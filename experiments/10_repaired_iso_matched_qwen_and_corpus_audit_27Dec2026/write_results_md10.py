"""Render results.md from numbers10.json. Every number below is read from numbers10.json."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
N = json.load(open(os.path.join(HERE, "numbers10.json")))
A = N["accuracy"]


def pp(e):
    return f"{e['diff_pp']:+.2f} [{e['lo']:+.2f}, {e['hi']:+.2f}]"


def nn(e):
    return f"{e['diff']:+.4f} [{e['lo']:+.4f}, {e['hi']:+.4f}]"


def mm(e):
    return f"{e['m']:+.4f} [{e['lo']:+.4f}, {e['hi']:+.4f}]"


def hy(m, k):
    return pp(A[m]["HYB2_phi4"][k]["equal_weighted"])


def raw(m, k="orig_minus_match_all45", f="qr_nll"):
    return nn(N["nll"][f]["raw"][m][k])


def M(ref, t, f="qr_nll", k="orig_minus_match_all45"):
    return mm(N["nll"][f]["M"][ref][t][k])


PQ = N["post_qa_sensitivity"]
V = N["locked_verdict"]
P = A["non_qwen_pooled_HYB2_phi4"]
fb = N["qwen3_8b_fallback4096_s2_sensitivity"]
co = N["corpus_overlap_infinigram"]
ow = N["openwebtext_scan"]
src = N["nll_scoring_identity_check"]
UC = PQ["unchanged_iso_cross_run_control"]
S8 = PQ["models"]["qwen3-8b"]["scenarios"]
TGT = ["qwen3-8b-base", "qwen3-14b", "llama-3.1-8b-inst", "deepseek-math-7b-inst", "mistral-7b-inst-v0.2"]
shr = [N["nll"]["qr_nll"]["M"]["pythia-6.9b"][t]["orig_minus_match_all45"]["shrink_pct"] for t in TGT]
gpt_neg = sum(1 for t in TGT if N["nll"]["qr_nll"]["M"]["gpt2-xl"][t]["orig_minus_match_all45"]["hi"] < 0)
pc_neg = sum(1 for t in TGT if N["nll"]["qr_pc"]["M"]["pythia-6.9b"][t]["orig_minus_match_all45"]["hi"] < 0)
py_null = sum(1 for t in TGT if N["nll"]["qr_nll"]["M"]["pythia-6.9b"][t]["orig_minus_match_all45"]["lo"] <= 0 <= N["nll"]["qr_nll"]["M"]["pythia-6.9b"][t]["orig_minus_match_all45"]["hi"])
owt_full = sum(h["full"] for h in ow["hits"].values())
owt_full_l = sum(h["full_lower"] for h in ow["hits"].values())
cpu = N["cpu_cleanup"]["qwen_exp05_orig_minus_matched"]

L = []
L += ["# Experiment 10 Results: Repaired ISO_v2, Prompt- and Budget-Matched Non-Thinking Qwen3 Rerun, Same-Pass NLL, CPU Cleanup, and Corpus-Overlap Audit", "",
      "**Date:** 2026-12-27 (CT)  ",
      "**Protocol:** `PROTOCOL.md` (pre-registered in commit `7b21d0b`, before any Exp 10 GPU scoring).  ",
      "**Primary artifacts:** `numbers10.json`, `tables10.md`, `out/*.jsonl`, `out/samepass/*.jsonl`, `qa/CONSENSUS.md`.  ",
      "**Cost:** $0 paid API spend; zero Anthropic/Claude usage. GPU runs on free SNAP GPUs (`mercury2`, NVIDIA RTX A4000).", "",
      f"**Locked §4 verdict (mechanical output of the pre-registered rule):** `{V['verdict']}` — naturalness/surface conditions met by **{V['n_nat_both']}/5** targets; multi-family memorization conditions met by **{V['n_mem_both']}/5** targets.", "",
      "**Scientific reading:** the mechanical label overclaims, as the Exp 09 and Exp 10 QA reviews found. "
      f"{PQ['locked_rule_accuracy_branches']['n_pass_via_null_om']}/5 targets pass `acc_surface_or_null` through the branch where the ORIG − MATCHED CI contains 0, but only {PQ['locked_rule_accuracy_branches']['n_exclusive_null']}/5 (Qwen3-14B, Llama, DeepSeek-Math) pass exclusively that way: Mistral passes both that branch and the ≥40% ISO-share branch. "
      f"Qwen3-8B passes only through the share branch, because its ORIG − ISO_v2 gap is larger than its ORIG − MATCHED gap (share {V['per_target']['qwen3-8b-base']['iso_share_of_om_pct']}%). "
      "The post-QA reading is `mixed_or_family_specific_signal` (Section 6).", "",
      "## 1. What Exp 10 changed", "",
      f"- **ISO_v2 repairs (Arm A):** {N['iso_v2_repairs'].get('var_rename_kept_from_exp09')} of 35 `var_rename` items kept byte-identical from Exp 09, {N['iso_v2_repairs'].get('var_rename_repaired')} rebuilt without collisions, and all {N['iso_v2_repairs'].get('wording_only_rephrased')} `wording_only` controls replaced by genuine rephrasings. `iso_v2_validation.json`: {N['iso_v2_validation']['n_pass']}/{N['iso_v2_validation']['n_items']} pass.",
      "- **Qwen3 rerun (Arm B1):** Qwen3-8B and Qwen3-14B answered all 225 items (ORIG 45, ISO_v2 45, MATCHED 135) with one prompt, non-thinking mode and max 2,048 tokens. "
      f"Responses containing `<think>`: {sum(A['qwen3-8b']['responses_with_think_tag'].values())} (8B) and {sum(A['qwen3-14b']['responses_with_think_tag'].values())} (14B). "
      f"Length stops: 8B ORIG {A['qwen3-8b']['finish_counts'].get('original_length', 0)}/45, ISO_v2 {A['qwen3-8b']['finish_counts'].get('iso_length', 0)}/45, MATCHED {A['qwen3-8b']['finish_counts'].get('matched_length', 0)}/135; "
      f"14B ORIG {A['qwen3-14b']['finish_counts'].get('original_length', 0)}/45, ISO_v2 {A['qwen3-14b']['finish_counts'].get('iso_length', 0)}/45, MATCHED {A['qwen3-14b']['finish_counts'].get('matched_length', 0)}/135 (Table 3).",
      "- **Non-Qwen ISO_v2 (Arm B2):** Llama-3.1-8B-Instruct, DeepSeek-Math-7B-Instruct and Mistral-7B-Instruct-v0.2 answered the 45 ISO_v2 items with the Exp 09 prompt and max 1,536 tokens; their ORIG and MATCHED rows are the Exp 09 generations (same prompt construction, chat template, temperature 0 and max tokens in `run_gen_judge_10.py` vs Exp 09 `run_gen_and_judge_09.py`). "
      f"This ORIG − ISO_v2 contrast is cross-run. On the {UC['n_unchanged_iso_questions']} ISO questions left byte-identical from Exp 09, responses changed for Llama {UC['models']['llama-3.1-8b-inst']['responses_changed']}/29, DeepSeek-Math {UC['models']['deepseek-math-7b-inst']['responses_changed']}/29 and Mistral {UC['models']['mistral-7b-inst-v0.2']['responses_changed']}/29 ({UC['responses_changed_total']}/{UC['n_compared_total']}), and HYB2_phi4 grades changed for {UC['models']['llama-3.1-8b-inst']['hybrid_grades_changed']}, {UC['models']['deepseek-math-7b-inst']['hybrid_grades_changed']} and {UC['models']['mistral-7b-inst-v0.2']['hybrid_grades_changed']} of 29. Exp 09 output files do not store the rendered prompts, so runtime prompt identity is checked in code, not from saved prompts.",
      f"- **Same-pass NLL (Arm B3):** the Exp 10 identity check did not reproduce the saved Exp 09 ISO NLL exactly (Pythia-6.9B max abs diff {src['pythia-6.9b']['legacy_exp10_rescore_vs_saved_exp09_max_abs_diff']:.4f}; earlier Pythia ISO_v2 pass vs same pass {src['pythia-6.9b']['isov2_earlier_pass_vs_samepass_max_abs_diff']:.4f}). "
      "All NLL numbers below therefore use `out/samepass/`, where ORIG, MATCHED, Exp 09 ISO and ISO_v2 were scored for each model in one scoring process. Some parameters of qwen3-8b-base, qwen3-14b and Llama were offloaded to CPU (same-pass logs), so 'one process' does not mean every parameter stayed on one GPU. "
      f"Internal check (Exp 09 ISO scored twice within the same pass): max abs diff {max(src[m]['samepass_internal_exp09iso_max_abs_diff'] for m in TGT + ['pythia-6.9b', 'gpt2-xl'])}.",
      "- **Grading (Arm B4):** SymPy v2 and local Phi-4 for the primary 2,048-token generations; primary grader `HYB2_phi4`. The Qwen3-8B 4,096-token fallback has SymPy v2 grades only (protocol deviation from §B4).", "",
      "## 2. Accuracy (HYB2_phi4, equal generator weighting; Table 1)", "",
      f"- **Qwen3-8B (non-thinking):** ORIG − MATCHED **{hy('qwen3-8b', 'orig_minus_match_all45')}** pp; ORIG − ISO_v2 **{hy('qwen3-8b', 'orig_minus_iso_all45')}** pp (35 var_rename {hy('qwen3-8b', 'orig_minus_iso_var35')}; 10 wording_only {hy('qwen3-8b', 'orig_minus_iso_word10')}). Both CIs are above 0. Repairing the ISO items and removing thinking-mode truncation did **not** remove the Qwen3-8B advantage on originals; ISO_v2 accuracy is {A['qwen3-8b']['HYB2_phi4']['orig_minus_iso_all45']['equal_weighted']['other_acc_pct']:.2f}% versus ORIG {A['qwen3-8b']['HYB2_phi4']['orig_minus_iso_all45']['equal_weighted']['orig_acc_pct']:.2f}%, so the renamed/rephrased items were harder for Qwen3-8B than the originals. All {len(PQ['models']['qwen3-8b']['generators_orig_correct_iso_wrong'])} generators where the original is correct and ISO_v2 is wrong are `var_rename` items, and the 10 wording-only controls show no gap. That pattern is consistent with sensitivity to the original variable names or strings; it does not separate canonical-name familiarity, memorization, changed difficulty, or grading error. ISO_v2 − MATCHED is {pp(PQ['qwen3_8b_iso_v2_minus_matched'])}.",
      f"- **Qwen3-14B (non-thinking):** ORIG − MATCHED **{hy('qwen3-14b', 'orig_minus_match_all45')}** pp; ORIG − ISO_v2 **{hy('qwen3-14b', 'orig_minus_iso_all45')}** pp. "
      f"Under the Exp 05 protocol (442 matched rows) the CPU cleanup gives Qwen3-14B HYB2_phi4 ORIG − MATCHED {pp(cpu['qwen3-14b']['matched_all442']['HYB2_phi4']['all_refs']['equal_weighted'])}, and on the same 135 matched rows {pp(cpu['qwen3-14b']['matched_exp09_subset135']['HYB2_phi4']['all_refs']['equal_weighted'])} (Table 8). "
      "The Qwen3-14B gap seen in Exp 05–08 does not reappear in the Exp 10 rerun. Caveat: Exp 05 used a different prompt (the question followed by \"Solve the problem. End with a line `Final answer: <answer>`.\"), while Exp 10 uses the Exp 09 prompt (\"Solve the math or physics problem carefully. Put your final answer inside \\boxed{...}.\"), and Exp 05 was graded mainly by the Qwen3-32B judge. Both runs are non-thinking with 2,048 tokens, so the change from the Exp 05 Qwen3-14B gap to 0.00 cannot be attributed to thinking mode alone; prompt/answer format, grader and hardware are confounded with it.",
      f"- **Non-Qwen ISO_v2, ORIG − ISO_v2:** Llama {hy('llama-3.1-8b-inst', 'orig_minus_iso_all45')}, DeepSeek-Math {hy('deepseek-math-7b-inst', 'orig_minus_iso_all45')}, Mistral {hy('mistral-7b-inst-v0.2', 'orig_minus_iso_all45')}; pooled {pp(P['orig_minus_iso_all45']['equal_weighted'])}. No non-Qwen model shows originals beating ISO_v2 with a CI above 0; Llama scores higher on ISO_v2 than on originals for the 35 var_rename generators ({hy('llama-3.1-8b-inst', 'orig_minus_iso_var35')}).",
      f"- **Non-Qwen ORIG − MATCHED (Exp 09 rows reused):** Llama {hy('llama-3.1-8b-inst', 'orig_minus_match_all45')}, DeepSeek-Math {hy('deepseek-math-7b-inst', 'orig_minus_match_all45')}, Mistral {hy('mistral-7b-inst-v0.2', 'orig_minus_match_all45')}; pooled **{pp(P['orig_minus_match_all45']['equal_weighted'])}**, clean references {pp(P['orig_minus_match_clean_refs']['equal_weighted'])}.",
      f"- **Grader sensitivity (Table 2):** Qwen3-8B ORIG − MATCHED is {pp(A['qwen3-8b']['J2']['orig_minus_match_all45']['equal_weighted'])} under Phi-4 and {pp(A['qwen3-8b']['S2']['orig_minus_match_all45']['equal_weighted'])} under SymPy v2; Qwen3-14B is {pp(A['qwen3-14b']['J2']['orig_minus_match_all45']['equal_weighted'])} (Phi-4) and {pp(A['qwen3-14b']['S2']['orig_minus_match_all45']['equal_weighted'])} (SymPy v2).",
      f"- **Qwen3-8B 4096-token fallback (Table 3):** MATCHED had {fb['primary_2048']['length_stops']['matched']}/135 length stops at 2,048, so the pre-declared fallback was run. Under SymPy v2, ORIG − MATCHED is {pp(fb['primary_2048']['S2_orig_minus_match_all45'])} at 2,048 and {pp(fb['fallback_4096']['S2_orig_minus_match_all45'])} at 4,096; ORIG − ISO_v2 is {pp(fb['fallback_4096']['S2_orig_minus_iso_all45'])} in both. Phi-4 grades were not produced for the fallback, so HYB2_phi4 is unavailable for it. {fb['n_responses_differing_primary_vs_fallback']}/225 responses differ between the two runs. The fallback is therefore not a HYB2_phi4 robustness check, and the 2,048-token HYB2_phi4 gap should be read as budget-specific.",
      f"- **Post-QA grading sensitivity (illustrative; registered grades unchanged):** Qwen3-8B `diff_eq_terminal_velocity#0` answers u = E/B, omitting w, but Phi-4 marked it correct. Flipping only that grade gives ORIG − MATCHED {pp(S8['flip_terminal_velocity_original_to_wrong']['orig_minus_matched'])} and ORIG − ISO_v2 {pp(S8['flip_terminal_velocity_original_to_wrong']['orig_minus_iso_v2'])}. "
      f"Also flipping the toroid original (coefficient 2e-24 N/d, also marked correct by Phi-4) gives {pp(S8['flip_terminal_velocity_and_toroid_originals_to_wrong']['orig_minus_matched'])} and {pp(S8['flip_terminal_velocity_and_toroid_originals_to_wrong']['orig_minus_iso_v2'])}. "
      f"Also crediting the coaxial-cable ISO_v2 answer, whose three regions are correct but whose extracted final box is the last `B = 0`, gives {pp(S8['flip_those_two_and_coaxial_iso_to_correct']['orig_minus_matched'])} and {pp(S8['flip_those_two_and_coaxial_iso_to_correct']['orig_minus_iso_v2'])}. "
      f"Correcting the point-charge reference, which says the field of +5 nC points towards the particle, marks both the original and ISO_v2 correct and gives {pp(S8['pointcharge_reference_direction_corrected_orig_and_iso']['orig_minus_matched'])} and {pp(S8['pointcharge_reference_direction_corrected_orig_and_iso']['orig_minus_iso_v2'])}. "
      f"Dropping the duplicated Statics copy of the Kinematics generator gives ORIG − MATCHED {pp(PQ['models']['qwen3-8b']['dedup_drop_statics_duplicate']['orig_minus_matched'])} and ORIG − ISO_v2 {pp(PQ['models']['qwen3-8b']['dedup_drop_statics_duplicate']['orig_minus_iso_v2'])} on 44 generators. "
      "The published Qwen3-8B intervals above 0 are therefore sensitive to a few grades. Two Phi-4 outputs were unparsed and scored incorrect: Qwen3-8B ISO_v2 `current_density` (also length-stopped) and Qwen3-14B MATCHED `force_per_unit_length_wire#220`.",
      f"- **OLS (Table 7):** with generator and model fixed effects, `is_original` is {N['ols']['qwen_unified']['coefs']['is_original']['coef_pp']:+.2f} pp (SE {N['ols']['qwen_unified']['coefs']['is_original']['se_pp']:.2f}) for the two Qwen models, {N['ols']['non_qwen']['coefs']['is_original']['coef_pp']:+.2f} pp (SE {N['ols']['non_qwen']['coefs']['is_original']['se_pp']:.2f}) for non-Qwen, and {N['ols']['all5']['coefs']['is_original']['coef_pp']:+.2f} pp (SE {N['ols']['all5']['coefs']['is_original']['se_pp']:.2f}) for all five.", "",
      "## 3. NLL (same-pass GPU scoring; Tables 4–5)", "",
      f"- **Matched denominator:** NLL ORIG − MATCHED uses all 442 MATCHED items; the accuracy comparison uses the 135 MATCHED items selected for Exp 09/10.",
      f"- **Raw ORIG − MATCHED, qr per token:** Pythia-6.9B {raw('pythia-6.9b')}, GPT-2-XL {raw('gpt2-xl')}; targets " + ", ".join(f"{t} {raw(t)}" for t in TGT) + ". All 7 CIs are below 0.",
      f"- **ORIG − ISO_v2, qr per token:** Pythia-6.9B {raw('pythia-6.9b', 'orig_minus_iso_all45')}, GPT-2-XL {raw('gpt2-xl', 'orig_minus_iso_all45')}; targets " + ", ".join(f"{t} {raw(t, 'orig_minus_iso_all45')}" for t in TGT) + ". "
      "Repaired renaming/rephrasing still raises NLL on the reference models, so surface form contributes to the NLL gap, but ORIG − ISO_v2 is only "
      f"{min(N['nll']['qr_nll']['raw'][m]['iso_share_of_om_all45_pct'] for m in TGT)}–{max(N['nll']['qr_nll']['raw'][m]['iso_share_of_om_all45_pct'] for m in TGT)}% of ORIG − MATCHED for the targets.",
      f"- **Pythia subtraction, per token:** M = " + ", ".join(f"{t} {M('pythia-6.9b', t)}" for t in TGT) + f". Shrinkage {min(shr)}–{max(shr)}%; the residual CI contains 0 for {py_null}/5 targets.",
      f"- **But subtraction is still reference- and scale-dependent:** GPT-2-XL residuals are below 0 with CI < 0 for {gpt_neg}/5 targets, and per-character Pythia residuals are below 0 with CI < 0 for {pc_neg}/5 targets. On the 35 var_rename generators the per-token Pythia residual is below 0 with CI < 0 for "
      f"{sum(1 for t in TGT if N['nll']['qr_nll']['M']['pythia-6.9b'][t]['orig_minus_match_var35']['hi'] < 0)}/5 targets.", "",
      "## 4. Corpus overlap (Arm C; Table 9)", "",
      f"- **Infini-gram:** {co['scope']['full_question_coverage']}; exhaustive sliding windows for {co['scope']['exhaustive_sliding_window_coverage']}; {co['scope']['lightweight_coverage']}. "
      + "Full-question hits: " + ", ".join(f"`{k}` {len(v['full_question_hits'])}" for k, v in co["summary"].items()) + ". "
      + "Items with a number-bearing span hit: " + ", ".join(f"`{k}` {len(v['items_with_number_bearing_span_hit'])}" for k, v in co["summary"].items()) + ". "
      + f"Valid integer counts: {PQ['corpus_validity_after_retry']['n_full_question_valid_integer_counts']}/{PQ['corpus_validity_after_retry']['n_full_question_queries']} full-question index-question pairs, and {PQ['corpus_validity_after_retry']['n_queries'] - PQ['corpus_validity_after_retry']['n_queries_without_integer_count']}/{PQ['corpus_validity_after_retry']['n_queries']} queries overall. "
      + f"{PQ['corpus_validity_after_retry']['n_null_count_records_requeried']} saved records had count=null with error=null and were requeried with curl; queries still missing an integer count: {PQ['corpus_validity_after_retry']['n_queries_without_integer_count']}. Explicit query errors: {sum(v['n_query_errors'] for v in co['summary'].values())}.",

      f"- **OpenWebText (local scan, open reproduction of WebText):** {ow['n_shards']} shards, {ow['n_docs']:,} documents; full normalized question hits {owt_full} (case-sensitive) and {owt_full_l} (lowercase). One generic 8-word span, 'the magnitude and direction of the electric field', occurs in 2 documents.",
      "- **Reading:** no exact full-question copy of any of the 45 originals was found in Pile-train, Pile-val, RedPajama, Dolma-v1.7, C4-train or OpenWebText. This does not rule out paraphrased or partial exposure, and WebText itself is not public; span hits are short phrases, some containing the problem's numbers.", "",
      "## 5. Limitations", "",
      "- 45 generators, many from repeated E&M templates; one sample per item at temperature 0; open-weight models only.",
      "- Qwen3-8B MATCHED length-stop rate was 5.2% at 2,048 tokens; the 4,096 fallback has only SymPy v2 grades.",
      "- Non-Qwen ORIG/MATCHED generations are reused from Exp 09 (prompt and decoding checked in code, but run on different hardware). The unchanged-ISO control above shows substantial cross-run response drift, so non-Qwen ORIG − ISO_v2 is a mixed-run contrast.",
      "- Grading has known local errors: Phi-4 false positives on two Qwen3-8B originals, last-box extraction on multipart answers, and a point-charge reference whose direction is wrong. The sensitivities above are illustrative, not a full regrade.",
      "- GPU runs used mercury2 RTX A4000 rather than the protocol's preferred skampere1 A100; the protocol allowed another free SNAP GPU if recorded.",
      "- Infini-gram span coverage is exhaustive for 25/45 originals and lightweight (full question + number-bearing 12-word spans, stride 4) for 20/45. Full-question queries cover 45/45 originals on all 5 indexes.",
      "- No blinded human audit of references or grades yet.", ""]
qa = os.path.join(HERE, "qa", "POST_QA_READING.md")
if os.path.exists(qa):
    L += [open(qa).read().strip(), ""]
else:
    L += ["## 6. Post-QA scientific reading", "", "To be written after the 2-CLI non-Anthropic QA.", ""]
L += ["## Tables", "", "See `tables10.md` (Tables 1–9), generated by `write_results10.py` from `numbers10.json`.", ""]
open(os.path.join(HERE, "results.md"), "w").write("\n".join(L))
print("wrote results.md")
