"""Analyze Experiment 11 Arms 11B (Controlled-Exposure Calibration) & 11C (GSM-Symbolic Transfer).

Produces:
- out/arm11b_summary.json (dose-response tables on ORIG vs zero-confound ORIG_fresh, with Pythia & GPT-2-XL M^(r))
- out/arm11c_summary.json (GSM-Symbolic 100 orig vs 300 variants NLL & M^(r) across pre-GSM8K & post-2021 models)
"""
import collections
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E10 = os.path.join(HERE, "..", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")
OUT = os.path.join(HERE, "out")


def load_jsonl(p):
    with open(p) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def boot_pair(a_by_gen, b_by_gen, B=10000, seed=42, scale=1.0, digits=4):
    gens = sorted(g for g in set(a_by_gen) & set(b_by_gen) if a_by_gen[g] and b_by_gen[g])
    da = np.array([np.mean(a_by_gen[g]) for g in gens])
    db = np.array([np.mean(b_by_gen[g]) for g in gens])
    d = (da - db) * scale
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = d[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {
        "n_gens": len(gens),
        "a": round(float(da.mean() * scale), digits),
        "b": round(float(db.mean() * scale), digits),
        "diff": round(float(d.mean()), digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
    }


def boot_m(fa, fb, ra, rb, B=10000, seed=42, digits=4):
    gens = sorted(set(fa) & set(fb) & set(ra) & set(rb))
    df = np.array([np.mean(fa[g]) - np.mean(fb[g]) for g in gens])
    dr = np.array([np.mean(ra[g]) - np.mean(rb[g]) for g in gens])
    m = df - dr
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(gens), size=(B, len(gens)))
    bs = m[idx].mean(axis=1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    shrink = None if abs(df.mean()) < 1e-12 else round(100.0 * (1.0 - abs(m.mean()) / abs(df.mean())), 1)
    return {
        "n_gens": len(gens),
        "df": round(float(df.mean()), digits),
        "dr": round(float(dr.mean()), digits),
        "m": round(float(m.mean()), digits),
        "lo": round(float(lo), digits),
        "hi": round(float(hi), digits),
        "shrink_pct": shrink,
    }


def by_gen(rows, role_key, role_val, field):
    d = collections.defaultdict(list)
    for r in rows:
        if r[role_key] == role_val:
            d[r["gen"]].append(float(r[field]))
    return d


def add_per_char(rows):
    for r in rows:
        r["q_pc"] = r["q_nll"] * r["q_tok"] / max(r["q_chars"], 1)
        r["qr_pc"] = r["qr_nll"] * r["qr_tok"] / max(r["qr_chars"], 1)


def analyze_11b():
    cal_dir = os.path.join(OUT, "arm11b")
    if not os.path.exists(os.path.join(cal_dir, "cal_base_E0.json")):
        print("[SKIP] Arm 11B outputs not found yet.")
        return None
    splits = json.load(open(os.path.join(HERE, "arm11b_splits.json")))
    role_of = {}
    for role in ("orig", "orig_fresh", "matched_eval"):
        for it in splits[role]:
            role_of[it["id"]] = role

    # Load fixed unexposed reference NLLs from Exp 10 samepass (exact same 180 items!)
    refs = {}
    for rm in ("pythia-6.9b", "gpt2-xl"):
        sp = load_jsonl(os.path.join(E10, "out", "samepass", f"nll_samepass_exp09items_{rm}.jsonl"))
        sel = []
        for r in sp:
            if r["id"] in role_of:
                rr = dict(r)
                rr["role"] = role_of[r["id"]]
                sel.append(rr)
        assert len(sel) == 180, (rm, len(sel))
        add_per_char(sel)
        refs[rm] = sel

    base = json.load(open(os.path.join(cal_dir, "cal_base_E0.json")))
    clean_model = "Qwen/Qwen3-8B" if "Qwen3-8B" in str(base["model"]) else os.path.basename(str(base["model"]))
    res = {"model": clean_model, "device": base["device"], "curves": {}}
    for target_role in ("orig", "orig_fresh"):
        curve = []
        for ep in (0, 1, 2, 4, 8):
            fn = os.path.join(cal_dir, "cal_base_E0.json" if ep == 0 else f"cal_{target_role}_E{ep}.json")
            if not os.path.exists(fn):
                continue
            obj = json.load(open(fn))
            rows = obj["rows"]
            add_per_char(rows)
            entry = {
                "epochs": ep,
                "train_losses": obj["train_losses"],
                "qr_nll": boot_pair(by_gen(rows, "role", target_role, "qr_nll"), by_gen(rows, "role", "matched_eval", "qr_nll")),
                "q_nll": boot_pair(by_gen(rows, "role", target_role, "q_nll"), by_gen(rows, "role", "matched_eval", "q_nll")),
                "qr_pc": boot_pair(by_gen(rows, "role", target_role, "qr_pc"), by_gen(rows, "role", "matched_eval", "qr_pc")),
                "verb_exact16_target_pct": round(100.0 * np.mean([r["verb_exact16"] for r in rows if r["role"] == target_role and r["verb_eligible"]]), 2),
                "verb_exact16_ctrl_pct": round(100.0 * np.mean([r["verb_exact16"] for r in rows if r["role"] == "matched_eval" and r["verb_eligible"]]), 2),
                "verb_tok_match_target_pct": round(100.0 * np.mean([r["verb_tok_match_frac"] for r in rows if r["role"] == target_role and r["verb_eligible"]]), 2),
                "M_pythia_qr": boot_m(
                    by_gen(rows, "role", target_role, "qr_nll"), by_gen(rows, "role", "matched_eval", "qr_nll"),
                    by_gen(refs["pythia-6.9b"], "role", target_role, "qr_nll"), by_gen(refs["pythia-6.9b"], "role", "matched_eval", "qr_nll"),
                ),
                "M_gpt2xl_qr": boot_m(
                    by_gen(rows, "role", target_role, "qr_nll"), by_gen(rows, "role", "matched_eval", "qr_nll"),
                    by_gen(refs["gpt2-xl"], "role", target_role, "qr_nll"), by_gen(refs["gpt2-xl"], "role", "matched_eval", "qr_nll"),
                ),
                "M_pythia_q": boot_m(
                    by_gen(rows, "role", target_role, "q_nll"), by_gen(rows, "role", "matched_eval", "q_nll"),
                    by_gen(refs["pythia-6.9b"], "role", target_role, "q_nll"), by_gen(refs["pythia-6.9b"], "role", "matched_eval", "q_nll"),
                ),
                "M_pythia_qr_pc": boot_m(
                    by_gen(rows, "role", target_role, "qr_pc"), by_gen(rows, "role", "matched_eval", "qr_pc"),
                    by_gen(refs["pythia-6.9b"], "role", target_role, "qr_pc"), by_gen(refs["pythia-6.9b"], "role", "matched_eval", "qr_pc"),
                ),
            }
            curve.append(entry)
        res["curves"][target_role] = curve

    # Paired tests ORIG(E=0) vs ORIG_fresh(E=4) and ORIG_fresh(E=8), plus clean-ref sensitivity
    e0_rows = json.load(open(os.path.join(cal_dir, "cal_base_E0.json")))["rows"]
    f4_rows = json.load(open(os.path.join(cal_dir, "cal_orig_fresh_E4.json")))["rows"]
    f8_rows = json.load(open(os.path.join(cal_dir, "cal_orig_fresh_E8.json")))["rows"]
    res["paired_floor_tests"] = {
        "orig_E0_minus_fresh_E4": boot_m(
            by_gen(e0_rows, "role", "orig", "qr_nll"), by_gen(e0_rows, "role", "matched_eval", "qr_nll"),
            by_gen(f4_rows, "role", "orig_fresh", "qr_nll"), by_gen(f4_rows, "role", "matched_eval", "qr_nll"),
        ),
        "orig_E0_minus_fresh_E8": boot_m(
            by_gen(e0_rows, "role", "orig", "qr_nll"), by_gen(e0_rows, "role", "matched_eval", "qr_nll"),
            by_gen(f8_rows, "role", "orig_fresh", "qr_nll"), by_gen(f8_rows, "role", "matched_eval", "qr_nll"),
        ),
    }
    bad_ids = {
        it["id"]
        for rkey in ("orig", "orig_fresh", "matched_eval")
        for it in splits[rkey]
        if re.search(r"(?<![A-Za-z])(?:nan|oo|zoo|False)(?![A-Za-z])", str(it["reference"]))
    }
    dup_gen = "physics/classical_mechanics/Statics/velocity_and_acceleration"
    clean_sens = {}
    for label, fn, role in [
        ("orig_E0", "cal_base_E0.json", "orig"),
        ("fresh_E0", "cal_base_E0.json", "orig_fresh"),
        ("fresh_E4", "cal_orig_fresh_E4.json", "orig_fresh"),
        ("fresh_E8", "cal_orig_fresh_E8.json", "orig_fresh"),
    ]:
        r_clean = [r for r in json.load(open(os.path.join(cal_dir, fn)))["rows"] if r["id"] not in bad_ids and r["gen"] != dup_gen]
        clean_sens[label] = boot_pair(by_gen(r_clean, "role", role, "qr_nll"), by_gen(r_clean, "role", "matched_eval", "qr_nll"))
    res["clean_ref_sensitivity"] = {"dropped_ref_ids": sorted(bad_ids), "dropped_dup_gen": dup_gen, "qr_nll": clean_sens}

    with open(os.path.join(OUT, "arm11b_summary.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("\n=== ARM 11B DOSE-RESPONSE CALIBRATION ===")
    for role, curve in res["curves"].items():
        print(f"-- Target: {role} --")
        for c in curve:
            q = c["qr_nll"]
            mp = c["M_pythia_qr"]
            mg = c["M_gpt2xl_qr"]
            print(f"  E={c['epochs']}: raw qrΔNLL={q['diff']:+.4f} [{q['lo']:+.4f},{q['hi']:+.4f}] | M_pythia={mp['m']:+.4f} [{mp['lo']:+.4f},{mp['hi']:+.4f}] | M_gpt2={mg['m']:+.4f} | verb16={c['verb_exact16_target_pct']:5.1f}% (ctrl {c['verb_exact16_ctrl_pct']:.1f}%)")
    return res


def analyze_11c():
    gsm_dir = os.path.join(OUT, "arm11c")
    if not os.path.exists(gsm_dir):
        print("[SKIP] Arm 11C outputs not found yet.")
        return None
    files = sorted(f for f in os.listdir(gsm_dir) if f.startswith("gsmsym_nll_") and f.endswith(".jsonl"))
    if not files:
        print("[SKIP] Arm 11C files empty.")
        return None
    per_model = {}
    roles = {}
    for fn in files:
        rows = load_jsonl(os.path.join(gsm_dir, fn))
        if len(rows) != 400:
            continue
        add_per_char(rows)
        m = rows[0]["model"]
        roles[m] = rows[0]["role"]
        per_model[m] = rows

    res = {"n_originals": 100, "n_symbolic": 300, "models": {}, "reference_subtracted": {}}
    for m, rows in per_model.items():
        res["models"][m] = {
            "role": roles[m],
            "qr_nll": boot_pair(by_gen(rows, "kind", "original", "qr_nll"), by_gen(rows, "kind", "symbolic", "qr_nll")),
            "q_nll": boot_pair(by_gen(rows, "kind", "original", "q_nll"), by_gen(rows, "kind", "symbolic", "q_nll")),
            "qr_pc": boot_pair(by_gen(rows, "kind", "original", "qr_pc"), by_gen(rows, "kind", "symbolic", "qr_pc")),
            "q_pc": boot_pair(by_gen(rows, "kind", "original", "q_pc"), by_gen(rows, "kind", "symbolic", "q_pc")),
        }

    ref_models = [m for m, r in roles.items() if r == "pre_gsm8k_ref"]
    tgt_models = [m for m, r in roles.items() if r != "pre_gsm8k_ref"]
    for tm in tgt_models:
        res["reference_subtracted"][tm] = {}
        for rm in ref_models:
            res["reference_subtracted"][tm][rm] = {
                "qr_nll": boot_m(
                    by_gen(per_model[tm], "kind", "original", "qr_nll"), by_gen(per_model[tm], "kind", "symbolic", "qr_nll"),
                    by_gen(per_model[rm], "kind", "original", "qr_nll"), by_gen(per_model[rm], "kind", "symbolic", "qr_nll"),
                ),
                "q_nll": boot_m(
                    by_gen(per_model[tm], "kind", "original", "q_nll"), by_gen(per_model[tm], "kind", "symbolic", "q_nll"),
                    by_gen(per_model[rm], "kind", "original", "q_nll"), by_gen(per_model[rm], "kind", "symbolic", "q_nll"),
                ),
                "qr_pc": boot_m(
                    by_gen(per_model[tm], "kind", "original", "qr_pc"), by_gen(per_model[tm], "kind", "symbolic", "qr_pc"),
                    by_gen(per_model[rm], "kind", "original", "qr_pc"), by_gen(per_model[rm], "kind", "symbolic", "qr_pc"),
                ),
                "q_pc": boot_m(
                    by_gen(per_model[tm], "kind", "original", "q_pc"), by_gen(per_model[tm], "kind", "symbolic", "q_pc"),
                    by_gen(per_model[rm], "kind", "original", "q_pc"), by_gen(per_model[rm], "kind", "symbolic", "q_pc"),
                ),
            }

    with open(os.path.join(OUT, "arm11c_summary.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print("\n=== ARM 11C EXTERNAL GSM-SYMBOLIC NLL (100 orig vs 300 sym) ===")
    for m, d in res["models"].items():
        qr = d["qr_nll"]
        q = d["q_nll"]
        print(f"  {m:24s} ({d['role']:13s}): qrΔNLL={qr['diff']:+.4f} [{qr['lo']:+.4f},{qr['hi']:+.4f}] | qΔNLL={q['diff']:+.4f} [{q['lo']:+.4f},{q['hi']:+.4f}]")
    print("-- Reference-subtracted M^(ref) on GSM-Symbolic (qr_nll) --")
    for tm, rd in res["reference_subtracted"].items():
        for rm, mv in rd.items():
            x = mv["qr_nll"]
            xp = mv["qr_pc"]
            print(f"  {tm:24s} - {rm:12s}: M_tok={x['m']:+.4f} [{x['lo']:+.4f},{x['hi']:+.4f}] (shrink {x['shrink_pct']}%) | M_char={xp['m']:+.4f} [{xp['lo']:+.4f},{xp['hi']:+.4f}]")
    return res


if __name__ == "__main__":
    analyze_11b()
    analyze_11c()
