# Results: character-level seq2seq on MathNet, 2017 GRU rebuilt against Transformers (study 03)

Run 7 Dec 2026 by ub9sc (Brando Miranda's assistant). Harness: Claude Code (Sonnet 5.5) wrote and ran the code; training on NVIDIA A100 80 GB GPUs of skampere1 with PyTorch (bf16 for the neural models), 3 seeds (0, 1, 2) per configuration. Protocol locked in `0dee81f`; this file and `runs/` were committed afterwards. Every number is printed by `aggregate.py` from `runs/*/results.json` (kept in this folder; also `numbers.json`, `tables_all.md`).

## Bottom line

- **Exact match on regenerations it has not seen is low for every model (0.0 to 2.9%)** (exact match, condition A): the best configuration, GRU with attention, reaches 2.9% [0.9, 5.8]; the 2017 GRU rebuilt reaches 0.0% (algebra) and 1.2% [0.0, 3.7] (all generators); the Transformers reach 0.7 to 0.8%. The answers are long strings that restate the question and print floats to about 15 digits: the median answer has 93 characters and 61.6% (2,496 of 4,050) exceed 72 characters (the 2017 model's window), so exact match is a very hard target. Copying the question gets 0.0%.
- **What the models do learn is the shape of the answer, and some of its digits.** Skeleton match (numbers masked) on A: GRU+attention 27.6% [21.1, 34.3], T-base 20.3% [14.5, 26.6], T-small 18.4% [12.8, 24.7], a skeleton lookup table 19.5% [13.4, 25.6], 2017 GRU 0 to 2%. Within 1% of the target on every number: GRU+attention 13.3%, Transformers 7.5%. Larger Transformers do not help (d=512, 6+6 layers: 0.8% EM, 20.3% skeleton; d=256: 0.7%, 18.4%). The Transformers are not better than the recurrent model with attention at these training budgets (20,000 to 30,000 steps); a longer schedule was not tried.
- **Exact and skeleton match are 0.0% on held-out generators (C and D) for every Study 03 model**; within-1% match is not zero (GRU+attention 2.0% on C, 3.9% on D; T-base 0.3% on C). This does not establish an absence of all transfer.

## Tables

Columns: A = regenerations of seen generators (n = 4,050 per run), B = originals of seen generators (n = 81), C = regenerations of held-out generators (n = 850), D = originals of held-out generators (n = 17). G17-alg uses the algebra generators only (A 350, B 7, C 50, D 1 rows). Intervals: 95% percentile bootstrap over generators of the mean over seeds; `copy` and `lookup` are single deterministic runs.

**Study 03: exact match** (percent, mean over seeds, 95% interval over generators)

| Config | Seeds | A_regen_seen_gen | B_orig_seen_gen | C_regen_heldout_gen | D_orig_heldout_gen |
| --- | ---: | --- | --- | --- | --- |
| copy | 1 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| lookup | 1 | 0.3 [0.0, 0.9] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| g17_alg | 3 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| g17_all | 3 | 1.2 [0.0, 3.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| ga | 3 | 2.9 [0.9, 5.8] | 0.4 [0.0, 1.2] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| tsmall | 3 | 0.7 [0.2, 1.4] | 1.2 [0.0, 3.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| tbase | 3 | 0.8 [0.1, 1.7] | 1.2 [0.0, 3.7] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

**Study 03: skeleton match (numbers masked)** (percent, mean over seeds, 95% interval over generators)

| Config | Seeds | A_regen_seen_gen | B_orig_seen_gen | C_regen_heldout_gen | D_orig_heldout_gen |
| --- | ---: | --- | --- | --- | --- |
| copy | 1 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| lookup | 1 | 19.5 [13.4, 25.6] | 6.2 [1.2, 12.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| g17_alg | 3 | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| g17_all | 3 | 2.0 [0.0, 5.3] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| ga | 3 | 27.6 [21.1, 34.3] | 12.8 [7.4, 18.9] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| tsmall | 3 | 18.4 [12.8, 24.7] | 15.6 [8.6, 23.5] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| tbase | 3 | 20.3 [14.5, 26.6] | 17.3 [9.9, 25.1] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |

**Study 03: other metrics, condition A (mean over seeds)**

| Config | within 1% | char similarity | number position accuracy |
| --- | ---: | ---: | ---: |
| copy | 0.0 | 0.245 | 6.1 |
| lookup | 0.0 | 0.238 | 0.0 |
| g17_alg | 0.0 | 0.610 | 4.4 |
| g17_all | 0.0 | 0.413 | 0.3 |
| ga | 13.3 | 0.550 | 32.7 |
| tsmall | 7.5 | 0.524 | 23.5 |
| tbase | 7.5 | 0.534 | 22.7 |

Training facts: validation cross-entropy at the last step, mean over seeds: GRU+attention 0.27 (13.0 M parameters, about 41 minutes), T-small 0.35 (7.7 M, about 56 minutes), T-base 0.30 (44.8 M, about 107 minutes). The 2017 GRU's validation mean squared error is 0.0098 (all) and 0.0063 (algebra). Share of answers longer than 72 characters: 61.6% on A for all generators, 57.1% for algebra.

## Predictions (written before any run)

| Prediction | Outcome |
| --- | --- |
| P1: G17 EM below 2% on A | Hit: 0.0% (algebra), 1.2% (all) |
| P2: order T-base >= T-small > GA > G17, T-base EM 5 to 50%, skeleton >= 70% | Missed: GA is the best neural model (2.9% EM); T-base EM 0.8%, skeleton 20.3%; T-small and T-base are within each other's intervals |
| P3: C EM below 2% and skeleton below 30% for every model | Hit: 0.0% and 0.0% for every model |
| P4: T-base EM on B at least 5 points above A | Missed: 1.2% vs 0.8% |
| P5: T-base within-1% at least 10 points above EM on A | Missed: 7.5% vs 0.8% (6.7 points) |

## Deviations and caveats

- After the protocol lock, and before any result, decoding was capped at the longest training answer plus 20 characters and the evaluation batch set to 512 for speed (`1a9c2e5`); a few runs ran out of memory with batch 512 when two runs shared a GPU and the batch went back to 256 (`9b55026`). Greedy decoding does not depend on the batch except for bf16 rounding.
- Two runs (`s04_n10_s1`, `s04_w512_s0`, study 04) hit an out-of-memory error during evaluation on a GPU shared with another run and were rerun from scratch alone on a GPU; the failed attempts are not counted (logs kept off-repo). No run of study 03 was repeated or dropped.
- The four G17 configurations follow the 2017 pipeline (lowercase, 72-character window, one-hot mean squared error); its EM is measured against the target after the same transformation. 
- Training budgets were fixed by the protocol and are modest: more steps, a larger learning rate sweep or a different tokenization might lift every neural model. This is not a statement about the best possible character-level model.
- Held-out generators are unseen generator files, not unseen mathematics.
- The 2017 numbers are not recoverable; these are new numbers, not a replication of old ones.
