# Study 06: grader audit, number-swap accuracy and a second reference model (protocol, 13 Dec 2026)

Written and committed **before any model in this study answered, graded or scored anything**. Author: Brando Miranda's Grok Bot executor (MathNet owner bot), on Brando's instruction of 13 Dec 2026 ("exp06: grader audit and number-swap accuracy, to de-risk the study-05 claims").
Everything below is decided from files that already exist (study-05 outputs, the census data); no study-06 model output was seen.

## Why

Study 05 (commits 98aa81d .. 54ec983, results.md) ended with: the registered rule returns "confirmed", the overall reading is inconclusive. Three weak points remain and QA (Gemini, Cursor) named them:
1. The accuracy gap (Qwen3-8B +11.5 [1.4, 22.3], Qwen3-14B +17.9 [6.5, 29.7]) is graded by one LLM judge (Qwen3-32B, "J1"), which agrees with the automatic number check on only 60-63% of rows; under the automatic check both gaps include zero.
2. Nobody has checked whether the original-vs-regeneration gap is about the specific numbers (recall of the original instance) or about wording and easiness.
3. The likelihood rebuttal (a reference model with no plausible exposure shares the number effect) rests on one reference family, GPT-2 XL.

## Hypotheses

- **H-a (grader independence).** The matched gaps of Qwen3-8B and Qwen3-14B are not an artefact of J1: a second grader from a different model family and a strict rule-based extractor give gaps of the same size and the same sign.
- **H-b (what the gap is).** If the original-minus-matched gap is recall of the specific original numbers/answers, then for the same original wording with other numbers swapped in (valid answers), accuracy on swaps is lower than on the original and about equal to accuracy on matched regenerations (the original instance is special). If instead it is wording familiarity or easiness, swapped accuracy is about equal to the original's and above the matched regenerations'.
- **H-c (reference robustness).** The likelihood signal of addendum A1 (original numbers are more likely than swapped ones under every model, including GPT-2 XL) is a property of the numbers, not of one reference model: other reference models of the same kind give the same adjusted score M.

## (a) Grader audit

Rows: every row of the three study-05 graded files (Qwen3-8B, Qwen3-14B, Qwen3-8B+LoRA; 937 rows each: 45 original, 442 matched, 450 unmatched). Graders:
- **J1**: Qwen3-32B judge of study 05 (judge_ok, unchanged).
- **J2**: a model from another family, same judge prompt (grade.py JUDGE), temperature 0, answer parsed as CORRECT / INCORRECT: microsoft/phi-4 (14B, MIT, not Qwen, not a derivative of Qwen). Fallbacks in this order, only if phi-4 cannot run: mistralai/Mistral-Small-3.2-24B-Instruct-2506, openai/gpt-oss-20b; any substitution is a recorded deviation.
- **R**: strict rule-based extractor and checker (rulegrade.py, independent of every LLM): the first line after the last "Final answer:" only; correct iff every answer number of the reference (reference numbers that are not question numbers) occurs within 1% among the numbers of that line; abstains on symbolic references or references with no answer number.
- **AU**: the study-01 automatic number check (auto_ok, unchanged).
- **MAJ**: majority of (J1, J2, R); when R abstains, J1 and J2 vote and J1 breaks a tie. **AND**: J1 and J2 both correct (conservative bound).
Rows without an extracted final answer count as incorrect for J1, J2, AU, MAJ, AND (as in study 05); R is False if its stricter extraction fails and a verdict exists.

Reported: pairwise agreement and Cohen's kappa; the J1-vs-AU disagreement rows (J1 yes / AU no, J1 no / AU yes) and how J2, R and MAJ side on them; matched and unmatched gaps for 8B, 14B and the LoRA control under J1, J2, R (rows where R is defined), AU, MAJ, AND. Gap statistic and bootstrap exactly as study 05 (generator-level paired bootstrap, ratio of sums, 2,000 draws, seed 0).

**Predictions (a).** Pooled 8B+14B: J1-J2 agreement at least 85% (kappa at least 0.6). On the J1-vs-AU disagreement rows J2 sides with J1 in at least 75% (the automatic check mostly misses correct answers that do not restate the whole reference). R defined on at least 50% of rows with R-J1 agreement at least 80% where defined. MAJ gaps within 4 points of the J1 gaps; the 14B MAJ interval stays above zero; the 8B MAJ interval includes zero. LoRA control: gap at least +50 under every grader.

**Locked rule (a).** For Qwen3-8B and for Qwen3-14B separately, the matched gap is *grader-robust* if the lower 95% bound is above 0 under J1, J2 and MAJ; *grader-dependent* if the lower bound is at or below 0 under J2 or MAJ; otherwise mixed. H-a is supported if both models are grader-robust, refuted if both are grader-dependent, mixed otherwise. The positive control must show a gap of at least +50 (interval above zero) under J2 and MAJ, else the new graders are called unreliable.

## (b) Number-swap accuracy

