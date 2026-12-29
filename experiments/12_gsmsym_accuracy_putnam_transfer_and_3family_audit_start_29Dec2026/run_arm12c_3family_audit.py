"""Experiment 12 Arm 12C: Three-Company Blinded Audit Completion (Google Gemini + OpenAI Codex + xAI Grok)
and Zero-Control-Reuse Verification on MathNet Arm 11A.

Executes strictly inside isolated /tmp directories containing ZERO repository files or blind keys:
  1. xAI Grok-4.7-High (`agent --mode ask --model grok-4.7-high -p`) on:
     - All 45 generator reference packets (arm11a_ref_packets.jsonl)
     - All 272 initial blind grade packets (arm11a_blind_packets.jsonl, 25k char limit -> 0 truncations)
     - All 62 extra blind grade packets (arm11a_extra_packets.jsonl)
  2. All 3 companies (`agy` gemini-4-carbon-high, `stanford-codex` codex exec, `agent` grok-4.7-high) on:
     - All 15 fresh REF_ERROR/decoy packets (arm12c_fresh_referr_packets.jsonl), guaranteeing 0/30
       unanimous_ctrl packets touch any scored row.
"""
import concurrent.futures
import json
import os
import re
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
E11 = os.path.abspath(os.path.join(HERE, "..", "11_blinded_audit_calibration_and_external_transfer_start_28Dec2026"))
OUT_DIR = os.path.join(HERE, "out", "arm12c")
BATCH_DIR = os.path.join(OUT_DIR, "batches")
os.makedirs(BATCH_DIR, exist_ok=True)


