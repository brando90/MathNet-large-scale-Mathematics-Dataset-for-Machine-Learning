"""Exp 10 Arm B3 same-pass rescoring.

The Exp 10 identity check (out/nllcheck_exp09iso_*.jsonl vs saved Exp 09 ISO rows) did not match exactly
(bf16 kernel differences across GPU architectures / CPU), so ORIG and MATCHED NLL are rescored here in the
SAME process and on the SAME device as the ISO_v2 rows, for every NLL model.

Scores, per model: the 45 ISO_v2 items (-> nll_samepass_isov2_<m>.jsonl), the 45 Exp 09 ISO items
(-> nll_samepass_exp09iso_<m>.jsonl) and all 532 Exp 09 items (ORIG/ISO/MATCHED -> nll_samepass_exp09items_<m>.jsonl).
Same score_text as run_nll_10.py / run_nll_09.py, bf16.

Usage: python score_nll_samepass_10.py exp10_items.jsonl exp09_iso_items_for_nll_check.jsonl exp09_items.jsonl out_dir
Env: EXP10_ONLY_MODEL, NLL_DEVICE, EXP10_DEVICE_MAP, EXP10_MODEL_ROOT, EXP10_FLAT_MODELS
"""
import gc, json, os, sys, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_nll_10 import MODELS, score_text

v2 = [json.loads(l) for l in open(sys.argv[1]) if json.loads(l)["kind"] == "iso"]
v1 = [json.loads(l) for l in open(sys.argv[2])]
e9 = [json.loads(l) for l in open(sys.argv[3])]
out_dir = sys.argv[4]
os.makedirs(out_dir, exist_ok=True)
assert len(v2) == 45 and len(v1) == 45 and len(e9) == 532
only = os.environ.get("EXP10_ONLY_MODEL", "").strip()
dev = os.environ.get("NLL_DEVICE", "cuda:0")


def dump(model, tok, items, p):
    with open(p, "w") as fh:
        for it in items:
            q_nll, q_tok = score_text(model, tok, it["question"])
            qr = it["question"] + "\n" + str(it["reference"])
            qr_nll, qr_tok = score_text(model, tok, qr)
            fh.write(json.dumps({"id": it["id"], "gen": it["gen"], "kind": it["kind"], "iso_type": it.get("iso_type"),
                                 "q_nll": round(q_nll, 6), "q_tok": q_tok, "qr_nll": round(qr_nll, 6), "qr_tok": qr_tok,
                                 "q_chars": len(it["question"]), "qr_chars": len(qr)}) + "\n")


for short, hf_id in MODELS:
    if only and short != only:
        continue
    paths = [os.path.join(out_dir, f"nll_samepass_{t}_{short}.jsonl") for t in ("isov2", "exp09iso", "exp09items")]
    if all(os.path.exists(p) and os.path.getsize(p) > 0 for p in paths):
        print("[SKIP]", short, flush=True)
        continue
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(hf_id, local_files_only=True, trust_remote_code=True)
    if os.environ.get("EXP10_DEVICE_MAP"):
        model = AutoModelForCausalLM.from_pretrained(hf_id, local_files_only=True, dtype=torch.bfloat16, trust_remote_code=True, device_map=os.environ["EXP10_DEVICE_MAP"])
    else:
        model = AutoModelForCausalLM.from_pretrained(hf_id, local_files_only=True, dtype=torch.bfloat16, trust_remote_code=True)
        model.to(dev)
    model.eval()
    for items, p in zip((v2, v1, e9), paths):
        dump(model, tok, items, p)
    print(f"[NLL] Done {short} on {os.environ.get('EXP10_DEVICE_MAP') or dev} in {time.time()-t0:.1f}s", flush=True)
    del model, tok
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
