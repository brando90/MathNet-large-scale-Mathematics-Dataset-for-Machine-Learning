"""Exp 09 Arm B: Exact per-token NLL (question-only AND question+reference) on ORIG/ISO/MATCHED
across 2 independent-corpus reference models (Pythia-6.9B on The Pile, GPT-2-XL on WebText)
and 5 target models across 4 independent open-weight families."""
import gc
import json
import os
import sys
import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODELS = [
    ("pythia-6.9b", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--EleutherAI--pythia-6.9b/snapshots/c0e3eee36dc47af0c49f361c74cfe459c09f7f23"),
    ("gpt2-xl", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--openai-community--gpt2-xl/snapshots/15ea56dee5df4983c59b2538573817e1667135e2"),
    ("qwen3-8b-base", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--Qwen--Qwen3-8B-Base/snapshots/49e3418fbbbca6ecbdf9608b4d22e5a407081db4"),
    ("qwen3-14b", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--Qwen--Qwen3-14B/snapshots/40c069824f4251a91eefaf281ebe4c544efd3e18"),
    ("llama-3.1-8b-inst", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--meta-llama--Llama-3.1-8B-Instruct/snapshots/0e9e39f249a16976918f6564b8830bc894c89659"),
    ("deepseek-math-7b-inst", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--deepseek-ai--deepseek-math-7b-instruct/snapshots/0a5828f800a36df0fd7f0ed581b983246c0677ff"),
    ("mistral-7b-inst-v0.2", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--mistralai--Mistral-7B-Instruct-v0.2/snapshots/41b61a33a2483885c981aa79e0df6b32407ed873"),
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
    items_path = sys.argv[1]
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    items = [json.loads(l) for l in open(items_path)]

    for short, hf_id in MODELS:
        out_p = os.path.join(out_dir, f"nll_{short}.jsonl")
        if os.path.exists(out_p) and sum(1 for _ in open(out_p)) == len(items):
            print(f"[SKIP] {short} already done", flush=True)
            continue
        t0 = time.time()
        print(f"[NLL] Loading {short} ({hf_id})...", flush=True)
        tok = AutoTokenizer.from_pretrained(hf_id, local_files_only=True, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            hf_id,
            local_files_only=True,
            dtype=torch.bfloat16,
            trust_remote_code=True,
        )
        model.to("cuda:0")
        model.eval()
        with open(out_p, "w") as fh:
            for it in items:
                q_nll, q_tok = score_text(model, tok, it["question"])
                qr_nll, qr_tok = score_text(model, tok, it["question"] + "\n" + str(it["reference"]))
                fh.write(json.dumps({
                    "id": it["id"],
                    "gen": it["gen"],
                    "kind": it["kind"],
                    "iso_type": it.get("iso_type"),
                    "q_nll": round(q_nll, 6),
                    "q_tok": q_tok,
                    "qr_nll": round(qr_nll, 6),
                    "qr_tok": qr_tok,
                }) + "\n")
        print(f"[NLL] Done {short} in {time.time()-t0:.1f}s -> {out_p}", flush=True)
        del model, tok
        gc.collect()
        torch.cuda.empty_cache()

if __name__ == "__main__":
    main()
