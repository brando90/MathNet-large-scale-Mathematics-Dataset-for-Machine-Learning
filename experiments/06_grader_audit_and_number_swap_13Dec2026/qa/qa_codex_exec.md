# QA round 2 (study 06): codex exec (Brando's installed CLI, read-only sandbox) as second reviewer, 14 Dec 2026 ~00:55 PT

(output below includes the echoed prompt; the review is after the last 'tokens used' line)

Reading additional input from stdin...
OpenAI Codex v0.177.4
--------
workdir: /private/tmp/mn06
model: gpt-6.3-astra
provider: openai
approval: never
sandbox: read-only
reasoning effort: ultra
reasoning summaries: none
session id: 01a273b7-8afd-7090-b150-796b42c41666
--------
user
I'm Brando Miranda. Act as a tough but fair ICML reviewer of the new Study 06 of my MathNet paper (a pre-registered follow-up to Study 05). Be concrete and short; never invent numbers; use only the text below.

Check, in order:
1. Does the verdict follow from the pre-registered rules in PROTOCOL.md (grader-robust / grader-dependent, pattern rule for number swaps, reference-robust rule, and the update rule for the study-05 call)? Is the application mechanical and honest (note the 8B J2 lower bound is -0.012 and the 14B J2 bound is +0.135)? Is "overall call unchanged: inconclusive" justified?
2. Number consistency between results.md and the paper paragraph/table (list every mismatch exactly).
3. Is Amendment A1 (rerunning the second judge after 15% of verdicts were truncated at 8 tokens) handled honestly and in a way that does not bias the outcome? Any other deviation that should be flagged?
4. Overclaims, missing caveats (14 generators, tier-V reference assumption, GPT-2 variants share a corpus, no human audit), confusing wording.
5. Publishability now: arXiv preprint, ICML 2027 workshop, ICML main track; what blocks each.
End with: VERDICT_CONSISTENT: yes/no; NUMBER_MISMATCHES: <count>; TOP_3_FIXES: ...

=== PROTOCOL.md ===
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


=== results.md ===
# Study 06: grader audit, number-swap accuracy, second reference model (results, 14 Dec 2026)

