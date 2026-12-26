**MathNet is not ready for ICML 2027 today, and it is not an award paper.** The experiments are more careful than the current manuscript. The paper still sells a 2017 generator reconstruction plus an inconclusive recall study, while Exp 07–09 have already moved the evidence to a narrower methods claim. ICML 2027 full papers are due **01-22-2027** (abstracts **01-14-2027**), 8 pages of main text, with two-stage review.

I read `DOSSIER.md`, `main_paper.txt`, `paper/main.pdf` (13 pages), Exp 05–09 `results.md`, and `experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/qa/CONSENSUS.md`. Exp 01–04 `results.md` files are not in this directory, so those numbers come from the dossier and manuscript. I did not recompute raw `jsonl` outputs. Source files report bootstrap intervals and no p-values, so every interval below is **p-val=n/a**.

---

## Direct answer

Submit the current PDF and the likely outcome is **Reject**, possibly at first-stage review. An honest rewrite that treats Exp 09 as mixed, family-specific evidence can reach **Borderline**. An ICML 2027 award would need a different, larger paper than the one in this folder, and that is not realistic before the deadline.

The real scientific progress is in the experiment files. The manuscript last rebuilt at study 06 (`dfcf082` per the dossier), still uses `icml2026.sty`, still titles the work “Revisited with Transformers,” still lists eight of nine affiliations as “to be confirmed,” and still concludes that pretrained recall is inconclusive.

---

## (a) Readiness and projected decision

ICML 2027 reviewers score soundness, presentation, significance, and originality. For a Datasets, Evaluations, and Benchmarks paper, the key test is whether the claimed evaluation finding is actually supported.

| Scenario | Readiness (0–10) | Projected ICML 2027 decision | Why |
|---|---:|---|---|
| **AS-IS TODAY** (current manuscript + current results) | **3/10** | **Reject** | The 13-page preprint is the wrong year, over length, not anonymized, and stops at study 06. The abstract’s own last scientific claim is that recall is inconclusive. Exp 07–09, which change the story, are absent. |
| **AFTER A MANUSCRIPT REWRITE** that incorporates Exp 07–09 honestly | **6/10** | **Borderline** | A tight methods paper can be reviewable. It still has 45 generators, defective isomorphic (ISO) items, a broken Qwen prompt/budget match, no human grades, and no closed frontier models. Weak Accept is the upside if claims stay inside the QA reading. |
| **AWARD CONTENDER** | **8/10** only if a new paper exists; **that paper is not this one** | **Oral** at best; **Best Paper is not realistic** | An award paper would need a clean causal protocol, repaired ISO, human-validated grades, frontier models, and evidence that the same confound appears on benchmarks people already cite (GSM-Symbolic, Putnam-AXIOM). That is not a 27-day rewrite. |

### AS-IS TODAY: 3/10, Reject

Strengths that keep this above a 1 or 2: protocols were committed before runs; missed predictions are kept; the LoRA (low-rank adaptation) positive control is large and consistent; the writing already refuses a recall claim.

Fatal submission problems:

- `paper/main.pdf` is 13 pages. ICML 2027 allows 8 pages of main text.
- Style file is ICML 2026. Names, Stanford affiliation, and the GitHub URL are in the PDF, which fails double-blind review.
- Exp 07, 08, and 09 are not in the manuscript. The dossier states this directly.
- Headline scientific result in the current abstract: “we read recall in these models as inconclusive.”
- Per-row graded files and dataset shards are off-repository (manuscript Section 9).
- No closed frontier models. No human grade audit.

A first-stage area chair can reject a paper that is clearly not competitive. This package is in that zone.

### AFTER AN HONEST REWRITE: 6/10, Borderline

The rewrite has to change the paper’s identity. The contribution type that fits is **Datasets, Evaluations, and Benchmarks**: an audit of original-versus-regenerated comparisons, not a new Transformer result and not a contamination finding.

What the rewrite can honestly carry:

- Character-level models do not solve the reconstructed task: exact match (EM) on unseen regenerations is **0.0–2.9%**.
- Heavy deliberate exposure can create an original-minus-regeneration gap: 100 copies raise original EM from **1.2% to 91.8%**, while regeneration EM moves from **0.7% to 0.8%**.
- The LoRA control is detected: gap **+81.7 [72.7, 89.3]** percentage points (pp) in `experiments/05_matched_recall_positive_control_start_13Dec2026/results.md`.
- Pretrained original-minus-matched gaps are grader-sensitive and family-sensitive (details in (b)).
- Raw negative log-likelihood (NLL) is lower on originals for all 7 models in Exp 09, including the two reference models.

What the rewrite cannot carry: memorization, “naturalness dominates,” or a resolved Qwen accuracy gap.

If the rewrite overclaims the locked Exp 09 label `naturalness_and_surface_confound_dominant`, I would move the projection back to **Reject**.

### AWARD CONTENDER: not realistic for ICML 2027

An award paper needs a finding other labs will reuse, with evidence that survives the obvious attacks. For this project that would mean:

1. Repaired ISO items, a clean Qwen protocol, and a human grade audit.
2. The same original / ISO / matched decomposition on GSM-Symbolic or Putnam-AXIOM, not only 45 MathNet generators.
3. Closed frontier models, or a clearly scoped open-weight claim that still changes practice.
4. A reusable diagnostic: when an original-minus-synthetic gap is, and is not, evidence of recall.

Even that package is more likely an Oral than a Best Paper. Best Paper needs a field-level result with little remaining doubt. Current evidence still leaves the Qwen accuracy gap unexplained, and Exp 09 QA already downgraded the locked label.

---

## (b) Strongest publishable thesis

**Thesis.** An original-minus-regeneration gap on a generator benchmark is not, by itself, evidence that a pretrained model memorized the original items. On MathNet, originals are more likely under models with no special MathNet link; renaming canonical variables changes likelihood and does not reduce accuracy; non-Qwen accuracy gaps are compatible with zero; the remaining Qwen accuracy gap is unexplained.

That is a methods finding about surface and naturalness confounds in original-versus-synthetic comparisons. It replaces the memorization-gap story. It does **not** prove that naturalness is the dominant cause of accuracy gaps.

### How the story moved

**Study 01** (manuscript Table 4): five open-weight models score **11.3 to 27.1 pp** higher on 98 originals than on 980 regenerations. The manuscript already refuses a recall reading because originals use smaller numbers and Qwen thinking models were truncated more often on regenerations.

**Exp 05** (`experiments/05_matched_recall_positive_control_start_13Dec2026/results.md`): number-matched gaps remain **+11.5 [1.4, 22.3]** (Qwen3-8B) and **+17.9 [6.5, 29.7]** (Qwen3-14B) under the Qwen3-32B judge. Base-model NLL is lower on originals: **−0.364 [−0.442, −0.283]** and **−0.488 [−0.576, −0.403]** nats/token. The locked rule returns “confirmed.” Further checks do not support recall: GPT-2 XL also prefers original numbers; verbatim continuation is **0/45**; automatic-check gaps include zero. Overall reading: inconclusive.

**Exp 06** (`experiments/06_grader_audit_and_number_swap_13Dec2026/results.md`): phi-4 gaps **+10.1 [−0.0, 21.1]** (8B) and **+10.8 [0.1, 22.1]** (14B). Rule-based checks include zero. Call stays inconclusive.

**Exp 07** (`experiments/07_symbolic_verifier_and_disputed_audit_20Dec2026/results.md`): three-judge majority (MAJ3) gaps **+11.0 [+1.6, +20.6]** (8B) and **+17.5 [+5.7, +29.6]** (14B); 3-judge Fleiss κ **0.744**. SymPy-only subset, 25 generators, about 55% coverage: **+2.9 [−3.7, +9.8]** (8B) and **+4.4 [−0.4, +10.4]** (14B). The gap concentrates in 20 harder generators where SymPy abstained. Verdict: `grader_objection_partially_resolved_s_subset_inconclusive`.