def load_jsonl(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def extract_json_array(text):
    text = text.strip()
    blocks = re.findall(r"```(?:json)?\s*(\[.*?\])\s*```", text, flags=re.S)
    candidates = blocks + [text]
    i = text.find("[")
    j = text.rfind("]")
    if i != -1 and j != -1 and j > i:
        candidates.append(text[i : j + 1])
    for cand in candidates:
        try:
            obj = json.loads(cand)
            if isinstance(obj, list) and all(isinstance(x, dict) for x in obj):
                return obj
        except Exception:
            pass
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("{") and line.endswith("}"):
            try:
                rows.append(json.loads(line))
            except Exception:
                pass
    if rows:
        return rows
    raise ValueError(f"Could not parse JSON array (len={len(text)}): {text[:300]!r}")


def call_family(family, prompt, workdir, timeout_s=360):
    clean_env = {k: v for k, v in os.environ.items() if k not in ("OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY")}
    if family == "grok":
        cmd = [
            "agent",
            "--trust",
            "--mode", "ask",
            "--model", "grok-4.7-high",
            "--output-format", "text",
            "-p", prompt,
        ]
        res = subprocess.run(cmd, cwd=workdir, env=clean_env, capture_output=True, text=True, timeout=timeout_s)
        if res.returncode != 0:
            raise RuntimeError(f"grok/agent failed rc={res.returncode}: {res.stderr[:400]}")
        return res.stdout
    elif family == "agy":
        cmd = [
            "agy",
            "--dangerously-skip-permissions",
            "--disable-slash-commands",
            "--model", "gemini-4-carbon-high",
            "--output-format", "text",
            "-p", prompt,
        ]
        res = subprocess.run(cmd, cwd=workdir, env=clean_env, capture_output=True, text=True, timeout=timeout_s)
        if res.returncode != 0:
            raise RuntimeError(f"agy failed rc={res.returncode}: {res.stderr[:400]}")
        return res.stdout
    elif family == "codex":
        out_file = os.path.join(workdir, "codex_last.txt")
        su_home = os.path.expanduser("~/.codex-su")
        env_cdx = dict(clean_env)
        if os.path.isdir(su_home):
            env_cdx["CODEX_HOME"] = su_home
        cmd = [
            "codex", "exec",
            "--ephemeral",
            "--web-search", "disabled",
            "--sandbox", "read-only",
            "--skip-git-repo-check",
            "-C", workdir,
            "-o", out_file,
            "-",
        ]
        res = subprocess.run(cmd, input=prompt, env=env_cdx, capture_output=True, text=True, timeout=timeout_s)
        if res.returncode != 0:
            raise RuntimeError(f"codex failed rc={res.returncode}: {res.stderr[:400]}")
        if os.path.exists(out_file) and os.path.getsize(out_file) > 0:
            return open(out_file).read()
        return res.stdout
    else:
        raise ValueError(family)


def build_ref_prompt(batch):
    payload = json.dumps(batch, indent=1, ensure_ascii=False)
    return (
        "You are an expert physicist and mathematician auditing textbook problem-reference pairs.\n"
        "Do NOT use web search or inspect any files. Evaluate each item purely from first principles.\n"
        "For EACH item in the JSON array below, verify whether `reference` is mathematically and physically\n"
        "correct and unambiguous for `question`:\n"
        "- Check signs, directions (e.g., electric field of positive charge points AWAY from the charge,\n"
        "  negative charge points TOWARDS), powers of 10, units, symbolic constants (mu_0, epsilon_0, pi),\n"
        "  differential equations, boundary conditions, and whether all referenced variables are defined.\n"
        "- Assign `status` strictly as one of:\n"
        "  * \"VALID\": mathematically and physically correct (minor formatting/unit style differences are fine)\n"
        "  * \"REF_ERROR\": mathematically or physically wrong reference (e.g., wrong sign/direction, missing factor, wrong exponent, NaN/Inf)\n"
        "  * \"AMBIGUOUS_OR_DUP\": question is underspecified/ill-posed so no unique answer exists, OR ambiguous wording makes reference non-unique\n"
        "Return ONLY a valid JSON array (no extra prose) with one object per input item in the exact schema:\n"
        "[{\"ref_id\": \"REF_01\", \"status\": \"VALID\", \"reason\": \"brief 1-sentence math/physics check\"}]\n\n"
        f"INPUT ITEMS ({len(batch)} items):\n{payload}\n"
    )


def build_grade_prompt(batch):
    clean_batch = []
    n_trunc = 0
    for x in batch:
        resp = x["model_response_full"]
        if len(resp) > 25000:
            resp = resp[:12500] + "\n...[MIDDLE TRUNCATED]...\n" + resp[-12500:]
            n_trunc += 1
        clean_batch.append({
            "blind_id": x["blind_id"],
            "question": x["question"],
            "generator_reference": x["generator_reference"],
            "model_response_full": resp,
        })
    assert n_trunc == 0, f"Unexpected >25k char truncation on {n_trunc} packets"
    payload = json.dumps(clean_batch, indent=1, ensure_ascii=False)
    return (
        "You are a strict, condition-blind mathematical and physical grader.\n"
        "Do NOT use web search or inspect any files. Grade ONLY from the text provided below.\n"
        "IMPORTANT RULES:\n"
        "1. Read the ENTIRE `model_response_full` (do NOT penalize multipart answers just because only one piece\n"
        "   appears inside the final \\boxed{...}; if the response explicitly and unambiguously gives all required\n"
        "   parts/regions/components in its conclusion, grade the full final answer!).\n"
        "2. However, be STRICT on mathematical and physical correctness: missing a symbolic variable (e.g., E/B\n"
        "   instead of E/(B*w)), wrong power of 10 (e.g., 2e-24 instead of 1e-6), wrong sign/direction, wrong\n"
        "   coefficient, or incomplete/truncated response that never reaches a final answer MUST be graded 0.\n"
        "3. Numeric tolerance: within 1% relative error (or standard physical constant rounding like g=9.8 vs 9.81,\n"
        "   mu_0=4*pi*1e-7) counts as equivalent. Algebraic equivalence (e.g., factored vs expanded, equivalent\n"
        "   normal vector up to nonzero scalar multiple for a plane equation) counts as equivalent.\n"
        "4. Output TWO independent binary integers (0 or 1) for EACH item:\n"
        "   - `matches_ref`: 1 if the model's full final answer is mathematically equivalent to `generator_reference`, else 0.\n"
        "   - `math_correct`: 1 if the model's full final answer is mathematically and physically correct for `question`\n"
        "     (even if `generator_reference` itself contains a sign/direction/formula error; e.g., positive charge E-field\n"
        "     pointing away when reference wrongly says towards -> matches_ref=0, math_correct=1), else 0.\n"
        "Return ONLY a valid JSON array (no extra prose) with one object per input item in the exact schema:\n"
        "[{\"blind_id\": \"BLIND_0001\", \"matches_ref\": 1, \"math_correct\": 1, \"short_reason\": \"<=20 words\"}]\n\n"
        f"INPUT ITEMS ({len(clean_batch)} items):\n{payload}\n"
    )


def run_batch(tag, task_kind, family, bidx, batch, id_key):
    out_path = os.path.join(BATCH_DIR, f"{tag}_{family}_b{bidx:02d}.json")
    expected_ids = [x[id_key] for x in batch]
    if os.path.exists(out_path):
        try:
            saved = json.load(open(out_path))
            if len(saved) == len(batch) and {r[id_key] for r in saved} == set(expected_ids):
                print(f"[SKIP] {tag} {family} b{bidx:02d} ({len(saved)}/{len(batch)})", flush=True)
                return saved
        except Exception:
            pass

    prompt = build_ref_prompt(batch) if task_kind == "ref" else build_grade_prompt(batch)
    last_err = None
    for attempt in range(1, 4):
        with tempfile.TemporaryDirectory(prefix=f"exp12c_{tag}_{family}_b{bidx:02d}_") as td:
            try:
                t0 = time.time()
                raw = call_family(family, prompt, td, timeout_s=420)
                parsed = extract_json_array(raw)
                by_id = {}
                for row in parsed:
                    rid = row.get(id_key)
                    if rid in expected_ids:
                        if task_kind == "ref":
                            st = str(row.get("status", "")).strip()
                            if st not in ("VALID", "REF_ERROR", "AMBIGUOUS_OR_DUP"):
                                raise ValueError(f"Bad status {st!r} for {rid}")
                            by_id[rid] = {"ref_id": rid, "status": st, "reason": str(row.get("reason", ""))[:300]}
                        else:
                            mr = int(row["matches_ref"])
                            mc = int(row["math_correct"])
                            if mr not in (0, 1) or mc not in (0, 1):
                                raise ValueError(f"Non-binary grade for {rid}")
                            by_id[rid] = {
                                "blind_id": rid,
                                "matches_ref": mr,
                                "math_correct": mc,
                                "short_reason": str(row.get("short_reason", ""))[:240],
                            }
                missing = [i for i in expected_ids if i not in by_id]
                if missing:
                    raise ValueError(f"Missing {len(missing)} IDs: {missing[:5]}")
                ordered = [by_id[i] for i in expected_ids]
                with open(out_path, "w") as fh:
                    json.dump(ordered, fh, indent=1, ensure_ascii=False)
                print(f"[DONE] {tag} {family} b{bidx:02d} ({len(ordered)} items) in {time.time()-t0:.1f}s (try {attempt})", flush=True)
                return ordered
            except Exception as e:
                last_err = e
                print(f"[WARN] {tag} {family} b{bidx:02d} try {attempt} failed: {e}", flush=True)
                time.sleep(3)
    raise RuntimeError(f"Batch {tag} {family} b{bidx:02d} failed after 3 tries: {last_err}")


def chunk(lst, n):
    return [lst[i : i + n] for i in range(0, len(lst), n)]


def write_merged(tag, fam, batches, out_fn):
    rows = []
    for bi in range(len(batches)):
        rows.extend(json.load(open(os.path.join(BATCH_DIR, f"{tag}_{fam}_b{bi:02d}.json"))))
    with open(os.path.join(OUT_DIR, out_fn), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[MERGED] {out_fn} ({len(rows)} rows)", flush=True)


def main():
    ref_items = load_jsonl(os.path.join(E11, "arm11a_ref_packets.jsonl"))
    init_items = load_jsonl(os.path.join(E11, "arm11a_blind_packets.jsonl"))
    extra_items = load_jsonl(os.path.join(E11, "arm11a_extra_packets.jsonl"))
    fresh_items = load_jsonl(os.path.join(HERE, "arm12c_fresh_referr_packets.jsonl"))

    ref_b = chunk(ref_items, 15)        # 3 batches
    init_b = chunk(init_items, 16)      # 17 batches
    extra_b = chunk(extra_items, 16)    # 4 batches
    fresh_b = chunk(fresh_items, 15)    # 1 batch

    jobs = []
    for bi, b in enumerate(ref_b):
        jobs.append(("ref45", "ref", "grok", bi, b, "ref_id"))
    for bi, b in enumerate(init_b):
        jobs.append(("init272", "grade", "grok", bi, b, "blind_id"))
    for bi, b in enumerate(extra_b):
        jobs.append(("extra62", "grade", "grok", bi, b, "blind_id"))
    for fam in ("grok", "agy", "codex"):
        for bi, b in enumerate(fresh_b):
            jobs.append(("fresh15", "grade", fam, bi, b, "blind_id"))

    print(f"Launching {len(jobs)} Arm 12C blind batches (max_workers=5)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(run_batch, *j) for j in jobs]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    write_merged("ref45", "grok", ref_b, "arm12c_ref_grok.jsonl")
    write_merged("init272", "grok", init_b, "arm12c_grade_init_grok.jsonl")
    write_merged("extra62", "grok", extra_b, "arm12c_grade_extra_grok.jsonl")
    for fam in ("grok", "agy", "codex"):
        write_merged("fresh15", fam, fresh_b, f"arm12c_fresh15_{fam}.jsonl")


if __name__ == "__main__":
    main()
