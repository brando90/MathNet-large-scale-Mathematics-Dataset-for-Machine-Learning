"""Exp 10 Arm 0: CPU-only unified re-analysis of saved Exp 05-09 outputs.

For every model and every available grader, ORIG - MATCHED accuracy gaps are computed with
  - equal-weighted generator pairing (mean over generators of per-generator means), and
  - ratio-of-sums (pooled correct / pooled rows),
each with a generator paired bootstrap 95% CI (B = 10,000, seed 42), on the full set and after
dropping the 21 invalid/divergent reference rows flagged by Exp 08 (sympy_v2_mode == ref_invalid_nan_or_inf).
Exp 09 ORIG - ISO is reported on the full 35 var_rename generators and on the clean 29-item subset.
Every gap is labeled by grader: AU, J1, J2, J3, MAJ3, S2, HYB2, HYB2_phi4.
Output: cpu_cleanup_numbers.json
"""
import collections
import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "..")
E05 = os.path.join(EXP, "05_matched_recall_positive_control_start_13Dec2026", "out")
E06 = os.path.join(EXP, "06_grader_audit_and_number_swap_13Dec2026", "out")
E07 = os.path.join(EXP, "07_symbolic_verifier_and_disputed_audit_20Dec2026", "out")
E08 = os.path.join(EXP, "08_multipart_sympy_verifier_26Dec2026", "out")
E09 = os.path.join(EXP, "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026")

ISO_DEFECTIVE_GENS = {
    "mathematics/multivariable_calculus/airport_temperature",
    "physics/electricity_and_magnetism/current_density",
    "physics/electricity_and_magnetism/diff_eq_terminal_velocity",
    "physics/electricity_and_magnetism/differential_equation",
    "physics/electricity_and_magnetism/efield_nonuniform_spheres",
    "physics/electricity_and_magnetism/power_flow_coaxial_cable",
}


def load(p):
    with open(p) as fh:
        return [json.loads(l) for l in fh]


def boot_equal(a, b, B=10000, seed=42):
    """a, b: dict gen -> list of 0/1. Equal-weighted generator pairing."""
    gens = sorted(g for g in set(a) & set(b) if a[g] and b[g])
    if not gens:
        return None
    da = np.array([np.mean(a[g]) for g in gens])
    db = np.array([np.mean(b[g]) for g in gens])
    d = (da - db) * 100
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = d[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n_gens": len(gens), "orig_acc_pct": round(100 * da.mean(), 2), "other_acc_pct": round(100 * db.mean(), 2),
            "diff_pp": round(float(d.mean()), 2), "lo": round(float(lo), 2), "hi": round(float(hi), 2)}


def boot_ratio(a, b, B=10000, seed=42):
    """Ratio-of-sums: pooled accuracy difference; bootstrap resamples generators."""
    gens = sorted(g for g in set(a) & set(b) if a[g] and b[g])
    if not gens:
        return None
    sa = np.array([np.sum(a[g]) for g in gens]); na = np.array([len(a[g]) for g in gens])
    sb = np.array([np.sum(b[g]) for g in gens]); nb = np.array([len(b[g]) for g in gens])
    def stat(ix):
        return 100 * (sa[ix].sum() / na[ix].sum() - sb[ix].sum() / nb[ix].sum())
    point = stat(np.arange(len(gens)))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = np.array([stat(ix) for ix in idx])
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n_gens": len(gens), "n_orig_rows": int(na.sum()), "n_other_rows": int(nb.sum()),
            "orig_acc_pct": round(100 * sa.sum() / na.sum(), 2), "other_acc_pct": round(100 * sb.sum() / nb.sum(), 2),
            "diff_pp": round(float(point), 2), "lo": round(float(lo), 2), "hi": round(float(hi), 2)}


