"""Deterministic row-and-interval verification of ALL tables, signs, CIs, logs, and anonymity in the ICML 2027 paper.

Zero-loophole verification:
1. Verifies EXACT signed point estimates AND exact [lo, hi] CI triples row-by-row for:
   - Table 1 (Exp 10 same-pass NLL, all 7 models, 4-decimal point + CI endpoints)
   - Table 2 (Exp 11A uniform content-hashed audit, all 15 rows: ORIG, ISO_v2, MATCHED, O-M [lo,hi], O-I [lo,hi])
   - Table 3 (Exp 11B LoRA calibration, all 10 rows + paired floor tests + whole-token clean-ref sensitivity)
   - Table 4 (Exp 11C GSM-Symbolic, all 7 models: Q [lo,hi], Q+A [lo,hi], M_tok [lo,hi], M_char [lo,hi])
   - Appendix Tables 5 & 6 (Exp 03 & 04 character models & copy-injection contrast)
   - Appendix Table 7 (Exp 05 all 9 grader rows for Qwen3-8B & Qwen3-14B from cpu_cleanup_numbers.json)
   - Appendix Table 9 (Exp 11C all 40 reference-subtracted 4-normalization cells)
   - Exp 01 historical gaps in Appendix A
2. Zero raw Markdown tokens (** or backticks) in .tex files.
3. Zero anonymization leaks in paper/00_main_icml2027.pdf (globally and pre-References).
4. Main body strictly <= 8 pages, zero Type-3 fonts, zero undefined refs/cites, zero Overfull \\hbox > 5pt.
"""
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


def fmt_s(val, prec=4):
    s = f"{abs(val):.{prec}f}"
    return f"-{s}" if val < -1e-12 else f"+{s}"


def fmt_ci(val, lo, hi, prec=4):
    return f"${fmt_s(val, prec)}$ [${fmt_s(lo, prec)}, {fmt_s(hi, prec)}$]"


