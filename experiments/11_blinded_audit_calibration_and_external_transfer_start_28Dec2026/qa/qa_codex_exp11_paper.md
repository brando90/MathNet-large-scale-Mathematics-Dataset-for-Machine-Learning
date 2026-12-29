**Overall QA verdict: HOLD. Do not push this as submission-ready.**

The underlying research has a defensible contribution. The manuscript currently contains materially incorrect numerical claims, incomplete preregistered analyses, and a grading confound that changes a headline conclusion.

I independently recomputed the results from saved raw outputs, inspected all 12 PDF pages, and checked the manuscript against the historical experiment summaries. **No files were edited.** One independent reviewer, one stage.

## A. Independent arithmetic verification

All experiment paths below are relative to `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/` unless otherwise indicated.

| Check | Independently recomputed | Verdict |
|---|---:|---|
| 11A reference agreement | 35/45, κ = 0.6114 | PASS |
| 11A reference-equivalence agreement | 248/272, κ = 0.7756 | PASS |
| 11A mathematical-correctness agreement | 241/272, κ = 0.7487 | PASS |
| 11A unanimously flagged / clean | 14/45 and 22/45 | PASS |
| 11A reported accuracy gaps and intervals | All three runs reproduced | PASS |
| 11B calibration | All nine runs, 1,620 rows | PASS |
| 11C likelihood calculations | Seven models, 2,800 rows | PASS |
| Main manuscript Tables 1–4 | Match summaries at displayed precision | PASS |
| Appendix Tables 5–6 | **31/96 numerical entries disagree** | FAIL |
| Appendix Table 7 | Matches Study 10 recomputation | PASS |

### Arm 11B independently reproduced

Question-plus-answer negative log-likelihood (NLL), in nats/token. \(M\) denotes Pythia-subtracted NLL.

| Epoch | ORIG raw | ORIG M | Fresh raw | Fresh M |
|---:|---:|---:|---:|---:|
| 0 | −0.3996 | −0.0278 | −0.0040 | −0.0027 |
| 1 | −0.4416 | −0.0698 | −0.0479 | −0.0467 |
| 2 | −0.5998 | −0.2280 | −0.1231 | −0.1218 |
| 4 | −1.0100 | −0.6382 | −0.3614 | −0.3601 |
| 8 | −1.1547 | −0.7828 | −0.7452 | −0.7439 |

Source: `out/arm11b_summary.json:5–715`, independently reconstructed using `out/arm11b/cal_*.json` and Study 10's same-pass reference scores.

**The arithmetic is substantially stronger than the manuscript's interpretation.**

## B–C. Findings by severity

### CRITICAL — blocks push/submission

**C1. The GSM-Symbolic headline is false.**

`paper/icml2027_body.tex:7,39,176,221,235,245`; `README.md:97,136`; `results.md:18,26,81`; readiness assessment line 25.

Llama-3.1-8B has a larger original advantage than either reference on both scoring formats.

| Model | Question ΔNLL | Q+A ΔNLL |
|---|---:|---:|
| GPT-2-XL | −0.1748 | −0.0931 |
| Pythia-6.9B | −0.2268 | −0.0918 |
| Llama-3.1-8B | **−0.2326** | **−0.0977** |

Against GPT-2-XL, Llama's question-only residual is **−0.0577 [−0.0910, −0.0246]**, significantly negative.

Moreover, the omitted question-only per-character analysis yields significantly negative residuals for **3/5 targets against GPT-2-XL** and **1/5 against Pythia**.

Source: `out/arm11c_summary.json:312–359`; `analyze11bc.py:188–204`.

The defensible claim is that **0/5 targets have significantly negative Q+A residuals** under either reference. The broader claim fails.

**C2. The 4,096-token accuracy collapse is confounded by changing graders.**

`analyze11a.py:165–193,265–270`; `paper/icml2027_body.tex:163–166`.

All 45 original Qwen3-8B responses are identical across budgets. Nevertheless, five lose credit because the fallback only audits SymPy abstentions, while the primary run also audits disagreements and controls.

My independent sensitivity analysis:

| Grading policy | 2,048-token O−MATCHED | 4,096-token O−MATCHED |
|---|---:|---:|
| Published BOTH_MATH | +13.33 [3.70, 24.44] | +5.93 [−1.48, 14.81] |
| Reuse primary grades on identical responses | +13.33 [3.70, 24.44] | **+12.59 [2.96, 23.70]** |
| SymPy whenever defined, both budgets | +6.67 [−0.74, 15.56] | +5.93 [−1.48, 14.81] |

