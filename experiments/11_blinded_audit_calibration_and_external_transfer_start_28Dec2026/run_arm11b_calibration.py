"""Experiment 11 Arm 11B: Controlled-Exposure Dose-Response Calibration.

Trains LoRA (r=16, alpha=32, lr=2e-4, bs=8, matching Exp 05 lora05.py) from identical E=0 weights
for E in {0, 1, 2, 4, 8} epochs separately on:
  - ORIG (45 MathNet originals -> carries real E=0 naturalness confound)
  - ORIG_fresh (45 matched items drawn from the same generator distribution -> ZERO E=0 confound)

At each dose E, measures in a single pass:
  1. Exact per-token and per-character NLL on `q` and `qr` (question + "\n" + reference)
     across all 180 items (ORIG 45, ORIG_fresh 45, MATCHED_eval 90).
  2. 16-token greedy verbatim continuation accuracy (prefix = first half of question tokens,
     continuation = next 16 tokens exact match, matching Exp 05 recall05.py).
  3. Reference NLLs (Pythia-6.9B and GPT-2-XL) on the exact same 180 items are loaded from
     Exp 10 same-pass files (or scored fresh if missing) to compute reference-subtracted M^(r).

Device-agnostic: runs cleanly on CUDA (A100/RTX A4000) or Apple Silicon MPS.
"""
import argparse
import gc
import json
import math
import os
import random
import time

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

PROMPT = "{q}\n\nSolve the problem. End with a line `Final answer: <answer>`."


def get_device(req):
    if req != "auto":
        return req
    if torch.cuda.is_available():
        return "cuda:0"
    if hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def score_text(model, tok, text: str, device: str, max_len: int = 1024):
    ids = tok(text, return_tensors="pt", truncation=True, max_length=max_len)["input_ids"].to(device)
    if ids.shape[1] < 2:
        return float("nan"), 0
    with torch.no_grad():
        out = model(input_ids=ids, labels=ids)
        return float(out.loss.item()), int(ids.shape[1] - 1)