def by_gen(rows, kind, grader, gens=None, drop=frozenset()):
    d = collections.defaultdict(list)
    for r in rows:
        if r["kind"] != kind or r["id"] in drop:
            continue
        if gens is not None and r["gen"] not in gens:
            continue
        v = r.get(grader)
        if v is None:
            continue
        d[r["gen"]].append(int(bool(v)))
    return d


def both(a, b):
    return {"equal_weighted": boot_equal(a, b), "ratio_of_sums": boot_ratio(a, b)}


def qwen_rows(model):
    base = load(os.path.join(E05, f"graded_{model}.part00.jsonl")) + load(os.path.join(E05, f"graded_{model}.part01.jsonl"))
    j2 = {r["id"]: r["j2_ok"] for r in load(os.path.join(E06, f"j2_{model}.jsonl"))}
    j3 = {r["id"]: r["j3_ok"] for r in load(os.path.join(E07, f"j3_{model}.jsonl"))}
    s2 = {r["id"]: r["sympy_v2_ok"] for r in load(os.path.join(E08, f"sympy_v2_{model}.jsonl"))}
    s2mode = {r["id"]: r["sympy_v2_mode"] for r in load(os.path.join(E08, f"sympy_v2_{model}.jsonl"))}
    out = []
    for r in base:
        j1 = bool(r["judge_ok"]); j2v = bool(j2[r["id"]]); j3v = bool(j3[r["id"]])
        maj = (int(j1) + int(j2v) + int(j3v)) >= 2
        sv = s2[r["id"]]
        out.append({
            "id": r["id"], "gen": r["gen"], "kind": r["kind"],
            "AU": bool(r["auto_ok"]), "J1": j1, "J2": j2v, "J3": j3v, "MAJ3": maj,
            "S2": sv,
            "HYB2": bool(sv) if sv is not None else maj,
            "HYB2_phi4": bool(sv) if sv is not None else j2v,
            "invalid_ref": s2mode[r["id"]] == "ref_invalid_nan_or_inf",
        })
    return out


def exp09_rows(model):
    gen = load(os.path.join(E09, "out", f"gen_{model}.jsonl"))
    j2 = {r["id"]: bool(r["j2_ok"]) for r in load(os.path.join(E09, "out", f"j2phi4_{model}.jsonl"))}
    s2 = {r["id"]: r["sympy_v2_ok"] for r in load(os.path.join(E09, "out", f"sympy_v2_{model}.jsonl"))}
    out = []
    for r in gen:
        sv = s2[r["id"]]
        out.append({"id": r["id"], "gen": r["gen"], "kind": r["kind"], "J2": j2[r["id"]], "S2": sv,
                    "HYB2_phi4": bool(sv) if sv is not None else j2[r["id"]]})
    return out


