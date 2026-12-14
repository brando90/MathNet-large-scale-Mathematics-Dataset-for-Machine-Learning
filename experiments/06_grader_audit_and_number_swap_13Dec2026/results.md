# Study 06: grader audit, number-swap accuracy, second reference model (results, 14 Dec 2026)

Protocol: PROTOCOL.md (commit 6a2c449, before any run). Run 13 Dec 23:51 - 14 Dec 00:31 PT on skampere3 (B200 GPUs shared with other users' jobs; only free memory was taken), Brando Miranda's SNAP account. Software as study 05 (vLLM 0.35.0). Harness: Brando's Grok Bot. Per-row outputs in out/; tables in tables06.md, c_tables.md; numbers in numbers06.json, c_numbers.json.

## Verdict in one paragraph

The study-05 overall call does **not** change: registered rule "confirmed" for H2, overall assessment **inconclusive**. Sub-results: (a) the matched accuracy gap is **not only a property of the Qwen judge**: a different-family LLM judge (phi-4) agrees with it on 88% of rows and gives positive gaps, smaller for Qwen3-14B (+10.8 [0.1, 22.1] against +17.9 under the Qwen judge) and about equal for Qwen3-8B (+10.1 [-0.0, 21.1]), but with lower bounds at zero; the rule-based and automatic checks (no judgement; the rule-based one defined on 26 generators) give intervals that include zero, and no human audit was done; by the locked rule Qwen3-14B is grader-robust and Qwen3-8B grader-dependent (J2 lower bound -0.012). (b) The number-swap test is **underpowered** (only 14 generators have a usable swap reference, 68 of the 118 swaps certain and 50 assuming a variable rename keeps the answer): original-minus-swapped +7.4 [-9.0, 26.3] (8B) and +9.1 [-7.4, 27.8] (14B), swapped-minus-matched +4.5 and -0.1, classification "mixed or underpowered"; the LoRA control behaves as a recall pattern (+83.1 [70.0, 94.0]), so the test is informative about strong memorisation only. (c) A second and third reference model (GPT-2 large, medium) reproduce the GPT-2 XL result: the likelihood signal is **reference-robust** (Qwen3-14B-Base M includes zero against all three; Qwen3-8B-Base M is negative against all three).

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
On the 447 J1-vs-AU disagreement rows where R has a verdict, R sides with J1 on 64.9% (the weakest agreement number). Predictions (a): J1-J2 agreement at least 85% (hit, 88.1%, kappa 0.76), J2 sides with J1 on at least 75% of J1-vs-AU disagreements (hit, 81.9%), R coverage at least 50% and agreement with J1 at least 80% (hit, 60.7%, 82.5%), MAJ within 4 points of J1 (hit: 8B 0.9, 14B 2.0), 14B MAJ interval above zero (hit), 8B MAJ interval includes zero (**missed**: +10.6 [0.3, 21.6], the lower bound is 0.3), LoRA gap at least +50 under every grader (hit).

## Sensitivity to the J2 verdict parser (amendment A1)

Counting every answer whose verdict word is not at the start as incorrect (first-word parse only, sens_first_only/) gives J2 lower bounds +4.4 (8B) and +8.6 (14B) and MAJ lower bounds -0.2 (8B) and +8.1 (14B): the labels are unchanged (8B grader-dependent via MAJ, 14B robust). Qwen3-8B's label thus depends on parser choice only in which grader fails it; Qwen3-14B's lower bound under J2 is +0.135 with the registered parser and +8.6 with the first-word parser. The 14B 'robust' label under the registered parser rests on a 0.135-point margin.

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
