The paper is not ready to submit to ICML 2027 (International Conference on Machine Learning 2027), and it is not an award paper. Experiment 10 (`experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/`) repaired several protocol defects, but the manuscript under `../../` was not edited and still stops at Study 06.

Strength: the December studies are careful. Study 04’s 100-copy control raises original-instance exact match from 1.2% to 91.8% [86.4, 96.3] while regeneration exact match stays 0.8% against 0.7%. Study 05’s LoRA (low-rank adaptation) positive control detects heavy deliberate exposure with an ORIG−MATCHED gap of 81.7 [72.7, 89.3] points. Experiment 10’s same-pass NLL (negative log-likelihood) scoring and corpus audit are the right checks for a memorization claim.

## 1. Score and decision for the paper as it stands today

**3/10, Reject.** Same as the 26 Dec 2026 consensus.

The manuscript in `../../main.tex` and `../../body.tex` is still an ICML 2026 preprint, names the authors, and lists “Affiliation to be confirmed.” The title is “MathNet: A Generator-based Mathematics Dataset for Machine Learning, Revisited with Transformers.” The abstract and `../../discussion.tex` still treat pretrained recall as inconclusive after Studies 05–06. Studies 07–10 are absent from the `.tex` sources. The 26 Dec consensus already recorded the draft as 13 pages; this checkout has no PDF, so I did not remeasure length.

A reviewer today would see a reconstruction paper whose headline language-model result is that the Study 01 gap of 11 to 27 points is not read as recall, while the later identification work is unpublished in the draft.

## 2. Score and decision if the manuscript is rewritten honestly around Exp 05–10

**5–6/10, Borderline.** Weak Accept only if claims stay at the post-QA reading `mixed_or_family_specific_signal` and the remaining Qwen3-8B accuracy gap survives a blinded human audit.

An honest rewrite can carry a methods thesis: original-versus-regeneration comparisons on this generator set do not, by themselves, identify pretraining memorization. The evidence that would support that thesis, using only numbers in the supplied files:

- Same-pass ORIG−MATCHED question+reference NLL is below 0 on all 7 models, including Pythia-6.9B −0.3661 [−0.4647, −0.2725] and GPT-2-XL −0.2665 [−0.3630, −0.1698], which have no special link to MathNet.
- Repaired ISO_v2 (isomorphic rename/rephrase items; 45/45 validation pass) still raises NLL, but ORIG−ISO_v2 is only 21.8–31.7% of ORIG−MATCHED for the five targets.
- Pythia subtraction shrinks the per-token gap 79.2–98.8%, and the residual CI (confidence interval) contains 0 for 4/5 targets. GPT-2-XL residuals are below 0 with CI < 0 for 4/5 targets; per-character Pythia residuals are below 0 with CI < 0 for 5/5.
- Non-thinking Qwen3-8B, primary grader HYB2_phi4 (hybrid SymPy v2 plus Phi-4), equal generator weighting: ORIG−MATCHED +11.11 [+2.22, +20.74] percentage points (pp); ORIG−ISO_v2 +13.33 [+4.44, +24.44] pp. ORIG is 55.56% and ISO_v2 is 42.22%. All 6 original-over-ISO_v2 wins are `var_rename` items; the 10 wording-only controls are +0.00 [+0.00, +0.00].
- That Qwen3-8B result is fragile. Flipping one Phi-4 false positive (`diff_eq_terminal_velocity#0`) gives ORIG−MATCHED +8.89 [−0.74, +19.26]. Under SymPy v2 the ORIG−MATCHED gap is +6.45 [+1.08, +13.98]. The 4,096-token fallback has SymPy v2 only: ORIG−MATCHED +5.21 [−5.21, +16.67].
- Qwen3-14B ORIG−MATCHED is +0.00 [−8.15, +8.89] under the Experiment 10 prompt. The earlier Study 05 gaps of +11.5 [1.4, 22.3] (Qwen3-8B) and +17.9 [6.5, 29.7] (Qwen3-14B) used a different prompt, answer format, and Qwen3-32B judge.
- Non-Qwen pooled ORIG−MATCHED accuracy remains +1.73 [−5.43, +9.14].
- No exact full-question copy of the 45 originals was found in Pile-train, Pile-val, RedPajama, Dolma-v1.7, C4-train, or 8,013,769 OpenWebText documents. That does not rule out paraphrased or partial exposure. WebText itself is not public.