def main():
    res = {"description": "CPU-only unified re-analysis of Exp 05-09 (Exp 10 Arm 0)", "bootstrap": {"B": 10000, "seed": 42, "unit": "generator"}}
    invalid = {}
    for m in ["qwen3-8b", "qwen3-14b"]:
        invalid[m] = {r["id"] for r in load(os.path.join(E08, f"sympy_v2_{m}.jsonl")) if r["sympy_v2_mode"] == "ref_invalid_nan_or_inf"}
    inv_ids = invalid["qwen3-8b"]
    assert inv_ids == invalid["qwen3-14b"]
    items09 = load(os.path.join(E09, "exp09_items.jsonl"))
    sub135 = {r["id"] for r in items09 if r["kind"] == "matched" and r["in_gen_sub"]}
    res["invalid_reference_rows"] = {
        "n_total": len(inv_ids),
        "ids": sorted(inv_ids),
        "n_in_exp09_matched135_subset": len(inv_ids & sub135),
        "ids_in_exp09_matched135_subset": sorted(inv_ids & sub135),
    }

    # ---- Qwen Exp 05 rows, all graders ----
    res["qwen_exp05_orig_minus_matched"] = {}
    for m in ["qwen3-8b", "qwen3-14b"]:
        rows = qwen_rows(m)
        out = {}
        for scope, keep in [("matched_all442", None), ("matched_exp09_subset135", sub135)]:
            srows = [r for r in rows if r["kind"] == "original" or (r["kind"] == "matched" and (keep is None or r["id"] in keep))]
            out[scope] = {}
            for grader in ["AU", "J1", "J2", "J3", "MAJ3", "S2", "HYB2", "HYB2_phi4"]:
                full = both(by_gen(srows, "original", grader), by_gen(srows, "matched", grader))
                clean = both(by_gen(srows, "original", grader, drop=inv_ids), by_gen(srows, "matched", grader, drop=inv_ids))
                out[scope][grader] = {"all_refs": full, "clean_refs_drop_invalid": clean}
        res["qwen_exp05_orig_minus_matched"][m] = out

    # ---- Exp 09 accuracy, non-Qwen (ORIG/ISO/MATCHED same prompt) and Qwen (ORIG/ISO thinking mode) ----
    iso = load(os.path.join(E09, "iso_dataset.jsonl"))
    var_gens = {r["gen"] for r in iso if r["iso_type"] == "var_rename"}
    clean_var = var_gens - ISO_DEFECTIVE_GENS
    res["exp09_iso_subsets"] = {"n_var_rename": len(var_gens), "n_clean_var_rename": len(clean_var), "defective": sorted(ISO_DEFECTIVE_GENS)}
    res["exp09_accuracy"] = {}
    for m in ["qwen3-8b", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]:
        rows = exp09_rows(m)
        out = {}
        for grader in ["J2", "S2", "HYB2_phi4"]:
            g = {}
            g["orig_minus_iso_all45"] = both(by_gen(rows, "original", grader), by_gen(rows, "iso", grader))
            g["orig_minus_iso_var35"] = both(by_gen(rows, "original", grader, var_gens), by_gen(rows, "iso", grader, var_gens))
            g["orig_minus_iso_clean_var29"] = both(by_gen(rows, "original", grader, clean_var), by_gen(rows, "iso", grader, clean_var))
            if m not in ("qwen3-8b", "qwen3-14b"):
                g["orig_minus_match_all45"] = both(by_gen(rows, "original", grader), by_gen(rows, "matched", grader))
                g["orig_minus_match_clean_refs"] = both(by_gen(rows, "original", grader, drop=inv_ids), by_gen(rows, "matched", grader, drop=inv_ids))
            else:
                g["note"] = "Qwen Exp 09 ORIG/ISO were generated in thinking mode; ORIG-MATCHED for Qwen is under qwen_exp05_orig_minus_matched."
            out[grader] = g
        res["exp09_accuracy"][m] = out

    # non-Qwen pooled (Exp 09), HYB2_phi4
    pooled = collections.defaultdict(list)
    for m in ["llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]:
        for r in exp09_rows(m):
            pooled[m].append(r)
    def pool_by_gen(kind, drop=frozenset(), gens=None):
        d = collections.defaultdict(list)
        for m, rows in pooled.items():
            for r in rows:
                if r["kind"] == kind and r["id"] not in drop and (gens is None or r["gen"] in gens):
                    d[r["gen"]].append(int(r["HYB2_phi4"]))
        return d
    res["exp09_non_qwen_pooled_HYB2_phi4"] = {
        "orig_minus_match_all45": both(pool_by_gen("original"), pool_by_gen("matched")),
        "orig_minus_match_clean_refs": both(pool_by_gen("original", inv_ids), pool_by_gen("matched", inv_ids)),
        "orig_minus_iso_all45": both(pool_by_gen("original"), pool_by_gen("iso")),
        "orig_minus_iso_clean_var29": both(pool_by_gen("original", gens=clean_var), pool_by_gen("iso", gens=clean_var)),
    }

    with open(os.path.join(HERE, "cpu_cleanup_numbers.json"), "w") as fh:
        json.dump(res, fh, indent=2)
    print("wrote cpu_cleanup_numbers.json")


if __name__ == "__main__":
    main()