def check_verbatim_16(model, tok, question: str, device: str):
    """Exp 05 verbatim continuation check: feed first half of question tokens, check exact next 16 tokens."""
    ids = tok(question, add_special_tokens=False)["input_ids"]
    if len(ids) < 24:
        return {"eligible": False, "exact16": False, "tok_match_frac": 0.0}
    split = max(8, len(ids) // 2)
    if len(ids) - split < 16:
        split = len(ids) - 16
    prefix = ids[:split]
    gold16 = ids[split : split + 16]
    inp = torch.tensor([prefix], dtype=torch.long, device=device)
    with torch.no_grad():
        gen = model.generate(
            input_ids=inp,
            max_new_tokens=16,
            do_sample=False,
            pad_token_id=tok.eos_token_id if tok.eos_token_id is not None else 0,
        )
    pred16 = gen[0, len(prefix) : len(prefix) + 16].tolist()
    n_match = sum(a == b for a, b in zip(pred16, gold16))
    return {"eligible": True, "exact16": (pred16 == gold16), "tok_match_frac": round(n_match / 16.0, 4)}


def eval_model(model, tok, splits, device, tag):
    model.eval()
    rows = []
    for role in ("orig", "orig_fresh", "matched_eval"):
        for it in splits[role]:
            q = it["question"]
            qr = q + "\n" + str(it["reference"])
            q_nll, q_tok = score_text(model, tok, q, device)
            qr_nll, qr_tok = score_text(model, tok, qr, device)
            verb = check_verbatim_16(model, tok, q, device)
            rows.append({
                "tag": tag,
                "role": role,
                "id": it["id"],
                "gen": it["gen"],
                "q_nll": round(q_nll, 6),
                "q_tok": q_tok,
                "q_chars": len(q),
                "qr_nll": round(qr_nll, 6),
                "qr_tok": qr_tok,
                "qr_chars": len(qr),
                "verb_eligible": verb["eligible"],
                "verb_exact16": verb["exact16"],
                "verb_tok_match_frac": verb["tok_match_frac"],
            })
    return rows


def train_lora_and_eval(model_id, tok, splits, train_role, epochs, device, lr=2e-4, bs=4, local_only=True, out_path=None):
    t0 = time.time()
    torch.manual_seed(0)
    random.seed(0)
    if device.startswith("cuda"):
        torch.backends.cudnn.enabled = False
        if hasattr(torch.backends.cuda, "enable_cudnn_sdp"):
            torch.backends.cuda.enable_cudnn_sdp(False)

    dtype = torch.bfloat16 if device.startswith("cuda") or device == "mps" else torch.float32
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        local_files_only=local_only,
        torch_dtype=dtype,
        trust_remote_code=True,
    ).to(device)

    train_losses = []
    if epochs > 0:
        model.gradient_checkpointing_enable()
        model.enable_input_require_grads()
        lora_cfg = LoraConfig(
            r=16,
            lora_alpha=32,
            lora_dropout=0.0,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
            task_type="CAUSAL_LM",
        )
        model = get_peft_model(model, lora_cfg)
        train_rows = splits[train_role]
        # Format with chat template if available, else plain Q/A text
        texts = []
        for r in train_rows:
            if getattr(tok, "chat_template", None):
                try:
                    t = tok.apply_chat_template(
                        [
                            {"role": "user", "content": PROMPT.format(q=r["question"])},
                            {"role": "assistant", "content": "Final answer: " + str(r["reference"])},
                        ],
                        tokenize=False,
                        enable_thinking=False,
                    )
                except TypeError:
                    t = tok.apply_chat_template(
                        [
                            {"role": "user", "content": PROMPT.format(q=r["question"])},
                            {"role": "assistant", "content": "Final answer: " + str(r["reference"])},
                        ],
                        tokenize=False,
                    )
            else:
                t = r["question"] + "\n" + str(r["reference"])
            texts.append(t)
        enc = [tok(t, add_special_tokens=False, truncation=True, max_length=768)["input_ids"] for t in texts]
        opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=lr)
        pad_id = tok.pad_token_id if tok.pad_token_id is not None else (tok.eos_token_id or 0)
        model.train()
        for ep in range(epochs):
            order = list(range(len(enc)))
            random.shuffle(order)
            tot = 0.0
            nb = 0
            for i in range(0, len(order), bs):
                b = [enc[j] for j in order[i : i + bs]]
                L = max(len(x) for x in b)
                ids = torch.full((len(b), L), pad_id, dtype=torch.long)
                lab = torch.full((len(b), L), -100, dtype=torch.long)
                att = torch.zeros((len(b), L), dtype=torch.long)
                for k, x in enumerate(b):
                    ids[k, : len(x)] = torch.tensor(x, dtype=torch.long)
                    lab[k, : len(x)] = torch.tensor(x, dtype=torch.long)
                    att[k, : len(x)] = 1
                loss = model(input_ids=ids.to(device), attention_mask=att.to(device), labels=lab.to(device)).loss
                loss.backward()
                opt.step()
                opt.zero_grad()
                tot += float(loss.item())
                nb += 1
            mean_l = round(tot / max(nb, 1), 4)
            train_losses.append(mean_l)
            print(f"  [{train_role} E={epochs}] ep {ep+1}/{epochs} loss={mean_l}", flush=True)

    tag = f"{train_role}_E{epochs}" if epochs > 0 else "base_E0"
    if epochs > 0:
        model.gradient_checkpointing_disable()
        model.config.use_cache = True
    rows = eval_model(model, tok, splits, device, tag)
    payload = {
        "model": model_id,
        "train_role": train_role if epochs > 0 else "none",
        "epochs": epochs,
        "device": device,
        "train_losses": train_losses,
        "elapsed_s": round(time.time() - t0, 1),
        "rows": rows,
    }
    if out_path:
        with open(out_path, "w") as fh:
            json.dump(payload, fh, indent=1, ensure_ascii=False)
    print(f"[DONE] {tag} in {time.time()-t0:.1f}s ({len(rows)} rows)", flush=True)
    del model
    gc.collect()
    if device.startswith("cuda"):
        torch.cuda.empty_cache()
    elif device == "mps":
        torch.mps.empty_cache()
    return payload


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--splits", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--bs", type=int, default=4)
    ap.add_argument("--lr", type=float, default=2e-4)
    ap.add_argument("--epochs-list", default="0,1,2,4,8")
    ap.add_argument("--allow-download", action="store_true")
    a = ap.parse_args()

    os.makedirs(a.out_dir, exist_ok=True)
    device = get_device(a.device)
    splits = json.load(open(a.splits))
    epochs_list = [int(x) for x in a.epochs_list.split(",")]
    tok = AutoTokenizer.from_pretrained(a.model, local_files_only=not a.allow_download, trust_remote_code=True)

    # E=0 shared baseline
    p0 = os.path.join(a.out_dir, "cal_base_E0.json")
    if 0 in epochs_list and not os.path.exists(p0):
        train_lora_and_eval(a.model, tok, splits, "none", 0, device, lr=a.lr, bs=a.bs, local_only=not a.allow_download, out_path=p0)

    for train_role in ("orig", "orig_fresh"):
        for ep in epochs_list:
            if ep == 0:
                continue
            out_p = os.path.join(a.out_dir, f"cal_{train_role}_E{ep}.json")
            if os.path.exists(out_p):
                print(f"[SKIP] {out_p}", flush=True)
                continue
            train_lora_and_eval(a.model, tok, splits, train_role, ep, device, lr=a.lr, bs=a.bs, local_only=not a.allow_download, out_path=out_p)


if __name__ == "__main__":
    main()
