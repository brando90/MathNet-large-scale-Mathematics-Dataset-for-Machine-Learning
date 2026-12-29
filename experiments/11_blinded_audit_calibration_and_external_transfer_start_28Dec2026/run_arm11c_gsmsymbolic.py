"""Experiment 11 Arm 11C: External Benchmark Replication on apple/GSM-Symbolic.

Downloads/loads apple/GSM-Symbolic (`main` config) and openai/gsm8k (`main`, `test` split)
BEFORE scoring (no internet during NLL scoring), pairs all 100 original GSM8K problems with
3 deterministic symbolic regenerations each (seed=42, 400 total items), and scores exact
same-pass per-token and per-character NLL (`q` and `qr`) across:
  - Temporally pre-GSM8K references (GSM8K released Oct 2021):
      * openai-community/gpt2-xl (WebText, 2019)
      * EleutherAI/pythia-6.9b   (The Pile, 2020)
  - Post-2021 open-weight target models (all available local snapshots passed via --models).
"""
import argparse
import collections
import gc
import json
import os
import random
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def prepare_dataset(out_path):
    if os.path.exists(out_path):
        rows = [json.loads(l) for l in open(out_path) if l.strip()]
        if len(rows) == 400:
            print(f"[SKIP] dataset exists: {out_path} ({len(rows)} rows)", flush=True)
            return rows
    from datasets import load_dataset
    ds = load_dataset("apple/GSM-Symbolic", name="main", split="test")
    by_oid = collections.defaultdict(list)
    for r in ds:
        by_oid[int(r["original_id"])].append(r)

    oids = sorted(by_oid.keys())
    assert len(oids) == 100, f"Expected 100 original_ids, got {len(oids)}"
    rng = random.Random(42)
    rows = []
    for oid in oids:
        grp = sorted(by_oid[oid], key=lambda x: int(x["instance"]))
        ref0 = grp[0]
        rows.append({
            "id": f"gsm8k_{oid}#orig",
            "gen": f"gsm8k_{oid}",
            "original_id": oid,
            "kind": "original",
            "question": ref0["original_question"].strip(),
            "reference": ref0["original_answer"].strip(),
        })
        chosen = rng.sample(grp, 3)
        for k, sym in enumerate(chosen):
            rows.append({
                "id": f"gsm8k_{oid}#sym_{sym['instance']}",
                "gen": f"gsm8k_{oid}",
                "original_id": oid,
                "kind": "symbolic",
                "instance": int(sym["instance"]),
                "question": sym["question"].strip(),
                "reference": sym["answer"].strip(),
            })
    assert len(rows) == 400
    with open(out_path, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[DATA] Wrote {len(rows)} GSM-Symbolic rows to {out_path}", flush=True)
    return rows


def score_text(model, tok, text: str, device: str, max_len: int = 1024):
    ids = tok(text, return_tensors="pt", truncation=True, max_length=max_len)["input_ids"].to(device)
    if ids.shape[1] < 2:
        return float("nan"), 0
    with torch.no_grad():
        out = model(input_ids=ids, labels=ids)
        return float(out.loss.item()), int(ids.shape[1] - 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--models-json", required=True, help="JSON list of [short_name, hf_path_or_id, role]")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--allow-download", action="store_true")
    a = ap.parse_args()

    os.makedirs(a.out_dir, exist_ok=True)
    rows = prepare_dataset(a.data)
    if a.device == "auto":
        if torch.cuda.is_available():
            device = "cuda:0"
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            device = "mps"
        else:
            device = "cpu"
    else:
        device = a.device

    models = json.load(open(a.models_json))
    for short, hf_id, role in models:
        out_p = os.path.join(a.out_dir, f"gsmsym_nll_{short}.jsonl")
        if os.path.exists(out_p) and sum(1 for _ in open(out_p)) == len(rows):
            print(f"[SKIP] {short}", flush=True)
            continue
        t0 = time.time()
        tok = AutoTokenizer.from_pretrained(hf_id, local_files_only=not a.allow_download, trust_remote_code=True)
        dtype = torch.bfloat16 if device.startswith("cuda") or device == "mps" else torch.float32
        model = AutoModelForCausalLM.from_pretrained(
            hf_id, local_files_only=not a.allow_download, torch_dtype=dtype, trust_remote_code=True
        ).to(device)
        model.eval()
        with open(out_p, "w") as fh:
            for it in rows:
                q = it["question"]
                qr = q + "\n" + it["reference"]
                q_nll, q_tok = score_text(model, tok, q, device)
                qr_nll, qr_tok = score_text(model, tok, qr, device)
                fh.write(json.dumps({
                    "id": it["id"],
                    "gen": it["gen"],
                    "kind": it["kind"],
                    "model": short,
                    "role": role,
                    "q_nll": round(q_nll, 6),
                    "q_tok": q_tok,
                    "q_chars": len(q),
                    "qr_nll": round(qr_nll, 6),
                    "qr_tok": qr_tok,
                    "qr_chars": len(qr),
                }) + "\n")
        print(f"[DONE] {short} ({role}) on {device} in {time.time()-t0:.1f}s", flush=True)
        del model, tok
        gc.collect()
        if device.startswith("cuda"):
            torch.cuda.empty_cache()
        elif device == "mps":
            torch.mps.empty_cache()


if __name__ == "__main__":
    main()