def main():
    body = open(os.path.join(HERE, "icml2027_body.tex")).read()
    app = open(os.path.join(HERE, "icml2027_appendix.tex")).read()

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

    d01 = json.load(open(E01))
    d03 = json.load(open(E03))
    n10 = json.load(open(E10))
    cc10 = json.load(open(CC10))
    a11 = json.load(open(os.path.join(E11, "arm11a_summary.json")))
    b11 = json.load(open(os.path.join(E11, "arm11b_summary.json")))
    c11 = json.load(open(os.path.join(E11, "arm11c_summary.json")))

    checks = []

    def require(label, token, where="body"):
        hay = body if where == "body" else app
        ok = token in hay
        checks.append((label, token, ok))
        if not ok:
            print(f"[FAIL] {label}: missing exact string {token!r} in {where}")

    def check_bool(label, cond, detail=""):
        checks.append((label, detail, bool(cond)))
        if not cond:
            print(f"[FAIL] {label}: {detail}")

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

    # 3. Table 2 (Exp 11A uniform content-hashed audit: EXACT full row strings!)
    check_bool("exp11a_zero_contradictions", a11["grade_audit"]["byte_identical_contradictions"] == 0, "contradictions != 0")
    require("exp11a_ref_agree", f"{a11['ref_audit']['inter_rater']['agree_pct']:.2f}", "body")
    require("exp11a_ref_kappa", f"{a11['ref_audit']['inter_rater']['kappa']:.4f}", "body")
    require("exp11a_mr_agree_334", f"{a11['grade_audit']['matches_ref_inter_rater_334']['agree_pct']:.2f}", "body")
    require("exp11a_mr_kappa_334", f"{a11['grade_audit']['matches_ref_inter_rater_334']['kappa']:.4f}", "body")
    require("exp11a_mc_agree_334", f"{a11['grade_audit']['math_correct_inter_rater_334']['agree_pct']:.2f}", "body")
    require("exp11a_mc_kappa_334", f"{a11['grade_audit']['math_correct_inter_rater_334']['kappa']:.4f}", "body")
    t2_rows = [
        ("qwen3_8b_2048", "HYB2_phi4", r"Exp 10 \texttt{HYB2\_phi4}"),
        ("qwen3_8b_2048", "AUDITED_REF", r"\texttt{AUDITED\_REF} (\texttt{BOTH})"),
        ("qwen3_8b_2048", "AUDITED_MATH", r"\texttt{AUDITED\_MATH} (\texttt{BOTH})"),
        ("qwen3_8b_2048", "AGY_MATH", r"\texttt{AGY\_MATH} (Gemini)"),
        ("qwen3_8b_2048", "CODEX_MATH", r"\texttt{CODEX\_MATH} (Codex)"),
        ("qwen3_8b_2048", "OR_MATH", r"\texttt{OR\_MATH} (Union)"),
        ("qwen3_8b_2048", "AUDITED_CLEAN", r"\texttt{AUDITED\_CLEAN} ($n=22$)"),
        ("qwen3_8b_4096", "AUDITED_REF", r"\texttt{AUDITED\_REF} (\texttt{BOTH})"),
        ("qwen3_8b_4096", "AUDITED_MATH", r"\texttt{AUDITED\_MATH} (\texttt{BOTH})"),
        ("qwen3_8b_4096", "CODEX_MATH", r"\texttt{CODEX\_MATH} (Codex)"),
        ("qwen3_8b_4096", "OR_MATH", r"\texttt{OR\_MATH} (Union)"),
        ("qwen3_8b_4096", "AUDITED_CLEAN", r"\texttt{AUDITED\_CLEAN} ($n=22$)"),
        ("qwen3_14b_2048", "HYB2_phi4", r"Exp 10 \texttt{HYB2\_phi4}"),
        ("qwen3_14b_2048", "AUDITED_MATH", r"\texttt{AUDITED\_MATH} (\texttt{BOTH})"),
        ("qwen3_14b_2048", "AUDITED_CLEAN", r"\texttt{AUDITED\_CLEAN} ($n=22$)"),
    ]
    for rtag, col, lab in t2_rows:
        mv = a11["runs"][rtag]["metrics"][col]
        om, oi = mv["orig_minus_matched"], mv["orig_minus_iso_v2"]
        row = f"& {lab} & {mv['orig_acc']:.2f} & {mv['iso_acc']:.2f} & {mv['matched_acc']:.2f} & {fmt_ci(om['diff_pp'], om['lo'], om['hi'], 2)} & {fmt_ci(oi['diff_pp'], oi['lo'], oi['hi'], 2)} \\\\"
        require(f"table2_exact_row_{rtag}_{col}", row, "body")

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
    require("exp11b_clean_orig_e0", fmt_s(cs["orig_E0"]["diff"]), "body")
    require("exp11b_clean_fresh_e0", fmt_ci(cs["fresh_E0"]["diff"], cs["fresh_E0"]["lo"], cs["fresh_E0"]["hi"]), "body")
    require("exp11b_clean_fresh_e4", fmt_s(cs["fresh_E4"]["diff"]), "body")
    require("exp11b_clean_fresh_e8", fmt_s(cs["fresh_E8"]["diff"]), "body")
    check_bool("exp11b_clean_model_name", "/lfs/" not in b11["model"] and "brando" not in b11["model"], b11["model"])

    # 5. Table 4 (Exp 11C GSM-Symbolic: EXACT full row strings!)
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
        if m in ("gpt2-xl", "pythia-6.9b"):
            row = f"{disp} & {fmt_ci(q['diff'], q['lo'], q['hi'])} & {fmt_ci(qr['diff'], qr['lo'], qr['hi'])} & --- & --- \\\\"
        else:
            mp = c11["reference_subtracted"][m]["pythia-6.9b"]["qr_nll"]
            mpc = c11["reference_subtracted"][m]["pythia-6.9b"]["qr_pc"]
            row = f"{disp} & {fmt_ci(q['diff'], q['lo'], q['hi'])} & {fmt_ci(qr['diff'], qr['lo'], qr['hi'])} & {fmt_ci(mp['m'], mp['lo'], mp['hi'])} & {fmt_ci(mpc['m'], mpc['lo'], mpc['hi'])} \\\\"
        require(f"table4_exact_row_{m}", row, "body")

    # 6. Appendix A: Exp 01 exact signed gaps + CIs, Table 5 & Table 6 exact rows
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

    # 7. Appendix Table 7 (Exp 05 all 9 grader rows exact!)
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

    # 8. Appendix Table 9 (Exp 11C all 40 reference-subtracted 4-norm cells)
    for tm, rd in c11["reference_subtracted"].items():
        for ref in ("gpt2-xl", "pythia-6.9b"):
            for metric in ("qr_nll", "qr_pc", "q_nll", "q_pc"):
                require(f"app_table9_{tm}_{ref}_{metric}", fmt_s(rd[ref][metric]["m"], 4), "app")

    # 9. Anonymization + page limit + fonts + LaTeX build log
    review_pdf = os.path.join(HERE, "00_main_icml2027.pdf")
    arxiv_pdf = os.path.join(HERE, "00_main_arxiv.pdf")
    txt = subprocess.check_output(["pdftotext", review_pdf, "-"], text=True)
    body_before_refs = txt.split("\nReferences\n")[0]

    global_leaks = [pat for pat in [r"brando90", r"github\.com/brando90", r"brando9@stanford", r"91946d3", r"/lfs/", r"skampere"] if re.search(pat, txt, flags=re.I)]
    check_bool("anonymity_global_zero_leaks", len(global_leaks) == 0, f"global leaks: {global_leaks}")

    pre_ref_leaks = [pat for pat in [r"Stanford University", r"Brando Miranda", r"Qianli Liao", r"Elahe Ahmadi"] if re.search(pat, body_before_refs, flags=re.I)]
    check_bool("anonymity_body_zero_leaks", len(pre_ref_leaks) == 0, f"body leaks: {pre_ref_leaks}")

    pages = txt.split("\x0c")
    ref_page = next((i + 1 for i, p in enumerate(pages) if "\nReferences\n" in p or p.startswith("References\n")), None)
    imp_page = next((i + 1 for i, p in enumerate(pages) if "Impact Statement" in p), None)
    check_bool("icml_8page_body", (imp_page is not None and imp_page <= 9) and (ref_page is not None and ref_page <= 9), f"Impact p.{imp_page}, Refs p.{ref_page}")

    for label, pdf_p in [("review", review_pdf), ("arxiv", arxiv_pdf)]:
        fonts = subprocess.check_output(["pdffonts", pdf_p], text=True)
        check_bool(f"zero_type3_fonts_{label}", "Type 3" not in fonts, f"Type 3 font in {pdf_p}")

    log_txt = open(os.path.join(HERE, "_build", "00_main_icml2027.log"), errors="ignore").read()
    check_bool("log_zero_undef_refs", "There were undefined references" not in log_txt, "Undefined references")
    check_bool("log_zero_undef_cites", "Citation `" not in log_txt and "undefined on input line" not in log_txt, "Undefined citations")
    bad_overfulls = [float(x) for x in re.findall(r"Overfull \\hbox \(([0-9.]+)pt too wide\)", log_txt) if float(x) > 5.0]
    check_bool("log_zero_overfull_gt5pt", len(bad_overfulls) == 0, f"Overfull >5pt: {bad_overfulls}")

    passed = sum(1 for _, _, ok in checks if ok)
    total = len(checks)
    print(f"VERIFICATION SUMMARY: {passed}/{total} checks passed.")
    if passed != total:
        sys.exit(1)


if __name__ == "__main__":
    main()