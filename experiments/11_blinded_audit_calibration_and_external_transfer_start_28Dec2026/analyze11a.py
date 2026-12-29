"""Analyze Experiment 11 Arm 11A (Post-QA Uniform Content-Hashed Edition).

Resolutions applied from dual-family QA (Codex gpt-6.3-astra + Gemini Carbon High):
1. Keys all audited grades by exact SHA-256 of (question, generator_reference, model_response_full),
   guaranteeing ZERO contradictory grades on byte-identical responses across 2,048 and 4,096 budgets.
2. Incorporates all 62 extra blinded completion packets (covering 100% of remaining rows on all 7
   unanimous REF_ERROR generators across all 3 runs + 100% of changed S2=False rows in 4,096).
3. Holds the unequal-probability 30-row unanimous (S2 == J2) control diagnostic strictly separate
   from all main estimators (eliminating selection bias).
4. Reports BOTH uniform grading policies cleanly side-by-side:
   - AUDITED_MATH (Uniform): uses blind dual-family math_correct on 100% of REF_ERROR-generator rows,
     100% of S2=None rows, 100% of S2!=J2 rows, and 100% of changed 4096 S2=False rows (content-hash unified);
     S2 otherwise.
   - S2_PLUS_REFERR_MATH (Strict S2 sensitivity): uses blind dual-family math_correct ONLY on S2=None
     and 100% of REF_ERROR-generator rows (never overriding S2 on non-REF_ERROR generators).
   - AUDITED_REF (Uniform): same uniform coverage as AUDITED_MATH using matches_ref.
   - Single-family (AGY_MATH, CODEX_MATH), Union (OR_MATH), and Clean-22 (AUDITED_CLEAN) sensitivities.
"""
import collections
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E10 = os.path.join(HERE, "..", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")
OUT = os.path.join(HERE, "out")
sys.path.insert(0, E10)
from cpu_cleanup import boot_equal, by_gen  # noqa: E402


def load_jsonl(p):
    with open(p) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def content_hash(q, ref, resp):
    h = hashlib.sha256()
    h.update(q.encode("utf-8"))
    h.update(b"\x00")
    h.update(str(ref).encode("utf-8"))
    h.update(b"\x00")
    h.update((resp or "").encode("utf-8"))
    return h.hexdigest()


def cohen_kappa(a, b):
    assert len(a) == len(b) and len(a) > 0
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = sorted(set(a) | set(b))
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    kappa = 1.0 if abs(1.0 - pe) < 1e-12 else (po - pe) / (1.0 - pe)
    return {"n": n, "agree_pct": round(100.0 * po, 2), "kappa": round(kappa, 4)}


def main():
    # 1. Reference audit (45/45 generators)
    ref_pkts = {r["ref_id"]: r for r in load_jsonl(os.path.join(HERE, "arm11a_ref_packets.jsonl"))}
    ref_agy = {r["ref_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_ref_agy.jsonl"))}
    ref_cdx = {r["ref_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_ref_codex.jsonl"))}
    ref_ids = sorted(ref_pkts.keys())
    ref_kappa = cohen_kappa([ref_agy[i]["status"] for i in ref_ids], [ref_cdx[i]["status"] for i in ref_ids])

    ref_final = {}
    unam_ref_err = set()
    for rid in ref_ids:
        a, c = ref_agy[rid], ref_cdx[rid]
        g = ref_pkts[rid]["gen"]
        if a["status"] == c["status"]:
            st = a["status"]
            if st == "REF_ERROR":
                unam_ref_err.add(g)
        else:
            st = "REF_ERROR" if "REF_ERROR" in (a["status"], c["status"]) else "AMBIGUOUS_OR_DUP"
        ref_final[g] = {
            "ref_id": rid,
            "status": st,
            "unanimous": (a["status"] == c["status"]),
            "agy_status": a["status"],
            "codex_status": c["status"],
        }
    assert len(unam_ref_err) == 7

    # 2. Load initial 272 + extra 62 blind packets (334 total blind packets)
    pkts_init = load_jsonl(os.path.join(HERE, "arm11a_blind_packets.jsonl"))
    key_init = json.load(open(os.path.join(HERE, "arm11a_blind_key.json")))["mapping"]
    ga_init = {r["blind_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_grade_agy.jsonl"))}
    gc_init = {r["blind_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_grade_codex.jsonl"))}

    pkts_extra = load_jsonl(os.path.join(HERE, "arm11a_extra_packets.jsonl"))
    ga_extra = {r["blind_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_extra_agy.jsonl"))}
    gc_extra = {r["blind_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_extra_codex.jsonl"))}

    # Inter-rater agreement across initial 272 AND pooled 334 packets
    bids_init = sorted(key_init.keys())
    mr_kappa_272 = cohen_kappa([ga_init[i]["matches_ref"] for i in bids_init], [gc_init[i]["matches_ref"] for i in bids_init])
    mc_kappa_272 = cohen_kappa([ga_init[i]["math_correct"] for i in bids_init], [gc_init[i]["math_correct"] for i in bids_init])

    all_mr_a = [ga_init[i]["matches_ref"] for i in bids_init] + [ga_extra[p["blind_id"]]["matches_ref"] for p in pkts_extra]
    all_mr_c = [gc_init[i]["matches_ref"] for i in bids_init] + [gc_extra[p["blind_id"]]["matches_ref"] for p in pkts_extra]
    all_mc_a = [ga_init[i]["math_correct"] for i in bids_init] + [ga_extra[p["blind_id"]]["math_correct"] for p in pkts_extra]
    all_mc_c = [gc_init[i]["math_correct"] for i in bids_init] + [gc_extra[p["blind_id"]]["math_correct"] for p in pkts_extra]
    mr_kappa_334 = cohen_kappa(all_mr_a, all_mr_c)
    mc_kappa_334 = cohen_kappa(all_mc_a, all_mc_c)

    # Diagnostic check on the 30 unanimous S2==J2 control rows (strictly separate from estimators!)
    ctrl_stats = collections.Counter()
    ctrl_hashes_only = set()
    non_ctrl_hashes = set()
    by_hash = {}  # content_hash -> grade dict (non-control packets take precedence if duplicate hash)

    for p in pkts_init:
        bid = p["blind_id"]
        meta = key_init[bid]
        ch = content_hash(p["question"], p["generator_reference"], p["model_response_full"])
        a, c = ga_init[bid], gc_init[bid]
        rec = {
            "blind_id": bid,
            "agy_mr": a["matches_ref"], "codex_mr": c["matches_ref"],
            "both_mr": int(a["matches_ref"] and c["matches_ref"]),
            "or_mr": int(a["matches_ref"] or c["matches_ref"]),
            "agy_mc": a["math_correct"], "codex_mc": c["math_correct"],
            "both_mc": int(a["math_correct"] and c["math_correct"]),
            "or_mc": int(a["math_correct"] or c["math_correct"]),
            "stratum": meta["stratum"],
        }
        if meta["stratum"].startswith("unanimous_ctrl_"):
            ctrl_stats["total"] += 1
            if rec["both_mr"] != meta["HYB2_phi4"]:
                ctrl_stats["mr_diff_from_hyb2"] += 1
            if rec["both_mc"] != meta["HYB2_phi4"]:
                ctrl_stats["mc_diff_from_hyb2"] += 1
            ctrl_hashes_only.add(ch)
            # Only store in by_hash if needed for REF_ERROR completion (tracked separately below)
            by_hash.setdefault(ch, rec)
        else:
            non_ctrl_hashes.add(ch)
            # Deterministic canonical preference: lowest blind_id among non-control packets with same hash
            if ch not in by_hash or by_hash[ch]["stratum"].startswith("unanimous_ctrl_") or bid < by_hash[ch]["blind_id"]:
                by_hash[ch] = rec

    for p in pkts_extra:
        bid = p["blind_id"]
        ch = content_hash(p["question"], p["generator_reference"], p["model_response_full"])
        a, c = ga_extra[bid], gc_extra[bid]
        non_ctrl_hashes.add(ch)
        by_hash[ch] = {
            "blind_id": bid,
            "agy_mr": a["matches_ref"], "codex_mr": c["matches_ref"],
            "both_mr": int(a["matches_ref"] and c["matches_ref"]),
            "or_mr": int(a["matches_ref"] or c["matches_ref"]),
            "agy_mc": a["math_correct"], "codex_mc": c["math_correct"],
            "both_mc": int(a["math_correct"] and c["math_correct"]),
            "or_mc": int(a["math_correct"] or c["math_correct"]),
            "stratum": "extra_completion",
        }

    bad_gens = {g for g, v in ref_final.items() if v["status"] != "VALID"}
    dup_gen = "physics/classical_mechanics/Statics/velocity_and_acceleration"
    clean_drop_gens = bad_gens | {dup_gen}

    def eval_run(run_tag, gen_file, s2_file, j2_file=None):
        gen_rows = load_jsonl(gen_file)
        s2_map = {r["id"]: r["sympy_v2_ok"] for r in load_jsonl(s2_file)}
        j2_map = {r["id"]: bool(r["j2_ok"]) for r in load_jsonl(j2_file)} if j2_file else {}

        rows = []
        n_audited_used = 0
        for r in gen_rows:
            rid = r["id"]
            g = r["gen"]
            sv = s2_map[rid]
            jv = j2_map.get(rid)
            hyb = (int(bool(sv)) if sv is not None else (int(jv) if jv is not None else None))
            ch = content_hash(r["question"], r["reference"], r.get("response") or "")

            # UNIFORM policy (ZERO unequal-probability unanimous_ctrl leakage!):
            # Use blind content-hashed grade iff:
            #   (a) g in unam_ref_err (100% of rows on all 7 unanimous REF_ERROR generators!), OR
            #   (b) ch in non_ctrl_hashes (S2=None, S2!=J2, or changed 4096 S2=False — unified by content hash!)
            use_uniform_blind = (g in unam_ref_err) or (ch in non_ctrl_hashes)
            if use_uniform_blind:
                assert ch in by_hash, f"Missing blind grade for {(run_tag, rid, g)}"
                adj = by_hash[ch]
                n_audited_used += 1
                aud_ref = adj["both_mr"]
                aud_math = adj["both_mc"]
                agy_mc = adj["agy_mc"]
                cdx_mc = adj["codex_mc"]
                or_ref = adj["or_mr"]
                or_mc = adj["or_mc"]
            else:
                assert sv is not None, f"S2=None without blind grade for {(run_tag, rid)}"
                val = int(bool(sv))
                aud_ref = aud_math = agy_mc = cdx_mc = or_ref = or_mc = val

            # Strict S2 sensitivity: override S2 ONLY on S2=None or 100% of unam_ref_err generators
            if sv is None or g in unam_ref_err:
                s2_strict_math = by_hash[ch]["both_mc"]
            else:
                s2_strict_math = int(bool(sv))

            rows.append({
                "id": rid, "gen": g, "kind": r["kind"], "ch": ch,
                "HYB2_phi4": hyb,
                "AUDITED_REF": aud_ref,
                "AUDITED_MATH": aud_math,
                "S2_STRICT_MATH": s2_strict_math,
                "AGY_MATH": agy_mc,
                "CODEX_MATH": cdx_mc,
                "OR_REF": or_ref,
                "OR_MATH": or_mc,
            })

        out = {"n_rows": len(rows), "n_audited_rows_used": n_audited_used, "metrics": {}}
        clean_gens = {r["gen"] for r in rows} - clean_drop_gens
        for col in ("HYB2_phi4", "AUDITED_REF", "AUDITED_MATH", "S2_STRICT_MATH", "AGY_MATH", "CODEX_MATH", "OR_REF", "OR_MATH"):
            if any(r[col] is None for r in rows):
                continue
            o = by_gen(rows, "original", col)
            i = by_gen(rows, "iso", col)
            m = by_gen(rows, "matched", col)
            out["metrics"][col] = {
                "orig_acc": round(100 * float(np.mean([np.mean(v) for v in o.values()])), 2),
                "iso_acc": round(100 * float(np.mean([np.mean(v) for v in i.values()])), 2),
                "matched_acc": round(100 * float(np.mean([np.mean(v) for v in m.values()])), 2),
                "orig_minus_matched": boot_equal(o, m),
                "orig_minus_iso_v2": boot_equal(o, i),
                "iso_v2_minus_matched": boot_equal(i, m),
            }
        o = by_gen(rows, "original", "AUDITED_MATH", clean_gens)
        i = by_gen(rows, "iso", "AUDITED_MATH", clean_gens)
        m = by_gen(rows, "matched", "AUDITED_MATH", clean_gens)
        out["metrics"]["AUDITED_CLEAN"] = {
            "n_gens": len(clean_gens),
            "orig_acc": round(100 * float(np.mean([np.mean(v) for v in o.values()])), 2),
            "iso_acc": round(100 * float(np.mean([np.mean(v) for v in i.values()])), 2),
            "matched_acc": round(100 * float(np.mean([np.mean(v) for v in m.values()])), 2),
            "orig_minus_matched": boot_equal(o, m),
            "orig_minus_iso_v2": boot_equal(o, i),
            "iso_v2_minus_matched": boot_equal(i, m),
        }
        return out, rows

    r8, rows8 = eval_run(
        "qwen3_8b_2048",
        os.path.join(E10, "out", "gen_qwen3-8b.jsonl"),
        os.path.join(E10, "out", "sympy_v2_qwen3-8b.jsonl"),
        os.path.join(E10, "out", "j2phi4_qwen3-8b.jsonl"),
    )
    r14, _ = eval_run(
        "qwen3_14b_2048",
        os.path.join(E10, "out", "gen_qwen3-14b.jsonl"),
        os.path.join(E10, "out", "sympy_v2_qwen3-14b.jsonl"),
        os.path.join(E10, "out", "j2phi4_qwen3-14b.jsonl"),
    )
    r8fb, rows8fb = eval_run(
        "qwen3_8b_4096",
        os.path.join(E10, "out", "fallback4096", "gen_qwen3-8b.jsonl"),
        os.path.join(E10, "out", "fallback4096", "sympy_v2_qwen3-8b.jsonl"),
        None,
    )

    # Assert ZERO byte-identical contradictions between qwen3_8b_2048 and qwen3_8b_4096!
    map8 = {r["id"]: r for r in rows8}
    n_ident = 0
    n_contra = 0
    for r in rows8fb:
        r0 = map8[r["id"]]
        if r["ch"] == r0["ch"]:
            n_ident += 1
            if r["AUDITED_MATH"] != r0["AUDITED_MATH"] or r["AUDITED_REF"] != r0["AUDITED_REF"]:
                n_contra += 1
    assert n_contra == 0, f"Found {n_contra} byte-identical contradictions!"

    # Pre-registered H11A verdict on uniform AUDITED_MATH
    m8 = r8["metrics"]["AUDITED_MATH"]
    m8_fb = r8fb["metrics"]["AUDITED_MATH"]
    survives = (
        m8["orig_minus_matched"]["lo"] > 0
        and m8["orig_minus_iso_v2"]["lo"] > 0
        and m8_fb["orig_minus_matched"]["lo"] > 0
        and m8_fb["orig_minus_iso_v2"]["lo"] > 0
    )
    verdict = "qwen8b_gap_survives_audit" if survives else "qwen8b_gap_collapses_under_audit"

    summary = {
        "ref_audit": {
            "inter_rater": ref_kappa,
            "unanimous_ref_error_gens": sorted(unam_ref_err),
            "status_counts": dict(collections.Counter(v["status"] for v in ref_final.values())),
            "per_generator": ref_final,
        },
        "grade_audit": {
            "n_initial_packets": len(bids_init),
            "n_extra_packets": len(pkts_extra),
            "n_total_packets": len(bids_init) + len(pkts_extra),
            "matches_ref_inter_rater_272": mr_kappa_272,
            "math_correct_inter_rater_272": mc_kappa_272,
            "matches_ref_inter_rater_334": mr_kappa_334,
            "math_correct_inter_rater_334": mc_kappa_334,
            "unanimous_ctrl_diagnostic_30": dict(ctrl_stats),
            "byte_identical_2048_4096_checked": n_ident,
            "byte_identical_contradictions": n_contra,
        },
        "runs": {"qwen3_8b_2048": r8, "qwen3_14b_2048": r14, "qwen3_8b_4096": r8fb},
        "h11a_verdict": verdict,
    }
    with open(os.path.join(OUT, "arm11a_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)

    print("=== ARM 11A POST-QA UNIFORM CONTENT-HASHED SUMMARY ===")
    print(f"Ref audit: {ref_kappa} | 7 unanimous REF_ERROR gens covered 100%")
    print(f"Grades (272): mr={mr_kappa_272} mc={mc_kappa_272}")
    print(f"Grades (334): mr={mr_kappa_334} mc={mc_kappa_334}")
    print(f"Byte-identical 2048/4096 checked: {n_ident}, contradictions: {n_contra}")
    print(f"Unanimous S2==J2 ctrl diagnostic (excluded from estimators): {dict(ctrl_stats)}")
    for rname, robj in summary["runs"].items():
        print(f"\n-- {rname} (audited_rows_used={robj['n_audited_rows_used']}/225) --")
        for col, mv in robj["metrics"].items():
            om, oi = mv["orig_minus_matched"], mv["orig_minus_iso_v2"]
            print(f"  {col:14s}: O={mv['orig_acc']:5.2f} I={mv['iso_acc']:5.2f} M={mv['matched_acc']:5.2f} | O-M={om['diff_pp']:+6.2f} [{om['lo']:+6.2f},{om['hi']:+6.2f}] | O-I={oi['diff_pp']:+6.2f} [{oi['lo']:+6.2f},{oi['hi']:+6.2f}]")
    print("\nH11A Verdict:", verdict)


if __name__ == "__main__":
    main()
