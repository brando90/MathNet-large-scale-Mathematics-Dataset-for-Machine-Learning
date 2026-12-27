"""Exp 10 Arm B3: exact per-token NLL with the identical score_text as Exp 09 run_nll_09.py.

Usage: python run_nll_10.py items_v2.jsonl items_v1_check.jsonl out_dir
Scores the 45 ISO_v2 items and, in the same process, the 45 Exp 09 ISO items (scoring-identity check
against the saved Exp 09 nll_*.jsonl rows). Also records character lengths for per-character NLL.
"""
import gc
import json
import math
import os
import sys
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

H = "/lfs/skampere1/0/brando9/.cache/huggingface/hub/"
MODELS = [
    ("pythia-6.9b", H + "models--EleutherAI--pythia-6.9b/snapshots/c0e3eee36dc47af0c49f361c74cfe459c09f7f23"),
    ("gpt2-xl", H + "models--openai-community--gpt2-xl/snapshots/15ea56dee5df4983c59b2538573817e1667135e2"),
    ("qwen3-8b-base", H + "models--Qwen--Qwen3-8B-Base/snapshots/49e3418fbbbca6ecbdf9608b4d22e5a407081db4"),
    ("qwen3-14b", H + "models--Qwen--Qwen3-14B/snapshots/40c069824f4251a91eefaf281ebe4c544efd3e18"),
    ("llama-3.1-8b-inst", H + "models--meta-llama--Llama-3.1-8B-Instruct/snapshots/0e9e39f249a16976918f6564b8830bc894c89659"),
    ("deepseek-math-7b-inst", H + "models--deepseek-ai--deepseek-math-7b-instruct/snapshots/0a5828f800a36df0fd7f0ed581b983246c0677ff"),
    ("mistral-7b-inst-v0.2", H + "models--mistralai--Mistral-7B-Instruct-v0.2/snapshots/41b61a33a2483885c981aa79e0df6b32407ed873"),
]


def score_text(model, tok, text: str, max_len: int = 1024):
    ids = tok(text, return_tensors="pt", truncation=True, max_length=max_len)["input_ids"].to(model.device)
    if ids.shape[1] < 2:
        return float("nan"), 0
    with torch.no_grad():
        out = model(input_ids=ids, labels=ids)
        n_tok = ids.shape[1] - 1
        nll_per_tok = float(out.loss.item())
    return nll_per_tok, n_tok


def main():
    v2 = [json.loads(l) for l in open(sys.argv[1]) if json.loads(l)["kind"] == "iso"]
    v1 = [json.loads(l) for l in open(sys.argv[2])]
    out_dir = sys.argv[3]
    os.makedirs(out_dir, exist_ok=True)
    assert len(v2) == 45 and len(v1) == 45
    for short, hf_id in MODELS:
        p2 = os.path.join(out_dir, f"nll_{short}.jsonl")
        p1 = os.path.join(out_dir, f"nllcheck_exp09iso_{short}.jsonl")
        if os.path.exists(p2) and os.path.exists(p1):
            print("[SKIP]", short, flush=True)
            continue
        t0 = time.time()
        tok = AutoTokenizer.from_pretrained(hf_id, local_files_only=True, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(hf_id, local_files_only=True, dtype=torch.bfloat16, trust_remote_code=True)
        model.to("cuda:0")
        model.eval()
        for items, p in [(v2, p2), (v1, p1)]:
            with open(p, "w") as fh:
                for it in items:
                    q_nll, q_tok = score_text(model, tok, it["question"])
                    qr = it["question"] + "\n" + str(it["reference"])
                    qr_nll, qr_tok = score_text(model, tok, qr)
                    fh.write(json.dumps({
                        "id": it["id"], "gen": it["gen"], "kind": it["kind"], "iso_type": it.get("iso_type"),
                        "q_nll": round(q_nll, 6), "q_tok": q_tok, "qr_nll": round(qr_nll, 6), "qr_tok": qr_tok,
                        "q_chars": len(it["question"]), "qr_chars": len(qr),
                    }) + "\n")
        print(f"[NLL] Done {short} in {time.time()-t0:.1f}s", flush=True)
        del model, tok
        gc.collect()
        torch.cuda.empty_cache()


if __name__ == "__main__":
    main()
