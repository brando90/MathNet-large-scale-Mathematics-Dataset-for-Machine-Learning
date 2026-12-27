"""Exp 10 unified analysis -> numbers10.json, tables10.md, results.md.

Inputs
- out/gen_qwen3-{8b,14b}.jsonl: Qwen3 on ORIG/ISO_v2/MATCHED, non-thinking, max 2048 (Arm B1)
- out/gen_{llama,deepseek,mistral}.jsonl: non-Qwen on ISO_v2 (Arm B2); ORIG/MATCHED reused from Exp 09
- out/nll_*.jsonl: ISO_v2 NLL; out/nllcheck_exp09iso_*.jsonl: Exp 09 ISO rescored (identity check)
- out/samepass/*.jsonl: primary NLL. When all 7 models are complete there, ORIG/MATCHED come from nll_samepass_exp09items_* and ISO_v2 from nll_samepass_isov2_* (one scoring process per model). Legacy Exp 10 / Exp 09 NLL files are used only for the identity check, or as a fallback if same-pass files are incomplete.
- grades: out/sympy_v2_*.jsonl, out/j2phi4_*.jsonl
Primary grader HYB2_phi4 = SymPy v2 when defined, else Phi-4 (J2).
"""
import collections
import json
import math
import os
import sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "..")
E08 = os.path.join(EXP, "08_multipart_sympy_verifier_26Dec2026")
E09 = os.path.join(EXP, "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026")
OUT = os.path.join(HERE, "out")
sys.path.insert(0, HERE)
from cpu_cleanup import boot_equal, boot_ratio, by_gen  # noqa: E402