**Exp 08** (`experiments/08_multipart_sympy_verifier_26Dec2026/results.md`): SymPy v2 coverage **68.73%** (8B) and **65.31%** (14B). Equal-weighted S2 gap: **+12.5 [+4.3, +22.2]** (8B) and **+2.6 [−5.0, +10.1]** (14B). Hybrid HYB2: **+8.2 [−1.0, +18.4]** (8B) and **+12.3 [+1.1, +24.3]** (14B). **31/45** generators rename canonical variables in regenerations; **21** invalid or divergent references. Verdict: `grader_objection_inconclusive_s2_and_hyb2_mixed`.

**Exp 09** (`experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/results.md` and `qa/CONSENSUS.md`) is the turn. The locked rule returns `naturalness_and_surface_confound_dominant` on **4/5** targets. Two independent QA reviewers found that label overclaims. Post-QA scientific reading: **`mixed_or_family_specific_signal`**.

### What Exp 09 can claim

These statements are supported by the files:

1. **Originals have lower NLL than matched regenerations on all 7 models**, including both reference models. Raw ORIG−MATCHED NLL, nats/token, question+reference: Pythia-6.9B **−0.3631 [−0.4614, −0.2695]**; GPT-2-XL **−0.2665 [−0.3632, −0.1699]**; Qwen3-8B-Base **−0.3759**; Qwen3-14B **−0.3697**; Llama-3.1-8B-Instruct **−0.4618**; DeepSeek-Math-7B-Instruct **−0.3884**; Mistral-7B-Instruct-v0.2 **−0.3380**.

2. **Renaming variables raises NLL.** Pythia ORIG−ISO NLL: **−0.0906 [−0.1342, −0.0475]** overall; **−0.1329 [−0.1770, −0.0952]** on 35 `var_rename` generators; **+0.0576 [−0.0133, +0.1465]** on 10 `wording_only` controls. ORIG−ISO is only **15.1–32.3%** of ORIG−MATCHED NLL over all 45 generators, and **31.2–44.8%** within the 35 `var_rename` generators.

3. **Renaming does not reduce accuracy** on any of the five accuracy models. ORIG−ISO under HYB2_phi4 (SymPy v2 first, Phi-4 fallback): Qwen3-8B **+2.22 [−11.11, +15.56]**; Qwen3-14B **−2.22 [−17.78, +11.11]**; Llama-3.1-8B **−8.89 [−22.22, +2.22]**; DeepSeek-Math-7B **−4.44 [−15.56, +6.67]**; Mistral-7B **0.00 [−8.89, +8.89]**. No interval lies entirely above zero. On the 29/35 ISO items that passed the item audit, ORIG−ISO accuracy is ≤ 0 for every model.

4. **Non-Qwen ORIG−MATCHED accuracy gaps are compatible with zero.** Llama **−3.70 [−14.07, +6.67]**; DeepSeek **+3.70 [−6.67, +14.81]**; Mistral **+5.19 [−3.70, +15.56]**; pooled non-Qwen **+1.73 [−5.43, +9.14]**. Non-Qwen OLS (ordinary least squares) `is_original` coefficient: **+1.03 pp** (SE 4.27).

5. **The Qwen accuracy gap remains unexplained.** Exp 09 regraded Exp 05 ORIG−MATCHED under HYB2_phi4: Qwen3-8B **+9.56 [−1.11, +20.89]**; Qwen3-14B **+12.22 [+2.00, +23.11]**. Qwen OLS `is_original`: **+9.91 pp** (SE 4.90, t 2.02). Exp 09 Qwen ORIG accuracy versus Exp 05: **−22.22 [−37.78, −6.67]** (8B) and **−24.44 [−40.00, −8.89]** (14B), attributed to thinking-mode truncation (**60–69%** length stops). These Qwen regimes must not be pooled.

6. **Reference subtraction is shared, incomplete, and unstable.** Pythia-subtracted per-token residuals shrink **78.6–98.2%**, and 4/5 target intervals include 0; Llama stays negative at **−0.0987 [−0.1291, −0.0710]**. GPT-2-XL-subtracted residuals stay negative for 4/5 targets. Per-character Pythia-subtracted residuals are negative for **5/5** targets (example: Qwen3-8B-Base **−0.0192 [−0.0324, −0.0059]**).