The locked mechanical label `naturalness_and_surface_confound_dominant` overclaims. Neither memorization nor a dominant surface-form explanation is established. Remaining reviewer risks: n = 45 generators with repeated electricity-and-magnetism templates; no human ground truth; grader, weighting, reference-model, and normalization sensitivity; non-Qwen ORIG−ISO_v2 is a cross-run contrast (responses changed on 67/87 unchanged ISO questions); related work versus GSM-Symbolic and Putnam-AXIOM is still thin.

## 3. Award outlook

**Not realistic for ICML 2027.** Oral remains the ceiling even after a much stronger paper. Best Paper is not realistic.

The 26 Dec award path still requires known-exposure calibration and replication on an external benchmark. Neither was run. Experiment 10 also did not add a blinded human audit. A mixed, family-specific finding on 45 generators, with the last accuracy signal sensitive to a few grades, is not an award result.

## 4. What Exp 10 changed relative to the 26 Dec assessment

Experiment 10 completed four items from the 26 Dec next-step list: CPU reanalysis with equal generator weighting and invalid-reference exclusions; ISO repair (29 of 35 `var_rename` items kept, 6 rebuilt, all 10 `wording_only` controls replaced; 45/45 pass); a matched non-thinking Qwen3-8B/14B rerun at 2,048 tokens; and a source-overlap audit. Same-pass NLL replaced the earlier ISO NLL numbers after the identity check failed to reproduce saved Experiment 09 ISO NLL (Pythia-6.9B max abs diff 0.1373).

It did **not** change the as-is score. The manuscript was not edited.

It **did** change the rewrite evidence:

- The ISO-defect and Qwen thinking-mode objections from 26 Dec are repaired for the Experiment 10 Qwen runs (`<think>` counts: 0 and 0).
- The Qwen3-14B accuracy gap does not reappear under the Experiment 10 prompt (+0.00 [−8.15, +8.89]). The remaining accuracy signal is Qwen3-8B, and it is grade-sensitive.
- Surface form still contributes to NLL, but ISO_v2 accounts for only 21.8–31.7% of the target ORIG−MATCHED NLL gap, down from the 26 Dec reading that renaming accounted for 15.1–32.3% of that gap over 45 generators. Those two shares are not the same quantity.
- Exact full-question overlap is now measured and is 0 on the queried corpora.

Not done, as the dossier states: blinded human audit; controlled-exposure calibration; GSM-Symbolic / Putnam-AXIOM transfer; manuscript rewrite; ICML 2027 style and anonymization.

## 5. Highest-value remaining next step, then the next two

1. **[p 8/10] Blinded human audit of reference validity and grading on a stratified sample.** The remaining Qwen3-8B intervals above 0 move when a few Phi-4 grades or the point-charge reference direction are corrected, and no human ground truth exists. This decides what an honest rewrite may claim about accuracy.
2. **[p 8/10] Rewrite the manuscript around Studies 05–10, then convert to ICML 2027 style, 8 pages, anonymized.** Until that happens, Experiment 10 cannot affect the submitted paper. The rewrite should keep the locked label as mechanical output only, report each pre-registered verdict next to the later checks, freeze one primary grader, and deposit per-row graded outputs.
3. **[p 7/10] Controlled-exposure calibration, then GSM-Symbolic / Putnam-AXIOM transfer.** Calibration is required before any memorization claim. External transfer answers the incremental-contribution objection. Closed frontier API runs remain lower priority.

Checks I did not perform: PDF compile or page count; recomputation of Experiment 10 from JSONL; web lookup of ICML 2027 rules.

**TLDR-end:** [ICML 2027 QA: independent review] As-is: 3/10 Reject. Honest rewrite around Exp 05–10: 5–6/10 Borderline. Award not realistic. Exp 10 repaired protocol defects and weakened the Qwen accuracy story, but the manuscript is unchanged. Highest-value next step: blinded human audit, then the rewrite.