NLL_REF = ["pythia-6.9b", "gpt2-xl"]
NLL_TGT = ["qwen3-8b-base", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]
QWEN = ["qwen3-8b", "qwen3-14b"]
NONQWEN = ["llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]
GEN_MODELS = QWEN + NONQWEN
T2G = {"qwen3-8b-base": "qwen3-8b", "qwen3-14b": "qwen3-14b", "llama-3.1-8b-inst": "llama-3.1-8b-inst",
       "deepseek-math-7b-inst": "deepseek-math-7b-inst", "mistral-7b-inst-v0.2": "mistral-7b-inst-v0.2"}


def load(p):
    with open(p) as fh:
        return [json.loads(l) for l in fh]


def boot_nll(a, b, B=10000, seed=42, digits=4):
    """Equal-weighted generator-paired bootstrap for NLL (nats), same estimator as Exp 09 paired_boot_diff (scale 1)."""
    gens = sorted(g for g in set(a) & set(b) if a[g] and b[g])
    if not gens:
        return {"n_gens": 0, "a": None, "b": None, "diff": None, "lo": None, "hi": None}
    da = np.array([np.mean(a[g]) for g in gens])
    db = np.array([np.mean(b[g]) for g in gens])
    d = da - db
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = d[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"n_gens": len(gens), "a": round(float(da.mean()), digits), "b": round(float(db.mean()), digits),
            "diff": round(float(d.mean()), digits), "lo": round(float(lo), digits), "hi": round(float(hi), digits)}


def both(a, b):
    return {"equal_weighted": boot_equal(a, b), "ratio_of_sums": boot_ratio(a, b)}


def boot_m(fa, fb, ra, rb, B=10000, seed=42, digits=4):
    gens = sorted(set(fa) & set(fb) & set(ra) & set(rb))
    df = np.array([np.mean(fa[g]) - np.mean(fb[g]) for g in gens])
    dr = np.array([np.mean(ra[g]) - np.mean(rb[g]) for g in gens])
    m = df - dr
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = m[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    shrink = None if abs(df.mean()) < 1e-12 else round(100 * (1 - abs(m.mean()) / abs(df.mean())), 1)
    return {"n_gens": len(gens), "df": round(float(df.mean()), digits), "dr": round(float(dr.mean()), digits),
            "m": round(float(m.mean()), digits), "lo": round(float(lo), digits), "hi": round(float(hi), digits),
            "shrink_pct": shrink}


def gbg(rows, kind, key, gens=None, drop=frozenset()):
    d = collections.defaultdict(list)
    for r in rows:
        if r["kind"] != kind or r["id"] in drop:
            continue
        if gens is not None and r["gen"] not in gens:
            continue
        v = r.get(key)
        if v is None or (isinstance(v, float) and math.isnan(v)):
            continue
        d[r["gen"]].append(float(v))
    return d


# ---------------------------------------------------------------- accuracy rows
def graded_rows(gen_rows, j2_rows, s2_rows, source):
    j2 = {r["id"]: bool(r["j2_ok"]) for r in j2_rows}
    s2 = {r["id"]: r["sympy_v2_ok"] for r in s2_rows}
    out = []
    for r in gen_rows:
        sv = s2[r["id"]]
        resp = r.get("response") or ""
        out.append({"id": r["id"], "gen": r["gen"], "kind": r["kind"], "question": r["question"],
                    "J2": int(j2[r["id"]]), "S2": None if sv is None else int(bool(sv)),
                    "HYB2_phi4": int(bool(sv)) if sv is not None else int(j2[r["id"]]),
                    "finish": r.get("finish"), "think": "<think>" in resp, "source": source, "model": r["model"]})
    return out


def accuracy_rows(m):
    new_gen = load(os.path.join(OUT, f"gen_{m}.jsonl"))
    new = graded_rows(new_gen, load(os.path.join(OUT, f"j2phi4_{m}.jsonl")), load(os.path.join(OUT, f"sympy_v2_{m}.jsonl")), "exp10")
    if m in QWEN:
        assert len(new) == 225, (m, len(new))
        return new
    old_gen = [r for r in load(os.path.join(E09, "out", f"gen_{m}.jsonl")) if r["kind"] in ("original", "matched")]
    old = graded_rows(old_gen, load(os.path.join(E09, "out", f"j2phi4_{m}.jsonl")), load(os.path.join(E09, "out", f"sympy_v2_{m}.jsonl")), "exp09")
    iso = [r for r in new if r["kind"] == "iso"]
    assert len(iso) == 45 and len(old) == 180, (m, len(iso), len(old))
    return old + iso


def analyze_accuracy(iso_type, invalid):
    var = {g for g, t in iso_type.items() if t == "var_rename"}
    word = {g for g, t in iso_type.items() if t == "wording_only"}
    res = {}
    allrows = {}
    for m in GEN_MODELS:
        rows = accuracy_rows(m)
        allrows[m] = rows
        out = {"finish_counts": {f"{k}_{f}": v for (k, f), v in sorted(collections.Counter((r["kind"], r["finish"]) for r in rows).items())},
               "responses_with_think_tag": dict(collections.Counter(r["kind"] for r in rows if r["think"])),
               "accuracy_pct_equal_weighted": {}}
        for grader in ["HYB2_phi4", "J2", "S2"]:
            g = {}
            for label, gens in [("all45", None), ("var35", var), ("word10", word)]:
                o = by_gen(rows, "original", grader, gens)
                i = by_gen(rows, "iso", grader, gens)
                mt = by_gen(rows, "matched", grader, gens)
                g[f"orig_minus_match_{label}"] = both(o, mt)
                g[f"orig_minus_iso_{label}"] = both(o, i)
                g[f"iso_minus_match_{label}"] = both(i, mt)
            o = by_gen(rows, "original", grader, drop=invalid)
            mt = by_gen(rows, "matched", grader, drop=invalid)
            i = by_gen(rows, "iso", grader)
            g["orig_minus_match_clean_refs"] = both(o, mt)
            g["iso_minus_match_clean_refs"] = both(i, mt)
            for kind in ["original", "iso", "matched"]:
                d = by_gen(rows, kind, grader)
                if d:
                    out["accuracy_pct_equal_weighted"][f"{grader}_{kind}"] = round(100 * float(np.mean([np.mean(v) for v in d.values()])), 2)
            out[grader] = g
        # length-stop sensitivity: length-stopped responses scored wrong
        strict = [dict(r, HYB2_phi4=(0 if r["finish"] == "length" else r["HYB2_phi4"])) for r in rows]
        out["length_as_wrong_HYB2_phi4"] = {
            "orig_minus_match_all45": both(by_gen(strict, "original", "HYB2_phi4"), by_gen(strict, "matched", "HYB2_phi4")),
            "orig_minus_iso_all45": both(by_gen(strict, "original", "HYB2_phi4"), by_gen(strict, "iso", "HYB2_phi4")),
        }
        res[m] = out
    # non-Qwen pooled
    pooled = [dict(r) for m in NONQWEN for r in allrows[m]]
    res["non_qwen_pooled_HYB2_phi4"] = {
        "orig_minus_match_all45": both(by_gen(pooled, "original", "HYB2_phi4"), by_gen(pooled, "matched", "HYB2_phi4")),
        "orig_minus_match_clean_refs": both(by_gen(pooled, "original", "HYB2_phi4", drop=invalid), by_gen(pooled, "matched", "HYB2_phi4", drop=invalid)),
        "orig_minus_iso_all45": both(by_gen(pooled, "original", "HYB2_phi4"), by_gen(pooled, "iso", "HYB2_phi4")),
        "orig_minus_iso_var35": both(by_gen(pooled, "original", "HYB2_phi4", var), by_gen(pooled, "iso", "HYB2_phi4", var)),
    }
    return res, allrows


# ---------------------------------------------------------------- NLL
SAMEPASS = os.path.join(OUT, "samepass")


def samepass_complete():
    for m in NLL_REF + NLL_TGT:
        for t, n in (("isov2", 45), ("exp09iso", 45), ("exp09items", 532)):
            p = os.path.join(SAMEPASS, f"nll_samepass_{t}_{m}.jsonl")
            if not os.path.exists(p) or len(load(p)) != n:
                return False
    return True


def nll_rows():
    """Primary NLL rows.

    The Exp 10 identity check (Exp 09 ISO items rescored in Exp 10 vs the saved Exp 09 rows) did not match
    exactly (bf16 differences across devices; Pythia-6.9B max |diff| 0.137), so ORIG/MATCHED from Exp 09 and
    ISO_v2 from Exp 10 are NOT mixed. When out/samepass/ is complete, every model uses rows scored in ONE
    process on ONE device: ORIG and MATCHED from nll_samepass_exp09items_<m>.jsonl and ISO_v2 from
    nll_samepass_isov2_<m>.jsonl. Otherwise the legacy mixed rows are returned (and flagged).
    """
    items09 = {r["id"]: r for r in load(os.path.join(E09, "exp09_items.jsonl"))}
    items10 = {r["id"]: r for r in load(os.path.join(HERE, "exp10_items.jsonl"))}
    data = {}
    check = {}
    use_same = samepass_complete()
    for m in NLL_REF + NLL_TGT:
        old = load(os.path.join(E09, "out", f"nll_{m}.jsonl"))
        new = load(os.path.join(OUT, f"nll_{m}.jsonl"))
        if use_same:
            sp_items = load(os.path.join(SAMEPASS, f"nll_samepass_exp09items_{m}.jsonl"))
            sp_iso = {r["id"]: r for r in load(os.path.join(SAMEPASS, f"nll_samepass_exp09iso_{m}.jsonl"))}
            sp_v2 = load(os.path.join(SAMEPASS, f"nll_samepass_isov2_{m}.jsonl"))
            in_items = {r["id"]: r for r in sp_items if r["kind"] == "iso"}
            # internal consistency: the 45 Exp 09 ISO items scored twice inside the same pass
            internal = max(abs(sp_iso[i][k] - in_items[i][k]) for i in sp_iso for k in ("q_nll", "qr_nll"))
            old_iso = {r["id"]: r for r in old if r["kind"] == "iso"}
            vs_saved = max(abs(sp_iso[i][k] - old_iso[i][k]) for i in sp_iso for k in ("q_nll", "qr_nll"))
            chk0 = {r["id"]: r for r in load(os.path.join(OUT, f"nllcheck_exp09iso_{m}.jsonl"))}
            legacy = max(abs(chk0[i][k] - old_iso[i][k]) for i in chk0 for k in ("q_nll", "qr_nll"))
            # ISO_v2 scored in the earlier Exp 10 pass vs the same-pass scoring
            new_by = {r["id"]: r for r in new}
            v2_shift = max(abs(r[k] - new_by[r["id"]][k]) for r in sp_v2 for k in ("q_nll", "qr_nll"))
            check[m] = {"source": "samepass",
                        "samepass_internal_exp09iso_max_abs_diff": internal,
                        "samepass_exp09iso_vs_saved_exp09_max_abs_diff": vs_saved,
                        "legacy_exp10_rescore_vs_saved_exp09_max_abs_diff": legacy,
                        "isov2_earlier_pass_vs_samepass_max_abs_diff": v2_shift,
                        "token_count_mismatches": sum(sp_iso[i][k] != old_iso[i][k] for i in sp_iso for k in ("q_tok", "qr_tok"))}
            rows = []
            for r in sp_items:
                if r["kind"] in ("original", "matched"):
                    it = items09[r["id"]]
                    rr = dict(r)
                    rr["q_chars"] = len(it["question"])
                    rr["qr_chars"] = len(it["question"] + chr(10) + str(it["reference"]))
                    rows.append(rr)
            for r in sp_v2:
                rr = dict(r)
                rr["kind"] = "iso"
                it = items10[r["id"]]
                rr.setdefault("q_chars", len(it["question"]))
                rr.setdefault("qr_chars", len(it["question"] + chr(10) + str(it["reference"])))
                rows.append(rr)
            assert sum(r["kind"] == "original" for r in rows) == 45
            assert sum(r["kind"] == "matched" for r in rows) == 442
            assert sum(r["kind"] == "iso" for r in rows) == 45
            for r in rows:
                for f in ("q", "qr"):
                    r[f + "_pc"] = r[f + "_nll"] * r[f + "_tok"] / r[f + "_chars"]
            data[m] = rows
            continue
        chk = {r["id"]: r for r in load(os.path.join(OUT, f"nllcheck_exp09iso_{m}.jsonl"))}
        old_iso = {r["id"]: r for r in old if r["kind"] == "iso"}
        diffs = [abs(chk[i][k] - old_iso[i][k]) for i in chk for k in ("q_nll", "qr_nll")]
        tok_mismatch = sum(chk[i][k] != old_iso[i][k] for i in chk for k in ("q_tok", "qr_tok"))
        check[m] = {"n_items": len(chk), "max_abs_diff": max(diffs), "token_count_mismatches": tok_mismatch}
        rows = []
        for r in old:
            if r["kind"] in ("original", "matched"):
                it = items09[r["id"]]
                rr = dict(r)
                rr["q_chars"] = len(it["question"])
                rr["qr_chars"] = len(it["question"] + "\n" + str(it["reference"]))
                rows.append(rr)
        for r in new:
            it = items10[r["id"]]
            rr = dict(r)
            rr["kind"] = "iso"
            rows.append(rr)
        for r in rows:
            for f in ("q", "qr"):
                r[f + "_pc"] = r[f + "_nll"] * r[f + "_tok"] / r[f + "_chars"]
        data[m] = rows
    check["_primary_source"] = "samepass_single_process_gpu" if use_same else "legacy_mixed_exp09_plus_exp10"
    return data, check


def analyze_nll(data, iso_type, invalid):
    var = {g for g, t in iso_type.items() if t == "var_rename"}
    word = {g for g, t in iso_type.items() if t == "wording_only"}
    out = {}
    for field in ["qr_nll", "q_nll", "qr_pc", "q_pc"]:
        out[field] = {"raw": {}, "M": {}}
        for m in NLL_REF + NLL_TGT:
            rows = data[m]
            d = {}
            for label, gens in [("all45", None), ("var35", var), ("word10", word)]:
                o = gbg(rows, "original", field, gens)
                i = gbg(rows, "iso", field, gens)
                mt = gbg(rows, "matched", field, gens)
                d[f"orig_minus_match_{label}"] = boot_nll(o, mt)
                d[f"orig_minus_iso_{label}"] = boot_nll(o, i)
                d[f"iso_minus_match_{label}"] = boot_nll(i, mt)
            d["orig_minus_match_clean_refs"] = boot_nll(gbg(rows, "original", field, drop=invalid), gbg(rows, "matched", field, drop=invalid))
            om = d["orig_minus_match_all45"]["diff"]
            d["iso_share_of_om_all45_pct"] = round(100 * d["orig_minus_iso_all45"]["diff"] / om, 1) if om else None
            omv = d["orig_minus_match_var35"]["diff"]
            d["iso_share_of_om_var35_pct"] = round(100 * d["orig_minus_iso_var35"]["diff"] / omv, 1) if omv else None
            out[field]["raw"][m] = d
        for ref in NLL_REF:
            out[field]["M"][ref] = {}
            for tgt in NLL_TGT:
                f = data[tgt]
                rr = data[ref]
                mm = {}
                for label, gens in [("all45", None), ("var35", var), ("word10", word)]:
                    mm[f"orig_minus_match_{label}"] = boot_m(gbg(f, "original", field, gens), gbg(f, "matched", field, gens),
                                                             gbg(rr, "original", field, gens), gbg(rr, "matched", field, gens))
                mm["orig_minus_match_clean_refs"] = boot_m(gbg(f, "original", field, drop=invalid), gbg(f, "matched", field, drop=invalid),
                                                           gbg(rr, "original", field, drop=invalid), gbg(rr, "matched", field, drop=invalid))
                out[field]["M"][ref][tgt] = mm
    return out


# ---------------------------------------------------------------- OLS
def extract_features(q):
    import re
    nums = re.findall(r"\b\d+(?:\.\d+)?\b", q)
    return len(q), max((len(n.replace(".", "")) for n in nums), default=0)


def ols(rows):
    gens = sorted({r["gen"] for r in rows})
    models = sorted({r["model"] for r in rows})
    gi = {g: i for i, g in enumerate(gens)}
    mi = {m: i for i, m in enumerate(models)}
    feats = ["intercept", "is_original", "is_iso", "q_len_per100", "max_digits"]
    n = len(rows)
    p = len(feats) + (len(models) - 1) + (len(gens) - 1)
    X = np.zeros((n, p)); y = np.zeros(n); cl = np.zeros(n, dtype=int)
    for i, r in enumerate(rows):
        ql, md = extract_features(r["question"])
        X[i, 0] = 1
        X[i, 1] = r["kind"] == "original"
        X[i, 2] = r["kind"] == "iso"
        X[i, 3] = ql / 100
        X[i, 4] = md
        if mi[r["model"]] > 0:
            X[i, len(feats) + mi[r["model"]] - 1] = 1
        if gi[r["gen"]] > 0:
            X[i, len(feats) + (len(models) - 1) + gi[r["gen"]] - 1] = 1
        y[i] = r["HYB2_phi4"]
        cl[i] = gi[r["gen"]]
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    resid = y - X @ beta
    rank = int(np.linalg.matrix_rank(X))
    inv = np.linalg.pinv(X.T @ X)
    G = len(gens)
    meat = np.zeros((p, p))
    for g in range(G):
        msk = cl == g
        u = X[msk].T @ resid[msk]
        meat += np.outer(u, u)
    V = (G / (G - 1)) * ((n - 1) / (n - rank)) * (inv @ meat @ inv)
    se = np.sqrt(np.maximum(np.diag(V), 0))
    out = {"n_obs": n, "n_gens": G, "n_models": len(models), "design_cols": p, "design_rank": rank, "full_rank": rank == p, "coefs": {}}
    for j, f in enumerate(feats):
        out["coefs"][f] = {"coef_pp": round(100 * float(beta[j]), 2), "se_pp": round(100 * float(se[j]), 2),
                           "t_stat": round(float(beta[j] / se[j]) if se[j] > 1e-12 else 0.0, 2)}
    return out


# ---------------------------------------------------------------- verdict
def verdict(nll, acc):
    per = {}
    n_nat = n_mem = 0
    for tgt in NLL_TGT:
        gm = T2G[tgt]
        mp = nll["qr_nll"]["M"]["pythia-6.9b"][tgt]["orig_minus_match_all45"]
        om = acc[gm]["HYB2_phi4"]["orig_minus_match_all45"]["equal_weighted"]
        oi = acc[gm]["HYB2_phi4"]["orig_minus_iso_all45"]["equal_weighted"]
        nll_expl = mp["df"] < 0 and ((mp["shrink_pct"] is not None and mp["shrink_pct"] >= 50) or mp["lo"] <= 0 <= mp["hi"])
        om_zero = om["lo"] <= 0 <= om["hi"]
        share = round(100 * oi["diff_pp"] / om["diff_pp"], 1) if om["diff_pp"] > 0 else None
        acc_ok = om_zero or (share is not None and share >= 40)
        mem_nll = mp["m"] < 0 and mp["hi"] < 0
        mem_acc = oi["diff_pp"] > 0 and oi["lo"] > 0
        n_nat += nll_expl and acc_ok
        n_mem += mem_nll and mem_acc
        per[tgt] = {"acc_model": gm, "raw_dnll": mp["df"], "m_pythia": mp["m"], "m_pythia_ci": [mp["lo"], mp["hi"]],
                    "shrink_pct": mp["shrink_pct"], "nll_explained": bool(nll_expl),
                    "hyb_om_pp": om["diff_pp"], "hyb_om_ci": [om["lo"], om["hi"]],
                    "hyb_oi_pp": oi["diff_pp"], "hyb_oi_ci": [oi["lo"], oi["hi"]],
                    "iso_share_of_om_pct": share, "acc_surface_or_null": bool(acc_ok),
                    "acc_branch_via_null_om": bool(om_zero), "mem_nll": bool(mem_nll), "mem_acc": bool(mem_acc)}
    label = ("naturalness_and_surface_confound_dominant" if n_nat >= 3 else
             "pretraining_memorization_confirmed_multifamily" if n_mem >= 3 else "mixed_or_family_specific_signal")
    return {"verdict": label, "n_nat_both": int(n_nat), "n_mem_both": int(n_mem), "per_target": per}


def fallback_qwen8_s2():
    """Pre-declared B1 fallback: Qwen3-8B matched arm had 7/135 = 5.2% length stops at max_tokens 2048,
    so one rerun at max_tokens 4096 was done. Only SymPy v2 grades exist for the fallback (no Phi-4 J2),
    so the sensitivity is reported under S2 only, next to the primary 2048 run under S2."""
    fdir = os.path.join(OUT, "fallback4096")
    gp = os.path.join(fdir, "gen_qwen3-8b.jsonl")
    sp = os.path.join(fdir, "sympy_v2_qwen3-8b.jsonl")
    if not (os.path.exists(gp) and os.path.exists(sp)):
        return None
    out = {}
    for label, gpath, spath in [("primary_2048", os.path.join(OUT, "gen_qwen3-8b.jsonl"), os.path.join(OUT, "sympy_v2_qwen3-8b.jsonl")),
                                ("fallback_4096", gp, sp)]:
        gen = load(gpath)
        s2 = {r["id"]: r["sympy_v2_ok"] for r in load(spath)}
        rows = [{"id": r["id"], "gen": r["gen"], "kind": r["kind"], "S2": None if s2[r["id"]] is None else int(bool(s2[r["id"]]))}
                for r in gen]
        fc = collections.Counter((r["kind"], r["finish"]) for r in gen)
        n_kind = collections.Counter(r["kind"] for r in gen)
        out[label] = {
            "n_rows": len(gen),
            "length_stops": {k: fc.get((k, "length"), 0) for k in ("original", "iso", "matched")},
            "n_by_kind": {k: n_kind[k] for k in ("original", "iso", "matched")},
            "responses_with_think_tag": sum("<think>" in (r.get("response") or "") for r in gen),
            "S2_orig_minus_match_all45": boot_equal(by_gen(rows, "original", "S2"), by_gen(rows, "matched", "S2")),
            "S2_orig_minus_iso_all45": boot_equal(by_gen(rows, "original", "S2"), by_gen(rows, "iso", "S2")),
        }
    prim = {r["id"]: r["response"] for r in load(os.path.join(OUT, "gen_qwen3-8b.jsonl"))}
    out["n_responses_differing_primary_vs_fallback"] = sum(prim[r["id"]] != r["response"] for r in load(gp))
    out["note"] = ("The fallback responses differ from the primary run "
                   "even on rows that stopped normally. Phi-4 (J2) grades were not produced for the fallback, so "
                   "HYB2_phi4 is not available for it; S2 is defined only on rows where the verifier does not abstain.")
    return out


def main():
    iso = load(os.path.join(HERE, "iso_dataset_v2.jsonl"))
    iso_type = {r["gen"]: r["iso_type"] for r in iso}
    invalid = {r["id"] for r in load(os.path.join(E08, "out", "sympy_v2_qwen3-8b.jsonl")) if r["sympy_v2_mode"] == "ref_invalid_nan_or_inf"}
    acc, allrows = analyze_accuracy(iso_type, invalid)
    data, check = nll_rows()
    nll = analyze_nll(data, iso_type, invalid)
    ols_nonqwen = ols([r for m in NONQWEN for r in allrows[m]])
    ols_qwen = ols([r for m in QWEN for r in allrows[m]])
    ols_all = ols([r for m in GEN_MODELS for r in allrows[m]])
    fallback = fallback_qwen8_s2()
    v = verdict(nll, acc)
    numbers = {
        "iso_v2_counts": dict(collections.Counter(iso_type.values())),
        "iso_v2_repairs": dict(collections.Counter(r["repair"] for r in iso)),
        "invalid_reference_rows_total": len(invalid),
        "nll_scoring_identity_check": check,
        "accuracy": acc,
        "nll": nll,
        "ols": {"non_qwen": ols_nonqwen, "qwen_unified": ols_qwen, "all5": ols_all},
        "locked_verdict": v,
        "qwen3_8b_fallback4096_s2_sensitivity": fallback,
    }
    for name, path in [("corpus", os.path.join(OUT, "corpus_overlap.json")), ("owt", os.path.join(OUT, "openwebtext_scan.json")),
                       ("validation", os.path.join(HERE, "iso_v2_validation.json")), ("cpu", os.path.join(HERE, "cpu_cleanup_numbers.json"))]:
        if os.path.exists(path):
            numbers[{"corpus": "corpus_overlap_infinigram", "owt": "openwebtext_scan", "validation": "iso_v2_validation", "cpu": "cpu_cleanup"}[name]] = json.load(open(path))
    with open(os.path.join(HERE, "numbers10.json"), "w") as fh:
        json.dump(numbers, fh, indent=2, ensure_ascii=False)
    print("LOCKED VERDICT:", v["verdict"], "n_nat", v["n_nat_both"], "n_mem", v["n_mem_both"])
    print("NLL identity check:", json.dumps(check))


if __name__ == "__main__":
    main()