### What Exp 09 cannot claim

- **Cannot claim memorization or recall** of MathNet originals in pretrained models. Multi-family memorization conditions were met for **0/5** targets. Verbatim continuation in Exp 05 was **0/45**.
- **Cannot claim the locked label** `naturalness_and_surface_confound_dominant`. QA found the rule reaches it through permissive branches: the NLL branch passes on ≥50% shrinkage even when the residual stays negative, and the accuracy branch passes for 4/5 targets because ORIG−MATCHED intervals include zero.
- **Cannot claim that renaming explains the accuracy gap.** **0/5** targets meet the direct criterion that ORIG−ISO explains ≥40% of the ORIG−MATCHED accuracy gap. ISO shares: 23.2%, −18.2%, n/a, −120.0%, 0.0%.
- **Cannot claim that surface form is irrelevant.** Renaming changes NLL. The accuracy and likelihood results dissociate.
- **Cannot claim that reference subtraction isolates, or rules out, target-specific memorization.** The residual depends on the reference model and on per-token versus per-character scaling.
- **Cannot claim a clean ISO intervention.** **6/35** renamed items have symbol collisions or incomplete renames. **7/10** wording-only controls only prepend “Solve the following problem:”.
- **Cannot claim a resolved Qwen gap**, a frontier-model result, or human-validated grades.

The honest one-sentence paper claim is: **original-versus-regenerated MathNet comparisons mix corpus-general likelihood, surface form, grading, and a family-specific accuracy pattern; they do not identify pretraining recall.**

---

## (c) Next steps, ranked by impact per effort

Grades use impact per effort. Items marked **$0 API** can be done with open-weight models and no paid application-programming-interface spend. GPU (graphics processing unit) time may still be needed.

### Manuscript work

1. **[p 9/10] Rewrite the paper as an 8-page ICML 2027 Datasets/Evaluations submission around the mixed, family-specific methods thesis, and put Exp 07–09 in the main text with the QA downgrade.** **$0 API.** This is the difference between Reject and a reviewable paper. Keep the locked Exp 09 label visible as a pre-registered output, then state `mixed_or_family_specific_signal` as the scientific reading.

2. **[p 8/10] Freeze one primary grader and reconcile every gap number.** **$0 API.** The manuscript still headlines Qwen3-32B gaps **+11.5** and **+17.9**. Exp 09 Table 4 reports HYB2_phi4 regrades of the same Exp 05 rows: **+9.56 [−1.11, +20.89]** and **+12.22 [+2.00, +23.11]**. Mixing those without labels will look like number shopping.

3. **[p 8/10] Make the PDF submittable: ICML 2027 style, 8 pages, anonymized, complete author list frozen by the abstract deadline, AI-use disclosure, impact statement.** **$0 API.** Current PDF is 13 pages, named, and ICML 2026.

4. **[p 7/10] Demote the character-level Transformer reconstruction to a short supporting section.** **$0 API.** EM **0.0–2.9%**, and Transformers below GRU+attention under untuned budgets, is not an ICML contribution. The 100-copy contrast can stay as a positive-control illustration that exposure can create a gap.

5. **[p 6/10] Deposit or clearly scope the missing per-row graded files and dataset shards.** **$0 API** if the files already exist off-repo. Reviewers will ask, because the manuscript says those files are not in the repository.

### New experiments

1. **[p 9/10] Repair the 6/35 defective ISO items and rerun ISO NLL and accuracy on the same open-weight models.** **$0 API**, needs GPU. QA already named this as the missing rerun. Until it exists, every ISO claim is provisional.

2. **[p 8/10] Rerun Qwen3-8B and Qwen3-14B on ORIG / ISO / MATCHED under the Exp 05 non-thinking, 2,048-token protocol.** **$0 API**, needs GPU. Exp 09 Qwen ORIG accuracy fell **22.22** and **24.44 pp** versus Exp 05 because of thinking-mode truncation. Without this rerun, Qwen ORIG/ISO/MATCHED cannot be decomposed.