Intervals are independent recomputations using 10,000 generator-paired bootstrap draws, seed 42. The latter two policies are post-hoc sensitivity checks.

The apparent budget effect depends heavily on grading policy. This materially undermines the central narrative.

Raw examples: `experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/out/{,fallback4096/}gen_qwen3-8b.jsonl:1,2,7,30,44`.

**C3. Arm 11A's preregistered adjudication was never completed.**

`PROTOCOL.md:25–40,43–50`; `analyze11a.py:70–85,118–134,154–163`; `out/arm11a_summary.json:13,389`.

- 10 unresolved reference disagreements.
- 41 unresolved grade disagreements.
- **54/105** response rows belonging to the seven unanimously erroneous generators received no blind audit.
- The supposedly interim intersection rule became the final estimator.

Consequently, the registered H11A verdict is unsupported as executed. Calling the surviving grades mathematically corrected is unjustified.

**C4. Appendix A contains extensive incorrect results.**

`paper/icml2027_appendix.tex:8,12,24–28,42–43,50`.

| Claim | Manuscript | Actual |
|---|---:|---:|
| 20-copy original exact match | 67.1% | **20.6% [13.6, 28.4]** |
| GRU-attention original exact match | 2.1% | **0.4%** |
| GRU-attention within 1% | 10.6% | **13.3%** |
| Skeleton lookup | 22.7% | **19.5%** |
| Study 01 Llama gap | +15.2 | **+13.2** |
| Study 01 Qwen3.6-27B gap | +21.5 | **+18.5** |
| Study 01 Qwen3-14B gap | +22.1 | **+26.2** |

The correct usable subject counts are **8, 5, 3, 25, 3, 17, 37**, in manuscript order. Line 12 also describes evaluation splits as training data.

Sources under `experiments/`: `01_frontier_llm_eval_start_04Dec2026/results.md:22–24`, `02_generator_census_and_dataset_start_07Dec2026/results.md:13–19`, `03_char_seq2seq_transformer_reproduction_start_07Dec2026/results.md:19–49`, `04_scaling_and_original_contrast_start_07Dec2026/results.md:37–40`.

**C5. The eleven-study preregistration claim is unsubstantiated.**

`paper/icml2027_body.tex:3,19,277`; `paper/icml2027_appendix.tex:139–143`; `README.md:85`.

Git history shows the protocol and numerical results first appearing together for Studies 07 (`daff6c4`), 08 (`b01ffcd`) and 09 (`719c774`). These are not independently verifiable preregistration locks under this repository's own rules.

Study 11's separate lock at `91946d3` is genuine, subject to the execution deviations above.

**C6. The claimed 93/93 verification is misleading.**

`paper/verify_paper_numbers.py:28–38,43–88,92–119`; `paper/icml2027_body.tex:288`.

The verifier searches for unsigned numerical substrings, ignores almost the entire appendix, permits missing Arm 11B and PDF files, and never performs its advertised build-log checks.

I supplied an empty appendix and reversed two result signs **in memory**. It still returned **93/93 PASS**.

### MAJOR — must fix before submission

1. **H11B-1 is incomplete and H11B-2 misses its joint criterion.** Accuracy was never measured. At two epochs, ORIG verbatim recall is 7/45 = 15.56%, exceeding the registered 10% ceiling. `PROTOCOL.md:62–69`; `results.md:17,25,78`; `paper/icml2027_body.tex:185–188`.

2. **The “more than four epochs” claim lacks statistical support.** My paired comparison of ORIG E=0 against fresh E=4 gives **−0.0382 [−0.1172, +0.0421]**. The interval includes zero. Eight epochs is the first tested dose exceeding the baseline point estimate. Similarly, the difference in one-epoch changes is +0.0019 [−0.0219, +0.0288]. A change in statistical significance does not establish degraded detection power. `paper/icml2027_body.tex:187–188`; `README.md:96,136`.

3. **The calibration includes known defective references.** `arm11b_splits.json:429–434,895–900,919–924` contains `-oo`, `oo` and `nan` answers. The 45 ORIG entries also contain one duplicate question. “Zero-confound” and independent-generator claims require qualification.

4. **Pythia's chronology is misrepresented.** The Pile's vintage is distinct from Pythia's model release. Describe it as trained on a pre-GSM8K corpus. Reserve the strict model chronology argument for GPT-2-XL. `paper/icml2027_body.tex:7,218,231,278`; `paper/refs.bib:91–96`.

