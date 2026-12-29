"""Analyze Experiment 11 Arm 11A: Reference Validity & Condition-Blinded Dual-Family Grade Audit.

Reads:
- arm11a_ref_packets.jsonl, out/arm11a_ref_agy.jsonl, out/arm11a_ref_codex.jsonl
- arm11a_blind_key.json, out/arm11a_grade_agy.jsonl, out/arm11a_grade_codex.jsonl
- Optional manual/symbolic adjudication overrides (for disagreements only) in out/arm11a_disagreement_resolutions.json
  and optional extra REF_ERROR-generator blind packets in out/arm11a_extra_ref_error_grades.json

Computes:
- Exact inter-rater agreement and Cohen's kappa between agy (Gemini 4 Carbon High) and codex (GPT-6.3-Astra)
- Exact error breakdown on unanimous S2==J2 control rows vs S2=None vs S2!=J2 rows
- Generator-paired bootstrap (B=10,000, seed=42) ORIG-MATCHED and ORIG-ISO_v2 under:
    HYB2_phi4 (Exp 10 unchanged),
    AUDITED_REF (fixing grading/extraction errors against generator reference),
    AUDITED_MATH (fixing generator reference errors too),
    AUDITED_CLEAN (dropping duplicate Statics generator + any REF_ERROR/AMBIGUOUS_OR_DUP generators),
    plus agy-only and codex-only single-family sensitivity bounds!
- Full ledger of every single flipped row across all runs for transparent human verification.
"""
import collections
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E10 = os.path.join(HERE, "..", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")
OUT = os.path.join(HERE, "out")
sys.path.insert(0, E10)
from cpu_cleanup import boot_equal, boot_ratio, by_gen  # noqa: E402


def load_jsonl(p):
    with open(p) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def cohen_kappa(a, b):
    assert len(a) == len(b) and len(a) > 0
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = sorted(set(a) | set(b))
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    kappa = 1.0 if abs(1.0 - pe) < 1e-12 else (po - pe) / (1.0 - pe)
    return {"n": n, "agree_pct": round(100.0 * po, 2), "kappa": round(kappa, 4)}


def main():
    ref_pkts = {r["ref_id"]: r for r in load_jsonl(os.path.join(HERE, "arm11a_ref_packets.jsonl"))}
    ref_agy = {r["ref_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_ref_agy.jsonl"))}
    ref_cdx = {r["ref_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_ref_codex.jsonl"))}

    res_path = os.path.join(OUT, "arm11a_disagreement_resolutions.json")
    resolutions = json.load(open(res_path)) if os.path.exists(res_path) else {"refs": {}, "grades": {}}

    # 1. Reference audit analysis
    ref_ids = sorted(ref_pkts.keys())
    ra_s = [ref_agy[i]["status"] for i in ref_ids]
    rc_s = [ref_cdx[i]["status"] for i in ref_ids]
    ref_kappa = cohen_kappa(ra_s, rc_s)
    ref_disagree = []
    ref_final = {}
    for rid in ref_ids:
        a, c = ref_agy[rid], ref_cdx[rid]
        if a["status"] == c["status"]:
            st = a["status"]
            src = "unanimous"
            note = a["reason"]
        elif rid in resolutions.get("refs", {}):
            st = resolutions["refs"][rid]["status"]
            src = "adjudicated"
            note = resolutions["refs"][rid]["reason"]
        else:
            st = "REF_ERROR" if "REF_ERROR" in (a["status"], c["status"]) else "AMBIGUOUS_OR_DUP"
            src = "unresolved_disagreement"
            note = f"agy={a['status']} | codex={c['status']}"
            ref_disagree.append({
                "ref_id": rid,
                "gen": ref_pkts[rid]["gen"],
                "agy": a,
                "codex": c,
                "question": ref_pkts[rid]["question"],
                "reference": ref_pkts[rid]["reference"],
            })
        ref_final[ref_pkts[rid]["gen"]] = {
            "ref_id": rid,
            "status": st,
            "source": src,
            "agy_status": a["status"],
            "codex_status": c["status"],
            "note": note,
        }

    # 2. Blind grade audit analysis
    key_obj = json.load(open(os.path.join(HERE, "arm11a_blind_key.json")))
    key_map = key_obj["mapping"]
    gr_agy = {r["blind_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_grade_agy.jsonl"))}
    gr_cdx = {r["blind_id"]: r for r in load_jsonl(os.path.join(OUT, "arm11a_grade_codex.jsonl"))}
    bids = sorted(key_map.keys())
    assert len(gr_agy) == len(bids) and len(gr_cdx) == len(bids)

    mr_kappa = cohen_kappa([gr_agy[i]["matches_ref"] for i in bids], [gr_cdx[i]["matches_ref"] for i in bids])
    mc_kappa = cohen_kappa([gr_agy[i]["math_correct"] for i in bids], [gr_cdx[i]["math_correct"] for i in bids])

    grade_disagree = []
    adjudicated = {}  # (run, id) -> dict
    ctrl_stats = collections.Counter()
    for bid in bids:
        meta = key_map[bid]
        a, c = gr_agy[bid], gr_cdx[bid]
        agree_mr = a["matches_ref"] == c["matches_ref"]
        agree_mc = a["math_correct"] == c["math_correct"]
        if agree_mr and agree_mc:
            mr, mc = a["matches_ref"], a["math_correct"]
            src = "unanimous"
            reason = a["short_reason"]
        elif bid in resolutions.get("grades", {}):
            r = resolutions["grades"][bid]
            mr, mc = int(r["matches_ref"]), int(r["math_correct"])
            src = "adjudicated"
            reason = r["reason"]
        else:
            # Conservative interim tie-break before explicit resolution: intersection (both=1)
            mr = int(a["matches_ref"] and c["matches_ref"])
            mc = int(a["math_correct"] and c["math_correct"])
            src = "unresolved_disagreement"
            reason = f"agy=({a['matches_ref']},{a['math_correct']}) vs codex=({c['matches_ref']},{c['math_correct']})"
            grade_disagree.append({
                "blind_id": bid,
                "meta": meta,
                "agy": a,
                "codex": c,
            })
        adjudicated[(meta["run"], meta["id"])] = {
            "blind_id": bid,
            "matches_ref": mr,
            "math_correct": mc,
            "agy_mr": a["matches_ref"],
            "agy_mc": a["math_correct"],
            "codex_mr": c["matches_ref"],
            "codex_mc": c["math_correct"],
            "source": src,
            "reason": reason,
            "stratum": meta["stratum"],
        }
        if meta["stratum"].startswith("unanimous_ctrl_"):
            ctrl_stats["total"] += 1
            if mr != meta["HYB2_phi4"]:
                ctrl_stats["mr_diff_from_hyb2"] += 1
            if mc != meta["HYB2_phi4"]:
                ctrl_stats["mc_diff_from_hyb2"] += 1

    # Load optional extra rows for REF_ERROR generators not in original 272
    extra_path = os.path.join(OUT, "arm11a_extra_ref_error_grades.json")
    if os.path.exists(extra_path):
        for rec in json.load(open(extra_path)):
            adjudicated[(rec["run"], rec["id"])] = rec

    # 3. Recompute accuracy gaps across all 3 runs
    bad_gens = {g for g, v in ref_final.items() if v["status"] != "VALID"}
    dup_gen = "physics/classical_mechanics/Statics/velocity_and_acceleration"
    clean_drop_gens = bad_gens | {dup_gen}

    def eval_run(run_tag, gen_file, s2_file, j2_file=None):
        gen_rows = load_jsonl(gen_file)
        s2_map = {r["id"]: r["sympy_v2_ok"] for r in load_jsonl(s2_file)}
        j2_map = {r["id"]: bool(r["j2_ok"]) for r in load_jsonl(j2_file)} if j2_file else {}

        rows = []
        flips_ref = []
        flips_math = []
        for r in gen_rows:
            rid = r["id"]
            sv = s2_map[rid]
            jv = j2_map.get(rid)
            hyb = (int(bool(sv)) if sv is not None else (int(jv) if jv is not None else None))
            adj = adjudicated.get((run_tag, rid))
            if adj is not None:
                aud_ref = adj["matches_ref"]
                aud_math = adj["math_correct"]
                agy_mc = adj.get("agy_mc", aud_math)
                cdx_mc = adj.get("codex_mc", aud_math)
                or_ref = int(bool(adj.get("agy_mr", aud_ref)) or bool(adj.get("codex_mr", aud_ref)))
                or_mc = int(bool(agy_mc) or bool(cdx_mc))
            else:
                assert hyb is not None, f"Missing grade for {(run_tag, rid)}"
                aud_ref = hyb
                aud_math = hyb
                agy_mc = hyb
                cdx_mc = hyb
                or_ref = hyb
                or_mc = hyb
            if hyb is not None and aud_ref != hyb:
                flips_ref.append({"id": rid, "gen": r["gen"], "kind": r["kind"], "hyb2": hyb, "aud_ref": aud_ref, "reason": adj["reason"], "source": adj["source"]})
            if hyb is not None and aud_math != hyb:
                flips_math.append({"id": rid, "gen": r["gen"], "kind": r["kind"], "hyb2": hyb, "aud_math": aud_math, "reason": adj["reason"], "source": adj["source"]})
            rows.append({
                "id": rid,
                "gen": r["gen"],
                "kind": r["kind"],
                "HYB2_phi4": hyb,
                "AUDITED_REF": aud_ref,
                "AUDITED_MATH": aud_math,
                "AGY_MATH": agy_mc,
                "CODEX_MATH": cdx_mc,
                "OR_REF": or_ref,
                "OR_MATH": or_mc,
            })

        out = {
            "n_rows": len(rows),
            "n_flips_ref": len(flips_ref),
            "n_flips_math": len(flips_math),
            "flips_ref_by_kind": dict(collections.Counter(f"{f['kind']}:{f['hyb2']}->{f['aud_ref']}" for f in flips_ref)),
            "flips_math_by_kind": dict(collections.Counter(f"{f['kind']}:{f['hyb2']}->{f['aud_math']}" for f in flips_math)),
            "flips_ref": flips_ref,
            "flips_math": flips_math,
            "metrics": {},
        }
        clean_gens = {r["gen"] for r in rows} - clean_drop_gens
        for col in ("HYB2_phi4", "AUDITED_REF", "AUDITED_MATH", "AGY_MATH", "CODEX_MATH", "OR_REF", "OR_MATH"):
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
        # Clean subset (exclude bad_gens + dup_gen)
        o = by_gen(rows, "original", "AUDITED_MATH", clean_gens)
        i = by_gen(rows, "iso", "AUDITED_MATH", clean_gens)
        m = by_gen(rows, "matched", "AUDITED_MATH", clean_gens)
        out["metrics"]["AUDITED_CLEAN"] = {
            "n_gens": len(clean_gens),
            "dropped_gens": sorted(clean_drop_gens),
            "orig_acc": round(100 * float(np.mean([np.mean(v) for v in o.values()])), 2),
            "iso_acc": round(100 * float(np.mean([np.mean(v) for v in i.values()])), 2),
            "matched_acc": round(100 * float(np.mean([np.mean(v) for v in m.values()])), 2),
            "orig_minus_matched": boot_equal(o, m),
            "orig_minus_iso_v2": boot_equal(o, i),
            "iso_v2_minus_matched": boot_equal(i, m),
        }
        return out

    runs = {
        "qwen3_8b_2048": eval_run(
            "qwen3_8b_2048",
            os.path.join(E10, "out", "gen_qwen3-8b.jsonl"),
            os.path.join(E10, "out", "sympy_v2_qwen3-8b.jsonl"),
            os.path.join(E10, "out", "j2phi4_qwen3-8b.jsonl"),
        ),
        "qwen3_14b_2048": eval_run(
            "qwen3_14b_2048",
            os.path.join(E10, "out", "gen_qwen3-14b.jsonl"),
            os.path.join(E10, "out", "sympy_v2_qwen3-14b.jsonl"),
            os.path.join(E10, "out", "j2phi4_qwen3-14b.jsonl"),
        ),
        "qwen3_8b_4096": eval_run(
            "qwen3_8b_4096",
            os.path.join(E10, "out", "fallback4096", "gen_qwen3-8b.jsonl"),
            os.path.join(E10, "out", "fallback4096", "sympy_v2_qwen3-8b.jsonl"),
            None,
        ),
    }

    # Pre-registered H11A verdict
    m8 = runs["qwen3_8b_2048"]["metrics"]["AUDITED_MATH"]
    m8_fb = runs["qwen3_8b_4096"]["metrics"]["AUDITED_MATH"]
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
            "status_counts": dict(collections.Counter(v["status"] for v in ref_final.values())),
            "n_unresolved_disagreements": len(ref_disagree),
            "per_generator": ref_final,
        },
        "grade_audit": {
            "n_packets": len(bids),
            "matches_ref_inter_rater": mr_kappa,
            "math_correct_inter_rater": mc_kappa,
            "n_unresolved_disagreements": len(grade_disagree),
            "unanimous_ctrl_stats": dict(ctrl_stats),
        },
        "runs": runs,
        "h11a_verdict": verdict,
    }
    with open(os.path.join(OUT, "arm11a_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    with open(os.path.join(OUT, "arm11a_unresolved_disagreements.json"), "w") as fh:
        json.dump({"refs": ref_disagree, "grades": grade_disagree}, fh, indent=1, ensure_ascii=False)

    print("=== ARM 11A SUMMARY ===")
    print("Ref audit:", ref_kappa, "counts:", summary["ref_audit"]["status_counts"], "unresolved:", len(ref_disagree))
    print("Grade audit: matches_ref", mr_kappa, "| math_correct", mc_kappa, "| unresolved:", len(grade_disagree))
    print("Unanimous S2==J2 ctrl (30):", dict(ctrl_stats))
    for rname, robj in runs.items():
        print(f"\n-- {rname} (flips_ref={robj['n_flips_ref']}, flips_math={robj['n_flips_math']}) --")
        for col, mv in robj["metrics"].items():
            om = mv["orig_minus_matched"]
            oi = mv["orig_minus_iso_v2"]
            print(f"  {col:14s}: ORIG={mv['orig_acc']:5.2f} ISO={mv['iso_acc']:5.2f} MATCH={mv['matched_acc']:5.2f} | O-M={om['diff_pp']:+6.2f} [{om['lo']:+6.2f},{om['hi']:+6.2f}] | O-I={oi['diff_pp']:+6.2f} [{oi['lo']:+6.2f},{oi['hi']:+6.2f}]")
    print("\nH11A Verdict:", verdict)


if __name__ == "__main__":
    main()
