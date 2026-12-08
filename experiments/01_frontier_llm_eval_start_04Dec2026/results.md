# Results: open-weight language models on MathNet originals and regenerations (study 01, protocol v2)

Run 7 Dec 2026 by ub9sc (Brando Miranda's assistant). Harness: Claude Code (Sonnet 5.5) wrote and ran the code. Answers: vLLM on NVIDIA A100 80 GB GPUs of skampere1, temperature 0, one sample, no internet. Primary grader: Qwen3-32B (local, no thinking). Second grader: Codex CLI, gpt-6-astra at ultra reasoning effort (Vals account), on a 100-row sample per model. Protocol: `PROTOCOL.md` (4 Dec) and `PROTOCOL_v2_07Dec2026.md` (locked in `1929555` before any answer); `AMENDMENT_v2_1_07Dec2026.md` records one grading bug fixed after the first grading run (answer extraction): the numbers below are v2.1, the first run is kept in `v2_0_superseded/` and is not used. Numbers are printed by `summarize.py` (`numbers.json`, `tables.md`), `posthoc.py` (`posthoc.json`, `posthoc.md`) and `truncation_by_kind.py` (`truncation_by_kind.md`) from the graded files; the graded files themselves (about 23 MB each) are on skampere1 and not committed (the question set is regenerable with `make_problems.py`).

**Scope.** Five open-weight models only. **No closed frontier model (GPT, Claude, Gemini) was run; the frontier cells are `not run`.** Nothing here is a frontier result.

## Bottom line

- **Every model scores higher on the original problems than on regenerations (+11 to +27 points, every 95% interval excludes zero), but this is not evidence that the models saw the originals.** Three things may explain part of it (not separated here). (1) The originals use small numbers: 81% have every number at most 10 in absolute value, against 26% of regenerations. (2) The thinking models were cut at the 8,192-token limit far more often on regenerations (Qwen3-8B 594/980, Qwen3-14B 464/980, Qwen3.6-27B 772/980) than on originals (28, 18 and 59 of 98), and a cut answer without a usable final-answer extract counts as wrong. (3) Among answered rows only, the gap of the three Qwen models is -0.0 to +8.5 points and its interval includes zero for all three (post hoc).
- With the number-size control (numbers at most 10; 30 originals, 251 regenerations; post hoc) the gap is -5.8 to +18.7 points. The interval excludes zero only for Qwen3-14B (3.3 to 34.8) and Qwen3-8B (3.9 to 33.1), two of the three models with the most cut answers (Qwen3.6-27B has the most, 831, but its interval includes zero); gpt-oss-120b, Llama-3.1-8B-Instruct and Qwen3.6-27B include zero. The protocol says a gap counts as recall only if its interval excludes zero and it is not otherwise interpreted; the truncation and number-size explanations are not ruled out, so **we make no recall claim**.
- gpt-oss-120b is best on regenerations (64.2%, 629 of 980) and almost always answers (7 of 1,078 without a usable extract, 4 cut). The other four models are limited by the token cap and by format: their regeneration scores (19.3 to 34.0%) are measured under the token cap and format rule, which cost the thinking models many cut answers; they are not capability estimates.
- The second grader (Codex gpt-6-astra, ultra effort) agrees with the Qwen3-32B judge on 88 to 98 of 100 rows per model (Cohen's kappa 0.64 to 0.86). It marks more rows correct than the primary judge for four of five models (29 rows against 11 the other way over 500), so the second grader's scores are higher on balance (a grading difference, not a ground truth).
- An earlier grading run (v2.0) had an answer-extraction bug and produced different numbers (for example gpt-oss-120b 62.3% and Qwen3-14B 26.6% on regenerations). It was found by the second grader before these files were committed and is superseded (see the amendment); the Army tab line and a message to Brando on Dec 7 carried the v2.0 numbers for a few hours and are corrected.

## Table (primary grader Qwen3-32B, v2.1)

Accuracy in percent with Wilson 95% intervals; gap = original minus regeneration in points with a generator-level paired bootstrap interval (2,000 draws). Originals: 98 (one per usable generator); regenerations: 980 (ten per generator, seeds with s mod 10 = 0). "Extract" counts answers with a usable final-answer extract (a `Final answer` label matched without regard to case, optional colon, possibly several lines; others count as wrong); "cut" counts answers stopped by the token limit (8,192 for gpt-oss-120b and the Qwen models, 2,048 for Llama-3.1-8B-Instruct).

| Model | Original (k/n) | Regenerations (k/n) | Gap, points [95%] | Usable extract | Cut at token limit |
| --- | --- | --- | --- | ---: | ---: |
| openai/gpt-oss-120b | 75.5 [66.1, 83.0] (74/98) | 64.2 [61.1, 67.1] (629/980) | 11.3 [3.9, 18.4] | 1071/1078 | 4 |
| meta-llama/Llama-3.1-8B-Instruct | 33.7 [25.1, 43.5] (33/98) | 20.5 [18.1, 23.2] (201/980) | 13.2 [5.4, 21.3] | 924/1078 | 144 |
| Qwen/Qwen3.6-27B | 37.8 [28.8, 47.6] (37/98) | 19.3 [16.9, 21.9] (189/980) | 18.5 [11.1, 26.4] | 247/1078 | 831 |
| Qwen/Qwen3-14B | 60.2 [50.3, 69.3] (59/98) | 34.0 [31.1, 37.0] (333/980) | 26.2 [17.3, 36.0] | 539/1078 | 482 |
| Qwen/Qwen3-8B | 52.0 [42.3, 61.7] (51/98) | 24.9 [22.3, 27.7] (244/980) | 27.1 [17.1, 36.7] | 412/1078 | 622 |

## Post-hoc analyses (not in the protocol; labelled as such)

Written after the first grading run, to check what the gap means. `posthoc.md` and `truncation_by_kind.md` have the full tables.
**Answered rows only, by kind** (final-answer line present; the gap is computed on the generators answered in both conditions, so the denominators differ from the counts here: see `posthoc_counts.md` for answered-and-paired counts)
**Answered rows only** (final-answer line present)

| Model | Answered original | Answered regenerations | Gap among answered, points [95%] |
| --- | --- | --- | --- |
| openai/gpt-oss-120b | 75.5 [66.1, 83.0] (74/98) | 64.6 [61.6, 67.6] (629/973) | 10.9 [3.4, 18.0] |
| meta-llama/Llama-3.1-8B-Instruct | 40.2 [30.3, 51.1] (33/82) | 23.9 [21.1, 26.9] (201/842) | 13.2 [3.4, 23.0] |
| Qwen/Qwen3.6-27B | 94.9 [83.1, 98.6] (37/39) | 90.9 [86.2, 94.1] (189/208) | -0.0 [-9.3, 6.6] |
| Qwen/Qwen3-14B | 80.8 [70.3, 88.2] (59/73) | 71.5 [67.2, 75.4] (333/466) | 3.7 [-8.1, 15.3] |
| Qwen/Qwen3-8B | 81.0 [69.6, 88.8] (51/63) | 69.9 [64.9, 74.5] (244/349) | 8.5 [-4.0, 21.5] |

**Number-size control** (rows whose question numbers are all at most T in absolute value; originals vs regenerations)

| Model | T | Original k/n | Regenerations k/n | Gap, points [95%] | Generators |
| --- | ---: | --- | --- | --- | ---: |
| openai/gpt-oss-120b | 10 | 30 | 251 | 9.2 [-2.1, 20.7] | 30 |
| openai/gpt-oss-120b | 20 | 32 | 256 | 8.2 [-3.7, 20.8] | 32 |
| meta-llama/Llama-3.1-8B-Instruct | 10 | 30 | 251 | -5.8 [-19.0, 7.1] | 30 |
| meta-llama/Llama-3.1-8B-Instruct | 20 | 32 | 256 | -6.6 [-19.1, 6.2] | 32 |
| Qwen/Qwen3.6-27B | 10 | 30 | 251 | 9.6 [-1.0, 20.9] | 30 |
| Qwen/Qwen3.6-27B | 20 | 32 | 256 | 7.8 [-2.0, 19.1] | 32 |
| Qwen/Qwen3-14B | 10 | 30 | 251 | 18.7 [3.3, 34.8] | 30 |
| Qwen/Qwen3-14B | 20 | 32 | 256 | 15.6 [0.5, 31.2] | 32 |
| Qwen/Qwen3-8B | 10 | 30 | 251 | 18.1 [3.9, 33.1] | 30 |
| Qwen/Qwen3-8B | 20 | 32 | 256 | 16.0 [1.6, 30.4] | 32 |

Share of questions whose numbers are all at most 10 in absolute value: originals 81%, regenerations 26%; at most 20: originals 82%, regenerations 26%.

**Cut and final-line rates by kind**

| Model | Cut, originals | Cut, regenerations | Usable extract, originals | Usable extract, regenerations |
| --- | ---: | ---: | ---: | ---: |
| openai/gpt-oss-120b | 0/98 | 4/980 | 98/98 | 973/980 |
| meta-llama/Llama-3.1-8B-Instruct | 15/98 | 129/980 | 82/98 | 842/980 |
| Qwen/Qwen3.6-27B | 59/98 | 772/980 | 39/98 | 208/980 |
| Qwen/Qwen3-14B | 18/98 | 464/980 | 73/98 | 466/980 |
| Qwen/Qwen3-8B | 28/98 | 594/980 | 63/98 | 349/980 |

## Predictions (from `PROTOCOL_v2_07Dec2026.md`)

| Prediction | Outcome |
| --- | --- |
| P1: regeneration accuracy 30 to 85% for the 8B to 27B models; simple generators easier than multi-step ones | Mostly missed: Qwen3-8B 24.9, Llama-3.1-8B 20.5, Qwen3.6-27B 19.3 (a floor, 772 of 980 answers cut) missed; Qwen3-14B 34.0 hit. The simple versus multi-step comparison was not run (no complexity labels exist). |
| P2: gap within +-8 points for every model | Missed: +11.3 to +27.1. |
| P3: gpt-oss-120b best on regenerations | Hit: 64.2%, next best 34.0%. |

## Deviations and caveats

- **Grading bug fixed after the first run (v2.1)**: see `AMENDMENT_v2_1_07Dec2026.md`.
- **Qwen3-14B replaced Qwen3.5-9B**: the Qwen3.5-9B weights were not in the offline cache.
- vLLM's FlashInfer sampler was switched off (its JIT build failed); decoding is temperature 0 (greedy) either way.
- **Truncation**: thinking models were capped at 8,192 tokens and a cut answer counts as wrong, so their scores are measured under the cap, the cut rate differs between originals and regenerations, and the ranking cannot be attributed to reasoning capability alone.
- Primary grader Qwen3-32B is a local open model. The re-read covers 100 randomly chosen answered rows per model (seed 0, rows with a final line), not all rows; unanswered rows are wrong by rule and were not re-graded. The second grader flagged `extraction_ok = false` on 1, 11, 0, 8 and 10 of 100 rows (gpt-oss-120b, Llama-3.1-8B, Qwen3.6-27B, Qwen3-14B, Qwen3-8B), i.e. the extracted line was not the model's actual answer, and left notes on rows where the reference answer or wording looks ambiguous (the 2017 generators sometimes print an answer in a form the question does not ask for); it graded those against the reference as told.
- The automatic number check (every reference number appears in the final line) agrees with the judge on only 52 to 88% of rows and is not used for any headline number.
- One sample at temperature 0: no variance over samples is measured. Thirty originals in the size-matched comparison make its intervals wide.
- No closed frontier model was run.

## Second grader agreement

`second_grader/`: samples, prompt, outputs and `agree.py` (prints `agree.json`). Codex CLI, gpt-6-astra, ultra effort, Vals account, all five models in one run. The v2.0 second-grader files are in `v2_0_superseded/second_grader/`.

| Model | Agree (of 100) | Kappa | Primary correct | Second correct | Primary-only correct | Second-only correct |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gpt-oss-120b | 88 | 0.64 | 76 | 82 | 3 | 9 |
| Llama-3.1-8B-Instruct | 90 | 0.74 | 27 | 25 | 6 | 4 |
| Qwen3.6-27B | 98 | 0.86 | 91 | 93 | 0 | 2 |
| Qwen3-14B | 94 | 0.83 | 74 | 80 | 0 | 6 |
| Qwen3-8B | 90 | 0.70 | 76 | 82 | 2 | 8 |