Protocol: PROTOCOL.md (commit 6a2c449, before any run). Run 13 Dec 23:51 - 14 Dec 00:31 PT on skampere3 (B200 GPUs shared with other users' jobs; only free memory was taken), Brando Miranda's SNAP account. Software as study 05 (vLLM 0.35.0). Harness: Brando's Grok Bot. Per-row outputs in out/; tables in tables06.md, c_tables.md; numbers in numbers06.json, c_numbers.json.

## Verdict in one paragraph

The study-05 overall call does **not** change: registered rule "confirmed" for H2, overall assessment **inconclusive**. Sub-results: (a) the matched accuracy gap is **not an artefact of the Qwen judge**: a different-family LLM judge (phi-4) agrees with it on 88% of rows and gives gaps of the same size (Qwen3-14B +10.8 [0.1, 22.1], Qwen3-8B +10.1 [-0.0, 21.1]), but with the lower bounds sitting at zero, and the strictly rule-based and automatic checks (lower coverage, no judgement) give gaps whose intervals include zero; by the locked rule Qwen3-14B is grader-robust and Qwen3-8B grader-dependent (J2 lower bound -0.012). (b) The number-swap test is **underpowered** (only 14 generators have a valid swap reference): original-minus-swapped +7.4 [-9.0, 26.3] (8B) and +9.1 [-7.4, 27.8] (14B), swapped-minus-matched +4.5 and -0.1, classification "mixed or underpowered"; the LoRA control behaves as a recall pattern (+83.1 [70.0, 94.0]), so the test is informative about strong memorisation only. (c) A second and third reference model (GPT-2 large, medium) reproduce the GPT-2 XL result: the likelihood signal is **reference-robust** (Qwen3-14B-Base M includes zero against all three; Qwen3-8B-Base M is negative against all three).

## Deviations and amendments (all recorded)

1. **Amendment A1 (J2 verdict parsing).** The first J2 run (phi-4) used the study-05 cap of 8 new tokens; about 15% of phi-4's answers began "To determine ..." and were cut before a verdict, so they counted as incorrect. This was found by looking at the verdict strings, before any gap under the new grader was examined for the fix. Rerun of J2 on the same rows with up to 512 new tokens; verdict = the first CORRECT/INCORRECT if the answer starts with it, else the LAST standalone CORRECT/INCORRECT word, none = incorrect (parse counts: exp05 rows first 2,380 / last 262 / none 72 / no final answer so not sent 97, of 2,811; swap rows first 361 / last 81 / none 49 / not sent 13, of 504, the 14B swap answers having the most, 27 of 168). The **first-run J2 results are kept as superseded** (out06_first_j2_superseded/; gaps: 8B +15.6 [4.4, 26.7], 14B +19.6 [8.6, 31.2], MAJ 8B +9.8 [-0.2, 20.0]) and are not used. This is a change to the registered J2 procedure (generation length and parsing), made without seeing any registered-rule outcome of the rerun.
2. **GPU placement.** The 32B judge (J1, Qwen3-32B) on the swap rows failed once with an out-of-memory error at 00:15 (another job took the memory in the moment between our check and our allocation; nothing of theirs was affected), and was rerun with tensor parallelism 2 on GPUs 6 and 1; study 05 used one GPU. Greedy decoding of a one-word verdict; any effect would be numerical only. Memory margins for phi-4 were lowered from 20 to 12 GB free (run06_s3.sh as run is in code_as_run/, the registered version is in commit 6a2c449).
3. The registered analysis script was extended once (analyze06.py reads the rerun J2 verdicts of the swap rows from a separate file); no statistic changed.

## (a) Grader audit

Graders: J1 Qwen3-32B (study 05), J2 phi-4 (Microsoft, not Qwen), R strict rule-based extractor (defined on 569 of 937 rows per model = 60.7%; symbolic references and references without an answer number abstain), AU study-01 number check, MAJ majority of (J1, J2, R), AND = J1 and J2.

Pooled over Qwen3-8B and Qwen3-14B (rows with a verdict from both):

| Pair | n | agreement | kappa |
| --- | --- | --- | --- |
| J1 vs J2 | 1,874 | 88.1% | 0.76 |
| J1 vs R | 1,138 | 82.5% | 0.64 |
| J2 vs R | 1,138 | 86.6% | 0.72 |
| J1 vs AU | 1,592 | 61.9% | 0.27 |
| J2 vs AU | 1,592 | 63.3% | 0.31 |

The 607 rows where J1 and AU disagree (533 J1 correct / AU not, 74 the reverse): J2 sides with J1 on 497 (81.9%) and with AU on 110; R (defined on 447 of them) sides with J1 on 290 (64.9%) and with AU on 157; MAJ sides with J1 on 530 (87.3%). So the automatic check's low agreement comes mostly from missed correct answers (final lines that do not restate the whole reference), as predicted; a different-family judge and a rule-based extractor both side with the Qwen judge on most of them.

Matched gap, original minus matched, points [95% generator bootstrap] (45 generators; gap vs unmatched in tables06.md):

| Model | J1 (study 05) | J2 | R (26 generators with a defined verdict) | AU | MAJ | AND |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3-8B | +11.5 [1.4, 22.3] | +10.1 [-0.0, 21.1] | +0.8 [-9.6, 9.7] | +8.3 [-3.8, 19.7] | +10.6 [0.3, 21.6] | +10.3 [-0.2, 20.8] |
| Qwen3-14B | +17.9 [6.5, 29.7] | +10.8 [0.1, 22.1] | +11.3 [-2.4, 24.5] | +9.6 [-3.8, 23.3] | +15.9 [5.3, 26.9] | +16.7 [5.7, 28.5] |
| Qwen3-8B + LoRA | +81.7 [72.7, 89.3] | +73.2 [61.2, 83.8] | +67.9 [51.2, 83.2] | +63.2 [50.4, 75.3] | +81.0 [72.4, 88.8] | +77.8 [66.1, 87.8] |

Locked rule: Qwen3-14B **grader-robust** (lower bounds J1 +6.5, J2 +0.1, MAJ +5.3, all above 0; J2's margin is 0.135). Qwen3-8B **grader-dependent** by the mechanical rule (J2 lower bound -0.012, MAJ +0.3, J1 +1.4; the AND bound is -0.2). H-a: mixed. The positive control passes (at least +50 under J2 and MAJ). Reading: both gaps are positive and similar in size under two independent LLM judges; the 8B interval touches zero under one of them; the two graders without judgement (AU, and R on the 26 generators where it has a verdict) have intervals that include zero, with R/AU gaps of the same sign for 14B (+9.6 to +11.3) and about zero for 8B under R. The grader dependence flagged in study 05 is therefore **real but partial**: it applies to Qwen3-8B and to the rule-based checks, not to Qwen3-14B under the two LLM judges.
Predictions (a): J1-J2 agreement at least 85% (hit, 88.1%, kappa 0.76), J2 sides with J1 on at least 75% of J1-vs-AU disagreements (hit, 81.9%), R coverage at least 50% and agreement with J1 at least 80% (hit, 60.7%, 82.5%), MAJ within 4 points of J1 (hit: 8B 0.9, 14B 2.0), 14B MAJ interval above zero (hit), 8B MAJ interval includes zero (**missed**: +10.6 [0.3, 21.6], the lower bound is 0.3), LoRA gap at least +50 under every grader (hit).

## (b) Number-swap accuracy (14 generators, 118 swapped questions)

Only 14 generators (of 98, 45 in the matched set) have regenerations that are the same template as their original, digit-matched, so that a swapped question has a certain reference; 9 have tier-S swaps (the swap text equals a real regeneration), 6 tier-V (renamed variables), one both. Accuracy under MAJ, original rows of those 14 generators from study 05:

| Model | Original | Swapped | Matched (study 05, same generators) | Original - swapped | Swapped - matched | Pattern (locked rule) |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen3-8B | 11/14 | 84/118 | 92/138 | +7.4 [-9.0, 26.3] | +4.5 [-2.9, 13.6] | mixed or underpowered |
| Qwen3-14B | 11/14 | 82/118 | 96/138 | +9.1 [-7.4, 27.8] | -0.1 [-6.9, 8.6] | mixed or underpowered |
| Qwen3-8B + LoRA | 14/14 | 20/118 | 15/138 | +83.1 [70.0, 94.0] | +6.1 [-0.0, 16.2] | number/answer recall pattern |

(Originals are 14 items, one per generator, so the "original" cells are counts of generators.) The positive control is informative (original minus swapped above zero by 83 points, and the LoRA model's swapped accuracy equals its matched accuracy within 8 points): the test detects strong instance memorisation. For the pretrained models the point estimates have the sign of a recall-or-easiness pattern (original above swapped by 7 to 9 points, swapped about equal to matched), but the intervals include zero and the test cannot separate the readings; as registered, original numbers being smaller makes a recall pattern equally compatible with number easiness. On the 9 generators with tier-S swaps only (swap text identical to a real regeneration, identical wording to the original except numbers), original minus swapped is **-3.8 [-19.7, 6.4]** (8B) and **-1.2 [-16.7, 10.0]** (14B): with the original's wording and other numbers there is no accuracy advantage of the original on those generators, so the +7 to +9 under all tiers comes from the tier-V generators. J1-only sensitivity: 8B +6.2 [-12.9, 26.2], 14B +10.4 [-8.4, 30.3]. Same-number regeneration vs swapped differs by at most 0.8 points.
Predictions (b): LoRA original-minus-swapped at least +60 (hit) and swapped about equal to matched (hit, +6.1); 8B and 14B original-minus-swapped between 0 and +20 with an interval including zero (hit both), swapped-minus-matched within 8 (hit both). H-b is **not decided** by this experiment.

## (c) Second reference models for the likelihood check (33 generators)

D = original minus number-swapped total NLL (nats per question): GPT-2 XL -26.35 [-44.03, -12.75], GPT-2 large -27.11 [-45.47, -13.06], GPT-2 medium -26.32 [-44.32, -12.70] (all within 30% of each other; hit). M = D(model) - D(reference):

| Model | M vs GPT-2 XL | M vs GPT-2 large | M vs GPT-2 medium |
| --- | --- | --- | --- |
| Qwen3-14B-Base | +0.63 [-1.61, +3.62] | +1.39 [-1.11, +4.96] | +0.60 [-1.61, +3.79] |
| Qwen3-8B-Base | -5.58 [-8.24, -3.06] | -4.82 [-7.43, -2.52] | -5.60 [-8.35, -3.09] |
| Qwen3-8B | -1.95 [-3.62, -0.04] | -1.19 [-3.22, +1.17] | -1.98 [-3.80, +0.10] |
| Qwen3-0.6B-Base | +0.00 [-1.43, +1.82] | +0.76 [-1.09, +2.81] | -0.03 [-1.53, +1.65] |
| Qwen3-8B + LoRA (control) | -30.03 [-35.38, -24.74] | -29.27 [-34.61, -24.07] | -30.06 [-35.69, -24.64] |

Locked rule: **reference-robust** (14B-Base includes zero against all three; 8B-Base negative against all three, interval excluding zero against each). Predictions (c): all hit. Limitation fixed in the protocol: GPT-2 large and medium share the corpus of GPT-2 XL, so this is a robustness check across model size, not an independent corpus; no available reference model is guaranteed free of exposure.

## Effect on the study-05 call

Update rule (decided in the protocol): upgrade needs a grader-robust model whose base model also shows M below zero against every reference and a recall pattern in (b): Qwen3-14B is grader-robust but its base model has M including zero, and (b) shows no pattern, so no upgrade. Downgrade needs both models grader-dependent and (c) reference-robust: Qwen3-14B is grader-robust, so no downgrade. **The overall call stays inconclusive.** What moved: (1) "the gap depends on the grader" is softened to "depends on the grader for Qwen3-8B (lower bound at zero under J2) and for the rule-based checks; Qwen3-14B's gap holds under two LLM judges"; (2) the likelihood leg is more firmly attributed to number naturalness (three references) with a small remaining signal for Qwen3-8B-Base only (and not for Qwen3-14B-Base, the model with the larger accuracy gap); (3) the swap test could not discriminate recall from number/wording easiness with 14 generators.
No hand audit of the judge disagreements was done by a human; J2 and R are the independent substitutes. No closed frontier model was run.


=== paper text (follow-up paragraph, table, reading paragraph, abstract tail) ===
\paragraph{Follow-up: a second grader, swapped accuracy and more references (study 06).} A second pre-registered study (protocol committed before any run; \texttt{experiments/06\_grader\_audit\_and\_number\_swap\_13Dec2026/}) checked the three weak points. \emph{Grader.} Every study-05 row was regraded by a different-family judge (phi-4, same prompt) and by a strict rule-based answer extractor (defined on 61\% of rows). The two LLM judges agree on 88.1\% of rows ($\kappa=0.76$); on the 607 rows where the Qwen judge and the automatic check disagree, phi-4 sides with the Qwen judge on 81.9\%. Matched gaps under phi-4 are $+$10.1 [$-$0.0, 21.1] (Qwen3-8B) and $+$10.8 [0.1, 22.1] (Qwen3-14B); under the majority of the three graders $+$10.6 [0.3, 21.6] and $+$15.9 [5.3, 26.9]. By the locked rule Qwen3-14B is grader-robust and Qwen3-8B is grader-dependent (lower bound $-$0.01 under phi-4); the automatic check and the rule-based check, which have no judgement, give intervals that include zero (Table~\ref{tab:study06}). The first run of the second judge truncated 15\% of its verdicts and was redone with a longer generation limit (amendment recorded; the superseded results are in the repository). \emph{Swapped accuracy.} Only 14 generators have a regeneration of the same template, so only 118 swapped questions have a certain reference. Original minus swapped accuracy is $+$7.4 [$-$9.0, 26.3] (Qwen3-8B) and $+$9.1 [$-$7.4, 27.8] (Qwen3-14B), swapped minus matched $+$4.5 and $-$0.1: the test cannot separate recall from easiness, although it detects the fine-tuned control ($+$83.1 [70.0, 94.0]). \emph{References.} Against GPT-2 large and GPT-2 medium (same corpus as GPT-2 XL) the specific-number signal is again null for Qwen3-14B-Base (interval includes zero against all three) and negative for Qwen3-8B-Base ($-$4.8 to $-$5.6). The registered update rule leaves the overall call unchanged.

\begin{table}[t]
\caption{Study 06 (\texttt{results.md}). Matched gap (original minus matched regenerations, points, generator-level bootstrap 95\%) under each grader; swapped accuracy on the 14 generators with a valid swap (majority grader).}
\label{tab:study06}
\centering\small
\resizebox{\columnwidth}{!}{%
\begin{tabular}{lcc}
\toprule
 & Qwen3-8B & Qwen3-14B \\
\midrule
Gap, Qwen3-32B judge & 11.5 [1.4, 22.3] & 17.9 [6.5, 29.7] \\
Gap, phi-4 judge & 10.1 [$-$0.0, 21.1] & 10.8 [0.1, 22.1] \\
Gap, majority of three & 10.6 [0.3, 21.6] & 15.9 [5.3, 26.9] \\
Gap, rule-based (26 generators) & 0.8 [$-$9.6, 9.7] & 11.3 [$-$2.4, 24.5] \\
Gap, automatic check & 8.3 [$-$3.8, 19.7] & 9.6 [$-$3.8, 23.3] \\
Original minus swapped (14 gen.) & 7.4 [$-$9.0, 26.3] & 9.1 [$-$7.4, 27.8] \\
Swapped minus matched (14 gen.) & 4.5 [$-$2.9, 13.6] & $-$0.1 [$-$6.9, 8.6] \\
\bottomrule
\end{tabular}}
\end{table}

\paragraph{Reading.} The regeneration gap detects heavy deliberate contamination (10 epochs of fine-tuning on the originals); its power for light exposure is not measured. In pretrained Qwen3 models gaps of 11.5 and 17.9 points survive number matching, and the registered rule returns ``confirmed'', but the likelihood evidence is largely shared by a reference model with no plausible exposure (only Qwen3-8B keeps a small specific-number signal), there is no verbatim recall, and the gap is partly grader-dependent (Qwen3-14B's holds under two LLM judges, Qwen3-8B's does not, and the judgement-free checks include zero). A second grader, a swapped-accuracy test and two more reference models (study 06) did not change this reading. We read the result as inconclusive about recall and recommend pairing any regeneration gap with a reference-adjusted recall test.
\paragraph{Reading.} The regeneration gap detects heavy deliberate contamination (10 epochs of fine-tuning on the originals); its power for light exposure is not measured. In pretrained Qwen3 models gaps of 11.5 and 17.9 points survive number matching, and the registered rule returns ``confirmed'', but the likelihood evidence is largely shared by a reference model with no plausible exposure (only Qwen3-8B keeps a small specific-number signal), there is no verbatim recall, and the gap is partly grader-dependent (Qwen3-14B's holds under two LLM judges, Qwen3-8B's does not, and the judgement-free checks include zero). A second grader, a swapped-accuracy test and two more reference models (study 06) did not change this reading. We read the result as inconclusive about recall and recommend pairing any regeneration gap with a reference-adjusted recall test.
\begin{abstract}
MathNet is a 2017 library of 128 program generators of textbook mathematics and physics problems: each generator states an original problem and is designed to regenerate it with new names, symbols, numbers and wording, recomputing the answer. We found no recorded evaluation scores in the available 2017 materials, so we reconstruct the character-level question-to-answer task on a newly generated dataset and implement the 2017 architecture on it. Of the 128 generators, 98 produce an original instance and at least 100 distinct regenerations under our census procedure. The all-subject character-model configurations (a gated recurrent unit (GRU) rebuilt from the 2017 code, a GRU with attention and two character-level Transformers) train on 81 generators and reach at most 2.9\% exact match and 27.6\% skeleton match on unseen regenerations; on the 17 held-out generators exact match and skeleton match are zero in Study 03. The two Transformers have lower mean exact match and skeleton match than the GRU with attention under these training configurations. Adding 100 copies of each seen generator's original instance raises original-instance exact match from 1.2\% to 91.8\%, while regeneration exact match changes from 0.7\% to 0.8\%, so repeated exposure can produce an original-minus-regeneration gap. Five pretrained open-weight language models score higher on originals than on regenerations by 11 to 27 percentage points, but originals use smaller numbers, the three Qwen thinking models are cut at the token limit less often on originals, and the reference answers were not audited; we do not read the gap as recall. A pre-registered follow-up with number-matched regenerations, likelihood tests and a fine-tuned positive control detects heavy deliberate contamination (an 81.7-point gap) and still finds 11.5- and 17.9-point gaps for Qwen3-8B and Qwen3-14B with lower likelihood for originals, which meets our registered criterion for recall; a post-hoc reference-model check, replicated with two further references, finds the likelihood evidence largely shared by a model with no plausible exposure, a second-family grader keeps the Qwen3-14B gap but not clearly the Qwen3-8B gap, no pretrained model continues an original verbatim, and we read recall in these models as inconclusive. Protocols were committed before results, with amendments listed, and code and aggregate results are public.
\end{abstract}
2026-12-14T08:42:19.322044Z  WARN codex_mcp_startup: MCP server unavailable server_name="eight-sleep" reason="startup still pending; omitted from this turn"
2026-12-14T08:42:19.322098Z  WARN codex_mcp_startup: MCP server unavailable server_name="pipedream" reason="startup still pending; omitted from this turn"
hook: SessionStart
hook: SessionStart Completed
codex
I’ll check the locked rules against the unrounded bounds, then compare the paper with `results.md`. I’ll use only the supplied text and flag anything it can’t establish.
2026-12-14T08:42:33.452116Z  WARN codex_mcp_startup: MCP server unavailable server_name="pipedream" reason="startup still pending; omitted from this turn"
2026-12-14T08:42:33.454986Z  WARN codex_mcp_startup: MCP server unavailable server_name="eight-sleep" reason="startup still pending; omitted from this turn"
codex
**Overall assessment: The registered verdict is correct. The interpretation is occasionally stronger than the evidence.** Study 06 strengthens the paper's credibility precisely because it preserves an inconclusive result despite several favorable findings.

### 1. Pre-registered verdict — PASS

| Rule | Mechanical application | Verdict |
|---|---|---|
| 8B grader robustness | Lower bounds +1.4, −0.012, +0.3 | Grader-dependent |
| 14B grader robustness | Lower bounds +6.5, +0.135, +5.3 | Grader-robust |
| H-a | One robust, one dependent | Mixed |
| Number swaps | Both models' two contrast intervals include zero | Mixed or underpowered |
| LoRA control | Passes both grader and swap requirements | Informative |
| Reference robustness | 14B-Base includes zero against all three. 8B-Base is negative against all three | Reference-robust |

The application is mechanical and honest. Treating −0.012 and +0.135 differently is required by registration, although scientifically the distinction is fragile.

**Overall call unchanged: inconclusive is justified.** Neither model satisfies the upgrade conjunction. The downgrade fails because 14B is grader-robust. Study 05's registered H2 confirmation remains distinct from the overall interpretation.

### 2. Number consistency — PASS

**Zero numerical mismatches.** All 14 table estimates and their intervals match `results.md`. The paragraph and overlapping abstract numbers also agree after rounding, including −0.012 → −0.01/−0.0, +0.135 → +0.1 and 60.7% → 61%.

There are substantive labeling and interpretation errors below.

### 3. Amendment A1 — Acceptable, with reservations

The amendment is transparently disclosed, motivated by genuine truncation, reportedly decided before examining the relevant gaps, and preserves the superseded results. Both rerun J2 gaps became smaller. I see no evidence of favorable outcome selection.

**Absence of bias remains unestablished.** The new last-verdict parser can misclassify explanatory responses. Moreover, 72 Study 05 responses and 49 swap responses still lacked parseable verdicts, including 27/168 for 14B swaps. Report failures by condition and rerun the analysis under alternative handling.

Other issues:

- GPU placement, memory margins and analysis-loader changes are disclosed adequately.
- Explain why AU comparisons cover 1,592 of 1,874 rows given the registered missing-answer policy.
- The supplied results omit the registered mean-reference comparison and full same-number-regeneration contrasts.

### 4. Overclaims and wording

| Problem | Required correction |
|---|---|
| “Not an artefact of the Qwen judge” | Agreement between judges cannot establish correctness. No human disagreement audit was performed. |
| “118 ... certain reference” | Only 68 tier-S swaps have certain template identity. The 50 tier-V swaps assume renaming invariance. |
| Swap interpretation | Emphasize 14 selected generators and report the tier-S reversal (−3.8, −1.2). Wide intervals establish neither equivalence nor absence of an advantage. |
| “No plausible exposure” | All GPT-2 sizes share WebText. The stated dates do not exclude exposure to a 2017 library. |
| “Only Qwen3-8B keeps” | Specify **Qwen3-8B-Base**. Ordinary 8B includes zero against two references. |
| Abstract's “lower likelihood for originals” | Check the direction. Negative original-minus-swapped NLL means **higher** original likelihood. Specify the comparator if referring to another test. |
| “Every study-05 row was regraded” | 97 were never sent to J2. State the default scoring convention. |

Delete the duplicated `Reading` paragraph. Report both exact J2 lower bounds in the paper.

### 5. Publishability

- **arXiv — Yes, after textual corrections.** Fix the likelihood direction, model identity, reference certainty and duplicated paragraph.
- **ICML 2027 workshop — Weak accept.** A credible negative-result and evaluation-methodology contribution. Add parser sensitivity and tier-S results prominently.
- **ICML main track — Weak reject.** The central recall question remains poorly identified. The strongest improvements would be a blinded human audit, substantially broader validated swaps controlling numerical difficulty, and an independently trained reference family.

The inconclusive outcome itself is publishable. The main weakness is insufficient validation of the instruments used to reach it.

VERDICT_CONSISTENT: yes; NUMBER_MISMATCHES: 0; TOP_3_FIXES: correct likelihood direction and model labels; validate grader parsing with a blinded human audit; disclose tier-V assumptions and tier-S reversal prominently.
tokens used
21,396
**Overall assessment: The registered verdict is correct. The interpretation is occasionally stronger than the evidence.** Study 06 strengthens the paper's credibility precisely because it preserves an inconclusive result despite several favorable findings.

### 1. Pre-registered verdict — PASS

| Rule | Mechanical application | Verdict |
|---|---|---|
| 8B grader robustness | Lower bounds +1.4, −0.012, +0.3 | Grader-dependent |
| 14B grader robustness | Lower bounds +6.5, +0.135, +5.3 | Grader-robust |
| H-a | One robust, one dependent | Mixed |
| Number swaps | Both models' two contrast intervals include zero | Mixed or underpowered |
| LoRA control | Passes both grader and swap requirements | Informative |
| Reference robustness | 14B-Base includes zero against all three. 8B-Base is negative against all three | Reference-robust |

The application is mechanical and honest. Treating −0.012 and +0.135 differently is required by registration, although scientifically the distinction is fragile.

**Overall call unchanged: inconclusive is justified.** Neither model satisfies the upgrade conjunction. The downgrade fails because 14B is grader-robust. Study 05's registered H2 confirmation remains distinct from the overall interpretation.

### 2. Number consistency — PASS

**Zero numerical mismatches.** All 14 table estimates and their intervals match `results.md`. The paragraph and overlapping abstract numbers also agree after rounding, including −0.012 → −0.01/−0.0, +0.135 → +0.1 and 60.7% → 61%.

There are substantive labeling and interpretation errors below.

### 3. Amendment A1 — Acceptable, with reservations

The amendment is transparently disclosed, motivated by genuine truncation, reportedly decided before examining the relevant gaps, and preserves the superseded results. Both rerun J2 gaps became smaller. I see no evidence of favorable outcome selection.

**Absence of bias remains unestablished.** The new last-verdict parser can misclassify explanatory responses. Moreover, 72 Study 05 responses and 49 swap responses still lacked parseable verdicts, including 27/168 for 14B swaps. Report failures by condition and rerun the analysis under alternative handling.

Other issues:

- GPU placement, memory margins and analysis-loader changes are disclosed adequately.
- Explain why AU comparisons cover 1,592 of 1,874 rows given the registered missing-answer policy.
- The supplied results omit the registered mean-reference comparison and full same-number-regeneration contrasts.

### 4. Overclaims and wording

| Problem | Required correction |
|---|---|
| “Not an artefact of the Qwen judge” | Agreement between judges cannot establish correctness. No human disagreement audit was performed. |
| “118 ... certain reference” | Only 68 tier-S swaps have certain template identity. The 50 tier-V swaps assume renaming invariance. |
| Swap interpretation | Emphasize 14 selected generators and report the tier-S reversal (−3.8, −1.2). Wide intervals establish neither equivalence nor absence of an advantage. |
| “No plausible exposure” | All GPT-2 sizes share WebText. The stated dates do not exclude exposure to a 2017 library. |
| “Only Qwen3-8B keeps” | Specify **Qwen3-8B-Base**. Ordinary 8B includes zero against two references. |
| Abstract's “lower likelihood for originals” | Check the direction. Negative original-minus-swapped NLL means **higher** original likelihood. Specify the comparator if referring to another test. |
| “Every study-05 row was regraded” | 97 were never sent to J2. State the default scoring convention. |

Delete the duplicated `Reading` paragraph. Report both exact J2 lower bounds in the paper.

### 5. Publishability

- **arXiv — Yes, after textual corrections.** Fix the likelihood direction, model identity, reference certainty and duplicated paragraph.
- **ICML 2027 workshop — Weak accept.** A credible negative-result and evaluation-methodology contribution. Add parser sensitivity and tier-S results prominently.
- **ICML main track — Weak reject.** The central recall question remains poorly identified. The strongest improvements would be a blinded human audit, substantially broader validated swaps controlling numerical difficulty, and an independently trained reference family.

The inconclusive outcome itself is publishable. The main weakness is insufficient validation of the instruments used to reach it.

VERDICT_CONSISTENT: yes; NUMBER_MISMATCHES: 0; TOP_3_FIXES: correct likelihood direction and model labels; validate grader parsing with a blinded human audit; disclose tier-V assumptions and tier-S reversal prominently.
