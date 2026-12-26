"""Exp 08 analysis: S2 coverage, matched gaps (both equal-weighted paired and ratio-of-sums),
Fleiss' kappa, HYB2, invalid-reference audit, and variable-renaming stratification."""
import json
import os
import re
import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E05 = os.path.join(REPO, "experiments/05_matched_recall_positive_control_start_13Dec2026/out")
E06 = os.path.join(REPO, "experiments/06_grader_audit_and_number_swap_13Dec2026/out")
E07 = os.path.join(REPO, "experiments/07_symbolic_verifier_and_disputed_audit_20Dec2026/out")
E08 = os.path.dirname(__file__)

MODELS = ["qwen3-8b", "qwen3-14b", "qwen3-8b-lora"]


def load_jsonl(paths):
    rows = []
    for p in paths:
        with open(p) as fh:
            rows.extend(json.loads(l) for l in fh)
    return rows


def paired_bootstrap_eq(orig_by_gen, match_by_gen, B=10000, seed=42):
    """Unbiased equal-weighted paired generator bootstrap (immune to differential per-generator coverage)."""
    common = sorted(set(orig_by_gen.keys()) & set(match_by_gen.keys()))
    if not common:
        return {"n_gens": 0, "orig": None, "match": None, "gap": None, "lo": None, "hi": None}
    o_arr = np.array([np.mean(orig_by_gen[g]) for g in common], dtype=float)
    m_arr = np.array([np.mean(match_by_gen[g]) for g in common], dtype=float)
    d_arr = (o_arr - m_arr) * 100.0
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(common), size=(B, len(common)))
    boots = d_arr[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {
        "n_gens": len(common),
        "orig": round(float(o_arr.mean() * 100.0), 2),
        "match": round(float(m_arr.mean() * 100.0), 2),
        "gap": round(float(d_arr.mean()), 2),
        "lo": round(float(lo), 2),
        "hi": round(float(hi), 2),
    }


def paired_bootstrap_ratio(orig_by_gen, match_by_gen, B=2000, seed=0):
    """Exp 05/06/07 ratio-of-sums generator paired bootstrap (exact match for 100%-coverage graders)."""
    common = sorted(set(orig_by_gen.keys()) & set(match_by_gen.keys()))
    if not common:
        return {"n_gens": 0, "orig": None, "match": None, "gap": None, "lo": None, "hi": None}
    G = np.array([[sum(orig_by_gen[g]), len(orig_by_gen[g]), sum(match_by_gen[g]), len(match_by_gen[g])] for g in common], dtype=float)
    f = lambda S: 100.0 * (S[:, 0].sum() / S[:, 1].sum() - S[:, 2].sum() / S[:, 3].sum())
    rng = np.random.default_rng(seed)
    boots = [f(G[rng.integers(0, len(G), len(G))]) for _ in range(B)]
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {
        "n_gens": len(common),
        "orig": round(float(100.0 * G[:, 0].sum() / G[:, 1].sum()), 2),
        "match": round(float(100.0 * G[:, 2].sum() / G[:, 3].sum()), 2),
        "gap": round(float(f(G)), 2),
        "lo": round(float(lo), 2),
        "hi": round(float(hi), 2),
    }


def cohen_kappa(a, b):
    n = len(a)
    if n == 0:
        return None, None
    agree = sum(int(x == y) for x, y in zip(a, b)) / n
    p1 = sum(a) / n
    p2 = sum(b) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    k = None if abs(1 - pe) < 1e-12 else round((agree - pe) / (1 - pe), 4)
    return round(agree * 100.0, 2), k


def fleiss_kappa(mat):
    N = len(mat)
    if N == 0:
        return None, None
    k = len(mat[0])
    p_pos = sum(sum(row) for row in mat) / (N * k)
    Pe = p_pos ** 2 + (1.0 - p_pos) ** 2
    Pis = []
    exact = 0
    for row in mat:
        n1 = sum(row)
        n0 = k - n1
        if n1 == 0 or n1 == k:
            exact += 1
        Pis.append((n1 * (n1 - 1) + n0 * (n0 - 1)) / (k * (k - 1)))
    Pbar = sum(Pis) / N
    kap = 1.0 if abs(1 - Pe) < 1e-12 else (Pbar - Pe) / (1.0 - Pe)
    return round(exact / N * 100.0, 2), kap


def get_vars(q):
    return set(c for c in re.findall(r'(?<![A-Za-z])[A-Za-z](?![A-Za-z])', q) if c not in {'a', 'A'})


def fmt(d):
    if not d or d["gap"] is None:
        return "n/a"
    return f"{d['gap']:+.1f} [{d['lo']:+.1f}, {d['hi']:+.1f}] (n={d['n_gens']})"


def main():
    e05_files = {
        "qwen3-8b": [f"{E05}/graded_qwen3-8b.part00.jsonl", f"{E05}/graded_qwen3-8b.part01.jsonl"],
        "qwen3-14b": [f"{E05}/graded_qwen3-14b.part00.jsonl", f"{E05}/graded_qwen3-14b.part01.jsonl"],
        "qwen3-8b-lora": [f"{E05}/graded_qwen3-8b-lora.jsonl"],
    }

    rows0 = load_jsonl(e05_files["qwen3-8b"])
    orig_q = {r["gen"]: r["question"] for r in rows0 if r["kind"] == "original"}
    match_qs = {}
    for r in rows0:
        if r["kind"] == "matched":
            match_qs.setdefault(r["gen"], []).append(r["question"])
    gen_jaccard = {}
    for g, oq in orig_q.items():
        vo = get_vars(oq)
        js = []
        for mq in match_qs.get(g, []):
            vm = get_vars(mq)
            u = vo | vm
            js.append(1.0 if not u else len(vo & vm) / len(u))
        gen_jaccard[g] = float(np.mean(js)) if js else 1.0

    var_preserved_gens = {g for g, j in gen_jaccard.items() if j >= 0.7}
    var_renamed_gens = {g for g, j in gen_jaccard.items() if j < 0.7}

    s1_8b = {r["id"]: r["sympy_ok"] for r in load_jsonl([f"{E07}/sympy_qwen3-8b.jsonl"])}
    s1_o_gens = {r["gen"] for r in rows0 if r["kind"] == "original" and s1_8b.get(r["id"]) is not None}
    s1_m_gens = {r["gen"] for r in rows0 if r["kind"] == "matched" and s1_8b.get(r["id"]) is not None}
    exp07_25_gens = s1_o_gens & s1_m_gens
    exp07_abstained_20_gens = set(orig_q.keys()) - exp07_25_gens

    out = {
        "n_gens_total": len(orig_q),
        "n_exp07_25_gens": len(exp07_25_gens),
        "n_exp07_abstained_20_gens": len(exp07_abstained_20_gens),
        "n_var_preserved_gens": len(var_preserved_gens),
        "n_var_renamed_gens": len(var_renamed_gens),
        "models": {},
        "pooled_8b_14b": {},
    }

    pooled_4rater = []
    pooled_pairs = {k: ([], []) for k in ["MAJ3", "J1", "J2", "J3", "AU"]}
    invalid_ref_counts = {"original": 0, "matched": 0, "unmatched": 0}

    for m in MODELS:
        e5 = load_jsonl(e05_files[m])
        j2_map = {r["id"]: bool(r["j2_ok"]) for r in load_jsonl([f"{E06}/j2_{m}.jsonl"])}
        j3_map = {r["id"]: bool(r["j3_ok"]) for r in load_jsonl([f"{E07}/j3_{m}.jsonl"])}
        s1_map = {r["id"]: r["sympy_ok"] for r in load_jsonl([f"{E07}/sympy_{m}.jsonl"])}
        s2_rows = load_jsonl([f"{E08}/out/sympy_v2_{m}.jsonl"])
        s2_map = {r["id"]: r["sympy_v2_ok"] for r in s2_rows}
        s2s_map = {r["id"]: r["sympy_v2_strict_ok"] for r in s2_rows}
        s2_rows_mode = {r["id"]: r["sympy_v2_mode"] for r in s2_rows}

        if m == "qwen3-8b":
            for r in s2_rows:
                if r["sympy_v2_mode"] == "ref_invalid_nan_or_inf":
                    invalid_ref_counts[r["kind"]] = invalid_ref_counts.get(r["kind"], 0) + 1

        def collect_both(grade_fn, gen_filter=None, match_kind="matched"):
            obg, mbg = {}, {}
            for r in e5:
                if gen_filter is not None and r["gen"] not in gen_filter:
                    continue
                v = grade_fn(r)
                if v is None:
                    continue
                if r["kind"] == "original":
                    obg.setdefault(r["gen"], []).append(int(v))
                elif r["kind"] == match_kind:
                    mbg.setdefault(r["gen"], []).append(int(v))
            return {"eq_wt": paired_bootstrap_eq(obg, mbg), "ratio": paired_bootstrap_ratio(obg, mbg)}

        def maj3(r):
            return (int(bool(r["judge_ok"])) + int(j2_map[r["id"]]) + int(j3_map[r["id"]])) >= 2

        def hyb2(r):
            s2 = s2_map[r["id"]]
            return s2 if s2 is not None else maj3(r)

        def hyb2_strict(r):
            s2 = s2s_map[r["id"]]
            return s2 if s2 is not None else maj3(r)

        n_s2_def = sum(1 for r in e5 if s2_map[r["id"]] is not None)
        n_s2s_def = sum(1 for r in e5 if s2s_map[r["id"]] is not None)
        n_s1_def = sum(1 for r in e5 if s1_map[r["id"]] is not None)

        out["models"][m] = {
            "n_rows": len(e5),
            "s1_cov_pct": round(100.0 * n_s1_def / len(e5), 2),
            "s2_cov_pct": round(100.0 * n_s2_def / len(e5), 2),
            "s2_strict_cov_pct": round(100.0 * n_s2s_def / len(e5), 2),
            "MAJ3_all45": collect_both(maj3),
            "HYB2_all45": collect_both(hyb2),
            "HYB2_clean_refs": collect_both(lambda r: None if s2_rows_mode[r["id"]] == "ref_invalid_nan_or_inf" else hyb2(r)),
            "HYB2_strict_all45": collect_both(hyb2_strict),
            "S1_matched": collect_both(lambda r: s1_map[r["id"]]),
            "S2_matched": collect_both(lambda r: s2_map[r["id"]]),
            "S2_strict_matched": collect_both(lambda r: s2s_map[r["id"]]),
            "S2_unmatched": collect_both(lambda r: s2_map[r["id"]], match_kind="unmatched"),
            "S2_exp07_25gens": collect_both(lambda r: s2_map[r["id"]], gen_filter=exp07_25_gens),
            "S2_new_20gens": collect_both(lambda r: s2_map[r["id"]], gen_filter=exp07_abstained_20_gens),
            "MAJ3_new_20gens": collect_both(maj3, gen_filter=exp07_abstained_20_gens),
            "HYB2_new_20gens": collect_both(hyb2, gen_filter=exp07_abstained_20_gens),
            "MAJ3_var_preserved": collect_both(maj3, gen_filter=var_preserved_gens),
            "MAJ3_var_renamed": collect_both(maj3, gen_filter=var_renamed_gens),
            "HYB2_var_preserved": collect_both(hyb2, gen_filter=var_preserved_gens),
            "HYB2_var_renamed": collect_both(hyb2, gen_filter=var_renamed_gens),
            "S2_var_preserved": collect_both(lambda r: s2_map[r["id"]], gen_filter=var_preserved_gens),
            "S2_var_renamed": collect_both(lambda r: s2_map[r["id"]], gen_filter=var_renamed_gens),
        }

        if m in ("qwen3-8b", "qwen3-14b"):
            for r in e5:
                s2 = s2_map[r["id"]]
                if s2 is not None:
                    j1v = int(bool(r["judge_ok"]))
                    j2v = int(j2_map[r["id"]])
                    j3v = int(j3_map[r["id"]])
                    auv = int(bool(r["auto_ok"]))
                    mv = int(maj3(r))
                    s2v = int(s2)
                    pooled_4rater.append([j1v, j2v, j3v, s2v])
                    for k, val in [("MAJ3", mv), ("J1", j1v), ("J2", j2v), ("J3", j3v), ("AU", auv)]:
                        pooled_pairs[k][0].append(s2v)
                        pooled_pairs[k][1].append(val)

    exact4, fk4 = fleiss_kappa(pooled_4rater)
    out["pooled_8b_14b"] = {
        "n_s2_defined": len(pooled_4rater),
        "fleiss_4rater_exact_pct": exact4,
        "fleiss_4rater_kappa": fk4,
        "pairwise_vs_S2": {k: {"agree_pct": cohen_kappa(a, b)[0], "kappa": cohen_kappa(a, b)[1]} for k, (a, b) in pooled_pairs.items()},
    }
    out["invalid_ref_counts"] = invalid_ref_counts

    m8, m14 = out["models"]["qwen3-8b"], out["models"]["qwen3-14b"]
    cov_ok = (m8["s2_cov_pct"] >= 60.0) and (m14["s2_cov_pct"] >= 60.0)
    hyb_pos = (m8["HYB2_all45"]["ratio"]["lo"] > 0) and (m14["HYB2_all45"]["ratio"]["lo"] > 0)
    s2_pos_eq = (m8["S2_matched"]["eq_wt"]["lo"] > 0) and (m14["S2_matched"]["eq_wt"]["lo"] > 0)
    s2_neg_eq = (m8["S2_matched"]["eq_wt"]["hi"] <= 0) and (m14["S2_matched"]["eq_wt"]["hi"] <= 0)
    if not cov_ok and hyb_pos:
        verdict = "grader_objection_partially_resolved_s2_under_coverage"
    elif s2_pos_eq and hyb_pos:
        verdict = "grader_objection_fully_resolved_deterministic_positive"
    elif s2_neg_eq:
        verdict = "grader_artifact_detected"
    elif hyb_pos:
        verdict = "grader_objection_resolved_hybrid_s2_inconclusive"
    elif s2_pos_eq:
        verdict = "grader_objection_s2_positive_hyb2_mixed"
    else:
        verdict = "grader_objection_inconclusive_s2_and_hyb2_mixed"
    out["locked_verdict"] = verdict

    with open(os.path.join(E08, "numbers08.json"), "w") as fh:
        json.dump(out, fh, indent=2)

    lines = [
        "# Experiment 08 Tables",
        "",
        "| Model | S1 Cov | S2 Cov | MAJ3 (45g, ratio) | HYB2 (45g, ratio) | S2 (eq-wt paired) | S2 (ratio, Simpson-biased) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for m in MODELS:
        d = out["models"][m]
        lines.append(
            f"| {m} | {d['s1_cov_pct']}% | {d['s2_cov_pct']}% | {fmt(d['MAJ3_all45']['ratio'])} | "
            f"{fmt(d['HYB2_all45']['ratio'])} | {fmt(d['S2_matched']['eq_wt'])} | {fmt(d['S2_matched']['ratio'])} |"
        )
    with open(os.path.join(E08, "tables08.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")

    print("LOCKED VERDICT:", verdict)
    print("\n".join(lines))
    print("\n=== DIAGNOSTIC STRATIFICATIONS (equal-weighted paired) ===")
    for m in ["qwen3-8b", "qwen3-14b"]:
        d = out["models"][m]
        print(f"  {m}:")
        for k in ["S2_exp07_25gens", "S2_new_20gens", "MAJ3_new_20gens", "HYB2_var_preserved", "HYB2_var_renamed", "S2_var_preserved", "S2_var_renamed"]:
            print(f"    {k:20s}: {fmt(d[k]['eq_wt'])}")


if __name__ == "__main__":
    main()
