"""Analyze Experiment 12 Arms 12A, 12B, and 12C per locked PREREG.md (commit 5304ef9).

Implements exact pre-registered statistical methods:
  - Equal-weighted template/generator percentile bootstrap 95% CIs (B=10,000, seed=42)
  - Two-sided 10,000-draw paired template sign-flip permutation p-values (Phipson-Smyth, seed=42)
  - Two-sample 10,000-draw permutation & bootstrap tests for Putnam-AXIOM temporal era shift (<=2019 vs >=2021)
  - Holm-Bonferroni step-down multiple-comparison corrections across every declared hypothesis family
  - 100-template cluster-robust & 10,000-draw cluster-bootstrap fixed-effects OLS regressions (Arm 12A H12A-3)
  - Three-company Fleiss' kappa, pairwise Cohen's kappa, override-free MAJ3_BLIND_MATH / UNAN3_MATH,
    and strictly zero-control-reuse AUDITED_MATH_NOCtrlReuse estimators (Arm 12C H12C-1)

Writes:
  - out/arm12a_summary.json
  - out/arm12b_summary.json
  - out/arm12c_summary.json
  - out/exp12_master_summary.json
"""
import collections
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
E10 = os.path.join(ROOT, "experiments", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")
E11 = os.path.join(ROOT, "experiments", "11_blinded_audit_calibration_and_external_transfer_start_28Dec2026")
OUT = os.path.join(HERE, "out")


def load_jsonl(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def content_hash(q, ref, resp):
    h = hashlib.sha256()
    h.update(q.encode("utf-8"))
    h.update(b"\x00")
    h.update(str(ref).encode("utf-8"))
    h.update(b"\x00")
    h.update((resp or "").encode("utf-8"))
    return h.hexdigest()


def holm_bonferroni(pvals):
    """Holm-Bonferroni step-down adjusted p-values preserving original order."""
    m = len(pvals)
    if m == 0:
        return []
    indexed = sorted(enumerate(pvals), key=lambda x: x[1])
    adj = [0.0] * m
    running_max = 0.0
    for rank, (orig_i, p) in enumerate(indexed):
        val = min(1.0, float(p) * (m - rank))
        running_max = max(running_max, val)
        adj[orig_i] = round(running_max, 6)
    return adj


def signflip_perm_pval(diffs, B=10000, seed=42):
    """Two-sided paired sign-flip permutation p-value across independent cluster differences."""
    d = np.asarray(diffs, dtype=float)
    n = len(d)
    if n == 0:
        return 1.0
    obs = abs(float(d.mean()))
    if obs < 1e-15:
        return 1.0
    if n <= 14:
        # Exact enumeration of all 2^n sign flips!
        signs = np.array(np.meshgrid(*[[-1.0, 1.0]] * n)).T.reshape(-1, n)
        means = np.abs((signs * d).mean(axis=1))
        return round(float(np.mean(means >= obs - 1e-15)), 6)
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(B, n))
    means = np.abs((signs * d).mean(axis=1))
    exceed = int(np.sum(means >= obs - 1e-15))
    return round(float((1 + exceed) / (B + 1)), 6)


def boot_paired_diffs(d_by_gen, B=10000, seed=42, scale=1.0, digits=4):
    gens = sorted(d_by_gen.keys())
    d = np.array([float(d_by_gen[g]) * scale for g in gens], dtype=float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = d[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    pval = signflip_perm_pval(d, B=B, seed=seed)
    return {
        "n_clusters": len(gens),
        "diff": round(float(d.mean()), digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
        "p_perm": pval,
    }


def boot_pair(a_by_gen, b_by_gen, B=10000, seed=42, scale=1.0, digits=4):
    gens = sorted(g for g in set(a_by_gen) & set(b_by_gen) if a_by_gen[g] and b_by_gen[g])
    da = np.array([np.mean(a_by_gen[g]) for g in gens], dtype=float)
    db = np.array([np.mean(b_by_gen[g]) for g in gens], dtype=float)
    d = (da - db) * scale
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = d[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    pval = signflip_perm_pval(d, B=B, seed=seed)
    return {
        "n_gens": len(gens),
        "a": round(float(da.mean() * scale), digits),
        "b": round(float(db.mean() * scale), digits),
        "diff": round(float(d.mean()), digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
        "p_perm": pval,
    }


def boot_m(fa, fb, ra, rb, B=10000, seed=42, digits=4):
    gens = sorted(g for g in set(fa) & set(fb) & set(ra) & set(rb) if fa[g] and fb[g] and ra[g] and rb[g])
    df = np.array([np.mean(fa[g]) - np.mean(fb[g]) for g in gens], dtype=float)
    dr = np.array([np.mean(ra[g]) - np.mean(rb[g]) for g in gens], dtype=float)
    m = df - dr
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = m[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    pval = signflip_perm_pval(m, B=B, seed=seed)
    shrink = None if abs(df.mean()) < 1e-12 else round(100.0 * (1.0 - abs(m.mean()) / abs(df.mean())), 1)
    return {
        "n_gens": len(gens),
        "df": round(float(df.mean()), digits),
        "dr": round(float(dr.mean()), digits),
        "m": round(float(m.mean()), digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
        "p_perm": pval,
        "shrink_pct": shrink,
    }


def two_sample_era_test(d_pre_dict, d_post_dict, B=10000, seed=42, digits=4):
    """Compare mean gap on pre_pile_le2019 (n=85) vs post_pile_ge2021 (n=13) via bootstrap & permutation."""
    x = np.array([d_pre_dict[k] for k in sorted(d_pre_dict)], dtype=float)
    y = np.array([d_post_dict[k] for k in sorted(d_post_dict)], dtype=float)
    obs = float(x.mean() - y.mean())
    rng = np.random.default_rng(seed)
    bx = x[rng.integers(0, len(x), size=(B, len(x)))].mean(axis=1)
    by = y[rng.integers(0, len(y), size=(B, len(y)))].mean(axis=1)
    bdiff = bx - by
    lo, hi = np.percentile(bdiff, [2.5, 97.5])
    pooled = np.concatenate([x, y])
    nx = len(x)
    exceed = 0
    for _ in range(B):
        perm = rng.permutation(pooled)
        if abs(float(perm[:nx].mean() - perm[nx:].mean())) >= abs(obs) - 1e-15:
            exceed += 1
    p_perm = round(float((1 + exceed) / (B + 1)), 6)
    return {
        "n_pre": len(x),
        "n_post": len(y),
        "mean_pre": round(float(x.mean()), digits),
        "mean_post": round(float(y.mean()), digits),
        "diff_pre_minus_post": round(obs, digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
        "p_perm": p_perm,
    }


def cohen_kappa(a, b):
    assert len(a) == len(b) and len(a) > 0
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    labels = sorted(set(a) | set(b))
    pe = sum((a.count(l) / n) * (b.count(l) / n) for l in labels)
    kappa = 1.0 if abs(1.0 - pe) < 1e-12 else (po - pe) / (1.0 - pe)
    return {"n": n, "agree_pct": round(100.0 * po, 2), "kappa": round(kappa, 4)}


def fleiss_kappa(ratings_matrix):
    """Exact Fleiss' kappa for N items rated by R raters into K categories."""
    N = len(ratings_matrix)
    R = len(ratings_matrix[0])
    cats = sorted({x for row in ratings_matrix for x in row})
    cat_idx = {c: j for j, c in enumerate(cats)}
    counts = np.zeros((N, len(cats)), dtype=float)
    for i, row in enumerate(ratings_matrix):
        for v in row:
            counts[i, cat_idx[v]] += 1.0
    P_i = (np.sum(counts * counts, axis=1) - R) / (R * (R - 1.0))
    P_bar = float(np.mean(P_i))
    p_j = np.sum(counts, axis=0) / (N * R)
    P_e = float(np.sum(p_j * p_j))
    unam = float(np.mean([len(set(row)) == 1 for row in ratings_matrix]))
    kappa = 1.0 if abs(1.0 - P_e) < 1e-12 else (P_bar - P_e) / (1.0 - P_e)
    return {
        "n_items": N,
        "n_raters": R,
        "unanimous_pct": round(100.0 * unam, 2),
        "pairwise_agree_pct": round(100.0 * P_bar, 2),
        "fleiss_kappa": round(float(kappa), 4),
    }


def cluster_ols_focal(y, X_cols, cluster_ids, focal_idx=0, B=10000, seed=42):
    """OLS with cluster-bootstrap 95% CI & two-sided cluster-bootstrap/Wald p-value on focal_idx."""
    y_arr = np.asarray(y, dtype=float)
    X_arr = np.asarray(X_cols, dtype=float)
    beta, _, rank, _ = np.linalg.lstsq(X_arr, y_arr, rcond=None)
    est = float(beta[focal_idx])

    clusters = sorted(set(cluster_ids))
    c_to_rows = collections.defaultdict(list)
    for i, c in enumerate(cluster_ids):
        c_to_rows[c].append(i)
    c_rows = [np.array(c_to_rows[c], dtype=int) for c in clusters]
    G = len(clusters)

    # Liang-Zeger CR1 cluster-robust SE
    resid = y_arr - X_arr @ beta
    XtX_inv = np.linalg.pinv(X_arr.T @ X_arr)
    meat = np.zeros((X_arr.shape[1], X_arr.shape[1]), dtype=float)
    for idx_g in c_rows:
        score_g = X_arr[idx_g].T @ resid[idx_g]
        meat += np.outer(score_g, score_g)
    dof_scale = (G / max(G - 1, 1)) * ((len(y_arr) - 1) / max(len(y_arr) - X_arr.shape[1], 1))
    cov_cr1 = dof_scale * (XtX_inv @ meat @ XtX_inv)
    se_cr1 = float(math.sqrt(max(cov_cr1[focal_idx, focal_idx], 0.0)))

    # 10,000-draw cluster bootstrap over the G=100 templates
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, G, size=(B, G))
    boot_ests = np.empty(B, dtype=float)
    for b in range(B):
        sel = np.concatenate([c_rows[g] for g in draws[b]])
        bb, _, _, _ = np.linalg.lstsq(X_arr[sel], y_arr[sel], rcond=None)
        boot_ests[b] = bb[focal_idx]
    lo, hi = np.percentile(boot_ests, [2.5, 97.5])
    # Restricted-null cluster scores. Keep the bootstrap tails as diagnostics only.
    controls = np.delete(X_arr, focal_idx, axis=1)
    xy = np.column_stack((X_arr[:, focal_idx], y_arr))
    partial = xy - controls @ np.linalg.lstsq(controls, xy, rcond=None)[0]
    scores = [partial[i, 0] @ partial[i, 1] for i in c_rows]
    p_perm = signflip_perm_pval(scores, B, seed)
    # Two-sided bootstrap p-value via sign inversion of centered bootstrap / null proportion
    p_lo = (1 + int(np.sum(boot_ests <= 0.0))) / (B + 1)
    p_hi = (1 + int(np.sum(boot_ests >= 0.0))) / (B + 1)
    p_boot = min(1.0, 2.0 * min(p_lo, p_hi))
    return {
        "n_obs": int(len(y_arr)),
        "n_clusters": G,
        "rank": int(rank),
        "n_params": int(X_arr.shape[1]),
        "coef_pp": round(100.0 * est, 3),
        "se_cr1_pp": round(100.0 * se_cr1, 3),
        "lo_pp": round(100.0 * float(lo), 3),
        "hi_pp": round(100.0 * float(hi), 3),
        "p_perm": p_perm,
        "se_boot_pp": round(100 * float(boot_ests.std(ddof=1)), 3),
        "p_boot": round(float(p_boot), 6),
    }


def add_per_char(rows):
    for r in rows:
        r["q_pc"] = r["q_nll"] * r["q_tok"] / max(r["q_chars"], 1)
        r["qr_pc"] = r["qr_nll"] * r["qr_tok"] / max(r["qr_chars"], 1)


def by_gen(rows, role_key, role_val, field, filter_fn=None):
    d = collections.defaultdict(list)
    for r in rows:
        if r[role_key] == role_val and (filter_fn is None or filter_fn(r)):
            d[r["gen"]].append(float(r[field]))
    return d


def check_panel(rows, model, *, gsm, parity):
    path = (os.path.join(E11, "arm11c_gsmsymbolic_400.jsonl") if gsm
            else os.path.join(HERE, "arm12b_putnam_axiom_400.jsonl"))
    items = {r["id"]: r for r in load_jsonl(path)}
    assert len(rows) == len(items) == 400 and {r["id"] for r in rows} == set(items), model
    for row in rows:
        item = items[row["id"]]
        assert row["model"] == model
        for field in (("gen", "kind") if gsm else ("gen", "kind", "era", "year", "var_type")):
            assert row[field] == item[field], (model, row["id"], field)
        if parity:
            assert 0 <= row["parity_max_diff"] < 1e-4, model
        if "strict_ok" in row:
            from run_arm12a_gsmsymbolic_acc import score_row_dict
            replay = score_row_dict(item, model, row["prompt"], row["response"],
                                    row["finish"], row["n_out_tokens"])
            assert replay == row and item["question"] in row["prompt"], (model, row["id"])
            assert row["finish"] != "length" or not row["strict_ok"]
        else:
            for k, text in (("q", item["question"]), ("qr", item["question"] + "\n" + item["reference"])):
                assert row[k+"_chars"] == len(text) and 0 < row[k+"_tok"] <= 1023
                assert math.isfinite(row[k+"_nll"]) and row[k+"_nll"] >= 0


def analyze_arm12a(*, accuracy_only=False):
    a_dir = os.path.join(OUT, "arm12a")
    primary_models = ["qwen3-8b", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]
    all_models = primary_models + ["qwen3-32b-awq"]
    if not os.path.isdir(a_dir) or not all(os.path.exists(os.path.join(a_dir, f"gsmsym_gen_{m}.jsonl")) for m in primary_models):
        print("[SKIP] Arm 12A not all 5 primary models present yet.")
        return None

    # Never substitute base-model likelihoods for the instruct model.
    nll_by_model = {}
    for rm in ["gpt2-xl", "pythia-6.9b", "qwen3-8b-base", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]:
        rows = load_jsonl(os.path.join(E11, "out", "arm11c", f"gsmsym_nll_{rm}.jsonl"))
        add_per_char(rows)
        check_panel(rows, rm, gsm=True, parity=False)
        nll_by_model[rm] = {r["id"]: r for r in rows}
    gen_by_model = {}
    for m in all_models:
        p = os.path.join(a_dir, f"gsmsym_gen_{m}.jsonl")
        if os.path.exists(p):
            rows = load_jsonl(p)
            check_panel(rows, m, gsm=True, parity=False)
            gen_by_model[m] = rows

    # H12A-1: Per-model & 5-model pooled deterministic accuracy gaps (Holm m=5 primary models)
    per_model = {}
    pvals_h1 = []
    for m in all_models:
        if m not in gen_by_model:
            continue
        rows = gen_by_model[m]
        st = boot_pair(by_gen(rows, "kind", "original", "strict_ok"), by_gen(rows, "kind", "symbolic", "strict_ok"), scale=100.0, digits=2)
        ln = boot_pair(by_gen(rows, "kind", "original", "lenient_ok"), by_gen(rows, "kind", "symbolic", "lenient_ok"), scale=100.0, digits=2)
        n_orig_ok = sum(r["strict_ok"] for r in rows if r["kind"] == "original")
        n_sym_ok = sum(r["strict_ok"] for r in rows if r["kind"] == "symbolic")
        n_len_stops_orig = sum(1 for r in rows if r["kind"] == "original" and r["finish"] == "length")
        n_len_stops_sym = sum(1 for r in rows if r["kind"] == "symbolic" and r["finish"] == "length")
        n_unparsed_orig = sum(1 for r in rows if r["kind"] == "original" and r["pred_strict"] is None)
        n_unparsed_sym = sum(1 for r in rows if r["kind"] == "symbolic" and r["pred_strict"] is None)
        per_model[m] = {
            "is_primary": (m in primary_models),
            "orig_ok_num": n_orig_ok,
            "orig_den": 100,
            "sym_ok_num": n_sym_ok,
            "sym_den": 300,
            "length_stops_orig": n_len_stops_orig,
            "length_stops_sym": n_len_stops_sym,
            "unparsed_strict_orig": n_unparsed_orig,
            "unparsed_strict_sym": n_unparsed_sym,
            "strict_marker": st,
            "lenient_last_num": ln,
        }
        if m in primary_models:
            pvals_h1.append(st["p_perm"])

    holm_h1 = holm_bonferroni(pvals_h1)
    for m, ph in zip(primary_models, holm_h1):
        per_model[m]["strict_marker"]["p_holm5"] = ph

    # 5-model pooled equal-weighted template mean
    pooled_orig = collections.defaultdict(list)
    pooled_sym = collections.defaultdict(list)
    for m in primary_models:
        for r in gen_by_model[m]:
            (pooled_orig if r["kind"] == "original" else pooled_sym)[r["gen"]].append(float(r["strict_ok"]))
    pooled_5 = boot_pair(pooled_orig, pooled_sym, scale=100.0, digits=2)

    # H12A-2: Zero-Naturalness-Advantage Stratum Test (Holm m=4 pre-2021 reference strata)
    items_400 = load_jsonl(os.path.join(E11, "arm11c_gsmsymbolic_400.jsonl"))
    orig_id_of_gen = {it["gen"]: it["id"] for it in items_400 if it["kind"] == "original"}
    sym_items = [it for it in items_400 if it["kind"] == "symbolic"]

    strata_defs = [
        ("pythia_qr_ge0", "pythia-6.9b", "qr_nll"),
        ("gpt2xl_qr_ge0", "gpt2-xl", "qr_nll"),
        ("pythia_q_ge0", "pythia-6.9b", "q_nll"),
        ("gpt2xl_q_ge0", "gpt2-xl", "q_nll"),
    ]
    strata_res = {}
    pvals_h2 = []
    for sname, rmod, nfield in strata_defs:
        nmap = nll_by_model[rmod]
        elig_sym_ids = {
            s["id"]
            for s in sym_items
            if (nmap[orig_id_of_gen[s["gen"]]][nfield] - nmap[s["id"]][nfield]) >= 0.0
        }
        # Per-template pooled paired difference across the 5 primary models on eligible pairs
        d_by_tpl = collections.defaultdict(list)
        ref_dnll_by_tpl = collections.defaultdict(list)
        for s in sym_items:
            if s["id"] not in elig_sym_ids:
                continue
            oid = orig_id_of_gen[s["gen"]]
            ref_dnll_by_tpl[s["gen"]].append(nmap[oid][nfield] - nmap[s["id"]][nfield])
        for m in primary_models:
            rmap = {r["id"]: r for r in gen_by_model[m]}
            for s in sym_items:
                if s["id"] in elig_sym_ids:
                    oid = orig_id_of_gen[s["gen"]]
                    d_by_tpl[s["gen"]].append(float(rmap[oid]["strict_ok"] - rmap[s["id"]]["strict_ok"]))
        tpl_means = {g: float(np.mean(v)) for g, v in d_by_tpl.items()}
        st_boot = boot_paired_diffs(tpl_means, scale=100.0, digits=2)
        st_boot["n_pairs"] = len(elig_sym_ids)
        st_boot["ref_model"] = rmod
        st_boot["nll_field"] = nfield
        st_boot["mean_ref_dnll"] = round(float(np.mean([np.mean(v) for v in ref_dnll_by_tpl.values()])), 4)
        strata_res[sname] = st_boot
        pvals_h2.append(st_boot["p_perm"])

    for (sname, _, _), ph in zip(strata_defs, holm_bonferroni(pvals_h2)):
        strata_res[sname]["p_holm4"] = ph

    if strata_res["pythia_qr_ge0"]["diff"] > 0 and strata_res["pythia_qr_ge0"]["p_holm4"] < 0.05 and strata_res["gpt2xl_qr_ge0"]["diff"] > 0 and strata_res["gpt2xl_qr_ge0"]["p_holm4"] < 0.05:
        h12a2_verdict = "accuracy_drop_persists_without_naturalness_gap"
    elif all(strata_res[k]["lo"] <= 0.0 <= strata_res[k]["hi"] for k, _, _ in strata_defs):
        h12a2_verdict = "accuracy_drop_collapses_when_naturalness_matched"
    else:
        h12a2_verdict = "mixed_stratum_sensitivity"

    summary = {
        "n_originals": 100,
        "n_symbolic": 300,
        "primary_models": primary_models,
        "per_model_accuracy": per_model,
        "pooled_5_primary": pooled_5,
        "pooled_strict_counts": {k: sum(per_model[m][k] for m in primary_models)
                                 for k in ("orig_ok_num", "orig_den", "sym_ok_num", "sym_den")},
        "h12a2_zero_naturalness_strata": strata_res,
        "h12a2_verdict": h12a2_verdict,
    }
    if accuracy_only:
        return summary

    q8_nll_p = os.path.join(a_dir, "gsmsym_nll_qwen3-8b.jsonl")
    if not os.path.exists(q8_nll_p):
        raise FileNotFoundError(q8_nll_p)
    rows = load_jsonl(q8_nll_p)
    check_panel(rows, "qwen3-8b", gsm=True, parity=True)
    add_per_char(rows)
    nll_by_model["qwen3-8b"] = {r["id"]: r for r in rows}

    # H12A-3: Paired within-template regression across 5 primary models x 300 pairs = 1,500 pairs
    y_vec = []
    clusters = []
    x_pythia_q = []
    x_gpt2_q = []
    x_m_qr = []
    x_m_q = []
    ctrl_rows = []

    for mi, m in enumerate(primary_models):
        rmap = {r["id"]: r for r in gen_by_model[m]}
        tmap = nll_by_model[m]
        pmap = nll_by_model["pythia-6.9b"]
        gmap = nll_by_model["gpt2-xl"]

        for s in sym_items:
            oid = orig_id_of_gen[s["gen"]]
            ro = rmap[oid]
            rs = rmap[s["id"]]
            y_vec.append(float(ro["strict_ok"] - rs["strict_ok"]))
            clusters.append(s["gen"])

            # Positive advantage in likelihood for original = -(NLL_orig - NLL_sym)
            dp_q = -(pmap[oid]["q_nll"] - pmap[s["id"]]["q_nll"])
            dg_q = -(gmap[oid]["q_nll"] - gmap[s["id"]]["q_nll"])
            dt_qr = -(tmap[oid]["qr_nll"] - tmap[s["id"]]["qr_nll"])
            dp_qr = -(pmap[oid]["qr_nll"] - pmap[s["id"]]["qr_nll"])
            dt_q = -(tmap[oid]["q_nll"] - tmap[s["id"]]["q_nll"])

            x_pythia_q.append(dp_q)
            x_gpt2_q.append(dg_q)
            x_m_qr.append(dt_qr - dp_qr)
            x_m_q.append(dt_q - dp_q)

            go = abs(float(ro["gold_num"]))
            gs = abs(float(rs["gold_num"]))
            d_mag = math.log10(gs + 1.0) - math.log10(go + 1.0)
            d_len = (pmap[s["id"]]["q_chars"] - pmap[oid]["q_chars"]) / 100.0
            fe = [1.0 if k == mi else 0.0 for k in range(1, len(primary_models))]
            ctrl_rows.append([1.0, d_mag, d_len] + fe)

    ctrl_mat = np.asarray(ctrl_rows, dtype=float)
    focal_specs = [
        ("neg_dnll_pythia_q", x_pythia_q),
        ("neg_dnll_gpt2xl_q", x_gpt2_q),
        ("neg_M_pythia_qr", x_m_qr),
        ("neg_M_pythia_q", x_m_q),
    ]
    reg_res = {}
    pvals_h3 = []
    for fname, fvec in focal_specs:
        X = np.column_stack([np.asarray(fvec, dtype=float), ctrl_mat])
        out_r = cluster_ols_focal(y_vec, X, clusters, focal_idx=0)
        reg_res[fname] = out_r
        pvals_h3.append(out_r["p_perm"])
    for (fname, _), ph in zip(focal_specs, holm_bonferroni(pvals_h3)):
        reg_res[fname]["p_holm4"] = ph

    # Joint horse-race specification: both pre-2021 Pythia naturalness (-ΔNLL_Pythia,q) and excess -M^(Pythia)_qr
    X_joint = np.column_stack([np.asarray(x_pythia_q, dtype=float), np.asarray(x_m_qr, dtype=float), ctrl_mat])
    joint_res = {
        "neg_dnll_pythia_q_in_joint": cluster_ols_focal(y_vec, X_joint, clusters, focal_idx=0),
        "neg_M_pythia_qr_in_joint": cluster_ols_focal(y_vec, X_joint, clusters, focal_idx=1),
    }

    # If qwen3-8b instruct NLL was also scored, summarize it alongside Arm 11C
    q8_instruct_nll = None
    if "qwen3-8b" in nll_by_model:
        q8_rows = list(nll_by_model["qwen3-8b"].values())
        p_rows = list(nll_by_model["pythia-6.9b"].values())
        q8_instruct_nll = {
            "q_nll": boot_pair(by_gen(q8_rows, "kind", "original", "q_nll"), by_gen(q8_rows, "kind", "symbolic", "q_nll")),
            "qr_nll": boot_pair(by_gen(q8_rows, "kind", "original", "qr_nll"), by_gen(q8_rows, "kind", "symbolic", "qr_nll")),
            "M_pythia_qr": boot_m(
                by_gen(q8_rows, "kind", "original", "qr_nll"), by_gen(q8_rows, "kind", "symbolic", "qr_nll"),
                by_gen(p_rows, "kind", "original", "qr_nll"), by_gen(p_rows, "kind", "symbolic", "qr_nll"),
            ),
        }

    summary.update({
        "h12a3_clustered_regressions": reg_res,
        "h12a3_joint_horserace": joint_res,
        "qwen3_8b_instruct_nll": q8_instruct_nll,
    })
    with open(os.path.join(OUT, "arm12a_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)
    print("=== ARM 12A GSM-SYMBOLIC ACCURACY VS NATURALNESS COMPLETE ===")
    for m, d in per_model.items():
        st = d["strict_marker"]
        ph = f" p_holm5={st.get('p_holm5')}" if "p_holm5" in st else ""
        print(f"  {m:24s}: ORIG={st['a']:5.2f}% ({d['orig_ok_num']}/100) SYM={st['b']:5.2f}% ({d['sym_ok_num']}/300) | diff={st['diff']:+6.2f} [{st['lo']:+6.2f},{st['hi']:+6.2f}] p={st['p_perm']}{ph}")
    print(f"  POOLED 5 PRIMARY        : ORIG={pooled_5['a']:5.2f}% SYM={pooled_5['b']:5.2f}% | diff={pooled_5['diff']:+6.2f} [{pooled_5['lo']:+6.2f},{pooled_5['hi']:+6.2f}] p={pooled_5['p_perm']}")
    print(f"  H12A-2 Verdict: {h12a2_verdict}")
    for k, v in strata_res.items():
        print(f"    {k:16s} (pairs={v['n_pairs']:2d}, tpls={v['n_clusters']:2d}): diff={v['diff']:+6.2f} [{v['lo']:+6.2f},{v['hi']:+6.2f}] p_holm4={v['p_holm4']}")
    for k, v in reg_res.items():
        print(f"    OLS {k:20s}: coef={v['coef_pp']:+6.3f} pp/nat [{v['lo_pp']:+6.3f},{v['hi_pp']:+6.3f}] p_holm4={v['p_holm4']}")
    return summary


def analyze_arm12b():
    b_dir = os.path.join(OUT, "arm12b")
    all_7 = ["gpt2-xl", "pythia-6.9b", "qwen3-8b-base", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]
    if not os.path.isdir(b_dir) or not all(os.path.exists(os.path.join(b_dir, f"putnam_nll_{m}.jsonl")) for m in all_7):
        print("[SKIP] Arm 12B not all 7 models present yet.")
        return None

    per_model_rows = {}
    max_parity = {}
    for m in all_7:
        rows = load_jsonl(os.path.join(b_dir, f"putnam_nll_{m}.jsonl"))
        check_panel(rows, m, gsm=False, parity=True)
        add_per_char(rows)
        per_model_rows[m] = rows
        max_parity[m] = max(float(r["parity_max_diff"]) for r in rows)

    models_summary = {}
    for m in all_7:
        rows = per_model_rows[m]
        role = rows[0]["role"]
        entry = {"role": role, "parity_max_diff": round(max_parity[m], 6), "strata": {}}
        for sname, fn in [
            ("all_100", None),
            ("pre_pile_le2019", lambda r: r["era"] == "pre_pile_le2019"),
            ("post_pile_ge2021", lambda r: r["era"] == "post_pile_ge2021"),
        ]:
            entry["strata"][sname] = {
                "qr_nll": boot_pair(by_gen(rows, "kind", "original", "qr_nll", fn), by_gen(rows, "kind", "variation", "qr_nll", fn)),
                "q_nll": boot_pair(by_gen(rows, "kind", "original", "q_nll", fn), by_gen(rows, "kind", "variation", "q_nll", fn)),
                "qr_pc": boot_pair(by_gen(rows, "kind", "original", "qr_pc", fn), by_gen(rows, "kind", "variation", "qr_pc", fn)),
                "q_pc": boot_pair(by_gen(rows, "kind", "original", "q_pc", fn), by_gen(rows, "kind", "variation", "q_pc", fn)),
            }
        # Variation-type breakdown (variable vs constant/significant)
        for vt_name, vfn in [
            ("var_type_variable", lambda r: r["kind"] == "original" or r["var_type"] == "variable"),
            ("var_type_const_sig", lambda r: r["kind"] == "original" or r["var_type"] in ("constant", "significant")),
        ]:
            entry["strata"][vt_name] = {
                "qr_nll": boot_pair(by_gen(rows, "kind", "original", "qr_nll", vfn), by_gen(rows, "kind", "variation", "qr_nll", vfn)),
                "q_nll": boot_pair(by_gen(rows, "kind", "original", "q_nll", vfn), by_gen(rows, "kind", "variation", "q_nll", vfn)),
            }
        models_summary[m] = entry

    # H12B-1 Holm m=4 across {gpt2-xl, pythia-6.9b} x {q_nll, qr_nll} on post_pile_ge2021
    h12b1_keys = [("gpt2-xl", "q_nll"), ("gpt2-xl", "qr_nll"), ("pythia-6.9b", "q_nll"), ("pythia-6.9b", "qr_nll")]
    h12b1_p = [models_summary[m]["strata"]["post_pile_ge2021"][f]["p_perm"] for m, f in h12b1_keys]
    for (m, f), ph in zip(h12b1_keys, holm_bonferroni(h12b1_p)):
        models_summary[m]["strata"]["post_pile_ge2021"][f]["p_holm4_post2021"] = ph

    # Reference-subtracted M^(ref) across all_100, pre_pile_le2019, post_pile_ge2021
    refs = ["gpt2-xl", "pythia-6.9b"]
    tgts = ["qwen3-8b-base", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]
    ref_sub = {}
    for tm in tgts:
        ref_sub[tm] = {}
        for rm in refs:
            ref_sub[tm][rm] = {}
            for sname, fn in [
                ("all_100", None),
                ("pre_pile_le2019", lambda r: r["era"] == "pre_pile_le2019"),
                ("post_pile_ge2021", lambda r: r["era"] == "post_pile_ge2021"),
            ]:
                ref_sub[tm][rm][sname] = {
                    metric: boot_m(
                        by_gen(per_model_rows[tm], "kind", "original", metric, fn),
                        by_gen(per_model_rows[tm], "kind", "variation", metric, fn),
                        by_gen(per_model_rows[rm], "kind", "original", metric, fn),
                        by_gen(per_model_rows[rm], "kind", "variation", metric, fn),
                    )
                    for metric in ("qr_nll", "q_nll", "qr_pc", "q_pc")
                }

    # H12B-2 Holm m=5 targets on Q+A per-token M^(Pythia) (all_100)
    p_m5 = [ref_sub[tm]["pythia-6.9b"]["all_100"]["qr_nll"]["p_perm"] for tm in tgts]
    for tm, ph in zip(tgts, holm_bonferroni(p_m5)):
        ref_sub[tm]["pythia-6.9b"]["all_100"]["qr_nll"]["p_holm5"] = ph

    # Temporal era shift tests (pre_pile_le2019 n=85 vs post_pile_ge2021 n=13)
    era_shifts = {}
    for m in all_7:
        rows = per_model_rows[m]
        for metric in ("qr_nll", "q_nll"):
            pre_o = by_gen(rows, "kind", "original", metric, lambda r: r["era"] == "pre_pile_le2019")
            pre_v = by_gen(rows, "kind", "variation", metric, lambda r: r["era"] == "pre_pile_le2019")
            post_o = by_gen(rows, "kind", "original", metric, lambda r: r["era"] == "post_pile_ge2021")
            post_v = by_gen(rows, "kind", "variation", metric, lambda r: r["era"] == "post_pile_ge2021")
            d_pre = {g: float(np.mean(pre_o[g]) - np.mean(pre_v[g])) for g in pre_o}
            d_post = {g: float(np.mean(post_o[g]) - np.mean(post_v[g])) for g in post_o}
            era_shifts[f"{m}_{metric}"] = two_sample_era_test(d_pre, d_post)

    # Pooled 5-target M^(Pythia) era shift
    for metric in ("qr_nll", "q_nll"):
        p_rows = per_model_rows["pythia-6.9b"]
        po = by_gen(p_rows, "kind", "original", metric)
        pv = by_gen(p_rows, "kind", "variation", metric)
        d_pre_m, d_post_m = {}, {}
        for g in po:
            era_g = next(r["era"] for r in p_rows if r["gen"] == g)
            if era_g not in ("pre_pile_le2019", "post_pile_ge2021"):
                continue
            vals = []
            for tm in tgts:
                to = by_gen(per_model_rows[tm], "kind", "original", metric)
                tv = by_gen(per_model_rows[tm], "kind", "variation", metric)
                vals.append((np.mean(to[g]) - np.mean(tv[g])) - (np.mean(po[g]) - np.mean(pv[g])))
            if era_g == "pre_pile_le2019":
                d_pre_m[g] = float(np.mean(vals))
            else:
                d_post_m[g] = float(np.mean(vals))
        era_shifts[f"pooled5_M_pythia_{metric}"] = two_sample_era_test(d_pre_m, d_post_m)

    summary = {
        "n_originals": 100,
        "n_variations": 300,
        "era_counts": {"pre_pile_le2019": 85, "boundary_2020": 2, "post_pile_ge2021": 13},
        "models": models_summary,
        "reference_subtracted": ref_sub,
        "temporal_era_shifts": era_shifts,
    }
    with open(os.path.join(OUT, "arm12b_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)

    print("\n=== ARM 12B PUTNAM-AXIOM TEMPORAL NLL REPLICATION COMPLETE ===")
    for m in all_7:
        a100 = models_summary[m]["strata"]["all_100"]
        p21 = models_summary[m]["strata"]["post_pile_ge2021"]
        print(f"  {m:24s}: all100 qr={a100['qr_nll']['diff']:+.4f} [{a100['qr_nll']['lo']:+.4f},{a100['qr_nll']['hi']:+.4f}] q={a100['q_nll']['diff']:+.4f} | post2021(n=13) qr={p21['qr_nll']['diff']:+.4f} q={p21['q_nll']['diff']:+.4f}")
    return summary


def analyze_arm12c():
    c_dir = os.path.join(OUT, "arm12c")
    req_files = [
        "arm12c_ref_grok.jsonl",
        "arm12c_grade_init_grok.jsonl",
        "arm12c_grade_extra_grok.jsonl",
        "arm12c_fresh15_grok.jsonl",
        "arm12c_fresh15_agy.jsonl",
        "arm12c_fresh15_codex.jsonl",
    ]
    if not os.path.isdir(c_dir) or not all(os.path.exists(os.path.join(c_dir, f)) for f in req_files):
        print("[SKIP] Arm 12C not all blind batch files present yet.")
        return None

    sys.path.insert(0, E10)
    from cpu_cleanup import boot_equal, by_gen as by_gen10  # noqa: E402

    # 1. Three-company Reference Audit (45/45 generators: Gemini + Codex + Grok)
    ref_pkts = {r["ref_id"]: r for r in load_jsonl(os.path.join(E11, "arm11a_ref_packets.jsonl"))}
    ra = {r["ref_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_ref_agy.jsonl"))}
    rc = {r["ref_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_ref_codex.jsonl"))}
    rg = {r["ref_id"]: r for r in load_jsonl(os.path.join(c_dir, "arm12c_ref_grok.jsonl"))}
    rids = sorted(ref_pkts.keys())

    ref_fleiss = fleiss_kappa([[ra[i]["status"], rc[i]["status"], rg[i]["status"]] for i in rids])
    ref_pairs = {
        "agy_vs_codex": cohen_kappa([ra[i]["status"] for i in rids], [rc[i]["status"] for i in rids]),
        "agy_vs_grok": cohen_kappa([ra[i]["status"] for i in rids], [rg[i]["status"] for i in rids]),
        "codex_vs_grok": cohen_kappa([rc[i]["status"] for i in rids], [rg[i]["status"] for i in rids]),
    }

    unam2_ref_err = set()
    maj3_valid_gens = set()
    unan3_valid_gens = set()
    ref_per_gen = {}
    for rid in rids:
        g = ref_pkts[rid]["gen"]
        votes = [ra[rid]["status"], rc[rid]["status"], rg[rid]["status"]]
        if ra[rid]["status"] == "REF_ERROR" and rc[rid]["status"] == "REF_ERROR":
            unam2_ref_err.add(g)
        c_cnt = collections.Counter(votes)
        top_st, top_n = c_cnt.most_common(1)[0]
        maj3_st = top_st if top_n >= 2 else ("REF_ERROR" if "REF_ERROR" in votes else "AMBIGUOUS_OR_DUP")
        if maj3_st == "VALID":
            maj3_valid_gens.add(g)
        if votes == ["VALID", "VALID", "VALID"]:
            unan3_valid_gens.add(g)
        ref_per_gen[g] = {
            "ref_id": rid,
            "agy": votes[0],
            "codex": votes[1],
            "grok": votes[2],
            "maj3_status": maj3_st,
            "unan3": len(set(votes)) == 1,
        }
    assert len(unam2_ref_err) == 7

    # 2. Load 3-company grades across all 304 non-control packets (242 init non-ctrl + 62 extra) + 5 fresh REF_ERROR non-ctrl = 309 strictly non-control packets!
    pkts_init = load_jsonl(os.path.join(E11, "arm11a_blind_packets.jsonl"))
    key_init = json.load(open(os.path.join(E11, "arm11a_blind_key.json")))["mapping"]
    ga_i = {r["blind_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_grade_agy.jsonl"))}
    gc_i = {r["blind_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_grade_codex.jsonl"))}
    gg_i = {r["blind_id"]: r for r in load_jsonl(os.path.join(c_dir, "arm12c_grade_init_grok.jsonl"))}

    pkts_extra = load_jsonl(os.path.join(E11, "arm11a_extra_packets.jsonl"))
    ga_e = {r["blind_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_extra_agy.jsonl"))}
    gc_e = {r["blind_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_extra_codex.jsonl"))}
    gg_e = {r["blind_id"]: r for r in load_jsonl(os.path.join(c_dir, "arm12c_grade_extra_grok.jsonl"))}

    pkts_fresh = load_jsonl(os.path.join(HERE, "arm12c_fresh_referr_packets.jsonl"))
    key_fresh = json.load(open(os.path.join(HERE, "arm12c_fresh_referr_key.json")))["mapping"]
    ga_f = {r["blind_id"]: r for r in load_jsonl(os.path.join(c_dir, "arm12c_fresh15_agy.jsonl"))}
    gc_f = {r["blind_id"]: r for r in load_jsonl(os.path.join(c_dir, "arm12c_fresh15_codex.jsonl"))}
    gg_f = {r["blind_id"]: r for r in load_jsonl(os.path.join(c_dir, "arm12c_fresh15_grok.jsonl"))}

    control_ids = {bid for bid, meta in key_init.items() if meta["stratum"].startswith("unanimous_ctrl_")}
    assert len(control_ids) == 30
    used_ids = set()
    by_hash_nocontrol = {}
    non_ctrl_records = []
    all_334_records = []

    def make_rec(bid, a, c, g, stratum):
        mc_v = [int(a["math_correct"]), int(c["math_correct"]), int(g["math_correct"])]
        mr_v = [int(a["matches_ref"]), int(c["matches_ref"]), int(g["matches_ref"])]
        return {
            "blind_id": bid,
            "stratum": stratum,
            "agy_mc": mc_v[0], "codex_mc": mc_v[1], "grok_mc": mc_v[2],
            "both2_mc": int(mc_v[0] and mc_v[1]),
            "or2_mc": int(mc_v[0] or mc_v[1]),
            "maj3_mc": int(sum(mc_v) >= 2),
            "unan3_mc": int(sum(mc_v) == 3),
            "agy_mr": mr_v[0], "codex_mr": mr_v[1], "grok_mr": mr_v[2],
            "both2_mr": int(mr_v[0] and mr_v[1]),
            "maj3_mr": int(sum(mr_v) >= 2),
            "unan3_mr": int(sum(mr_v) == 3),
        }

    for p in pkts_init:
        bid = p["blind_id"]
        meta = key_init[bid]
        ch = content_hash(p["question"], p["generator_reference"], p["model_response_full"])
        rec = make_rec(bid, ga_i[bid], gc_i[bid], gg_i[bid], meta["stratum"])
        all_334_records.append(rec)
        if meta["stratum"].startswith("unanimous_ctrl_"):
            # STRICTLY NEVER STORED IN by_hash_nocontrol! Zero control leakage!
            continue
        non_ctrl_records.append(rec)
        if ch not in by_hash_nocontrol or bid < by_hash_nocontrol[ch]["blind_id"]:
            by_hash_nocontrol[ch] = rec

    for p in pkts_extra:
        bid = p["blind_id"]
        ch = content_hash(p["question"], p["generator_reference"], p["model_response_full"])
        rec = make_rec(bid, ga_e[bid], gc_e[bid], gg_e[bid], "extra_completion")
        all_334_records.append(rec)
        non_ctrl_records.append(rec)
        by_hash_nocontrol[ch] = rec

    fresh_referr_hashes = set()
    for p in pkts_fresh:
        bid = p["blind_id"]
        meta = key_fresh[bid]
        if meta["role"] == "fresh_referr_nocontrol":
            ch = content_hash(p["question"], p["generator_reference"], p["model_response_full"])
            assert ch == meta["content_hash"]
            rec = make_rec(bid, ga_f[bid], gc_f[bid], gg_f[bid], "fresh_referr_nocontrol")
            non_ctrl_records.append(rec)
            by_hash_nocontrol[ch] = rec
            fresh_referr_hashes.add(ch)
    assert len(fresh_referr_hashes) == 5

    # Inter-rater stats across all 309 strictly non-control packets (and all 334 Exp 11A packets)
    def ir_block(recs):
        return {
            "n_packets": len(recs),
            "math_correct_fleiss": fleiss_kappa([[r["agy_mc"], r["codex_mc"], r["grok_mc"]] for r in recs]),
            "matches_ref_fleiss": fleiss_kappa([[r["agy_mr"], r["codex_mr"], r["grok_mr"]] for r in recs]),
            "math_correct_pairwise": {
                "agy_vs_codex": cohen_kappa([r["agy_mc"] for r in recs], [r["codex_mc"] for r in recs]),
                "agy_vs_grok": cohen_kappa([r["agy_mc"] for r in recs], [r["grok_mc"] for r in recs]),
                "codex_vs_grok": cohen_kappa([r["codex_mc"] for r in recs], [r["grok_mc"] for r in recs]),
            },
            "matches_ref_pairwise": {
                "agy_vs_codex": cohen_kappa([r["agy_mr"] for r in recs], [r["codex_mr"] for r in recs]),
                "agy_vs_grok": cohen_kappa([r["agy_mr"] for r in recs], [r["grok_mr"] for r in recs]),
                "codex_vs_grok": cohen_kappa([r["codex_mr"] for r in recs], [r["grok_mr"] for r in recs]),
            },
        }

    # Tie-break breakdown on the 47 two-family disagreement packets in all_334_records
    dis47 = [r for r in all_334_records if r["agy_mc"] != r["codex_mc"] or r["agy_mr"] != r["codex_mr"]]
    mc_dis36 = [r for r in all_334_records if r["agy_mc"] != r["codex_mc"]]
    grok_sides_with_agy_mc = sum(1 for r in mc_dis36 if r["grok_mc"] == r["agy_mc"])
    grok_sides_with_cdx_mc = sum(1 for r in mc_dis36 if r["grok_mc"] == r["codex_mc"])

    dup_gen = "physics/classical_mechanics/Statics/velocity_and_acceleration"
    clean22_gens = unan3_valid_gens - {dup_gen}
    # Also keep exact Exp 11A 2-family clean22 set for direct comparison
    exp11a_clean22 = {
        g for g, v in ref_per_gen.items()
        if v["agy"] == "VALID" and v["codex"] == "VALID" and g != dup_gen
    }
    maj3_clean_gens = maj3_valid_gens - {dup_gen}

    def eval_run_3fam(run_tag, gen_file, s2_file, j2_file=None):
        gen_rows = load_jsonl(gen_file)
        s2_map = {r["id"]: r["sympy_v2_ok"] for r in load_jsonl(s2_file)}
        j2_map = {r["id"]: bool(r["j2_ok"]) for r in load_jsonl(j2_file)} if j2_file else {}

        rows = []
        selected = []
        for r in gen_rows:
            rid = r["id"]
            g = r["gen"]
            sv = s2_map[rid]
            ch = content_hash(r["question"], r["reference"], r.get("response") or "")
            use_blind = (g in unam2_ref_err) or (ch in by_hash_nocontrol and ch not in fresh_referr_hashes)
            if use_blind:
                assert ch in by_hash_nocontrol, f"Missing nocontrol blind grade for {(run_tag, rid, g)}"
                adj = by_hash_nocontrol[ch]
                assert not adj["stratum"].startswith("unanimous_ctrl_"), "Control packet leaked!"
                selected.append(adj["blind_id"])
                maj3_mc = adj["maj3_mc"]
                maj3_mr = adj["maj3_mr"]
                unan3_mc = adj["unan3_mc"]
                both2_noc = adj["both2_mc"]
                grok_mc = adj["grok_mc"]
                # Codex post-fix diagnostic: revert the 5 fresh_referr_hashes to S2 (no control & no fresh replacement)
                s2_fb_noc = int(bool(sv)) if ch in fresh_referr_hashes else adj["both2_mc"]
            else:
                assert sv is not None
                val = int(bool(sv))
                maj3_mc = maj3_mr = unan3_mc = both2_noc = grok_mc = s2_fb_noc = val

            rows.append({
                "id": rid, "gen": g, "kind": r["kind"], "ch": ch,
                "MAJ3_BLIND_MATH": maj3_mc,
                "MAJ3_BLIND_REF": maj3_mr,
                "UNAN3_MATH": unan3_mc,
                "AUDITED_MATH_NOCtrlReuse": both2_noc,
                "GROK_MATH": grok_mc,
                "S2_FALLBACK_NOCtrl": s2_fb_noc,
            })

        used_ids.update(selected)
        used_ctrl_count = len(control_ids.intersection(selected))
        assert used_ctrl_count == 0
        assert len(rows) == len({r["id"] for r in rows}) == 225

        def summarize_col(col, allowed_gens=None):
            o = by_gen10(rows, "original", col, allowed_gens)
            i = by_gen10(rows, "iso", col, allowed_gens)
            m = by_gen10(rows, "matched", col, allowed_gens)
            om = boot_equal(o, m)
            oi = boot_equal(o, i)
            d_om = {g: 100.0 * (float(np.mean(o[g])) - float(np.mean(m[g]))) for g in sorted(set(o) & set(m))}
            d_oi = {g: 100.0 * (float(np.mean(o[g])) - float(np.mean(i[g]))) for g in sorted(set(o) & set(i))}
            om["p_perm"] = signflip_perm_pval(list(d_om.values()))
            oi["p_perm"] = signflip_perm_pval(list(d_oi.values()))
            return {
                "n_gens": len(o),
                "correct": [int(sum(map(sum, d.values()))) for d in (o, i, m)],
                "attempted": [sum(map(len, d.values())) for d in (o, i, m)],
                "orig_acc": round(100.0 * float(np.mean([np.mean(v) for v in o.values()])), 2),
                "iso_acc": round(100.0 * float(np.mean([np.mean(v) for v in i.values()])), 2),
                "matched_acc": round(100.0 * float(np.mean([np.mean(v) for v in m.values()])), 2),
                "orig_minus_matched": om,
                "orig_minus_iso_v2": oi,
            }

        metrics = {}
        for col in ("MAJ3_BLIND_MATH", "MAJ3_BLIND_REF", "UNAN3_MATH", "AUDITED_MATH_NOCtrlReuse", "GROK_MATH", "S2_FALLBACK_NOCtrl"):
            metrics[col] = summarize_col(col)
        metrics["MAJ3_CLEAN_2OF3"] = summarize_col("MAJ3_BLIND_MATH", maj3_clean_gens)
        metrics["MAJ3_CLEAN_EXP11A22"] = summarize_col("MAJ3_BLIND_MATH", exp11a_clean22)
        metrics["MAJ3_CLEAN_UNAN3"] = summarize_col("MAJ3_BLIND_MATH", clean22_gens)
        return {"n_rows": len(rows), "blind_rows": len(selected), "symbolic_rows": len(rows)-len(selected), "zero_ctrl_packets_used": (used_ctrl_count == 0), "metrics": metrics}, rows

    r8, rows8 = eval_run_3fam(
        "qwen3_8b_2048",
        os.path.join(E10, "out", "gen_qwen3-8b.jsonl"),
        os.path.join(E10, "out", "sympy_v2_qwen3-8b.jsonl"),
        os.path.join(E10, "out", "j2phi4_qwen3-8b.jsonl"),
    )
    r8fb, rows8fb = eval_run_3fam(
        "qwen3_8b_4096",
        os.path.join(E10, "out", "fallback4096", "gen_qwen3-8b.jsonl"),
        os.path.join(E10, "out", "fallback4096", "sympy_v2_qwen3-8b.jsonl"),
    )
    r14, _ = eval_run_3fam(
        "qwen3_14b_2048",
        os.path.join(E10, "out", "gen_qwen3-14b.jsonl"),
        os.path.join(E10, "out", "sympy_v2_qwen3-14b.jsonl"),
        os.path.join(E10, "out", "j2phi4_qwen3-14b.jsonl"),
    )

    # Assert ZERO byte-identical contradictions across 2048 and 4096!
    m8_by_id = {r["id"]: r for r in rows8}
    n_contra = sum(
        1 for r in rows8fb
        if r["ch"] == m8_by_id[r["id"]]["ch"] and r["MAJ3_BLIND_MATH"] != m8_by_id[r["id"]]["MAJ3_BLIND_MATH"]
    )
    assert len(non_ctrl_records) == 309
    assert n_contra == 0
    # H12C-1 Holm m=4 across {O-I, O-M} x {2048, 4096} on MAJ3_BLIND_MATH
    h12c_list = [
        (r8["metrics"]["MAJ3_BLIND_MATH"]["orig_minus_iso_v2"], "8b_2048_OI"),
        (r8["metrics"]["MAJ3_BLIND_MATH"]["orig_minus_matched"], "8b_2048_OM"),
        (r8fb["metrics"]["MAJ3_BLIND_MATH"]["orig_minus_iso_v2"], "8b_4096_OI"),
        (r8fb["metrics"]["MAJ3_BLIND_MATH"]["orig_minus_matched"], "8b_4096_OM"),
    ]
    for (obj, _), ph in zip(h12c_list, holm_bonferroni([x[0]["p_perm"] for x in h12c_list])):
        obj["p_holm4"] = ph

    summary = {
        "ref_audit_3company": {
            "fleiss": ref_fleiss,
            "pairwise": ref_pairs,
            "n_maj3_valid_nondup": len(maj3_clean_gens),
            "n_unan3_valid_nondup": len(clean22_gens),
            "n_exp11a_2fam_valid_nondup": len(exp11a_clean22),
            "per_generator": ref_per_gen,
        },
        "grade_audit_3company": {
            "strict_nocontrol_309": ir_block(non_ctrl_records),
            "exp11a_334": ir_block(all_334_records),
            "disagreement_tiebreak_36_mc": {
                "n_agy_ne_codex_mc": len(mc_dis36),
                "grok_agrees_with_agy": grok_sides_with_agy_mc,
                "grok_agrees_with_codex": grok_sides_with_cdx_mc,
                "n_any_disagreement": len(dis47),
            },
            "byte_identical_contradictions": n_contra,
            "control_packets_reused_in_estimators": len(control_ids & used_ids),
        },
        "runs": {
            "qwen3_8b_2048": r8,
            "qwen3_8b_4096": r8fb,
            "qwen3_14b_2048": r14,
        },
    }
    with open(os.path.join(OUT, "arm12c_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=1, ensure_ascii=False)

    print("\n=== ARM 12C THREE-COMPANY BLIND AUDIT COMPLETE (0/30 CTRL REUSE) ===")
    print("Ref Fleiss:", ref_fleiss)
    print("Grade 309 Fleiss (mc):", summary["grade_audit_3company"]["strict_nocontrol_309"]["math_correct_fleiss"])
    print("36 mc tiebreaks -> Grok=Gemini:", grok_sides_with_agy_mc, "Grok=Codex:", grok_sides_with_cdx_mc)
    for rname in ("qwen3_8b_2048", "qwen3_8b_4096", "qwen3_14b_2048"):
        print(f"-- {rname} --")
        for col, mv in summary["runs"][rname]["metrics"].items():
            om, oi = mv["orig_minus_matched"], mv["orig_minus_iso_v2"]
            print(f"  {col:24s} (n={mv['n_gens']:2d}): O={mv['orig_acc']:5.2f} I={mv['iso_acc']:5.2f} M={mv['matched_acc']:5.2f} | O-M={om['diff_pp']:+6.2f} [{om['lo']:+6.2f},{om['hi']:+6.2f}] | O-I={oi['diff_pp']:+6.2f} [{oi['lo']:+6.2f},{oi['hi']:+6.2f}]")
    return summary


def main():
    os.makedirs(OUT, exist_ok=True)
    s12a = analyze_arm12a()
    s12b = analyze_arm12b()
    s12c = analyze_arm12c()
    master = {
        "arm12a_ready": s12a is not None,
        "arm12b_ready": s12b is not None,
        "arm12c_ready": s12c is not None,
    }
    with open(os.path.join(OUT, "exp12_master_summary.json"), "w") as fh:
        json.dump(master, fh, indent=1)


if __name__ == "__main__":
    main()
