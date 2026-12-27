"""Post-QA sensitivities for Exp 10. Adds post_qa_sensitivity to numbers10.json.

Registered HYB2_phi4 results are not changed. These are illustrative grade corrections
identified by the 2-CLI QA and checked against the saved responses, plus a duplicate-generator
check and the unchanged-ISO cross-run reproducibility control.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cpu_cleanup import boot_equal, by_gen  # noqa: E402
import analyze10 as A  # noqa: E402

E09 = os.path.join(HERE, "..", "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026")


def load(p):
    return [json.loads(l) for l in open(p)]


def gaps(rows):
    om = boot_equal(by_gen(rows, "original", "HYB2_phi4"), by_gen(rows, "matched", "HYB2_phi4"))
    oi = boot_equal(by_gen(rows, "original", "HYB2_phi4"), by_gen(rows, "iso", "HYB2_phi4"))
    return {"orig_minus_matched": om, "orig_minus_iso_v2": oi}


def apply(rows, changes):
    return [dict(r, HYB2_phi4=changes.get(r["id"], r["HYB2_phi4"])) for r in rows]


TV = "physics/electricity_and_magnetism/diff_eq_terminal_velocity#0"
TOR = "physics/electricity_and_magnetism/magnetic_field_toroid#0"
COAX = "physics/electricity_and_magnetism/b_field_coaxial_cable#isov2_0"
EFP_O = "physics/electricity_and_magnetism/electric_force_pointcharge#0"
EFP_I = "physics/electricity_and_magnetism/electric_force_pointcharge#isov2_0"

scenarios = {
    "published_HYB2_phi4": {},
    "flip_terminal_velocity_original_to_wrong": {TV: 0},
    "flip_terminal_velocity_and_toroid_originals_to_wrong": {TV: 0, TOR: 0},
    "flip_those_two_and_coaxial_iso_to_correct": {TV: 0, TOR: 0, COAX: 1},
    "pointcharge_reference_direction_corrected_orig_and_iso": {EFP_O: 1, EFP_I: 1},
}
notes = {
    TV: "Qwen3-8B final answer u = E/B omits the rail separation w; reference u = e/(b w). SymPy v2 abstained; Phi-4 marked CORRECT. Qwen3-14B answered u = E/(B w), so this flip is specific to Qwen3-8B.",
    TOR: "Qwen3-8B final answer has coefficient 2e-24 N/d; reference is (mu_0 n 5)/(2 pi d), order 1e-6 n/d. SymPy v2 abstained; Phi-4 marked CORRECT. Qwen3-14B final coefficient is 1.257e-15/d, also not the reference scale; not flipped here.",
    COAX: "ISO_v2 response states all three regions, including B = mu_0 P/(2 pi D) between the conductors; the extractor kept only the last boxed B = 0, and both SymPy v2 and Phi-4 graded that extracted answer wrong.",
    EFP_O: "Reference says the field of q = 5 nC points towards the particle; a positive charge's field points away. Both Qwen models answered away and were graded wrong on ORIG and ISO_v2.",
}

out = {"note": "Illustrative post-QA sensitivities. Registered results are unchanged.", "grade_notes": notes, "models": {}}
for m in ["qwen3-8b", "qwen3-14b"]:
    rows = A.accuracy_rows(m)
    byid = {r["id"]: r for r in rows}
    rec = {"published_grade_of_flagged_rows": {i: byid[i]["HYB2_phi4"] for i in [TV, TOR, COAX, EFP_O, EFP_I]}, "scenarios": {}}
    for name, ch in scenarios.items():
        # Only flip rows whose published grade differs from the proposed grade.
        ch2 = {i: v for i, v in ch.items() if byid[i]["HYB2_phi4"] != v}
        if m == "qwen3-14b":
            # The two Phi-4 false positives are Qwen3-8B answers; Qwen3-14B's terminal-velocity answer includes w.
            ch2 = {i: v for i, v in ch2.items() if i not in (TV, TOR)}
        rec["scenarios"][name] = {"rows_changed": sorted(ch2), **gaps(apply(rows, ch2))}
    drop = "physics/classical_mechanics/Statics/velocity_and_acceleration"
    rr = [r for r in rows if r["gen"] != drop]
    rec["dedup_drop_statics_duplicate"] = {"dropped_generator": drop, **gaps(rr)}
    o = by_gen(rows, "original", "HYB2_phi4")
    iso = by_gen(rows, "iso", "HYB2_phi4")
    rec["generators_orig_correct_iso_wrong"] = sorted(g for g in o if o[g] > iso[g])
    rec["generators_orig_wrong_iso_correct"] = sorted(g for g in o if o[g] < iso[g])
    out["models"][m] = rec

# ISO_v2 minus MATCHED for Qwen3-8B, equal weighted
rows = A.accuracy_rows("qwen3-8b")
out["qwen3_8b_iso_v2_minus_matched"] = boot_equal(by_gen(rows, "iso", "HYB2_phi4"), by_gen(rows, "matched", "HYB2_phi4"))

# unchanged ISO reproducibility control
iso_rows = load(os.path.join(HERE, "iso_dataset_v2.jsonl"))
kept = {r["gen"] for r in iso_rows if r["repair"] == "var_rename_kept_from_exp09"}
ctrl = {"n_unchanged_iso_questions": len(kept), "models": {}}


def hyb(sym, j2):
    S = {x["id"]: x for x in load(sym)}
    J = {x["id"]: x for x in load(j2)}
    return {i: (int(bool(s["sympy_v2_ok"])) if s["sympy_v2_ok"] is not None else int(bool(J[i]["j2_ok"]))) for i, s in S.items()}


for m in ["llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]:
    a = load(os.path.join(E09, "out", f"gen_{m}.jsonl"))
    b = load(os.path.join(HERE, "out", f"gen_{m}.jsonl"))
    aiso = {x["gen"]: x for x in a if x["kind"] == "iso"}
    biso = {x["gen"]: x for x in b if x["kind"] == "iso"}
    common = sorted(g for g in kept if g in aiso and g in biso and aiso[g]["question"] == biso[g]["question"])
    h9 = hyb(os.path.join(E09, "out", f"sympy_v2_{m}.jsonl"), os.path.join(E09, "out", f"j2phi4_{m}.jsonl"))
    h10 = hyb(os.path.join(HERE, "out", f"sympy_v2_{m}.jsonl"), os.path.join(HERE, "out", f"j2phi4_{m}.jsonl"))
    ctrl["models"][m] = {
        "n_compared": len(common),
        "responses_changed": sum(aiso[g]["response"] != biso[g]["response"] for g in common),
        "hybrid_grades_changed": sum(h9[aiso[g]["id"]] != h10[biso[g]["id"]] for g in common),
    }
ctrl["responses_changed_total"] = sum(v["responses_changed"] for v in ctrl["models"].values())
ctrl["hybrid_grades_changed_total"] = sum(v["hybrid_grades_changed"] for v in ctrl["models"].values())
ctrl["n_compared_total"] = sum(v["n_compared"] for v in ctrl["models"].values())
out["unchanged_iso_cross_run_control"] = ctrl

# locked-rule branch accounting
V = json.load(open(os.path.join(HERE, "numbers10.json")))["locked_verdict"]["per_target"]
br = {}
for t, v in V.items():
    null = bool(v["acc_branch_via_null_om"])
    share = v["iso_share_of_om_pct"]
    share_ok = bool(v["hyb_om_pp"] > 0 and share is not None and share >= 40)
    br[t] = {"via_null_om": null, "via_iso_share_ge_40": share_ok, "exclusive_null": null and not share_ok}
out["locked_rule_accuracy_branches"] = {
    "per_target": br,
    "n_pass_via_null_om": sum(v["via_null_om"] for v in br.values()),
    "n_exclusive_null": sum(v["exclusive_null"] for v in br.values()),
}

# corpus validity
C = json.load(open(os.path.join(HERE, "out", "corpus_overlap.json")))
q = full = full_ok = nonint = retr = 0
gens_ok = 0
for it in C["items"]:
    ok = True
    for rows_ in it["per_index"].values():
        for x in rows_:
            q += 1
            if not isinstance(x.get("count"), int):
                nonint += 1
            if "count=null" in str(x.get("retry_note", "")):
                retr += 1
            if x["kind"] == "full":
                full += 1
                full_ok += isinstance(x.get("count"), int)
                ok = ok and isinstance(x.get("count"), int)
    gens_ok += ok
out["corpus_validity_after_retry"] = {
    "n_queries": q, "n_full_question_queries": full, "n_full_question_valid_integer_counts": full_ok,
    "n_queries_without_integer_count": nonint, "n_null_count_records_requeried": retr,
    "n_generators_with_valid_full_question_count_on_all_5_indexes": gens_ok,
}

path = os.path.join(HERE, "numbers10.json")
N = json.load(open(path))
N["post_qa_sensitivity"] = out
json.dump(N, open(path, "w"), indent=1, ensure_ascii=False)


def f(e):
    return f"{e['diff_pp']:+.2f} [{e['lo']:+.2f}, {e['hi']:+.2f}]"


for m, rec in out["models"].items():
    print("==", m, rec["published_grade_of_flagged_rows"])
    for name, s in rec["scenarios"].items():
        print(" ", name, s["rows_changed"], "OM", f(s["orig_minus_matched"]), "OI", f(s["orig_minus_iso_v2"]))
    d = rec["dedup_drop_statics_duplicate"]
    print("  dedup OM", f(d["orig_minus_matched"]), "OI", f(d["orig_minus_iso_v2"]))
    print("  wins", rec["generators_orig_correct_iso_wrong"])
print("iso-matched", f(out["qwen3_8b_iso_v2_minus_matched"]))
print(json.dumps(ctrl))
print(json.dumps(out["locked_rule_accuracy_branches"]))
print(json.dumps(out["corpus_validity_after_retry"]))