5. **Anonymous submission packaging remains unsafe.** The PDF author metadata is anonymous, but page 8 contains three live links to `github.com/brando90/MathNet-…`, and page 4 provides the exact recent experiment commit. Together they make the submission traceable. A citation to historical work is legitimate, but the current artifact linkage deserves separate treatment. The claimed anonymized supplementary repository was not present in the checkout. `paper/refs.bib:83–89`; `paper/icml2027_body.tex:117`; `paper/icml2027_appendix.tex:162`. Raw `out/arm11b_summary.json:2` also exposes a personal cluster path.

6. **The statistical methods description is inaccurate.** `paper/icml2027_body.tex:51` claims equal weighting and 10,000 draws with seed 42 throughout. Studies 01, 03, 05–07 use 2,000 draws for relevant reported results, and several use pooled ratios. See `experiments/05_matched_recall_positive_control_start_13Dec2026/analyze05.py:24–29`.

7. **Strict isolation and full-response claims exceed the evidence.** `run_arm11a_blind_audit.py:63–94,119–125` does not enforce isolation equally for both graders or pin the Codex model explicitly. `arm11a_blind_packets.jsonl:27` contains a 12,448-character response subject to middle truncation. The saved Gemini batch-level provenance is absent.

8. **Figure readability is poor.** Figures 1–2 have legends obscuring observations. Figure 2's right-axis label is clipped. Tables 1, 2 and 4 render at approximately **4.08, 4.76 and 3.89 pt**, respectively. `paper/make_icml2027_figures.py:92,132,174,217–220`; `paper/icml2027_body.tex:86,133,225`.

### MINOR — polish

- `paper/icml2027_appendix.tex:95` prints literal Markdown `**` in the PDF.
- `paper/icml2027_appendix.tex:153` and `README.md:140` incorrectly call all 21 invalid references matched. The split is 13 matched and eight unmatched.
- `paper/icml2027_appendix.tex:108` incorrectly attributes all three control disagreements to erroneous physics references. One is an algebra ambiguity, and another agrees mathematically with the reference. See `out/arm11a_grade_codex.jsonl:53,197,215`.
- `paper/icml2027_body.tex:5,32` switches from reference-equivalence grading at 2,048 tokens to mathematical-correctness grading at 4,096. Use a consistent estimator.
- `README.md:85,110,136–146` has stale publication status and abbreviated source paths. The reviewed manuscript and Arm 11B artifacts remain untracked at checkout HEAD `3f9a6ca`.

## PDF inspection

:codex-file-citation{path="/Users/brandomiranda/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/paper/00_main_icml2027.pdf" purpose="source"}

| Requirement | Result |
|---|---|
| Total pages | 12 |
| Main text | Ends page 7 — PASS |
| Impact and AI disclosure | Page 7 |
| References | Pages 7–8 |
| Appendix | Pages 9–12 |
| Anonymous author metadata | PASS |
| Anonymity throughout artifacts | HOLD |
| Type-3 fonts / undefined citations / overfull boxes | None detected |
| Numerical consistency | FAIL |

## D. Independent Senior Area Chair verdict

These are subjective acceptance estimates for the **current manuscript**, not calibrated probabilities.

| Venue | Score | Acceptance probability | Decision |
|---|---:|---:|---|
| ICML 2027 Main Track | **3/10** | **5–10%** | **Reject** |
| TMLR | **4/10** | **15–25%** | **Reject as submitted** |
| ICML Best Paper | **1/10** | **<0.01%** | Not realistic |

I disagree materially with `paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md:10–13,19–25,37–38`. Its 45–60% ICML and 80–90% TMLR estimates assume methodological issues that remain unresolved.

**The strongest contribution survives:** original-versus-regeneration likelihood gaps can arise without benchmark exposure. GPT-2-XL's GSM-Symbolic result provides compelling evidence. The evidence does not establish that naturalness explains every residual or that the remaining MathNet accuracy signal disappears.

The decisive repair is uniform blinded grading across both token budgets, complete adjudication of affected references, and a corrected external-replication analysis reporting every registered normalization. A spot-check of 28 flipped rows alone is insufficient.

**TLDR-end:** [MathNet: independent ICML 2027 audit] **HOLD — 6 critical, 8 major, 5 minor findings.** The raw arithmetic largely reproduces. The scientific conclusions and manuscript verification do not. No files changed.