"""Exp 10 Arm B generation + Arm C grading.

Usage: python run_gen_judge_10.py --stage gen_qwen|gen_nonqwen_iso|judge --items exp10_items.jsonl --out out_dir [--gpu_mem 0.80]

gen_qwen: Qwen3-8B and Qwen3-14B on all 225 items (ORIG, ISO_v2, MATCHED) with the Exp 09 system prompt,
          enable_thinking=False, temperature 0, max_tokens 2048 (PROTOCOL Arm B1).
gen_nonqwen_iso: Llama-3.1-8B-Instruct, DeepSeek-Math-7B-Instruct, Mistral-7B-Instruct-v0.2 on the 45 ISO_v2
          items with the exact Exp 09 prompt, temperature 0, max_tokens 1536 (PROTOCOL Arm B2).
judge: local Phi-4 grading of every gen_*.jsonl in out_dir, identical judge prompt to Exp 09.
"""
import argparse
import gc
import json
import os
import re
import time

import torch
from transformers import AutoTokenizer
from vllm import LLM, SamplingParams

H = "/lfs/skampere1/0/brando9/.cache/huggingface/hub/"
QWEN = [
    ("qwen3-8b", H + "models--Qwen--Qwen3-8B/snapshots/b968826d9c46dd6066d109eabc6255188de91218"),
    ("qwen3-14b", H + "models--Qwen--Qwen3-14B/snapshots/40c069824f4251a91eefaf281ebe4c544efd3e18"),
]
NONQWEN = [
    ("llama-3.1-8b-inst", H + "models--meta-llama--Llama-3.1-8B-Instruct/snapshots/0e9e39f249a16976918f6564b8830bc894c89659"),
    ("deepseek-math-7b-inst", H + "models--deepseek-ai--deepseek-math-7b-instruct/snapshots/0a5828f800a36df0fd7f0ed581b983246c0677ff"),
    ("mistral-7b-inst-v0.2", H + "models--mistralai--Mistral-7B-Instruct-v0.2/snapshots/41b61a33a2483885c981aa79e0df6b32407ed873"),
]
PHI4 = H + "models--microsoft--phi-4/snapshots/2db69c1c3e91a05d2c64a3185acfbaf36f744e25"

SYS_PROMPT = "Solve the math or physics problem carefully. Put your final answer inside \\boxed{...}."


def extract_final(text: str) -> str:
    # identical to Exp 09 run_gen_and_judge_09.extract_final
    if not text:
        return ""
    t = re.sub(r'<think>.*?</think>', '', text, flags=re.S).strip()
    if not t:
        t = text.strip()
    idx = t.rfind("\\boxed{")
    if idx != -1:
        depth = 0
        start = idx
        for j in range(idx + len("\\boxed{"), len(t)):
            if t[j] == "{":
                depth += 1
            elif t[j] == "}":
                if depth == 0:
                    return t[start:j+1].strip()
                depth -= 1
    lines = [ln.strip() for ln in t.splitlines() if ln.strip()]
    return lines[-1][:300] if lines else ""


def build_prompt(tok, question, qwen_nonthinking):
    msgs = [{"role": "user", "content": SYS_PROMPT + "\n\nProblem:\n" + question}]
    if qwen_nonthinking:
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def generate(models, items, out_dir, prefix, max_tok, max_len, qwen_nonthinking, gpu_mem):
    for short, hf_id in models:
        out_p = os.path.join(out_dir, f"{prefix}{short}.jsonl")
        if os.path.exists(out_p) and sum(1 for _ in open(out_p)) == len(items):
            print(f"[SKIP] {out_p}", flush=True)
            continue
        t0 = time.time()
        tok = AutoTokenizer.from_pretrained(hf_id, local_files_only=True, trust_remote_code=True)
        prompts = [build_prompt(tok, it["question"], qwen_nonthinking) for it in items]
        if short == models[0][0]:
            print("[PROMPT EXAMPLE]", repr(prompts[0][:600]), flush=True)
        llm = LLM(model=hf_id, dtype="bfloat16", gpu_memory_utilization=gpu_mem, max_model_len=max_len,
                  max_num_seqs=32, enforce_eager=True, trust_remote_code=True)
        outs = llm.generate(prompts, SamplingParams(temperature=0.0, max_tokens=max_tok))
        with open(out_p, "w") as fh:
            for it, p, o in zip(items, prompts, outs):
                txt = o.outputs[0].text
                fh.write(json.dumps({
                    "id": it["id"], "gen": it["gen"], "kind": it["kind"], "iso_type": it.get("iso_type"),
                    "question": it["question"], "reference": it["reference"], "model": short,
                    "prompt": p, "response": txt, "finish": o.outputs[0].finish_reason,
                    "n_out_tokens": len(o.outputs[0].token_ids), "final": extract_final(txt),
                }, ensure_ascii=False) + "\n")
        print(f"[GEN] Done {short} in {time.time()-t0:.1f}s -> {out_p}", flush=True)
        del llm, tok
        gc.collect()
        torch.cuda.empty_cache()


