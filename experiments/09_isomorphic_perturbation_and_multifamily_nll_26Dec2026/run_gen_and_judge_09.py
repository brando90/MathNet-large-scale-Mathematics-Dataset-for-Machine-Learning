"""Exp 09 Arm C: Greedy generation (temp=0) on ORIG/ISO/MATCHED across 4 independent open model families
+ local Phi-4 (J2) judging for 100% coverage alongside deterministic SymPy v2."""
import gc
import json
import os
import re
import sys
import time
import torch
from vllm import LLM, SamplingParams
from transformers import AutoTokenizer

GEN_MODELS = [
    ("llama-3.1-8b-inst", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--meta-llama--Llama-3.1-8B-Instruct/snapshots/0e9e39f249a16976918f6564b8830bc894c89659", "all_sub", 1536, False),
    ("deepseek-math-7b-inst", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--deepseek-ai--deepseek-math-7b-instruct/snapshots/0a5828f800a36df0fd7f0ed581b983246c0677ff", "all_sub", 1536, False),
    ("mistral-7b-inst-v0.2", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--mistralai--Mistral-7B-Instruct-v0.2/snapshots/41b61a33a2483885c981aa79e0df6b32407ed873", "all_sub", 1536, False),
    ("qwen3-8b", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--Qwen--Qwen3-8B/snapshots/b968826d9c46dd6066d109eabc6255188de91218", "orig_iso", 4096, True),
    ("qwen3-14b", "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--Qwen--Qwen3-14B/snapshots/40c069824f4251a91eefaf281ebe4c544efd3e18", "orig_iso", 4096, True),
]

SYS_PROMPT = "Solve the math or physics problem carefully. Put your final answer inside \\boxed{...}."

def extract_final(text: str) -> str:
    if not text:
        return ""
    # Strip <think>...</think> if present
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

def build_prompt(tok, question: str, is_qwen3: bool):
    msgs = [{"role": "user", "content": SYS_PROMPT + "\n\nProblem:\n" + question}]
    try:
        if is_qwen3:
            return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=True)
        return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
    except Exception:
        return SYS_PROMPT + "\n\nProblem:\n" + question + "\n\nSolution:\n"

def run_generations(items, out_dir):
    for short, hf_id, mode, max_tok, is_qwen3 in GEN_MODELS:
        out_p = os.path.join(out_dir, f"gen_{short}.jsonl")
        sub = [it for it in items if (it["kind"] in ("original", "iso") if mode == "orig_iso" else it["in_gen_sub"])]
        if os.path.exists(out_p) and sum(1 for _ in open(out_p)) == len(sub):
            print(f"[SKIP GEN] {short} already done ({len(sub)} rows)", flush=True)
            continue
        t0 = time.time()
        print(f"[GEN] Loading {short} ({hf_id}) for {len(sub)} items...", flush=True)
        tok = AutoTokenizer.from_pretrained(hf_id, local_files_only=True, trust_remote_code=True)
        prompts = [build_prompt(tok, it["question"], is_qwen3) for it in sub]
        llm = LLM(
            model=hf_id,
            dtype="bfloat16",
            gpu_memory_utilization=0.55,
            max_model_len=4096 if not is_qwen3 else 6144,
            max_num_seqs=32,
            enforce_eager=True,
            trust_remote_code=True,
        )
        sp = SamplingParams(temperature=0.0, max_tokens=max_tok)
        outs = llm.generate(prompts, sp)
        with open(out_p, "w") as fh:
            for it, o in zip(sub, outs):
                txt = o.outputs[0].text
                fin = extract_final(txt)
                fh.write(json.dumps({
                    "id": it["id"],
                    "gen": it["gen"],
                    "kind": it["kind"],
                    "iso_type": it.get("iso_type"),
                    "question": it["question"],
                    "reference": it["reference"],
                    "model": short,
                    "response": txt,
                    "finish": o.outputs[0].finish_reason,
                    "final": fin,
                }, ensure_ascii=False) + "\n")
        print(f"[GEN] Done {short} in {time.time()-t0:.1f}s -> {out_p}", flush=True)
        del llm, tok
        gc.collect()
        torch.cuda.empty_cache()

def run_phi4_judge(out_dir):
    all_to_judge = []
    for short, _, _, _, _ in GEN_MODELS:
        gen_p = os.path.join(out_dir, f"gen_{short}.jsonl")
        j_p = os.path.join(out_dir, f"j2phi4_{short}.jsonl")
        if os.path.exists(j_p) and sum(1 for _ in open(j_p)) == sum(1 for _ in open(gen_p)):
            print(f"[SKIP J2] {short} already judged", flush=True)
            continue
        rows = [json.loads(l) for l in open(gen_p)]
        all_to_judge.append((short, j_p, rows))
    if not all_to_judge:
        return
    t0 = time.time()
    hf_id = "/lfs/skampere1/0/brando9/.cache/huggingface/hub/models--microsoft--phi-4/snapshots/2db69c1c3e91a05d2c64a3185acfbaf36f744e25"
    print(f"[J2] Loading Phi-4 ({hf_id}) to judge {sum(len(r) for _,_,r in all_to_judge)} rows...", flush=True)
    tok = AutoTokenizer.from_pretrained(hf_id, local_files_only=True, trust_remote_code=True)
    llm = LLM(
        model=hf_id,
        dtype="bfloat16",
        gpu_memory_utilization=0.55,
        max_model_len=4096,
        max_num_seqs=32,
        enforce_eager=True,
        trust_remote_code=True,
    )
    sp = SamplingParams(temperature=0.0, max_tokens=16)
    for short, j_p, rows in all_to_judge:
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
            msgs = [{"role": "user", "content": p_txt}]
            prompts.append(tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True))
        outs = llm.generate(prompts, sp)
        with open(j_p, "w") as fh:
            for r, o in zip(rows, outs):
                jt = o.outputs[0].text.strip()
                j_ok = bool(re.match(r'^CORRECT\b', jt, re.I)) and not bool(re.match(r'^INCORRECT\b', jt, re.I))
                fh.write(json.dumps({"id": r["id"], "gen": r["gen"], "kind": r["kind"], "j2_ok": j_ok, "j2_text": jt}) + "\n")
        print(f"[J2] Judged {short} ({len(rows)} rows) -> {j_p}", flush=True)
    print(f"[J2] All judging done in {time.time()-t0:.1f}s", flush=True)
    del llm, tok
    gc.collect()
    torch.cuda.empty_cache()

def main():
    items_path = sys.argv[1]
    out_dir = sys.argv[2]
    items = [json.loads(l) for l in open(items_path)]
    run_generations(items, out_dir)
    run_phi4_judge(out_dir)

if __name__ == "__main__":
    main()