3. **[p 8/10] Recompute accuracy gaps after dropping the 21 invalid or divergent references from Exp 08, using scores already collected.** **$0 API**, CPU only. This is a sensitivity analysis, not a new generation run.

4. **[p 7/10] Human-grade a stratified sample of disputed rows, including the 607 J1-versus-automatic-check disputes and the ISO/accuracy disagreements.** **$0 API**, needs human time. Every current “correct” label is a model or SymPy label. Exp 07’s error taxonomy is explicitly heuristic, not blinded human adjudication.

5. **[p 7/10] Audit whether MathNet originals appear in The Pile or WebText.** **$0 API**, CPU. Exp 09 states that no source-overlap audit was run. “Independent corpus” currently means “different training set,” not “shown unexposed.”

6. **[p 6/10] Replace the 7/10 prefix-only wording controls with real wording edits, then rerun NLL and accuracy.** **$0 API**, needs GPU. The current controls are too weak to isolate wording from variable names.

7. **[p 5/10] Run the same ORIG / ISO / MATCHED diagnostic on GSM-Symbolic or Putnam-AXIOM with open-weight models.** **$0 API** if those sets can be evaluated locally; this is the award-path experiment, and it is a new paper-scale study.

8. **[p 4/10] Evaluate closed frontier models.** This needs paid API spend or equivalent access. It would strengthen an Accept case. It is not required to stop the current paper from overclaiming.

The one experiment that would change my Borderline rewrite score: repaired ISO plus a Qwen rerun under the Exp 05 protocol. If ORIG−ISO accuracy still does not fall, the accuracy-confound claim stays dead and the paper is only a likelihood/naturalness warning. If ORIG−ISO accuracy falls by a large share of ORIG−MATCHED on several families, the methods claim gets stronger.

---

## Main risks a reviewer would raise

1. **The current paper’s own conclusion is inconclusive**, and the latest experiments are missing from the manuscript.
2. **n = 45 generators**, many from repeated electricity-and-magnetism templates; 98 usable generators overall; 53 of 98 could not be number-matched in Exp 05.
3. **ISO is not a clean isomorphism:** 6/35 defective items; 7/10 weak wording controls.
4. **Qwen prompt and budget changed across experiments**, with 60–69% length stops in Exp 09.
5. **Accuracy depends on the grader.** Exp 08 S2 and HYB2 are mixed across 8B and 14B. No human audit.
6. **Reference subtraction does not identify memorization.** Pythia versus GPT-2 XL, and per-token versus per-character, change the residual.
7. **Locked versus post-QA labels disagree.** A reviewer who reads only the locked Exp 09 verdict will think the authors overclaimed; a reviewer who reads QA will ask why the manuscript is silent.
8. **Related work already uses generators:** GSM-Symbolic and Putnam-AXIOM. MathNet must show a methods finding those papers do not already imply.
9. **Reproducibility gaps:** per-row grades and shards off-repo; 2017 scores unrecovered; character-model internet condition unrecorded.
10. **No frontier models**, so the paper cannot speak to the models people currently cite for contamination.
11. **Reference answers were not fully audited.** Exp 08 found 0 invalid original references versus 13 matched and 8 unmatched.
12. **ICML 2027 process risk:** 8-page limit, anonymization, contribution type, AI disclosure, and first-stage rejection of papers that look unfinished.

---

## Checks I did not perform

- Raw `jsonl` recomputation.
- Direct inspection of the 45 ISO items.
- Reading Exp 01–04 `results.md` (not in this directory).
- Any new model run.

**Confidence: 4/5.** The manuscript, dossier, Exp 05–09 reports, and Exp 09 QA consensus are consistent on the headline numbers I used. Residual uncertainty is about raw-file recomputation and about how an ICML committee would weigh a carefully hedged methods paper with n = 45.

**TLDR-end:** [MathNet: ICML 2027 readiness] Not ready and not an award paper: as-is 3/10 Reject; honest Exp 07–09 rewrite 6/10 Borderline; award path unrealistic. Strongest claim is a mixed, family-specific methods finding, not memorization and not “naturalness dominates.”
