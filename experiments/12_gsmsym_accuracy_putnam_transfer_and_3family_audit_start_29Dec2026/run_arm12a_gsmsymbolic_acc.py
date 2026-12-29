"""Experiment 12 Arm 12A: Deterministic GSM-Symbolic Accuracy-vs-Naturalness Evaluation.

Evaluates the frozen 400-item Arm 11C GSM-Symbolic dataset (100 Oct-2021 GSM8K originals +
300 apple/GSM-Symbolic variants) with ZERO LLM judge (100% deterministic numeric equivalence
against `#### <number>`) and strict offline execution (no internet).

Supports:
  1. --mode vllm_http : calls an already-running localhost vLLM OpenAI-compatible server
                        (e.g., mercury1 127.0.0.1:18500 qwen3-14b, 127.0.0.1:18501 qwen3-32b-awq)
                        with temperature=0.0, max_tokens=512, enable_thinking=False.
  2. --mode hf_local  : offline HuggingFace AutoModelForCausalLM greedy generation (do_sample=False,
                        max_new_tokens=384) with per-sequence marker StoppingCriteria, plus optional
                        --also-score-nll single-pass teacher-forced q_nll and qr_nll scoring.
"""
import argparse
import concurrent.futures
from decimal import Decimal, InvalidOperation
from fractions import Fraction
import gc
import json
import os
import re
import time
import urllib.request

PROMPT_TEMPLATE = (
    "Solve the following math word problem concisely step-by-step (in at most 6 short lines). "
    "On the final line, write ONLY `#### <number>` with the final numeric answer "
    "(digits, optional minus sign and decimal point, no units or currency symbols).\n\n"
    "Problem:\n{question}"
)

NUM_RE = r"[-+]?\$?\s*[0-9][0-9,]*(?:\.[0-9]+)?(?:\s*/\s*[-+]?[0-9][0-9,]*)?"


def parse_rational(raw_str: str):
    if raw_str is None:
        return None
    s = raw_str.strip()
    s = re.sub(r"\\text\{[^}]*\}", "", s)
    s = s.replace("$", "").replace("%", "").replace(",", "").replace(" ", "").strip()
    s = s.rstrip(".")
    if not s:
        return None
    try:
        if "/" in s:
            num, den = s.split("/", 1)
            d_val = Fraction(Decimal(den))
            if d_val == 0:
                return None
            return Fraction(Decimal(num)) / d_val
        return Fraction(Decimal(s))
    except (InvalidOperation, ValueError, ZeroDivisionError):
        return None


def extract_gold_number(ref_text: str) -> Fraction:
    m = re.findall(r"####\s*(" + NUM_RE + r")", ref_text)
    assert m, f"Could not parse gold #### number from: {ref_text[-100:]!r}"
    val = parse_rational(m[-1])
    assert val is not None, f"Invalid gold rational from: {m[-1]!r}"
    return val


def extract_last_boxed(text: str):
    idx = text.rfind("\\boxed{")
    if idx == -1:
        return None
    depth = 0
    start = idx + len("\\boxed{")
    for j in range(start, len(text)):
        if text[j] == "{":
            depth += 1
        elif text[j] == "}":
            if depth == 0:
                inner = text[start:j].strip()
                inner = re.sub(r"\\d?frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", inner)
                m = re.findall(NUM_RE, inner)
                return m[-1] if m else None
            depth -= 1
    return None


