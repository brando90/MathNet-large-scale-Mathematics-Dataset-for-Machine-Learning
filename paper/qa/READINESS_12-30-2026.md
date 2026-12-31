# When Regeneration Misleads — readiness on 12-30-2026

As of 12-30-2026, the strongest defensible finding is methodological. A benchmark can show a clear original-wording advantage even when that comparison cannot establish what a model saw during training.

## Wave 3 venue judgment

**Transactions on Machine Learning Research (TMLR)** is the strongest fit. The results support submission as a careful measurement audit after the authors confirm affiliations and review the disclosures. The sequential controls, preserved disagreements and reproducible failure cases are the contribution.

**International Conference on Machine Learning (ICML) 2027** is borderline. I would not call it ready for a competitive main-track submission as a contamination detector. On GSM-Symbolic the five primary solvers got 374/500 originals and 1,034/1,500 variants right. The gap is +5.87 percentage points (95% template interval +2.40 to +9.67), yet 0/4 tests conditioned on older-model preference pass Holm correction. Only 1/5 individual models passes correction. Accepting unmarked numbers cuts that model's gap from 10.67 to 6.67 points. The study cannot attribute the difference to training exposure.

**Award case** is weak. On MathNet the 8B original-minus-renaming interval runs from −11.11 to +15.61 points. Three automated raters agree unanimously on only 22 valid nonduplicate generators out of 45. Precision, external validity and human validation all limit the result. A controlled low-rank adaptation experiment also cannot recover an unknown pretraining history.

## Evidence missing after Wave 3

The highest-value independent check is blinded human adjudication of disputed grades and references. No human labels were collected. This requires actual raters. The arXiv copy still contains provisional affiliations, and author confirmation is outstanding. No public preregistration was made in this wave. No venue submission or external deposit was attempted.

[Study 12 results](../../experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/results.md) · [Disclosure](../../experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/REGISTRATION_DISCLOSURE.md) · [Review manuscript](../00_main_icml2027.pdf)

## Wave 4 assessment, 12-30-2026

**TMLR 7/10. ICML 2027 main track 5/10. Award NO.** These are my judgments of fit and evidence, not calibrated probabilities. I would submit a measurement audit to TMLR after author review and affiliation confirmation. I would not submit a claim to detect pretraining contamination. The methods contribution is more credible than a detector claim, but the limited population and missing human evidence make a competitive conference or award case weak.

On 12-30-2026, [Study 12](../../experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/results.md) recovered the final numerical panel. On 13 later exam templates, all four corrected tests favor originals even for models trained on older corpora. Earlier versions could still have circulated. The temporal check tests exposure to the release, not familiarity with the mathematics.

[Study 13](../../experiments/13_blind_adjudication_bounds_start_30Dec2026/results.md) stopped on three conflicting repeated judgments. [Study 14](../../experiments/14_repeated_vote_sensitivity_start_30Dec2026/results.md) then locked its treatment of all such conflicts. With 27/45 originals and 26/45 renamed questions correct for Qwen3-8B at both limits, two disputed decisions can reverse both gaps. The exact renaming range is −2.22 to +11.11 points. The matched gap stays positive at a minimum of +2.96 on the fixed 45, yet can reverse when the reference votes also determine eligibility. These are finite-panel ranges. They exclude neither shared mistakes nor sampling error. The new analysis used no internet. Historical enforcement was not independently recorded.

**#1 blocker [p 8/10]** — A blinded human study should resolve the [29 disputed responses, 29 masking responses and 45 references](../../experiments/14_repeated_vote_sensitivity_start_30Dec2026/HUMAN_FOLLOWUP.md). Freeze eligibility and abstention rules before recruitment. The decisive check is whether both human-scored renaming gaps stay positive and the matched sign survives independently determined eligibility. Zero human labels exist. No invitations were sent.