def judge(out_dir, gpu_mem):
    todo = []
    for fn in sorted(os.listdir(out_dir)):
        if fn.startswith("gen_") and fn.endswith(".jsonl"):
            short = fn[4:-6]
            jp = os.path.join(out_dir, f"j2phi4_{short}.jsonl")
            rows = [json.loads(l) for l in open(os.path.join(out_dir, fn))]
            if os.path.exists(jp) and sum(1 for _ in open(jp)) == len(rows):
                continue
            todo.append((short, jp, rows))
    if not todo:
        print("[J2] nothing to judge", flush=True)
        return
    tok = AutoTokenizer.from_pretrained(PHI4, local_files_only=True, trust_remote_code=True)
    llm = LLM(model=PHI4, dtype="bfloat16", gpu_memory_utilization=gpu_mem, max_model_len=4096,
              max_num_seqs=32, enforce_eager=True, trust_remote_code=True)
    sp = SamplingParams(temperature=0.0, max_tokens=16)
    for short, jp, rows in todo:
        prompts = []
        for r in rows:
            p_txt = (
                "You are a strict math and physics grader. Compare the student's final answer to the reference answer. "
                "Allow algebraic, symbolic, and numeric equivalence (within 1% rounding, SI constants like mu_0=4*pi*1e-7, "
                "and nonzero scalar multiples for normal vectors). Require correct signs, factors, and directions.\n\n"
                f"Question: {r['question'][:1200]}\n"
                f"Reference Answer: {str(r['reference'])[:600]}\n"
                f"Student Final Answer: {str(r['final'])[:600]}\n\n"
                "Reply with ONLY a single word: CORRECT or INCORRECT."
            )
            prompts.append(tok.apply_chat_template([{"role": "user", "content": p_txt}], tokenize=False, add_generation_prompt=True))
        outs = llm.generate(prompts, sp)
        with open(jp, "w") as fh:
            for r, o in zip(rows, outs):
                jt = o.outputs[0].text.strip()
                j_ok = bool(re.match(r'^CORRECT\b', jt, re.I)) and not bool(re.match(r'^INCORRECT\b', jt, re.I))
                fh.write(json.dumps({"id": r["id"], "gen": r["gen"], "kind": r["kind"], "j2_ok": j_ok, "j2_text": jt}) + "\n")
        print(f"[J2] Judged {short} ({len(rows)} rows) -> {jp}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True)
    ap.add_argument("--items", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--gpu_mem", type=float, default=0.80)
    ap.add_argument("--qwen_max_tokens", type=int, default=2048)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    items = [json.loads(l) for l in open(a.items)]
    if a.stage == "gen_qwen":
        generate(QWEN, items, a.out, "gen_", a.qwen_max_tokens, a.qwen_max_tokens + 2048, True, a.gpu_mem)
    elif a.stage == "gen_nonqwen_iso":
        iso = [it for it in items if it["kind"] == "iso"]
        assert len(iso) == 45
        generate(NONQWEN, iso, a.out, "gen_", 1536, 4096, False, a.gpu_mem)
    elif a.stage == "judge":
        judge(a.out, a.gpu_mem)
    else:
        raise SystemExit("bad stage")


if __name__ == "__main__":
    main()
