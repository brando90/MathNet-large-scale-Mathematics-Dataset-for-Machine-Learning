"""Exp 09 Analysis:
- Arm A: Controlled isomorphic variable-renaming decomposition (ORIG vs ISO vs MATCHED)
- Arm B: Independent-corpus reference-subtracted NLL (M statistic vs Pythia-6.9B and GPT-2-XL)
- Arm C: Multi-family open-weight breadth (4 families, 5 models) + OLS observable difficulty regression
- Locked §3 Verdict & programmatic generation of numbers09.json, tables09.md, results.md
"""
import collections
import json
import math
import os
import re
import sys
import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E05 = os.path.join(REPO, "experiments/05_matched_recall_positive_control_start_13Dec2026/out")
E06 = os.path.join(REPO, "experiments/06_grader_audit_and_number_swap_13Dec2026/out")
E08 = os.path.join(REPO, "experiments/08_multipart_sympy_verifier_26Dec2026")
E09 = os.path.dirname(os.path.abspath(__file__))
OUT09 = os.path.join(E09, "out")

sys.path.insert(0, E08)
import sympy_grader_v2 as sg2

NLL_REF_MODELS = ["pythia-6.9b", "gpt2-xl"]
NLL_TARGET_MODELS = [
    "qwen3-8b-base",
    "qwen3-14b",
    "llama-3.1-8b-inst",
    "deepseek-math-7b-inst",
    "mistral-7b-inst-v0.2",
]
GEN_MODELS = [
    "qwen3-8b",
    "qwen3-14b",
    "llama-3.1-8b-inst",
    "deepseek-math-7b-inst",
    "mistral-7b-inst-v0.2",
]
TARGET_TO_GEN = {
    "qwen3-8b-base": "qwen3-8b",
    "qwen3-14b": "qwen3-14b",
    "llama-3.1-8b-inst": "llama-3.1-8b-inst",
    "deepseek-math-7b-inst": "deepseek-math-7b-inst",
    "mistral-7b-inst-v0.2": "mistral-7b-inst-v0.2",
}


def load_jsonl(path):
    with open(path) as fh:
        return [json.loads(l) for l in fh]