def extract_pred_numbers(response: str):
    """Return (strict_raw, strict_val, lenient_raw, lenient_val) per PREREG.md §3.1."""
    if not response:
        return None, None, None, None
    clean = re.sub(r"<think>.*?</think>", "", response, flags=re.S).strip()
    if not clean:
        clean = response.strip()

    strict_raw = None
    # Priority 1: last #### <number>
    m_hash = re.findall(r"####\s*(" + NUM_RE + r")", clean)
    if m_hash:
        strict_raw = m_hash[-1]
    else:
        # Priority 2: last \boxed{...}
        b_raw = extract_last_boxed(clean)
        if b_raw is not None:
            strict_raw = b_raw
        else:
            # Priority 3: explicit "Final answer:" / "The answer is"
            m_ans = re.findall(r"(?:final\s+answer|the\s+answer\s+is)\s*[:=]?\s*(" + NUM_RE + r")", clean, flags=re.I)
            if m_ans:
                strict_raw = m_ans[-1]

    strict_val = parse_rational(strict_raw) if strict_raw is not None else None
    if strict_val is not None:
        return strict_raw, strict_val, strict_raw, strict_val

    # Secondary parser sensitivity: last standalone number in response
    all_nums = re.findall(NUM_RE, clean)
    lenient_raw = all_nums[-1] if all_nums else None
    lenient_val = parse_rational(lenient_raw) if lenient_raw is not None else None
    return None, None, lenient_raw, lenient_val


def is_equiv(pred: Fraction, gold: Fraction) -> bool:
    if pred is None or gold is None:
        return False
    diff = abs(float(pred - gold))
    tol = 1e-6 * max(1.0, abs(float(gold)))
    return diff <= tol


def score_row_dict(item, short_name, prompt_used, raw_resp, finish_reason, n_out_tok):
    gold = extract_gold_number(item["reference"])
    s_raw, s_val, l_raw, l_val = extract_pred_numbers(raw_resp)
    return {
        "id": item["id"],
        "gen": item["gen"],
        "original_id": item["original_id"],
        "kind": item["kind"],
        "model": short_name,
        "prompt": prompt_used,
        "response": raw_resp,
        "finish": finish_reason,
        "n_out_tokens": int(n_out_tok),
        "gold_num": str(gold),
        "pred_strict": str(s_val) if s_val is not None else None,
        "pred_strict_raw": s_raw,
        "strict_ok": int(is_equiv(s_val, gold)),
        "pred_lenient": str(l_val) if l_val is not None else None,
        "pred_lenient_raw": l_raw,
        "lenient_ok": int(is_equiv(l_val, gold)),
    }


def run_vllm_http(items, endpoint, model_id, short_name, out_path, max_tokens=512, workers=8):
    t0 = time.time()

    def call_one(it):
        user_msg = PROMPT_TEMPLATE.format(question=it["question"])
        payload = {
            "model": model_id,
            "messages": [{"role": "user", "content": user_msg}],
            "temperature": 0.0,
            "max_tokens": max_tokens,
            "chat_template_kwargs": {"enable_thinking": False},
        }
        for attempt in range(3):
            try:
                req = urllib.request.Request(
                    f"{endpoint.rstrip('/')}/v1/chat/completions",
                    data=json.dumps(payload).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                )
                resp = json.loads(urllib.request.urlopen(req, timeout=180).read())
                ch = resp["choices"][0]
                txt = ch["message"]["content"] or ""
                fin = ch.get("finish_reason") or "stop"
                ntok = resp.get("usage", {}).get("completion_tokens", 0)
                return score_row_dict(it, short_name, user_msg, txt, fin, ntok)
            except Exception as e:
                if attempt == 2:
                    raise
                time.sleep(2 * (attempt + 1))

    results_by_id = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futs = {ex.submit(call_one, it): it["id"] for it in items}
        for idx, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            r = fut.result()
            results_by_id[r["id"]] = r
            if idx % 50 == 0 or idx == len(items):
                print(f"  [vLLM {short_name}] {idx}/{len(items)} ({time.time()-t0:.1f}s)", flush=True)

    ordered = [results_by_id[it["id"]] for it in items]
    with open(out_path, "w") as fh:
        for r in ordered:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    acc = 100.0 * sum(r["strict_ok"] for r in ordered) / len(ordered)
    print(f"[DONE] {short_name} via vLLM in {time.time()-t0:.1f}s | overall strict_ok={acc:.2f}% -> {out_path}", flush=True)


