"""Experiment 12 Arm 12B: Putnam-AXIOM Third-Benchmark Same-Pass NLL & Temporal Split.

Scores the frozen 400-item Putnam-AXIOM dataset (100 Putnam originals [85 <=2019, 2 ==2020,
13 >=2021] paired with 300 strictly string-distinct Python functional variations) across
pre-2021 reference models (GPT-2-XL, Pythia-6.9B) and post-2021 target models in a single
PyTorch process per model (strict offline HF_HUB_OFFLINE=1, local_files_only=True).

Includes mandatory 10-item single-item vs right-padded batch parity assertion on every model.
"""
import argparse
import gc
import json
import os
import time

import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer


def score_single(model, tok, text: str, device: str, max_len: int = 1024):
    ids = tok(text, return_tensors="pt", truncation=True, max_length=max_len)["input_ids"].to(device)
    if ids.shape[1] < 2:
        return float("nan"), 0
    with torch.no_grad():
        out = model(input_ids=ids, labels=ids)
        return float(out.loss.item()), int(ids.shape[1] - 1)


def score_batched_rightpad(model, tok, texts, device: str, batch_size: int = 16, max_len: int = 1024):
    """Exact right-padded causal cross-entropy per sequence (mathematically invariant to right padding)."""
    pad_id = tok.pad_token_id if tok.pad_token_id is not None else (tok.eos_token_id or 0)
    enc_list = [tok(t, truncation=True, max_length=max_len)["input_ids"] for t in texts]
    # Sort by length to minimize right-pad waste, then restore original order
    order = sorted(range(len(texts)), key=lambda i: len(enc_list[i]))
    results = [None] * len(texts)

    for start in range(0, len(order), batch_size):
        b_idx = order[start : start + batch_size]
        seqs = [enc_list[i] for i in b_idx]
        max_l = max(len(s) for s in seqs)
        if max_l < 2:
            for i in b_idx:
                results[i] = (float("nan"), 0)
            continue
        inp = torch.full((len(seqs), max_l), pad_id, dtype=torch.long, device=device)
        att = torch.zeros((len(seqs), max_l), dtype=torch.long, device=device)
        for k, s in enumerate(seqs):
            inp[k, : len(s)] = torch.tensor(s, dtype=torch.long, device=device)
            att[k, : len(s)] = 1
        with torch.no_grad():
            logits = model(input_ids=inp, attention_mask=att).logits
            for k, orig_i in enumerate(b_idx):
                L = len(seqs[k])
                if L < 2:
                    results[orig_i] = (float("nan"), 0)
                else:
                    loss_val = F.cross_entropy(
                        logits[k, : L - 1].float(),
                        inp[k, 1:L],
                        reduction="mean",
                    )
                    results[orig_i] = (float(loss_val.item()), int(L - 1))
    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--models-json", required=True, help="JSON list of [short_name, local_path, role]")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float32"])
    ap.add_argument("--batch-size", type=int, default=16)
    ap.add_argument("--out-prefix", default="putnam_nll_")
    a = ap.parse_args()

    os.makedirs(a.out_dir, exist_ok=True)
    rows = [json.loads(l) for l in open(a.data) if l.strip()]
    assert len(rows) == 400
    device = ("cuda:0" if torch.cuda.is_available() else "cpu") if a.device == "auto" else a.device
    dtype = torch.bfloat16 if a.dtype == "bfloat16" else torch.float32
    tol = 1.5e-2 if a.dtype == "bfloat16" else 1e-4

    models = json.load(open(a.models_json))
    q_texts = [r["question"] for r in rows]
    qr_texts = [r["question"] + "\n" + r["reference"] for r in rows]

    for short, hf_path, role in models:
        out_p = os.path.join(a.out_dir, f"{a.out_prefix}{short}.jsonl")
        if os.path.exists(out_p) and sum(1 for _ in open(out_p)) == len(rows):
            print(f"[SKIP] {out_p} already complete", flush=True)
            continue
        t0 = time.time()
        tok = AutoTokenizer.from_pretrained(hf_path, local_files_only=True, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            hf_path, local_files_only=True, dtype=dtype, trust_remote_code=True
        ).to(device)
        model.eval()
        print(f"[LOAD] {short} on {device} ({a.dtype}) in {time.time()-t0:.1f}s", flush=True)

        # Mandatory 10-item single vs batched parity check (PREREG.md §3.2)
        chk_texts = qr_texts[:10]
        b_chk = score_batched_rightpad(model, tok, chk_texts, device, batch_size=5, max_len=1024)
        s_chk = [score_single(model, tok, t, device, max_len=1024) for t in chk_texts]
        max_diff = max(abs(b_chk[i][0] - s_chk[i][0]) for i in range(10))
        tok_match = all(b_chk[i][1] == s_chk[i][1] for i in range(10))
        print(f"  [PARITY] {short}: max_abs_diff={max_diff:.6f}, tok_match={tok_match}", flush=True)
        assert tok_match and max_diff < tol, f"Parity check failed for {short}: max_diff={max_diff} >= {tol}"

        q_scores = score_batched_rightpad(model, tok, q_texts, device, batch_size=a.batch_size, max_len=1024)
        print(f"  [Q DONE] {short} in {time.time()-t0:.1f}s", flush=True)
        qr_scores = score_batched_rightpad(model, tok, qr_texts, device, batch_size=a.batch_size, max_len=1024)

        with open(out_p, "w") as fh:
            for it, (qn, qt), (qrn, qrt) in zip(rows, q_scores, qr_scores):
                q = it["question"]
                qr = q + "\n" + it["reference"]
                rec = {
                    "id": it["id"],
                    "gen": it["gen"],
                    "kind": it["kind"],
                    "model": short,
                    "role": role,
                    "q_nll": round(qn, 6),
                    "q_tok": qt,
                    "q_chars": len(q),
                    "qr_nll": round(qrn, 6),
                    "qr_tok": qrt,
                    "qr_chars": len(qr),
                    "parity_max_diff": round(max_diff, 6),
                }
                for opt_k in ("year", "era", "var_type"):
                    if opt_k in it:
                        rec[opt_k] = it[opt_k]
                fh.write(json.dumps(rec) + "\n")
        print(f"[DONE] {short} ({role}) in {time.time()-t0:.1f}s -> {out_p}", flush=True)
        del model, tok
        gc.collect()
        if device.startswith("cuda"):
            torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