def paired_boot_diff(a_by_gen, b_by_gen, scale=1.0, B=10000, seed=42, digits=4):
    common = sorted(set(a_by_gen.keys()) & set(b_by_gen.keys()))
    if not common:
        return {"n_gens": 0, "a": None, "b": None, "diff": None, "lo": None, "hi": None}
    a_arr = np.array([np.mean(a_by_gen[g]) for g in common], dtype=float)
    b_arr = np.array([np.mean(b_by_gen[g]) for g in common], dtype=float)
    d_arr = (a_arr - b_arr) * scale
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(common), size=(B, len(common)))
    boots = d_arr[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {
        "n_gens": len(common),
        "a": round(float(a_arr.mean() * scale), digits),
        "b": round(float(b_arr.mean() * scale), digits),
        "diff": round(float(d_arr.mean()), digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
    }


def paired_boot_m(f_a, f_b, r_a, r_b, B=10000, seed=42, digits=4):
    common = sorted(set(f_a) & set(f_b) & set(r_a) & set(r_b))
    if not common:
        return {"n_gens": 0, "df": None, "dr": None, "m": None, "lo": None, "hi": None, "shrink_pct": None}
    df_arr = np.array([np.mean(f_a[g]) - np.mean(f_b[g]) for g in common], dtype=float)
    dr_arr = np.array([np.mean(r_a[g]) - np.mean(r_b[g]) for g in common], dtype=float)
    m_arr = df_arr - dr_arr
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(common), size=(B, len(common)))
    boots = m_arr[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    df_m = float(df_arr.mean())
    dr_m = float(dr_arr.mean())
    m_m = float(m_arr.mean())
    shrink = None if abs(df_m) < 1e-12 else round(100.0 * (1.0 - abs(m_m) / abs(df_m)), 1)
    return {
        "n_gens": len(common),
        "df": round(df_m, digits),
        "dr": round(dr_m, digits),
        "m": round(m_m, digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
        "shrink_pct": shrink,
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


def run_sympy_v2_grading():
    summary = {}
    for m in GEN_MODELS:
        gen_p = os.path.join(OUT09, f"gen_{m}.jsonl")
        s2_p = os.path.join(OUT09, f"sympy_v2_{m}.jsonl")
        rows = load_jsonl(gen_p)
        n_def = n_true = 0
        with open(s2_p, "w") as fh:
            for r in rows:
                v, mode, detail = sg2.sympy_grade_v2(
                    r["gen"], r["question"], r["reference"], r.get("final"), strict=False
                )
                if v is not None:
                    n_def += 1
                    n_true += int(v)
                fh.write(json.dumps({
                    "id": r["id"],
                    "gen": r["gen"],
                    "kind": r["kind"],
                    "sympy_v2_ok": v,
                    "sympy_v2_mode": mode,
                    "sympy_v2_detail": str(detail)[:200],
                }, ensure_ascii=False) + "\n")
        summary[m] = {
            "total": len(rows),
            "defined": n_def,
            "cov_pct": round(100.0 * n_def / len(rows), 1),
            "true": n_true,
        }
    return summary


def group_by_gen(rows, kind, key, filter_gens=None):
    d = collections.defaultdict(list)
    for r in rows:
        if r["kind"] != kind:
            continue
        if filter_gens is not None and r["gen"] not in filter_gens:
            continue
        val = r.get(key)
        if val is None or (isinstance(val, float) and math.isnan(val)):
            continue
        d[r["gen"]].append(float(val))
    return d


def analyze_nll(iso_type_by_gen):
    all_nll = {m: load_jsonl(os.path.join(OUT09, f"nll_{m}.jsonl")) for m in NLL_REF_MODELS + NLL_TARGET_MODELS}
    var_gens = {g for g, t in iso_type_by_gen.items() if t == "var_rename"}
    word_gens = {g for g, t in iso_type_by_gen.items() if t == "wording_only"}

    out = {"qr_nll": {"raw": {}, "M": {}}, "q_nll": {"raw": {}, "M": {}}}
    for field in ["qr_nll", "q_nll"]:
        for m in NLL_REF_MODELS + NLL_TARGET_MODELS:
            rows = all_nll[m]
            o_all = group_by_gen(rows, "original", field)
            i_all = group_by_gen(rows, "iso", field)
            m_all = group_by_gen(rows, "matched", field)
            o_var = group_by_gen(rows, "original", field, var_gens)
            i_var = group_by_gen(rows, "iso", field, var_gens)
            m_var = group_by_gen(rows, "matched", field, var_gens)
            o_w = group_by_gen(rows, "original", field, word_gens)
            i_w = group_by_gen(rows, "iso", field, word_gens)
            m_w = group_by_gen(rows, "matched", field, word_gens)
            out[field]["raw"][m] = {
                "orig_minus_match": paired_boot_diff(o_all, m_all, scale=1.0, digits=4),
                "orig_minus_iso": paired_boot_diff(o_all, i_all, scale=1.0, digits=4),
                "iso_minus_match": paired_boot_diff(i_all, m_all, scale=1.0, digits=4),
                "var_rename_orig_minus_iso": paired_boot_diff(o_var, i_var, scale=1.0, digits=4),
                "wording_only_orig_minus_iso": paired_boot_diff(o_w, i_w, scale=1.0, digits=4),
                "var_rename_orig_minus_match": paired_boot_diff(o_var, m_var, scale=1.0, digits=4),
                "wording_only_orig_minus_match": paired_boot_diff(o_w, m_w, scale=1.0, digits=4),
            }
        for ref in NLL_REF_MODELS:
            r_rows = all_nll[ref]
            ro = group_by_gen(r_rows, "original", field)
            ri = group_by_gen(r_rows, "iso", field)
            rm = group_by_gen(r_rows, "matched", field)
            out[field]["M"][ref] = {}
            for tgt in NLL_TARGET_MODELS:
                f_rows = all_nll[tgt]
                fo = group_by_gen(f_rows, "original", field)
                fi = group_by_gen(f_rows, "iso", field)
                fm = group_by_gen(f_rows, "matched", field)
                out[field]["M"][ref][tgt] = {
                    "orig_minus_match": paired_boot_m(fo, fm, ro, rm),
                    "orig_minus_iso": paired_boot_m(fo, fi, ro, ri),
                    "iso_minus_match": paired_boot_m(fi, fm, ri, rm),
                }
    return out


def analyze_accuracy(iso_type_by_gen):
    var_gens = {g for g, t in iso_type_by_gen.items() if t == "var_rename"}
    word_gens = {g for g, t in iso_type_by_gen.items() if t == "wording_only"}
    acc = {}
    non_qwen_reg_rows = []
    qwen_e05_reg_rows = []
    truncation = {}
    for m in GEN_MODELS:
        gen_rows = load_jsonl(os.path.join(OUT09, f"gen_{m}.jsonl"))
        j2_map = {r["id"]: bool(r["j2_ok"]) for r in load_jsonl(os.path.join(OUT09, f"j2phi4_{m}.jsonl"))}
        s2_map = {r["id"]: r["sympy_v2_ok"] for r in load_jsonl(os.path.join(OUT09, f"sympy_v2_{m}.jsonl"))}
        merged09 = []
        s2_vals, j2_vals = [], []
        t_cnt = collections.Counter((r["kind"], r.get("finish", "unknown")) for r in gen_rows)
        truncation[m] = {f"{k}_{f}": v for (k, f), v in sorted(t_cnt.items())}
        for r in gen_rows:
            s2 = s2_map[r["id"]]
            j2 = j2_map[r["id"]]
            hyb = bool(s2) if s2 is not None else j2
            if s2 is not None:
                s2_vals.append(int(s2))
                j2_vals.append(int(j2))
            merged09.append({
                "id": r["id"], "gen": r["gen"], "kind": r["kind"], "question": r["question"],
                "hyb": int(hyb), "j2": int(j2), "s2": (None if s2 is None else int(s2)), "model": m,
            })
        agree_pct, kap = cohen_kappa(s2_vals, j2_vals)
        if m in ("qwen3-8b", "qwen3-14b"):
            e05_rows = (
                load_jsonl(os.path.join(E05, f"graded_{m}.part00.jsonl"))
                + load_jsonl(os.path.join(E05, f"graded_{m}.part01.jsonl"))
            )
            e06_j2 = {r["id"]: bool(r["j2_ok"]) for r in load_jsonl(os.path.join(E06, f"j2_{m}.jsonl"))}
            e08_s2 = {r["id"]: r["sympy_v2_ok"] for r in load_jsonl(os.path.join(E08, f"out/sympy_v2_{m}.jsonl"))}
            e05_merged = []
            for r in e05_rows:
                s2 = e08_s2[r["id"]]
                j2 = e06_j2[r["id"]]
                hyb = bool(s2) if s2 is not None else j2
                e05_merged.append({
                    "id": r["id"], "gen": r["gen"], "kind": r["kind"], "question": r["question"],
                    "hyb": int(hyb), "j2": int(j2), "s2": (None if s2 is None else int(s2)), "model": m,
                })
            qwen_e05_reg_rows.extend([x for x in e05_merged if x["kind"] in ("original", "matched")])
            m_res = {
                "s2_vs_j2_agree_pct": agree_pct, "s2_vs_j2_kappa": kap,
                "s2_n_defined": len(s2_vals), "s2_cov_pct": round(100.0 * len(s2_vals) / len(merged09), 1),
                "prompt_note": "ORIG-vs-ISO from Exp 09 (identical prompt); ORIG-vs-MATCHED from Exp 05/06/08 (identical prompt); ISO(09)-vs-MATCHED(05) also reported with ORIG(09)-vs-ORIG(05) prompt-offset check.",
            }
            for grader in ["hyb", "j2", "s2"]:
                o09 = group_by_gen(merged09, "original", grader)
                i09 = group_by_gen(merged09, "iso", grader)
                o05 = group_by_gen(e05_merged, "original", grader)
                m05 = group_by_gen(e05_merged, "matched", grader)
                o09_v = group_by_gen(merged09, "original", grader, var_gens)
                i09_v = group_by_gen(merged09, "iso", grader, var_gens)
                o09_w = group_by_gen(merged09, "original", grader, word_gens)
                i09_w = group_by_gen(merged09, "iso", grader, word_gens)
                m_res[grader] = {
                    "orig_minus_match": paired_boot_diff(o05, m05, scale=100.0, digits=2),
                    "orig_minus_iso": paired_boot_diff(o09, i09, scale=100.0, digits=2),
                    "iso_minus_match_cross_prompt": paired_boot_diff(i09, m05, scale=100.0, digits=2),
                    "orig09_minus_orig05_check": paired_boot_diff(o09, o05, scale=100.0, digits=2),
                    "var_rename_orig_minus_iso": paired_boot_diff(o09_v, i09_v, scale=100.0, digits=2),
                    "wording_only_orig_minus_iso": paired_boot_diff(o09_w, i09_w, scale=100.0, digits=2),
                }
            acc[m] = m_res
        else:
            non_qwen_reg_rows.extend(merged09)
            m_res = {
                "s2_vs_j2_agree_pct": agree_pct, "s2_vs_j2_kappa": kap,
                "s2_n_defined": len(s2_vals), "s2_cov_pct": round(100.0 * len(s2_vals) / len(merged09), 1),
                "prompt_note": "ORIG (45), ISO (45), MATCHED (135 = 3/gen) all freshly generated in Exp 09 under identical prompt.",
            }
            for grader in ["hyb", "j2", "s2"]:
                o = group_by_gen(merged09, "original", grader)
                i = group_by_gen(merged09, "iso", grader)
                mt = group_by_gen(merged09, "matched", grader)
                ov = group_by_gen(merged09, "original", grader, var_gens)
                iv = group_by_gen(merged09, "iso", grader, var_gens)
                ow = group_by_gen(merged09, "original", grader, word_gens)
                iw = group_by_gen(merged09, "iso", grader, word_gens)
                m_res[grader] = {
                    "orig_minus_match": paired_boot_diff(o, mt, scale=100.0, digits=2),
                    "orig_minus_iso": paired_boot_diff(o, i, scale=100.0, digits=2),
                    "iso_minus_match": paired_boot_diff(i, mt, scale=100.0, digits=2),
                    "var_rename_orig_minus_iso": paired_boot_diff(ov, iv, scale=100.0, digits=2),
                    "wording_only_orig_minus_iso": paired_boot_diff(ow, iw, scale=100.0, digits=2),
                }
            acc[m] = m_res
    return acc, non_qwen_reg_rows, qwen_e05_reg_rows, truncation


def extract_features(q: str):
    nums = re.findall(r"\b\d+(?:\.\d+)?\b", q)
    max_dig = max((len(n.replace(".", "")) for n in nums), default=0)
    return len(q), len(nums), max_dig


def run_ols_cluster(reg_rows, include_iso=True):
    gens = sorted({r["gen"] for r in reg_rows})
    models = sorted({r["model"] for r in reg_rows})
    gen_idx = {g: i for i, g in enumerate(gens)}
    mod_idx = {m: i for i, m in enumerate(models)}
    # QA fix (26 Dec 2026): n_numbers is constant within every generator, so generator FE absorb it
    # (design rank-deficient: 51/52 non-Qwen, 49/50 Qwen). Dropped; see qa/CONSENSUS.md.
    feat_names = ["intercept", "is_original", "is_iso", "q_len_per100", "max_digits"] if include_iso else ["intercept", "is_original", "q_len_per100", "max_digits"]
    n = len(reg_rows)
    p = len(feat_names) + (len(models) - 1) + (len(gens) - 1)
    X = np.zeros((n, p), dtype=float)
    y = np.zeros(n, dtype=float)
    clusters = np.zeros(n, dtype=int)
    for i, r in enumerate(reg_rows):
        ql, nn, md = extract_features(r["question"])
        X[i, 0] = 1.0
        X[i, 1] = 1.0 if r["kind"] == "original" else 0.0
        if include_iso:
            X[i, 2] = 1.0 if r["kind"] == "iso" else 0.0
            X[i, 3] = ql / 100.0
            X[i, 4] = float(md)
        else:
            X[i, 2] = ql / 100.0
            X[i, 3] = float(md)
        mi = mod_idx[r["model"]]
        if mi > 0:
            X[i, len(feat_names) + mi - 1] = 1.0
        gi = gen_idx[r["gen"]]
        if gi > 0:
            X[i, len(feat_names) + (len(models) - 1) + gi - 1] = 1.0
        y[i] = float(r["hyb"])
        clusters[i] = gi
    beta, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    XtX_inv = np.linalg.pinv(X.T @ X)
    G = len(gens)
    meat = np.zeros((p, p), dtype=float)
    for g in range(G):
        mask = clusters == g
        u = X[mask].T @ resid[mask]
        meat += np.outer(u, u)
    rank = int(np.linalg.matrix_rank(X))
    scale = (G / (G - 1)) * ((n - 1) / (n - rank))
    V = scale * (XtX_inv @ meat @ XtX_inv)
    se = np.sqrt(np.maximum(np.diag(V), 0.0))
    res = {"n_obs": n, "n_gens": G, "n_models": len(models), "design_cols": p, "design_rank": rank, "dropped_collinear": ["n_numbers"], "r2": round(float(1.0 - np.var(resid) / np.var(y)), 4), "coefs": {}}
    for j, name in enumerate(feat_names):
        b = float(beta[j])
        s = float(se[j])
        t = b / s if s > 1e-12 else 0.0
        res["coefs"][name] = {"coef_pp": round(b * 100.0, 2), "se_pp": round(s * 100.0, 2), "t_stat": round(t, 2)}
    return res


def evaluate_locked_verdict(nll_res, acc_res):
    per_target = {}
    n_nat_cond1 = n_nat_cond2 = n_nat_both = n_mem_both = 0
    for tgt in NLL_TARGET_MODELS:
        gm = TARGET_TO_GEN[tgt]
        m_pyth = nll_res["qr_nll"]["M"]["pythia-6.9b"][tgt]["orig_minus_match"]
        raw_df = m_pyth["df"]
        m_val = m_pyth["m"]
        m_lo, m_hi = m_pyth["lo"], m_pyth["hi"]
        shrink = m_pyth["shrink_pct"]
        hyb_om = acc_res[gm]["hyb"]["orig_minus_match"]
        hyb_oi = acc_res[gm]["hyb"]["orig_minus_iso"]
        ci_incl_zero_m = (m_lo <= 0.0 <= m_hi)
        cond_nll_explained = (raw_df < 0.0) and ((shrink is not None and shrink >= 50.0) or ci_incl_zero_m)
        om_crosses_zero = (hyb_om["lo"] <= 0.0 <= hyb_om["hi"])  # QA fix: containment, not just lo <= 0
        share_pct = round(100.0 * hyb_oi["diff"] / hyb_om["diff"], 1) if hyb_om["diff"] > 0 else None
        cond_acc_surface_or_null = om_crosses_zero or (share_pct is not None and share_pct >= 40.0)
        cond_mem_nll = (m_val < 0.0 and m_hi < 0.0)
        cond_mem_acc = (hyb_oi["diff"] > 0.0 and hyb_oi["lo"] > 0.0)
        if cond_nll_explained: n_nat_cond1 += 1
        if cond_acc_surface_or_null: n_nat_cond2 += 1
        if cond_nll_explained and cond_acc_surface_or_null: n_nat_both += 1
        if cond_mem_nll and cond_mem_acc: n_mem_both += 1
        per_target[tgt] = {
            "acc_model": gm, "raw_dnll": raw_df, "m_pythia": m_val, "m_pythia_ci": [m_lo, m_hi],
            "shrink_pct": shrink, "cond_nll_explained": cond_nll_explained,
            "hyb_om_pp": hyb_om["diff"], "hyb_om_ci": [hyb_om["lo"], hyb_om["hi"]],
            "hyb_oi_pp": hyb_oi["diff"], "hyb_oi_ci": [hyb_oi["lo"], hyb_oi["hi"]],
            "iso_share_of_om_pct": share_pct, "cond_acc_surface_or_null": cond_acc_surface_or_null,
            "cond_mem_nll": cond_mem_nll, "cond_mem_acc": cond_mem_acc,
        }
    if n_nat_both >= 3:
        verdict = "naturalness_and_surface_confound_dominant"
    elif n_mem_both >= 3:
        verdict = "pretraining_memorization_confirmed_multifamily"
    else:
        verdict = "mixed_or_family_specific_signal"
    return {
        "verdict": verdict,
        "n_nat_cond1_nll_explained": n_nat_cond1,
        "n_nat_cond2_acc_surface_or_null": n_nat_cond2,
        "n_nat_both": n_nat_both,
        "n_mem_both": n_mem_both,
        "per_target": per_target,
    }


def fmt_ci(d, key="diff", unit="", digits=2):
    v = d[key]
    if v is None: return "—"
    sgn = "+" if v > 0 else ""
    slo = "+" if d["lo"] > 0 else ""
    shi = "+" if d["hi"] > 0 else ""
    return f"{sgn}{v:.{digits}f}{unit} [{slo}{d['lo']:.{digits}f}, {shi}{d['hi']:.{digits}f}]"


def write_tables_and_results(numbers):
    bt = chr(96)
    lines = [f"# Experiment 09 Verified Tables (auto-generated from {bt}numbers09.json{bt})", ""]
    lines.append(f"## Table 1: Arm B — Raw Per-Token NLL ({bt}question + reference{bt}, nats/token, 45 generators)")
    lines.append("| Model | Role | ORIG | ISO | MATCHED | ORIG − MATCHED (95% CI) | ORIG − ISO (95% CI) | ISO − MATCHED (95% CI) |")
    lines.append("|---|---|---:|---:|---:|---|---|---|")
    for m in NLL_REF_MODELS + NLL_TARGET_MODELS:
        role = "Reference" if m in NLL_REF_MODELS else "Target"
        r = numbers["nll"]["qr_nll"]["raw"][m]
        om, oi, im = r["orig_minus_match"], r["orig_minus_iso"], r["iso_minus_match"]
        lines.append(f"| {bt}{m}{bt} | {role} | {om['a']:.4f} | {oi['b']:.4f} | {om['b']:.4f} | {fmt_ci(om, 'diff', '', 4)} | {fmt_ci(oi, 'diff', '', 4)} | {fmt_ci(im, 'diff', '', 4)} |")
    lines.append("")
    lines.append(f"## Table 2: Arm B — Independent-Corpus Reference-Subtracted NLL ($M^{{(r)}}$ on {bt}question + reference{bt})")
    lines.append("| Target Model | Raw ΔNLL (O−M) | $M^{(\\text{Pythia-6.9B})}$ (O−M) | Pythia Shrink | $M^{(\\text{GPT-2-XL})}$ (O−M) | GPT-2 Shrink | $M^{(\\text{Pythia-6.9B})}$ (O−I) |")
    lines.append("|---|---:|---|---:|---|---:|---|")
    for tgt in NLL_TARGET_MODELS:
        mp = numbers["nll"]["qr_nll"]["M"]["pythia-6.9b"][tgt]["orig_minus_match"]
        mg = numbers["nll"]["qr_nll"]["M"]["gpt2-xl"][tgt]["orig_minus_match"]
        mpi = numbers["nll"]["qr_nll"]["M"]["pythia-6.9b"][tgt]["orig_minus_iso"]
        lines.append(f"| {bt}{tgt}{bt} | {mp['df']:+.4f} | {fmt_ci(mp, 'm', '', 4)} | {mp['shrink_pct']:.1f}% | {fmt_ci(mg, 'm', '', 4)} | {mg['shrink_pct']:.1f}% | {fmt_ci(mpi, 'm', '', 4)} |")
    lines.append("")
    lines.append(f"## Table 2b: Arm B Sensitivity — Question-Only NLL ({bt}q_nll{bt}, nats/token)")
    lines.append("| Target Model | Raw Δq_nll (O−M) | M^(Pythia-6.9B) (O−M) | Pythia Shrink | M^(GPT-2-XL) (O−M) | GPT-2 Shrink |")
    lines.append("|---|---:|---|---:|---|---:|")
    for tgt in NLL_TARGET_MODELS:
        mp = numbers["nll"]["q_nll"]["M"]["pythia-6.9b"][tgt]["orig_minus_match"]
        mg = numbers["nll"]["q_nll"]["M"]["gpt2-xl"][tgt]["orig_minus_match"]
        lines.append(f"| {bt}{tgt}{bt} | {mp['df']:+.4f} | {fmt_ci(mp, 'm', '', 4)} | {mp['shrink_pct']:.1f}% | {fmt_ci(mg, 'm', '', 4)} | {mg['shrink_pct']:.1f}% |")
    lines.append("")
    lines.append(f"## Table 3: Arm B — Variable-Renaming ({bt}var_rename{bt}, 35 gens) vs. Negative Control ({bt}wording_only{bt}, 10 gens) NLL")
    lines.append(f"| Model | {bt}var_rename{bt} ORIG − ISO (35 gens) | {bt}wording_only{bt} ORIG − ISO (10 gens) |")
    lines.append("|---|---|---|")
    for m in NLL_REF_MODELS + NLL_TARGET_MODELS:
        r = numbers["nll"]["qr_nll"]["raw"][m]
        lines.append(f"| {bt}{m}{bt} | {fmt_ci(r['var_rename_orig_minus_iso'], 'diff', '', 4)} | {fmt_ci(r['wording_only_orig_minus_iso'], 'diff', '', 4)} |")
    lines.append("")
    lines.append(f"## Table 4: Arm A & C — Multi-Family Accuracy Decomposition ({bt}HYB2_phi4{bt}: SymPy v2 + Phi-4 fallback, 100% cov)")
    lines.append("| Model | S2 Cov | S2 vs J2 (κ) | ORIG (O−M) | MATCHED | ORIG − MATCHED (pp) | ORIG (O−I) | ISO | ORIG − ISO (pp) | ISO − MATCHED (pp) |")
    lines.append("|---|---:|---|---:|---:|---|---:|---:|---|---|")
    for m in GEN_MODELS:
        a = numbers["accuracy"][m]
        h = a["hyb"]
        om, oi = h["orig_minus_match"], h["orig_minus_iso"]
        im = h.get("iso_minus_match")
        im_str = fmt_ci(im, "diff", " pp", 2) if im is not None else "n/a (cross-prompt)"
        lines.append(f"| {bt}{m}{bt} | {a['s2_cov_pct']:.1f}% | {a['s2_vs_j2_agree_pct']:.1f}% ({a['s2_vs_j2_kappa']:.3f}) | {om['a']:.1f}% | {om['b']:.1f}% | {fmt_ci(om, 'diff', ' pp', 2)} | {oi['a']:.1f}% | {oi['b']:.1f}% | {fmt_ci(oi, 'diff', ' pp', 2)} | {im_str} |")
    lines.append("")
    lines.append(f"## Table 5: Arm A — {bt}HYB2_phi4{bt} Stratified by Perturbation Type ({bt}var_rename{bt} 35 gens vs {bt}wording_only{bt} 10 gens)")
    lines.append(f"| Model | {bt}var_rename{bt} ORIG − ISO (35 gens) | {bt}wording_only{bt} ORIG − ISO (10 gens) | Deterministic {bt}S2{bt}-only ORIG − ISO (n gens) |")
    lines.append("|---|---|---|---|")
    for m in GEN_MODELS:
        h = numbers["accuracy"][m]["hyb"]
        s2_oi = numbers["accuracy"][m]["s2"]["orig_minus_iso"]
        lines.append(f"| {bt}{m}{bt} | {fmt_ci(h['var_rename_orig_minus_iso'], 'diff', ' pp', 2)} | {fmt_ci(h['wording_only_orig_minus_iso'], 'diff', ' pp', 2)} | {fmt_ci(s2_oi, 'diff', ' pp', 2)} (n={s2_oi['n_gens']}) |")
    lines.append("")
    ols3 = numbers["ols_non_qwen_3fam"]
    olsq = numbers["ols_qwen_e05"]
    lines.append(f"## Table 6a: Arm C — Prompt-Clean OLS Observable-Difficulty Regression: 3 Non-Qwen Families ({bt}HYB2_phi4{bt}, Generator-Clustered SEs)")
    lines.append(f"Observations: **{ols3['n_obs']}** across **{ols3['n_models']}** models (Llama-3.1-8B, DeepSeek-Math-7B, Mistral-7B) and **{ols3['n_gens']}** generators ($R^2 = {ols3['r2']:.4f}$, model + generator FE).")
    lines.append("| Term | Coef (pp) | Clustered SE (pp) | t-stat |")
    lines.append("|---|---:|---:|---:|")
    for k, v in ols3["coefs"].items():
        if k == "intercept": continue
        lines.append(f"| {bt}{k}{bt} | {v['coef_pp']:+.2f} | {v['se_pp']:.2f} | {v['t_stat']:+.2f} |")
    lines.append("")
    lines.append(f"## Table 6b: Arm C — Prompt-Clean OLS Observable-Difficulty Regression: Qwen3-8B + 14B Exp 05 ({bt}HYB2_phi4{bt}, Generator-Clustered SEs)")
    lines.append(f"Observations: **{olsq['n_obs']}** across **{olsq['n_models']}** models and **{olsq['n_gens']}** generators ($R^2 = {olsq['r2']:.4f}$, model + generator FE).")
    lines.append("| Term | Coef (pp) | Clustered SE (pp) | t-stat |")
    lines.append("|---|---:|---:|---:|")
    for k, v in olsq["coefs"].items():
        if k == "intercept": continue
        lines.append(f"| {bt}{k}{bt} | {v['coef_pp']:+.2f} | {v['se_pp']:.2f} | {v['t_stat']:+.2f} |")
    lines.append("")
    qa = numbers["qa_sensitivity"]
    lines.append("")
    lines.append("## Table 7: Post-QA — Share of the ORIG − MATCHED NLL gap accounted for by ORIG − ISO (per-token, question + reference)")
    lines.append("| Model | All 45 gens: (O−I)/(O−M) | 35 var_rename gens: (O−I)/(O−M) |")
    lines.append("|---|---:|---:|")
    for m, v in qa["nll_strata"]["iso_share_of_om_nll"].items():
        lines.append(f"| {bt}{m}{bt} | {v['all45_oi_over_om_pct']:.1f}% | {v['var_rename_oi_over_om_pct']:.1f}% |")
    lines.append("")
    lines.append("## Table 8: Post-QA — Per-character NLL sensitivity (question + reference, nats/character) and Pythia M by stratum")
    lines.append("| Target Model | Raw O−M per char | M^(Pythia) per char (95% CI) | M^(GPT-2-XL) per char (95% CI) | Pythia M per token, 35 var_rename | Pythia M per token, 10 wording_only |")
    lines.append("|---|---:|---|---|---|---|")
    pcr = qa["nll_per_char"]["qr_nll"]
    for tgt in NLL_TARGET_MODELS:
        mp = pcr["M"]["pythia-6.9b"][tgt]
        mg = pcr["M"]["gpt2-xl"][tgt]
        sv = qa["nll_strata"]["pythia_M_om_by_stratum"][tgt]["var_rename"]
        sw = qa["nll_strata"]["pythia_M_om_by_stratum"][tgt]["wording_only"]
        lines.append(f"| {bt}{tgt}{bt} | {mp['df']:+.4f} | {mp['m']:+.4f} [{mp['lo']:+.4f}, {mp['hi']:+.4f}] | {mg['m']:+.4f} [{mg['lo']:+.4f}, {mg['hi']:+.4f}] | {sv['m']:+.4f} [{sv['lo']:+.4f}, {sv['hi']:+.4f}] | {sw['m']:+.4f} [{sw['lo']:+.4f}, {sw['hi']:+.4f}] |")
    lines.append("")
    lines.append(f"## Table 9: Post-QA — Accuracy sensitivity: clean var_rename ISO subset ({qa['accuracy']['clean_var_rename_gens']}/35 pass item audit) and unclosed-think-as-wrong")
    lines.append("| Model | Clean var_rename ORIG − ISO, HYB2 (pp) | Clean var_rename ORIG − ISO, J2 (pp) | Unclosed think (credited) | Strict unclosed=wrong ORIG − ISO, HYB2 (pp) |")
    lines.append("|---|---|---|---|---|")
    for m in GEN_MODELS:
        v = qa["accuracy"]["per_model"][m]
        nu = sum(v["unclosed_think"].values())
        nc = sum(v["unclosed_think_credited"].values())
        lines.append(f"| {bt}{m}{bt} | {fmt_ci(v['clean_var_rename_orig_minus_iso_hyb'], 'diff', '', 2)} | {fmt_ci(v['clean_var_rename_orig_minus_iso_j2'], 'diff', '', 2)} | {nu} ({nc}) | {fmt_ci(v['strict_unclosed_wrong_orig_minus_iso_hyb'], 'diff', '', 2)} |")
    pq = qa["accuracy"]["non_qwen_pooled"]
    lines.append("")
    lines.append(f"Pooled 3 non-Qwen families (equal generator weighting, HYB2): ORIG − MATCHED **{fmt_ci(pq['orig_minus_match_hyb'], 'diff', ' pp', 2)}**, ORIG − ISO **{fmt_ci(pq['orig_minus_iso_hyb'], 'diff', ' pp', 2)}**, ORIG − ISO on 35 var_rename **{fmt_ci(pq['orig_minus_iso_var_rename_hyb'], 'diff', ' pp', 2)}**.")
    tables_md = "\n".join(lines)
    with open(os.path.join(E09, "tables09.md"), "w") as fh:
        fh.write(tables_md)

    lv = numbers["locked_verdict"]
    pyth_raw = numbers["nll"]["qr_nll"]["raw"]["pythia-6.9b"]
    gpt2_raw = numbers["nll"]["qr_nll"]["raw"]["gpt2-xl"]
    qa = numbers["qa_sensitivity"]
    acc_s = qa["accuracy"]["per_model"]
    pooled = qa["accuracy"]["non_qwen_pooled"]
    strata = qa["nll_strata"]
    tr = numbers["truncation"]

    def pct_len(m, k):
        d = tr[m]
        return d.get(f"{k}_length", 0)

    res_lines = [
        "# Experiment 09 Results: Controlled Isomorphic Perturbation, Independent-Corpus NLL References, and Multi-Family Breadth",
        "",
        f"**Locked §3 verdict (mechanical output of the pre-registered rule in {bt}PROTOCOL.md{bt}):** {bt}{lv['verdict']}{bt}",
        f"- Naturalness & surface confound conditions met: **{lv['n_nat_both']}/5** targets (NLL explained by Pythia-6.9B: **{lv['n_nat_cond1_nll_explained']}/5**; accuracy gap surface-driven or null: **{lv['n_nat_cond2_acc_surface_or_null']}/5**).",
        f"- Multi-family pretraining memorization confirmed conditions met: **{lv['n_mem_both']}/5** targets.",
        "",
        f"**Post-QA scientific reading (2-CLI non-Anthropic audit, see {bt}qa/CONSENSUS.md{bt}): {bt}mixed_or_family_specific_signal{bt}.** "
        "The locked label is kept visible because it is what the pre-registered rule returns, but both independent reviewers and our own re-checks found that the rule reaches it through permissive branches: "
        "the NLL branch passes on ≥50% shrinkage even when the residual stays significantly negative, and the accuracy branch passes for 4/5 targets only because their ORIG − MATCHED CI is compatible with zero (a low-power null), "
        "while **0/5** targets meet the direct criterion that ORIG − ISO explains ≥40% of the ORIG − MATCHED accuracy gap. "
        "The defensible findings are: (i) originals get lower NLL than matched regenerations on all 7 models, including both reference models; "
        "(ii) renaming variables raises NLL on every model, so surface form contributes to the NLL gap, but ORIG − ISO is only part of ORIG − MATCHED; "
        "(iii) renaming does **not** reduce accuracy on any model; (iv) the non-Qwen ORIG − MATCHED accuracy gaps are small and compatible with zero; "
        "(v) whether the Qwen accuracy gap reflects memorization, difficulty, or grading remains unresolved.",
        "",
        "## 1. Executive Summary",
        f"Experiment 09 tests whether the original-vs-regeneration gaps observed in Experiments 05–08 reflect **pretraining memorization of MathNet** or **surface-symbol naturalness and instance-difficulty confounds**, across 4 open-weight model families ({bt}Qwen3{bt}, {bt}Llama-3.1{bt}, {bt}DeepSeek-Math{bt}, {bt}Mistral-7B{bt}) and 2 reference models trained on other corpora ({bt}Pythia-6.9B{bt} on The Pile; {bt}GPT-2-XL{bt} on WebText), with **$0 paid API spend**.",
        "",
        "### Key Findings",
        f"1. **Arm B, raw NLL is corpus-general:** both reference models show a large negative ΔNLL(ORIG−MATCHED) on full {bt}question+reference{bt}: {bt}pythia-6.9b{bt} = **{fmt_ci(pyth_raw['orig_minus_match'], 'diff', '', 4)}** and {bt}gpt2-xl{bt} = **{fmt_ci(gpt2_raw['orig_minus_match'], 'diff', '', 4)}** nats/token. Renaming variables (ORIG − ISO) shifts NLL even on {bt}pythia-6.9b{bt}: **{fmt_ci(pyth_raw['orig_minus_iso'], 'diff', '', 4)}** overall, **{fmt_ci(pyth_raw['var_rename_orig_minus_iso'], 'diff', '', 4)}** on the 35 {bt}var_rename{bt} generators, vs **{fmt_ci(pyth_raw['wording_only_orig_minus_iso'], 'diff', '', 4)}** on the 10 {bt}wording_only{bt} controls. "
        f"Across all 45 generators, ORIG − ISO is **{min(v['all45_oi_over_om_pct'] for v in strata['iso_share_of_om_nll'].values()):.1f}–{max(v['all45_oi_over_om_pct'] for v in strata['iso_share_of_om_nll'].values()):.1f}%** of ORIG − MATCHED; within the 35 {bt}var_rename{bt} generators it is **{min(v['var_rename_oi_over_om_pct'] for v in strata['iso_share_of_om_nll'].values()):.1f}–{max(v['var_rename_oi_over_om_pct'] for v in strata['iso_share_of_om_nll'].values()):.1f}%** (Table 7). Variable names matter for NLL but do not account for most of the gap.",
        "2. **Arm B, reference subtraction depends on the reference and the normalization:** subtracting Pythia-6.9B shrinks the per-token |ΔNLL(ORIG−MATCHED)| by "
        f"**{min(numbers['nll']['qr_nll']['M']['pythia-6.9b'][t]['orig_minus_match']['shrink_pct'] for t in NLL_TARGET_MODELS):.1f}–{max(numbers['nll']['qr_nll']['M']['pythia-6.9b'][t]['orig_minus_match']['shrink_pct'] for t in NLL_TARGET_MODELS):.1f}%**, and the Pythia residual CI includes 0 for 4/5 targets (Llama-3.1 stays negative). "
        "But GPT-2-XL residuals stay significantly negative for 4/5 targets (Table 2), and with NLL normalized per character instead of per token the Pythia-subtracted residual is significantly negative for **5/5** targets (Table 8). "
        "Reference subtraction shows that much of the raw NLL gap is shared with models that have no special link to MathNet, but it does not isolate, and cannot rule out, target-specific memorization.",
        f"3. **Arms A & C, accuracy:** under {bt}HYB2_phi4{bt} (SymPy v2 first, Phi-4 fallback), ORIG − ISO accuracy is +2.22 pp (Qwen3-8B), −2.22 (Qwen3-14B), −8.89 (Llama-3.1), −4.44 (DeepSeek-Math) and 0.00 (Mistral); no CI lies entirely above 0 (Table 4). Renaming canonical variables did not make the problems harder to solve. "
        f"Pooled over the 3 non-Qwen families, ORIG − MATCHED = **{fmt_ci(pooled['orig_minus_match_hyb'], 'diff', ' pp', 2)}** and ORIG − ISO = **{fmt_ci(pooled['orig_minus_iso_hyb'], 'diff', ' pp', 2)}**.",
        f"4. **Arm C, OLS (prompt-clean, generator + model FE):** in the 3 non-Qwen families (n={ols3['n_obs']}), {bt}is_original{bt} = **{ols3['coefs']['is_original']['coef_pp']:+.2f} pp** (SE {ols3['coefs']['is_original']['se_pp']:.2f}, t={ols3['coefs']['is_original']['t_stat']:+.2f}), {bt}is_iso{bt} = **{ols3['coefs']['is_iso']['coef_pp']:+.2f} pp** (SE {ols3['coefs']['is_iso']['se_pp']:.2f}, t={ols3['coefs']['is_iso']['t_stat']:+.2f}), {bt}q_len_per100{bt} = **{ols3['coefs']['q_len_per100']['coef_pp']:+.2f} pp** (t={ols3['coefs']['q_len_per100']['t_stat']:+.2f}). In Qwen3-8B+14B Exp 05 (n={olsq['n_obs']}), {bt}is_original{bt} = **{olsq['coefs']['is_original']['coef_pp']:+.2f} pp** (SE {olsq['coefs']['is_original']['se_pp']:.2f}, t={olsq['coefs']['is_original']['t_stat']:+.2f}). "
        f"{bt}n_numbers{bt} was dropped after QA because it is constant within every generator and perfectly collinear with the generator fixed effects (original designs had rank 51/52 and 49/50), so its earlier coefficient was unidentified.",
        "",
        "## 2. Prompt-Consistency, Truncation & Extraction Audit",
        f"Exp 09 ran Qwen3-8B and Qwen3-14B with {bt}enable_thinking=True, max_tokens=4096{bt}. Length stops: 8B {pct_len('qwen3-8b','original')}/45 ORIG and {pct_len('qwen3-8b','iso')}/45 ISO; 14B {pct_len('qwen3-14b','original')}/45 ORIG and {pct_len('qwen3-14b','iso')}/45 ISO (60–69%). "
        f"Unclosed {bt}<think>{bt} blocks: 8B {sum(acc_s['qwen3-8b']['unclosed_think'].values())}/90 ({sum(acc_s['qwen3-8b']['unclosed_think_credited'].values())} credited by the hybrid grader), 14B {sum(acc_s['qwen3-14b']['unclosed_think'].values())}/90 ({sum(acc_s['qwen3-14b']['unclosed_think_credited'].values())} credited), because the extractor only strips closed think blocks. "
        f"Scoring every unclosed-think response as wrong gives ORIG − ISO = **{fmt_ci(acc_s['qwen3-8b']['strict_unclosed_wrong_orig_minus_iso_hyb'], 'diff', ' pp', 2)}** (8B) and **{fmt_ci(acc_s['qwen3-14b']['strict_unclosed_wrong_orig_minus_iso_hyb'], 'diff', ' pp', 2)}** (14B) (Table 9). "
        "Qwen3 ORIG−ISO is compared only within Exp 09 (same prompt and budget), Qwen3 ORIG−MATCHED only within Exp 05/06/08, and the two regimes are never pooled. "
        f"Non-Qwen length stops: DeepSeek {sum(v for k, v in tr['deepseek-math-7b-inst'].items() if k.endswith('_length'))}/225, Mistral {sum(v for k, v in tr['mistral-7b-inst-v0.2'].items() if k.endswith('_length'))}/225, Llama-3.1 {sum(v for k, v in tr['llama-3.1-8b-inst'].items() if k.endswith('_length'))}/225 "
        f"(ORIG {pct_len('llama-3.1-8b-inst','original')}/45, ISO {pct_len('llama-3.1-8b-inst','iso')}/45, MATCHED {pct_len('llama-3.1-8b-inst','matched')}/135).",
    ]
    for qm in ["qwen3-8b", "qwen3-14b"]:
        chk = numbers["accuracy"][qm]["hyb"]["orig09_minus_orig05_check"]
        res_lines.append(f"- {bt}{qm}{bt} Exp 09 ORIG vs Exp 05 ORIG ({bt}HYB2_phi4{bt}): {chk['a']:.1f}% vs {chk['b']:.1f}% (diff = **{fmt_ci(chk, 'diff', ' pp', 2)}**).")
    res_lines.extend([
        "",
        "## 3. Per-Target Locked Verdict Audit (§3)",
        "Note: \"Acc Surface/Null\" is True for 4/5 targets through the CI-compatible-with-zero branch; the ISO-share column shows that no target reaches the ≥40% share criterion. \"n/a\" means ORIG − MATCHED ≤ 0.",
        "",
        "| Target (Acc Model) | Raw ΔNLL | M^(Pythia) (95% CI) | Shrink | NLL Explained? | HYB2 O−M (pp) | HYB2 O−I (pp) | ISO Share | Acc Surface/Null? | Mem Confirmed? |",
        "|---|---:|---|---:|---|---:|---:|---:|---|---|",
    ])
    for tgt in NLL_TARGET_MODELS:
        pt = lv["per_target"][tgt]
        sh = f"{pt['iso_share_of_om_pct']:.1f}%" if pt["iso_share_of_om_pct"] is not None else "n/a"
        res_lines.append(
            f"| {bt}{tgt}{bt} ({bt}{pt['acc_model']}{bt}) | {pt['raw_dnll']:+.4f} | {pt['m_pythia']:+.4f} [{pt['m_pythia_ci'][0]:+.4f}, {pt['m_pythia_ci'][1]:+.4f}] | "
            f"{pt['shrink_pct']:.1f}% | {pt['cond_nll_explained']} | {pt['hyb_om_pp']:+.2f} [{pt['hyb_om_ci'][0]:+.2f}, {pt['hyb_om_ci'][1]:+.2f}] | "
            f"{pt['hyb_oi_pp']:+.2f} [{pt['hyb_oi_ci'][0]:+.2f}, {pt['hyb_oi_ci'][1]:+.2f}] | {sh} | "
            f"{pt['cond_acc_surface_or_null']} | {pt['cond_mem_nll'] and pt['cond_mem_acc']} |"
        )
    res_lines.extend([
        "",
        "## 4. Limitations Found by QA",
        "- **ISO construction defects:** 6/35 renamed items are not clean isomorphisms: airport_temperature (x→p collides with point label p(200, 200)), current_density (mass m→M in the question but m kept in the reference), diff_eq_terminal_velocity (v→u collides with terminal speed u; dv(t)/dt not renamed), differential_equation (dv(t)/dt not renamed), efield_nonuniform_spheres (r→s but r_1, r_2 left), power_flow_coaxial_cable (I→P collides with power P). Excluding them (29 clean generators) leaves ORIG − ISO accuracy ≤ 0 for every model (Table 9).",
        "- **Wording-only controls:** 7/10 only prepend \"Solve the following problem:\", and several still contain variables, so they are weak negative controls.",
        "- **Qwen regime:** thinking-mode truncation and cross-experiment prompt differences prevent a clean ORIG/ISO/MATCHED decomposition for Qwen; the NLL arm uses Qwen3-8B-Base while the accuracy arm uses Qwen3-8B.",
        "- **Reference models:** no source-overlap audit was run for The Pile or WebText; \"independent corpus\" does not guarantee no exposure.",
        "- **Scale:** 45 generators (many from repeated E&M templates), 3 matched items per generator for non-Qwen accuracy, no frontier closed models, no human grading.",
    ])
    res_lines.extend(["", "---", "", tables_md])
    with open(os.path.join(E09, "results.md"), "w") as fh:
        fh.write("\n".join(res_lines) + "\n")



# ---------------------------------------------------------------------------
# Post-QA sensitivity analyses (added 26 Dec 2026 after 2-CLI non-Anthropic QA).
# These do NOT change the locked §3 verdict; they test its robustness.
# ---------------------------------------------------------------------------
ISO_DEFECTIVE_GENS = {
    # item-by-item audit of iso_dataset.jsonl (see qa/CONSENSUS.md)
    "mathematics/multivariable_calculus/airport_temperature": "x->p collides with existing point label p(200, 200)",
    "physics/electricity_and_magnetism/current_density": "mass m->M in question but reference keeps m (unit heuristic)",
    "physics/electricity_and_magnetism/diff_eq_terminal_velocity": "v->u collides with terminal speed u; dv(t)/dt not renamed",
    "physics/electricity_and_magnetism/differential_equation": "dv(t)/dt not renamed while v(t)->u(t)",
    "physics/electricity_and_magnetism/efield_nonuniform_spheres": "free r->s but subscripted r_1, r_2 left unrenamed",
    "physics/electricity_and_magnetism/power_flow_coaxial_cable": "current I->P collides with requested power P",
}


def _char_len(item, field):
    if field == "q_nll":
        return len(item["question"])
    return len(item["question"] + "\n" + str(item["reference"]))


def sensitivity_nll_per_char():
    items = {r["id"]: r for r in load_jsonl(os.path.join(E09, "exp09_items.jsonl"))}
    all_nll = {m: load_jsonl(os.path.join(OUT09, f"nll_{m}.jsonl")) for m in NLL_REF_MODELS + NLL_TARGET_MODELS}
    out = {}
    for field in ["qr_nll", "q_nll"]:
        tokf = field.replace("nll", "tok")
        per = {}
        for m, rows in all_nll.items():
            per[m] = []
            for r in rows:
                rr = dict(r)
                rr["pc"] = r[field] * r[tokf] / _char_len(items[r["id"]], field)
                per[m].append(rr)
        out[field] = {"raw": {}, "M": {}}
        for m in per:
            out[field]["raw"][m] = {
                "orig_minus_match": paired_boot_diff(group_by_gen(per[m], "original", "pc"), group_by_gen(per[m], "matched", "pc")),
                "orig_minus_iso": paired_boot_diff(group_by_gen(per[m], "original", "pc"), group_by_gen(per[m], "iso", "pc")),
            }
        for ref in NLL_REF_MODELS:
            out[field]["M"][ref] = {}
            for tgt in NLL_TARGET_MODELS:
                out[field]["M"][ref][tgt] = paired_boot_m(
                    group_by_gen(per[tgt], "original", "pc"), group_by_gen(per[tgt], "matched", "pc"),
                    group_by_gen(per[ref], "original", "pc"), group_by_gen(per[ref], "matched", "pc"))
    return out


def sensitivity_nll_strata(iso_type_by_gen):
    var_gens = {g for g, t in iso_type_by_gen.items() if t == "var_rename"}
    word_gens = {g for g, t in iso_type_by_gen.items() if t == "wording_only"}
    all_nll = {m: load_jsonl(os.path.join(OUT09, f"nll_{m}.jsonl")) for m in NLL_REF_MODELS + NLL_TARGET_MODELS}
    out = {"iso_share_of_om_nll": {}, "pythia_M_om_by_stratum": {}}
    for m, rows in all_nll.items():
        om = paired_boot_diff(group_by_gen(rows, "original", "qr_nll"), group_by_gen(rows, "matched", "qr_nll"))
        oi = paired_boot_diff(group_by_gen(rows, "original", "qr_nll"), group_by_gen(rows, "iso", "qr_nll"))
        oiv = paired_boot_diff(group_by_gen(rows, "original", "qr_nll", var_gens), group_by_gen(rows, "iso", "qr_nll", var_gens))
        omv = paired_boot_diff(group_by_gen(rows, "original", "qr_nll", var_gens), group_by_gen(rows, "matched", "qr_nll", var_gens))
        out["iso_share_of_om_nll"][m] = {
            "all45_oi_over_om_pct": round(100.0 * oi["diff"] / om["diff"], 1),
            "var_rename_oi_over_om_pct": round(100.0 * oiv["diff"] / omv["diff"], 1),
        }
    ref = all_nll["pythia-6.9b"]
    for tgt in NLL_TARGET_MODELS:
        f = all_nll[tgt]
        out["pythia_M_om_by_stratum"][tgt] = {}
        for name, gs in [("var_rename", var_gens), ("wording_only", word_gens)]:
            out["pythia_M_om_by_stratum"][tgt][name] = paired_boot_m(
                group_by_gen(f, "original", "qr_nll", gs), group_by_gen(f, "matched", "qr_nll", gs),
                group_by_gen(ref, "original", "qr_nll", gs), group_by_gen(ref, "matched", "qr_nll", gs))
    return out


def _hyb_rows(m, strict_unclosed=False):
    gen_rows = load_jsonl(os.path.join(OUT09, f"gen_{m}.jsonl"))
    j2 = {r["id"]: bool(r["j2_ok"]) for r in load_jsonl(os.path.join(OUT09, f"j2phi4_{m}.jsonl"))}
    s2 = {r["id"]: r["sympy_v2_ok"] for r in load_jsonl(os.path.join(OUT09, f"sympy_v2_{m}.jsonl"))}
    rows = []
    for r in gen_rows:
        sv = s2[r["id"]]
        h = int(bool(sv) if sv is not None else j2[r["id"]])
        resp = r.get("response") or ""
        unclosed = ("<think>" in resp) and ("</think>" not in resp)
        if strict_unclosed and unclosed:
            h = 0
        rows.append({"id": r["id"], "gen": r["gen"], "kind": r["kind"], "hyb": h, "j2": int(j2[r["id"]]), "unclosed": unclosed})
    return rows


def sensitivity_accuracy(iso_type_by_gen):
    var_gens = {g for g, t in iso_type_by_gen.items() if t == "var_rename"}
    clean = var_gens - set(ISO_DEFECTIVE_GENS)
    out = {"clean_var_rename_gens": len(clean), "defective_gens": ISO_DEFECTIVE_GENS, "per_model": {}}
    pooled = collections.defaultdict(lambda: collections.defaultdict(list))
    for m in GEN_MODELS:
        rows = _hyb_rows(m)
        strict = _hyb_rows(m, strict_unclosed=True)
        res = {
            "unclosed_think": dict(collections.Counter(r["kind"] for r in rows if r["unclosed"])),
            "unclosed_think_credited": dict(collections.Counter(r["kind"] for r in rows if r["unclosed"] and r["hyb"])),
        }
        for key in ["hyb", "j2"]:
            res["clean_var_rename_orig_minus_iso_" + key] = paired_boot_diff(
                group_by_gen(rows, "original", key, clean), group_by_gen(rows, "iso", key, clean), scale=100.0, digits=2)
        res["strict_unclosed_wrong_orig_minus_iso_hyb"] = paired_boot_diff(
            group_by_gen(strict, "original", "hyb"), group_by_gen(strict, "iso", "hyb"), scale=100.0, digits=2)
        res["strict_counts"] = {k: [sum(r["hyb"] for r in strict if r["kind"] == k), sum(1 for r in strict if r["kind"] == k)] for k in ["original", "iso", "matched"]}
        out["per_model"][m] = res
        if m not in ("qwen3-8b", "qwen3-14b"):
            for r in rows:
                pooled[r["kind"]][r["gen"]].append(r["hyb"])
                if r["gen"] in var_gens:
                    pooled[r["kind"] + "_var"][r["gen"]].append(r["hyb"])
    out["non_qwen_pooled"] = {
        "orig_minus_match_hyb": paired_boot_diff(pooled["original"], pooled["matched"], scale=100.0, digits=2),
        "orig_minus_iso_hyb": paired_boot_diff(pooled["original"], pooled["iso"], scale=100.0, digits=2),
        "orig_minus_iso_var_rename_hyb": paired_boot_diff(pooled["original_var"], pooled["iso_var"], scale=100.0, digits=2),
    }
    return out

def main():
    iso_rows = load_jsonl(os.path.join(E09, "iso_dataset.jsonl"))
    iso_type_by_gen = {r["gen"]: r["iso_type"] for r in iso_rows}
    s2_summary = run_sympy_v2_grading()
    nll_res = analyze_nll(iso_type_by_gen)
    acc_res, non_qwen_rows, qwen_e05_rows, trunc = analyze_accuracy(iso_type_by_gen)
    ols_non_qwen = run_ols_cluster(non_qwen_rows, include_iso=True)
    ols_qwen_e05 = run_ols_cluster(qwen_e05_rows, include_iso=False)
    verdict_res = evaluate_locked_verdict(nll_res, acc_res)
    numbers = {
        "iso_counts": dict(collections.Counter(iso_type_by_gen.values())),
        "truncation": trunc,
        "sympy_v2_summary": s2_summary,
        "nll": nll_res,
        "accuracy": acc_res,
        "ols_non_qwen_3fam": ols_non_qwen,
        "ols_qwen_e05": ols_qwen_e05,
        "locked_verdict": verdict_res,
        "qa_sensitivity": {
            "nll_per_char": sensitivity_nll_per_char(),
            "nll_strata": sensitivity_nll_strata(iso_type_by_gen),
            "accuracy": sensitivity_accuracy(iso_type_by_gen),
        },
    }
    with open(os.path.join(E09, "numbers09.json"), "w") as fh:
        json.dump(numbers, fh, indent=2)
    write_tables_and_results(numbers)
    print("LOCKED VERDICT:", verdict_res["verdict"])
    print("n_nat_both:", verdict_res["n_nat_both"], "n_mem_both:", verdict_res["n_mem_both"])


if __name__ == "__main__":
    main()