def run_hf_local(items, model_path, short_name, out_path, qwen_nonthinking, batch_size, max_new_tokens, device_req, dtype_name, also_nll_path=None):
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer, StoppingCriteria, StoppingCriteriaList

    if device_req == "auto":
        device = "cuda:0" if torch.cuda.is_available() else "cpu"
    else:
        device = device_req

    dtype = torch.bfloat16 if dtype_name == "bfloat16" else torch.float32
    t0 = time.time()
    tok = AutoTokenizer.from_pretrained(model_path, local_files_only=True, trust_remote_code=True)
    tok.padding_side = "left"
    if tok.pad_token_id is None:
        tok.pad_token_id = tok.eos_token_id if tok.eos_token_id is not None else 0

    model = AutoModelForCausalLM.from_pretrained(
        model_path, local_files_only=True, dtype=dtype, trust_remote_code=True
    ).to(device)
    model.eval()
    print(f"[LOAD] {short_name} on {device} ({dtype_name}) in {time.time()-t0:.1f}s", flush=True)

    if also_nll_path and not (os.path.exists(also_nll_path) and sum(1 for _ in open(also_nll_path)) == len(items)):
        tn0 = time.time()
        with open(also_nll_path, "w") as nfh:
            for it in items:
                q = it["question"]
                qr = q + "\n" + it["reference"]
                q_ids = tok(q, return_tensors="pt", truncation=True, max_length=1024)["input_ids"].to(device)
                qr_ids = tok(qr, return_tensors="pt", truncation=True, max_length=1024)["input_ids"].to(device)
                with torch.no_grad():
                    ql = float(model(input_ids=q_ids, labels=q_ids).loss.item())
                    qrl = float(model(input_ids=qr_ids, labels=qr_ids).loss.item())
                nfh.write(json.dumps({
                    "id": it["id"], "gen": it["gen"], "kind": it["kind"], "model": short_name, "role": "post_2021_target",
                    "q_nll": round(ql, 6), "q_tok": int(q_ids.shape[1] - 1), "q_chars": len(q),
                    "qr_nll": round(qrl, 6), "qr_tok": int(qr_ids.shape[1] - 1), "qr_chars": len(qr),
                }) + "\n")
        print(f"[NLL DONE] {short_name} 400 items in {time.time()-tn0:.1f}s -> {also_nll_path}", flush=True)

    prompts = []
    for it in items:
        msg = [{"role": "user", "content": PROMPT_TEMPLATE.format(question=it["question"])}]
        if getattr(tok, "chat_template", None):
            if qwen_nonthinking:
                p = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False)
            else:
                p = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
        else:
            p = PROMPT_TEMPLATE.format(question=it["question"]) + "\n\nAnswer:\n"
        prompts.append(p)

    eos_ids = set()
    if isinstance(model.generation_config.eos_token_id, int):
        eos_ids.add(model.generation_config.eos_token_id)
    elif isinstance(model.generation_config.eos_token_id, (list, tuple)):
        eos_ids.update(model.generation_config.eos_token_id)
    if tok.eos_token_id is not None:
        eos_ids.add(tok.eos_token_id)

    marker_done_re = re.compile(r"####\s*[-+]?\$?\s*[0-9][0-9,]*(?:\.[0-9]+)?\s*(?:\n|$)")

    class BatchMarkerStop(StoppingCriteria):
        def __init__(self, prompt_len, batch_n):
            self.prompt_len = prompt_len
            self.done = [False] * batch_n
            self.cut_len = [None] * batch_n
            self.steps = 0

        def __call__(self, input_ids, scores, **kwargs):
            self.steps += 1
            for b in range(len(self.done)):
                if self.done[b]:
                    continue
                last_tok = int(input_ids[b, -1].item())
                if last_tok in eos_ids:
                    self.done[b] = True
                    self.cut_len[b] = int(input_ids.shape[1] - self.prompt_len)
                elif self.steps % 4 == 0:
                    gen_txt = tok.decode(input_ids[b, self.prompt_len:], skip_special_tokens=True)
                    # Check newline-terminated #### <num>\n so multi-digit numbers are never cut mid-digit!
                    if re.search(r"####\s*[-+]?\$?\s*[0-9][0-9,]*(?:\.[0-9]+)?\s*\n", gen_txt):
                        self.done[b] = True
                        self.cut_len[b] = int(input_ids.shape[1] - self.prompt_len)
            return all(self.done)

    # Sort indices by prompt length to minimize left-padding overhead, then restore exact order!
    indexed = sorted( range(len(items)), key=lambda i: len(prompts[i]) )
    results_by_idx = {}
    tg0 = time.time()

    for start in range(0, len(indexed), batch_size):
        b_idxs = indexed[start : start + batch_size]
        b_prompts = [prompts[i] for i in b_idxs]
        enc = tok(b_prompts, return_tensors="pt", padding=True, truncation=True, max_length=1024).to(device)
        plen = int(enc["input_ids"].shape[1])
        stopper = BatchMarkerStop(plen, len(b_idxs))
        with torch.no_grad():
            gen_ids = model.generate(
                **enc,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                pad_token_id=tok.pad_token_id,
                stopping_criteria=StoppingCriteriaList([stopper]),
            )
        for k, orig_idx in enumerate(b_idxs):
            n_gen = stopper.cut_len[k] if stopper.cut_len[k] is not None else int(gen_ids.shape[1] - plen)
            out_slice = gen_ids[k, plen : plen + n_gen].tolist()
            # Truncate at first EOS token if present
            for pos, tid in enumerate(out_slice):
                if tid in eos_ids:
                    out_slice = out_slice[:pos]
                    break
            txt = tok.decode(out_slice, skip_special_tokens=True)
            # If stopped on #### <number>\n, trim any trailing garbage emitted while waiting for sibling batch rows
            m_trim = re.search(r"(####\s*[-+]?\$?\s*[0-9][0-9,]*(?:\.[0-9]+)?)", txt)
            if m_trim and stopper.cut_len[k] is not None:
                txt_end = m_trim.end()
                # Keep up to end of line containing #### <number>
                nl = txt.find("\n", txt_end)
                if nl != -1:
                    txt = txt[:nl].strip()
            fin = "stop" if (stopper.done[k] or len(out_slice) < max_new_tokens) else "length"
            results_by_idx[orig_idx] = score_row_dict(items[orig_idx], short_name, prompts[orig_idx], txt, fin, len(out_slice))

        done_n = min(start + batch_size, len(items))
        print(f"  [HF {short_name}] {done_n}/{len(items)} ({time.time()-tg0:.1f}s)", flush=True)

    ordered = [results_by_idx[i] for i in range(len(items))]
    with open(out_path, "w") as fh:
        for r in ordered:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    acc = 100.0 * sum(r["strict_ok"] for r in ordered) / len(ordered)
    print(f"[DONE] {short_name} ({device}) in {time.time()-t0:.1f}s | overall strict_ok={acc:.2f}% -> {out_path}", flush=True)
    del model, tok
    gc.collect()
    if device.startswith("cuda"):
        torch.cuda.empty_cache()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["vllm_http", "hf_local"], required=True)
    ap.add_argument("--short-name", required=True)
    ap.add_argument("--endpoint", default="http://127.0.0.1:18500")
    ap.add_argument("--model-id", default="qwen3-14b")
    ap.add_argument("--model-path", default="")
    ap.add_argument("--qwen-nonthinking", type=int, default=0)
    ap.add_argument("--batch-size", type=int, default=32)
    ap.add_argument("--max-new-tokens", type=int, default=384)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float32"])
    ap.add_argument("--also-nll-path", default="")
    a = ap.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    items = [json.loads(l) for l in open(a.data) if l.strip()]
    assert len(items) == 400
    if os.path.exists(a.out) and sum(1 for _ in open(a.out)) == len(items):
        print(f"[SKIP] {a.out} already complete ({len(items)} rows)", flush=True)
        return

    if a.mode == "vllm_http":
        run_vllm_http(items, a.endpoint, a.model_id, a.short_name, a.out, max_tokens=512)
    else:
        run_hf_local(
            items, a.model_path, a.short_name, a.out,
            bool(a.qwen_nonthinking), a.batch_size, a.max_new_tokens,
            a.device, a.dtype, also_nll_path=(a.also_nll_path or None),
        )


if __name__ == "__main__":
    main()
