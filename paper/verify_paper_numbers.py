"""Check manuscript values, build logs, anonymity markers and layout.

Run with --self-test to verify detection of known corruptions. Study 14 also has
an independent exhaustive check in its experiment folder.
"""
import argparse
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
E01 = os.path.join(ROOT, "experiments", "01_frontier_llm_eval_start_04Dec2026", "numbers.json")
E03 = os.path.join(ROOT, "experiments", "03_char_seq2seq_transformer_reproduction_start_07Dec2026", "numbers.json")
E10 = os.path.join(ROOT, "experiments", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026", "numbers10.json")
CC10 = os.path.join(ROOT, "experiments", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026", "cpu_cleanup_numbers.json")
E11 = os.path.join(ROOT, "experiments", "11_blinded_audit_calibration_and_external_transfer_start_28Dec2026", "out")
E12 = os.path.join(ROOT, "experiments", "12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026", "out")


E14 = os.path.join(ROOT, "experiments", "14_repeated_vote_sensitivity_start_30Dec2026", "bounds.json")


def fmt_s(val, prec=4):
    s = f"{abs(val):.{prec}f}"
    return f"-{s}" if val < -1e-12 else f"+{s}"


def fmt_ci(val, lo, hi, prec=4):
    return f"${fmt_s(val, prec)}$ [${fmt_s(lo, prec)}, {fmt_s(hi, prec)}$]"


def run_verification(body, app, review_pdf_txt, fonts_review, fonts_arxiv, log_txt, verbose=True):
    d01 = json.load(open(E01))
    d03 = json.load(open(E03))
    n10 = json.load(open(E10))
    cc10 = json.load(open(CC10))
    a11 = json.load(open(os.path.join(E11, "arm11a_summary.json")))
    b11 = json.load(open(os.path.join(E11, "arm11b_summary.json")))
    c11 = json.load(open(os.path.join(E11, "arm11c_summary.json")))

    checks = []

    def require(label, token, where="body"):
        if where == "body":
            hay = body
        elif where == "app":
            hay = app
        else:
            hay = body + "\n" + app
        ok = token in hay
        checks.append((label, token, ok))
        if not ok and verbose:
            print(f"[FAIL] {label}: missing exact string {token!r} in {where}")

    def check_bool(label, cond, detail=""):
        checks.append((label, detail, bool(cond)))
        if not cond and verbose:
            print(f"[FAIL] {label}: {detail}")

    # Collect all legitimate 4-decimal signed strings from committed JSON summaries
    valid_4dec = set()

    def harvest_4dec(obj):
        if isinstance(obj, dict):
            for v in obj.values():
                harvest_4dec(v)
        elif isinstance(obj, list):
            for v in obj:
                harvest_4dec(v)
        elif isinstance(obj, float):
            valid_4dec.add(fmt_s(obj, 4))

    for jdoc in (d01, d03, n10, cc10, a11, b11, c11):
        harvest_4dec(jdoc)
    for fn12 in ("arm12a_summary.json", "arm12b_summary.json", "arm12c_summary.json"):
        p12 = os.path.join(E12, fn12)
        if os.path.exists(p12):
            harvest_4dec(json.load(open(p12)))
    # Legacy Exp 05/06/09 4-decimal numbers cited in historical text if any
    for legacy_p in [
        os.path.join(ROOT, "experiments", "05_matched_recall_positive_control_start_13Dec2026", "numbers05.json"),
        os.path.join(ROOT, "experiments", "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026", "numbers09.json"),
    ]:
        if os.path.exists(legacy_p):
            harvest_4dec(json.load(open(legacy_p)))

    for where_name, tex_src in [("body", body), ("app", app)]:
        # Strip LaTeX comments before scanning signed 4-decimal tokens
        uncommented = re.sub(r"(?<!\\)%.*", "", tex_src)
        found_4dec = re.findall(r"[+-][0-9]+\.[0-9]{4}\b", uncommented)
        unverified = sorted({tok for tok in found_4dec if tok not in valid_4dec})
        check_bool(f"all_4dec_provenance_{where_name}", len(unverified) == 0, f"Unverified 4-dec tokens in {where_name}: {unverified}")

    # 1. Raw Markdown checks
    check_bool("no_markdown_bold_body", "**" not in body, "Found '**' in body")
    check_bool("no_markdown_bold_app", "**" not in app, "Found '**' in appendix")
    check_bool("no_markdown_backtick_body", not re.search(r"`[A-Za-z0-9_]+`", body), "Found backtick in body")
    check_bool("no_markdown_backtick_app", not re.search(r"`[A-Za-z0-9_]+`", app), "Found backtick in appendix")

    # 2. Table 1 (Exp 10 same-pass NLL: EXACT 4-decimal point + [lo, hi] CI triples!)
    t1_names = [
        ("pythia-6.9b", "Pythia-6.9B (Ref)"),
        ("gpt2-xl", "GPT-2-XL (Ref)"),
        ("qwen3-8b-base", "Qwen3-8B-Base"),
        ("qwen3-14b", "Qwen3-14B"),
        ("llama-3.1-8b-inst", "Llama-3.1-8B"),
        ("deepseek-math-7b-inst", "DeepSeek-Math-7B"),
        ("mistral-7b-inst-v0.2", "Mistral-7B-v0.2"),
    ]
    for m, disp in t1_names:
        om = n10["nll"]["qr_nll"]["raw"][m]["orig_minus_match_all45"]
        oi = n10["nll"]["qr_nll"]["raw"][m]["orig_minus_iso_all45"]
        if m in ("pythia-6.9b", "gpt2-xl"):
            row = f"{disp} & {fmt_ci(om['diff'], om['lo'], om['hi'])} & {fmt_ci(oi['diff'], oi['lo'], oi['hi'])} & --- & --- \\\\"
        else:
            mp = n10["nll"]["qr_nll"]["M"]["pythia-6.9b"][m]["orig_minus_match_all45"]
            mpc = n10["nll"]["qr_pc"]["M"]["pythia-6.9b"][m]["orig_minus_match_all45"]
            row = f"{disp} & {fmt_ci(om['diff'], om['lo'], om['hi'])} & {fmt_ci(oi['diff'], oi['lo'], oi['hi'])} & {fmt_ci(mp['m'], mp['lo'], mp['hi'])} & {fmt_ci(mpc['m'], mpc['lo'], mpc['hi'])} \\\\"
        require(f"table1_exact_row_{m}", row, "body")

    # 3. Table 2 (Exp 11A dual-family audit core rows, verified in body or appendix)
    check_bool("exp11a_zero_contradictions", a11["grade_audit"]["byte_identical_contradictions"] == 0, "contradictions != 0")
    require("exp11a_ref_kappa", f"{a11['ref_audit']['inter_rater']['kappa']:.4f}", "any")
    require("exp11a_mr_kappa_334", f"{a11['grade_audit']['matches_ref_inter_rater_334']['kappa']:.4f}", "any")
    require("exp11a_mc_kappa_334", f"{a11['grade_audit']['math_correct_inter_rater_334']['kappa']:.4f}", "any")

    t2_core_rows = [
        ("qwen3_8b_2048", "HYB2_phi4", r"Exp 10 \texttt{HYB2\_phi4}"),
        ("qwen3_8b_2048", "AUDITED_MATH", r"\texttt{AUDITED\_MATH} (\texttt{BOTH})"),
        ("qwen3_8b_2048", "CODEX_MATH", r"\texttt{CODEX\_MATH} (Codex)"),
        ("qwen3_8b_2048", "OR_MATH", r"\texttt{OR\_MATH} (Union)"),
        ("qwen3_8b_2048", "AUDITED_CLEAN", r"\texttt{AUDITED\_CLEAN} ($n=22$)"),
        ("qwen3_8b_4096", "AUDITED_MATH", r"\texttt{AUDITED\_MATH} (\texttt{BOTH})"),
        ("qwen3_8b_4096", "CODEX_MATH", r"\texttt{CODEX\_MATH} (Codex)"),
        ("qwen3_8b_4096", "OR_MATH", r"\texttt{OR\_MATH} (Union)"),
        ("qwen3_8b_4096", "AUDITED_CLEAN", r"\texttt{AUDITED\_CLEAN} ($n=22$)"),
        ("qwen3_14b_2048", "HYB2_phi4", r"Exp 10 \texttt{HYB2\_phi4}"),
        ("qwen3_14b_2048", "AUDITED_MATH", r"\texttt{AUDITED\_MATH} (\texttt{BOTH})"),
        ("qwen3_14b_2048", "AUDITED_CLEAN", r"\texttt{AUDITED\_CLEAN} ($n=22$)"),
    ]
    for rtag, col, lab in t2_core_rows:
        mv = a11["runs"][rtag]["metrics"][col]
        om, oi = mv["orig_minus_matched"], mv["orig_minus_iso_v2"]
        row = f"& {lab} & {mv['orig_acc']:.2f} & {mv['iso_acc']:.2f} & {mv['matched_acc']:.2f} & {fmt_ci(om['diff_pp'], om['lo'], om['hi'], 2)} & {fmt_ci(oi['diff_pp'], oi['lo'], oi['hi'], 2)} \\\\"
        require(f"table2_exact_row_{rtag}_{col}", row, "any")

    # 4. Table 3 (Exp 11B LoRA calibration: EXACT full row strings + paired floor tests + clean-ref!)
    for role, rtex in [("orig", r"\texttt{ORIG}"), ("orig_fresh", r"\texttt{ORIG\_fresh}")]:
        for item in b11["curves"][role]:
            ep = item["epochs"]
            q = item["qr_nll"]
            mp = item["M_pythia_qr"]
            row = f"{ep} & {rtex} & {fmt_ci(q['diff'], q['lo'], q['hi'])} & {fmt_ci(mp['m'], mp['lo'], mp['hi'])} & {item['verb_exact16_target_pct']:.1f} & {item['verb_exact16_ctrl_pct']:.1f} \\\\"
            require(f"table3_exact_row_{role}_E{ep}", row, "body")
    p4 = b11["paired_floor_tests"]["orig_E0_minus_fresh_E4"]
    p8 = b11["paired_floor_tests"]["orig_E0_minus_fresh_E8"]
    require("exp11b_paired_e4", f"{fmt_s(p4['m'])}$ [${fmt_s(p4['lo'])}, {fmt_s(p4['hi'])}$]", "body")
    require("exp11b_paired_e8", fmt_ci(p8["m"], p8["lo"], p8["hi"]), "body")
    cs = b11["clean_ref_sensitivity"]["qr_nll"]
    require("exp11b_clean_orig_e0", fmt_s(cs["orig_E0"]["diff"]), "any")
    require("exp11b_clean_fresh_e0", fmt_ci(cs["fresh_E0"]["diff"], cs["fresh_E0"]["lo"], cs["fresh_E0"]["hi"]), "any")
    require("exp11b_clean_fresh_e4", fmt_s(cs["fresh_E4"]["diff"]), "any")
    require("exp11b_clean_fresh_e8", fmt_s(cs["fresh_E8"]["diff"]), "any")
    check_bool("exp11b_clean_model_name", "/lfs/" not in b11["model"] and "brando" not in b11["model"], b11["model"])

    # 5. Table 4 (Exp 11C GSM-Symbolic NLL: EXACT full row prefixes or full rows!)
    t4_names = [
        ("gpt2-xl", "GPT-2-XL (2019 WebText)"),
        ("pythia-6.9b", "Pythia-6.9B (2020 Pile)"),
        ("qwen3-8b-base", "Qwen3-8B-Base (2025)"),
        ("qwen3-14b", "Qwen3-14B (2025)"),
        ("llama-3.1-8b-inst", "Llama-3.1-8B (2024)"),
        ("deepseek-math-7b-inst", "DeepSeek-Math-7B (2024)"),
        ("mistral-7b-inst-v0.2", "Mistral-7B-v0.2 (2023)"),
    ]
    for m, disp in t4_names:
        q = c11["models"][m]["q_nll"]
        qr = c11["models"][m]["qr_nll"]
        require(f"exp11c_q_{m}", fmt_ci(q["diff"], q["lo"], q["hi"]), "any")
        require(f"exp11c_qr_{m}", fmt_ci(qr["diff"], qr["lo"], qr["hi"]), "any")
        if m not in ("gpt2-xl", "pythia-6.9b"):
            mp = c11["reference_subtracted"][m]["pythia-6.9b"]["qr_nll"]
            mpc = c11["reference_subtracted"][m]["pythia-6.9b"]["qr_pc"]
            require(f"exp11c_mp_tok_{m}", fmt_ci(mp["m"], mp["lo"], mp["hi"]), "any")
            require(f"exp11c_mp_char_{m}", fmt_ci(mpc["m"], mpc["lo"], mpc["hi"]), "any")

    # Study 12 is mandatory, even if a future edit removes the heading.
    study12_active = ("Study~12" in body or "Study 12" in body or "MAJ3\\_BLIND\\_MATH" in body)
    check_bool("study12_in_body", study12_active)
    if study12_active:
        a12 = json.load(open(os.path.join(E12, "arm12a_summary.json")))
        b12 = json.load(open(os.path.join(E12, "arm12b_summary.json")))
        c12 = json.load(open(os.path.join(E12, "arm12c_summary.json")))

        # Arm 12C 3-company blind audit checks
        check_bool("exp12c_zero_ctrl_reuse", c12["grade_audit_3company"]["control_packets_reused_in_estimators"] == 0, "ctrl reuse != 0")
        check_bool("exp12c_zero_contradictions", c12["grade_audit_3company"]["byte_identical_contradictions"] == 0, "contradictions != 0")
        require("exp12c_ref_fleiss", f"{c12['ref_audit_3company']['fleiss']['fleiss_kappa']:.4f}", "any")
        require("exp12c_grade_fleiss_309", f"{c12['grade_audit_3company']['strict_nocontrol_309']['math_correct_fleiss']['fleiss_kappa']:.4f}", "any")
        for rtag in ("qwen3_8b_2048", "qwen3_8b_4096", "qwen3_14b_2048"):
            for col, lab in [
                ("MAJ3_BLIND_MATH", r"\texttt{MAJ3\_BLIND\_MATH} (3-co.)"),
                ("MAJ3_CLEAN_UNAN3", r"\texttt{MAJ3\_CLEAN\_UNAN3} ($n=22$)"),
            ]:
                mv = c12["runs"][rtag]["metrics"][col]
                om, oi = mv["orig_minus_matched"], mv["orig_minus_iso_v2"]
                row = f"& {lab} & {mv['orig_acc']:.2f} & {mv['iso_acc']:.2f} & {mv['matched_acc']:.2f} & {fmt_ci(om['diff_pp'], om['lo'], om['hi'], 2)} & {fmt_ci(oi['diff_pp'], oi['lo'], oi['hi'], 2)} \\\\"
                require(f"exp12c_exact_row_{rtag}_{col}", row, "any")

        # Arm 12A GSM-Symbolic deterministic accuracy & strata & regressions
        for m in a12["primary_models"] + ["qwen3-32b-awq"]:
            st = a12["per_model_accuracy"][m]["strict_marker"]
            require(f"exp12a_acc_ci_{m}", fmt_ci(st["diff"], st["lo"], st["hi"], 2), "any")
            md = a12["per_model_accuracy"][m]
            require(f"exp12a_counts_{m}", f"{md['orig_ok_num']}/100 & {md['sym_ok_num']}/300 & " + fmt_ci(st["diff"], st["lo"], st["hi"], 2), "app")
        counts = a12["pooled_strict_counts"]
        require("exp12a_pooled_counts", f"{counts['orig_ok_num']}/{counts['orig_den']} & {counts['sym_ok_num']}/{counts['sym_den']}", "app")
        p5 = a12["pooled_5_primary"]
        require("exp12a_pooled5_ci", fmt_ci(p5["diff"], p5["lo"], p5["hi"], 2), "any")
        for sname in a12["h12a2_zero_naturalness_strata"]:
            sv = a12["h12a2_zero_naturalness_strata"][sname]
            require(f"exp12a_stratum_{sname}", fmt_ci(sv["diff"], sv["lo"], sv["hi"], 2), "any")
        for rname in a12["h12a3_clustered_regressions"]:
            rv = a12["h12a3_clustered_regressions"][rname]
            require(f"exp12a_reg_{rname}", fmt_ci(rv["coef_pp"], rv["lo_pp"], rv["hi_pp"], 3), "any")

        # Arm 12B Putnam-AXIOM temporal NLL
        for m in ("gpt2-xl", "pythia-6.9b", "qwen3-8b-base", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"):
            check_bool(f"exp12b_strict_parity_{m}", 0 <= b12["models"][m]["parity_max_diff"] < 1e-4)
            a100 = b12["models"][m]["strata"]["all_100"]
            post21 = b12["models"][m]["strata"]["post_pile_ge2021"]
            require(f"exp12b_all100_qr_{m}", fmt_ci(a100["qr_nll"]["diff"], a100["qr_nll"]["lo"], a100["qr_nll"]["hi"]), "any")
            require(f"exp12b_all100_q_{m}", fmt_ci(a100["q_nll"]["diff"], a100["q_nll"]["lo"], a100["q_nll"]["hi"]), "any")
            require(f"exp12b_post21_qr_{m}", fmt_s(post21["qr_nll"]["diff"], 4), "any")
            if m not in ("gpt2-xl", "pythia-6.9b"):
                mp = b12["reference_subtracted"][m]["pythia-6.9b"]["all_100"]["qr_nll"]
                require(f"exp12b_m_pythia_qr_{m}", fmt_ci(mp["m"], mp["lo"], mp["hi"]), "any")

        # Bind the signed values and corrected probabilities to the SAME row.
        model_names = {"gpt2-xl": "GPT-2-XL", "pythia-6.9b": "Pythia-6.9B",
                       "qwen3-8b-base": "Qwen3-8B-Base", "qwen3-14b": "Qwen3-14B",
                       "llama-3.1-8b-inst": "Llama-3.1-8B-Inst.",
                       "deepseek-math-7b-inst": "DeepSeek-Math-7B-Inst.",
                       "mistral-7b-inst-v0.2": "Mistral-7B-Inst.-v0.2"}
        for m, name in model_names.items():
            strata = b12["models"][m]["strata"]
            late = strata["post_pile_ge2021"]
            if m in ("gpt2-xl", "pythia-6.9b"):
                for metric, label in (("q_nll", "Q"), ("qr_nll", "Q+A")):
                    v = late[metric]
                    row = " & ".join([name, label, fmt_ci(v["diff"], v["lo"], v["hi"]),
                                      f"{v['p_holm4_post2021']:.6f}"])
                    require(f"late_holm_{m}_{metric}", row, "app")
            else:
                v = b12["reference_subtracted"][m]["pythia-6.9b"]["all_100"]["qr_nll"]
                row = " & ".join([name, "Q+A", fmt_ci(v["m"], v["lo"], v["hi"]),
                                  f"{v['p_holm5']:.6f}"])
                require(f"residual_holm_{m}", row, "app")
            cells = [strata["all_100"][k] for k in ("q_nll", "qr_nll")] + [late["qr_nll"]]
            require(f"putnam_row_{m}", " & ".join([name] + [
                fmt_ci(v["diff"], v["lo"], v["hi"]) for v in cells]), "app")
        for k, v in a12["h12a3_clustered_regressions"].items():
            require(f"regression_holm_{k}", fmt_ci(v["coef_pp"], v["lo_pp"], v["hi_pp"], 3)
                    + f" & {v['p_holm4']:.6f}", "app")

    with open(E14) as src:
        bounds = json.load(src)

    def span(values):
        return "$[" + ", ".join(f"{v:+.2f}" if v else "0.00" for v in values) + "]$"

    for key, label in (("iso", "Renamed"), ("matched", "Matched")):
        for cap in bounds["budgets"]:
            cell = bounds[key][str(cap)]
            selected = bounds["selected_packet_only"][key][str(cap)]
            row = " & ".join([label, f"{cap:,}", f"${cell['majority_pp']:+.2f}$",
                              span(selected["bounds_pp"]), span(cell["bounds_pp"]),
                              span(cell["reference_bounds_pp"])])
            require(f"bounds_{key}_{cap}", row, "app")
            check_bool(f"reference_range_{key}_{cap}",
                       cell["reference_bounds_pp"] == selected["reference_bounds_pp"])
    check_bool("joint_costs", bounds["iso"]["negative"]["flips"] == 2
               and bounds["iso"]["nonpositive"]["flips"] == 1
               and bounds["matched"]["nonpositive"] is None
               and bounds["selected_packet_only"]["iso"]["negative"] is None)
    require("joint_claim", "Two can reverse it to $-2.22$ points", "body")
    require("joint_witness", "two reach $(-3,-3)$", "app")
    audit = bounds["eligible_content"]
    require("repeated_keys", f"{audit['packets']} non-control packets represent {audit['keys']} distinct triples", "app")
    require("study13_stop", "stopped before estimating bounds", "app")
    require("fig_bounds", "fig3_adjudication.pdf", "body")
    check_bool("placeholders", not re.search(r"%PUTNAM_MAIN|@@[A-Z]+@@", body + app))

    require("release_scope", "Earlier copies of individual questions or related problems may still have circulated.")
    check_bool("no_temporal_overclaim", "temporally impossible" not in body + app
               and "reference models predate" not in body + app)
    # 7. Appendix A: Exp 01 exact signed gaps + CIs, Table 5 & Table 6 exact rows
    for m in d01:
        g, lo, hi = [100.0 * x for x in d01[m]["gap"]]
        require(f"app_exp01_{m}", fmt_ci(g, lo, hi, 1), "app")
    for k, disp in [
        ("copy", "Copy question"), ("lookup", "Skeleton lookup"),
        ("g17_all", "2017 GRU (all, G17)"), ("ga", "GRU + attention (GA)"),
        ("tsmall", "T-small ($d=256$, 4+4L)"), ("tbase", "T-base ($d=512$, 6+6L)"),
    ]:
        ea = d03[k]["A_regen_seen_gen"]["em"]
        sa = d03[k]["A_regen_seen_gen"]["skeleton"]
        c1 = 100.0 * d03[k]["A_regen_seen_gen"]["close1pct"]
        eb = d03[k]["B_orig_seen_gen"]["em"]
        row = f"{disp} & {100*ea['mean']:.1f} [{100*ea['lo']:.1f}, {100*ea['hi']:.1f}] & {100*sa['mean']:.1f} [{100*sa['lo']:.1f}, {100*sa['hi']:.1f}] & {c1:.1f} & {100*eb['mean']:.1f} [{100*eb['lo']:.1f}, {100*eb['hi']:.1f}] & 0.0 / 0.0 \\\\"
        require(f"app_table5_exact_{k}", row, "app")
    for k, disp in [("tsmall", "0 (baseline)"), ("s04_orig1", "1"), ("s04_orig20", "20"), ("s04_orig100", "100")]:
        eb = d03[k]["B_orig_seen_gen"]["em"]
        ea = d03[k]["A_regen_seen_gen"]["em"]
        row = f"{disp} & {100*eb['mean']:.1f} [{100*eb['lo']:.1f}, {100*eb['hi']:.1f}] & {100*ea['mean']:.1f} [{100*ea['lo']:.1f}, {100*ea['hi']:.1f}] \\\\"
        require(f"app_table6_exact_{k}", row, "app")

    # 8. Appendix Table 7 (Exp 05 all 9 grader rows exact!)
    t7_spec = [
        ("J1", "equal_weighted", r"\texttt{J1} (Qwen3-32B judge) & Equal-weighted"),
        ("J1", "ratio_of_sums", r"\texttt{J1} (Qwen3-32B judge) & Ratio-of-sums"),
        ("J2", "equal_weighted", r"\texttt{J2} (Phi-4 judge) & Equal-weighted"),
        ("J3", "equal_weighted", r"\texttt{J3} (Mistral-Small-24B judge) & Equal-weighted"),
        ("MAJ3", "equal_weighted", r"\texttt{MAJ3} (3-judge majority) & Equal-weighted"),
        ("S2", "equal_weighted", r"\texttt{S2} (SymPy v2, $n=34$ gens) & Equal-weighted"),
        ("S2", "ratio_of_sums", r"\texttt{S2} (SymPy v2, $n=34$ gens) & Ratio-of-sums"),
        ("HYB2_phi4", "equal_weighted", r"\texttt{HYB2\_phi4} (\texttt{S2} else \texttt{J2}) & Equal-weighted"),
        ("AU", "equal_weighted", r"\texttt{AU} (Automatic number check) & Equal-weighted"),
    ]
    for gkey, wkey, prefix in t7_spec:
        v8 = cc10["qwen_exp05_orig_minus_matched"]["qwen3-8b"]["matched_all442"][gkey]["all_refs"][wkey]
        v14 = cc10["qwen_exp05_orig_minus_matched"]["qwen3-14b"]["matched_all442"][gkey]["all_refs"][wkey]
        row = f"{prefix} & {fmt_ci(v8['diff_pp'], v8['lo'], v8['hi'], 2)} & {fmt_ci(v14['diff_pp'], v14['lo'], v14['hi'], 2)} \\\\"
        require(f"app_table7_exact_{gkey}_{wkey}", row, "app")

    # 9. Appendix Table 9 (Exp 11C all 40 reference-subtracted 4-norm cells)
    for tm, rd in c11["reference_subtracted"].items():
        for ref in ("gpt2-xl", "pythia-6.9b"):
            for metric in ("qr_nll", "qr_pc", "q_nll", "q_pc"):
                require(f"app_table9_{tm}_{ref}_{metric}", fmt_s(rd[ref][metric]["m"], 4), "app")

    # 10. Anonymization + strict ICML 8-page technical body + fonts + LaTeX build log
    body_before_refs = review_pdf_txt.split("\nReferences\n")[0]
    global_leak_pats = [
        r"brando90", r"github\.com/brando90", r"brando9@stanford",
        r"91946d3", r"3f9a6ca", r"cdfb76b", r"5304ef9", r"1a1963b", r"e23bcfc", r"9a946a2", r"07e7b5c", r"96f9653", r"f56856a", r"06477b3", r"05d09ca", r"43f0ae8", r"7c09221",
        r"/lfs/", r"skampere", r"mercury1", r"mercury2",
    ]
    global_leaks = [pat for pat in global_leak_pats if re.search(pat, review_pdf_txt, flags=re.I)]
    check_bool("anonymity_global_zero_leaks", len(global_leaks) == 0, f"global leaks: {global_leaks}")

    pre_ref_leaks = [
        pat for pat in [r"Stanford University", r"Brando Miranda", r"Qianli Liao", r"Elahe Ahmadi", r"Sanmi Koyejo"]
        if re.search(pat, body_before_refs, flags=re.I)
    ]
    check_bool("anonymity_body_zero_leaks", len(pre_ref_leaks) == 0, f"body leaks: {pre_ref_leaks}")

    pages = review_pdf_txt.split("\x0c")
    imp_page = next((i + 1 for i, p in enumerate(pages) if "Impact Statement" in p), None)
    ref_page = next((i + 1 for i, p in enumerate(pages) if "\nReferences\n" in p or p.startswith("References\n")), None)
    # Strict ICML 8-page main technical body check:
    # The technical discussion must actually reach p. 8 and finish there.
    if imp_page == 9:
        before_imp = pages[8].split("Impact Statement")[0]
        # Strip running header ("When Regeneration Misleads..." and page number)
        cleaned = re.sub(r"When Regeneration Misleads[^\n]*", "", before_imp)
        cleaned = re.sub(r"^\s*[0-9]+\s*$", "", cleaned, flags=re.M).strip()
        strict_8p_ok = not cleaned and "Conclusion" in pages[7]
    else:
        strict_8p_ok = False
    check_bool("icml_strict_8page_body", strict_8p_ok and (ref_page is not None and ref_page <= 10), f"Impact p.{imp_page}, Refs p.{ref_page}")

    check_bool("zero_type3_fonts_review", "Type 3" not in fonts_review, "Type 3 font in review PDF")
    check_bool("zero_type3_fonts_arxiv", "Type 3" not in fonts_arxiv, "Type 3 font in arxiv PDF")

    check_bool("log_zero_undef_refs", "There were undefined references" not in log_txt, "Undefined references")
    check_bool("log_zero_undef_cites", "Citation `" not in log_txt and "undefined on input line" not in log_txt, "Undefined citations")
    check_bool("zero_overfull_boxes", "Overfull " not in log_txt, "Overfull box in build logs")
    check_bool("no_undefined_references", "undefined" not in log_txt.lower(), "Undefined reference in build logs")

    return checks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true", help="Run adversarial mutation self-tests.")
    args = ap.parse_args()

    for req_path in [
        E01, E03, E10, CC10,
        os.path.join(E11, "arm11a_summary.json"),
        os.path.join(E11, "arm11b_summary.json"),
        os.path.join(E11, "arm11c_summary.json"),
        os.path.join(HERE, "00_main_icml2027.pdf"),
        os.path.join(HERE, "00_main_arxiv.pdf"),
        os.path.join(HERE, "_build", "00_main_icml2027.log"),
    ]:
        if not os.path.exists(req_path):
            print(f"[FAIL] Required file missing: {req_path}")
            sys.exit(1)

    body = open(os.path.join(HERE, "icml2027_body.tex")).read()
    app = open(os.path.join(HERE, "icml2027_appendix.tex")).read()
    review_pdf = os.path.join(HERE, "00_main_icml2027.pdf")
    arxiv_pdf = os.path.join(HERE, "00_main_arxiv.pdf")
    review_txt = subprocess.check_output(["pdftotext", review_pdf, "-"], text=True)
    fonts_rev = subprocess.check_output(["pdffonts", review_pdf], text=True)
    fonts_arx = subprocess.check_output(["pdffonts", arxiv_pdf], text=True)
    log_txt = open(os.path.join(HERE, "_build", "00_main_icml2027.log"), errors="ignore").read()

    log_txt += open(os.path.join(HERE, "_build", "00_main_arxiv.log"), errors="ignore").read()
    checks = run_verification(body, app, review_txt, fonts_rev, fonts_arx, log_txt, verbose=True)
    passed = sum(1 for _, _, ok in checks if ok)
    total = len(checks)
    print(f"VERIFICATION SUMMARY: {passed}/{total} checks passed.")
    if passed != total:
        sys.exit(1)

    if args.self_test:
        mutations = [
            ("sign_flip_table1", body.replace("-0.3661", "+0.3661"), app, review_txt),
            ("point_est_drift_table2", body.replace("55.56", "55.57"), app, review_txt),
            ("ci_endpoint_drift_table3", body.replace("-0.4682", "-0.4689"), app, review_txt),
            ("study12_count_drift", body, app.replace("1034/1500", "1035/1500"), review_txt),
            ("adjudication_bound", body, app.replace("-12.50, +11.54", "-12.51, +11.54"), review_txt),
            ("joint_cost", body.replace("Two can reverse", "Three can reverse"), app, review_txt),
            ("temporal_adjustment", body, app.replace("0.000976", "0.009976"), review_txt),
            ("scope_drift", body + "\nGSM8K exposure is temporally impossible.\n", app, review_txt),
            ("raw_markdown_bold", body + "\n**leaked markdown**\n", app, review_txt),
            ("anonymity_leak_inject", body, app, review_txt + "\ngithub.com/brando90\n"),
            ("body_page9_overflow", body, app, "\x0c".join(["p"] * 8 + ["Technical text spilled onto page 9.\nImpact Statement\n...\nReferences\n"])),
        ]
        caught = 0
        for mname, mb, ma, mtxt in mutations:
            mchecks = run_verification(mb, ma, mtxt, fonts_rev, fonts_arx, log_txt, verbose=False)
            if not all(ok for _, _, ok in mchecks):
                caught += 1
            else:
                print(f"[SELF-TEST FAIL] Mutation {mname} was NOT caught!")
                sys.exit(1)
        print(f"SELF-TEST SUMMARY: {caught}/{len(mutations)} adversarial mutations caught.")


if __name__ == "__main__":
    main()