Set (swap_set.jsonl, sha256 25c7de0c98e8fe54e9abf4b903c0d64c33df574b1ececc1170a95c524b784e19, built by make_swap_set.py from the census files, no model output): for each generator with at least 2 qualifying regenerations (same count of numbers and, position by position, same integer-digit count as the original; same template: question and reference equal the original's after masking numbers, alphabetic runs of at most 2 letters and case), up to the first 10 by seed. The **swapped question** is the ORIGINAL question text with the regeneration's numbers substituted position by position; its **reference is the regeneration's reference** (a real generator output for the same template, so it is the answer for the swapped numbers). Tier S: the swapped text equals the regeneration's own text (certain). Tier V: the regeneration differs from the swap only by renamed variables (the swap's reference assumes that a variable renaming does not change the answer). 14 generators, 118 swapped questions (68 tier S, 50 tier V; 9 generators have tier-S swaps, 6 have tier-V swaps, one has both), plus the 50 tier-V regeneration texts. All 14 generators are in the study-05 matched set. This is **all** the generators for which a valid reference exists; the first design (swaps of every exp05 matched regeneration, 318 questions) was rejected because only 15 of 33 generators had a template-identical regeneration and wording changes beyond variable renames make the regeneration's reference unusable.

Models: Qwen3-8B, Qwen3-14B, Qwen3-8B+LoRA (the study-05 adapter), non-thinking, 2,048 tokens, temperature 0, one sample, study-05 prompt (solve05.py). Graders: J1, J2, R, MAJ as in (a); MAJ is primary, J1 only is the sensitivity.
Quantities per model (generator-level paired bootstrap as above, on the 14 generators): original accuracy (study-05 rows of those generators), swapped accuracy, study-05 matched accuracy on the same generators ("matched"), accuracy on the same-number regeneration (the tier-S swap is that regeneration; tier-V regeneration texts are solved separately), and the differences original-minus-swapped, swapped-minus-matched, swapped-minus-same-number-regeneration. Sensitivity: tier-S generators only.

**Predictions (b).** LoRA control: original-minus-swapped at least +60 with an interval above zero (so the test can detect instance memorisation) and swapped about equal to matched. Qwen3-8B and Qwen3-14B: original-minus-swapped between 0 and +20 with an interval including zero (only 14 generators, so the classification below will mostly be "mixed or underpowered"), swapped-minus-matched within +-8.

**Locked rule (b)** (equivalence margin 8 points, as study 05's P1), per model under MAJ on all 14 generators:
- *number/answer-recall pattern*: original-minus-swapped interval above 0 AND swapped-minus-matched interval includes 0 with point estimate within +-8;
- *wording/easiness pattern*: original-minus-swapped interval includes 0 with point estimate within +-8 AND swapped-minus-matched interval above 0;
- otherwise *mixed or underpowered*.
The test counts as informative only if the LoRA control has original-minus-swapped above zero. Caveat fixed now: original numbers are smaller (89% of originals have every number at most 10, against 71% of matched regenerations), so a recall pattern is also what number easiness would produce; a recall pattern is therefore at most "compatible with recall", never proof. No decision uses swaps whose reference is unverified.

## (c) Second reference models for the likelihood check (addendum A1)

Same swapped.jsonl (318 swaps, 45 originals; sha256 2c0db641944a821b1802b40a96ea31152ab9dfa0b087f80f8ae4e25c4a580e8d) and recall05b.py as A1, with two further models trained on the same pre-2019 WebText corpus as GPT-2 XL (no plausible exposure to a 2017 library of generators; this is a robustness check across model size, not an independent corpus): openai-community/gpt2-large and gpt2-medium. Statistic: M(model; ref) = D(model) - D(ref) for ref in GPT-2 XL, large, medium and their mean (analyze_c.py), 33 generators, same bootstrap.
**Predictions (c).** D(gpt2-large) and D(gpt2-medium) within 30% of D(gpt2-xl) (-26.35). M(Qwen3-14B-Base) includes zero against every reference; M(Qwen3-8B-Base) has a negative point estimate against every reference and an interval excluding zero against GPT-2 XL and large.
**Locked rule (c).** *Reference-robust* iff M(Qwen3-14B-Base) includes zero against all three single references AND M(Qwen3-8B-Base) has a negative point estimate against all three. Otherwise *reference-dependent*, and the study-05 statement that the likelihood evidence is largely shared by a model with no plausible exposure is withdrawn for the models concerned.

## Update rule for the study-05 overall call (decided now)

- **Upgrade to "evidence for recall (moderate)"** only if: (a) at least one of 8B/14B is grader-robust, AND (c) M for the base model of that size is below zero with an interval excluding zero against all three single references, AND (b) shows the recall pattern for that model with the LoRA control informative.
- **Downgrade to "evidence against recall"** if: (a) both models are grader-dependent (MAJ interval includes zero) AND (c) is reference-robust.
- **Otherwise the call stays "inconclusive"**, with whatever sub-results moved (stated in results.md).

## Compute and rules

Brando's own SNAP account (skampere3, B200s, shared GPUs: only free memory is used, util = (used+need)/total, no one else's job touched); no Cursor cloud, no new spending, no arXiv/SDR upload. Python, venv and HF cache in /dev/shm/brando9_mathnet06 (removed at the end). Software as study 05 (vLLM 0.35.0, PyTorch 2.14.0+cu130). Deviations (model substitutions, failed steps) are listed in results.md. Numbers are only those produced by the runs.

## Files

make_swap_set.py, swap_set.jsonl (b); grade_multi.py, rulegrade.py (a, b); solve05.py, grade.py, common.py, recall05b.py, swapped.jsonl (reused unchanged from study 05); analyze06.py (a, b), analyze_c.py (c); setup06_s3.sh, run06_s3.sh (drivers).
