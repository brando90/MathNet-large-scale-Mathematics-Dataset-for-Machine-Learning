# Results: data scaling, width and the original-instance contrast (study 04)

Run 7 Dec 2026 by ub9sc (Brando Miranda's assistant). Harness: Claude Code (Sonnet 5.5), training on NVIDIA A100 80 GB GPUs of skampere1 with PyTorch. Protocol locked in `0dee81f`; results committed afterwards. Numbers printed by `../03_*/aggregate.py` from `runs/*/results.json` here and in study 03.

## Bottom line

- **The Putnam-AXIOM-style contrast, in miniature, is large and clean.** When each seen generator's original problem is added to the training set 100 times, exact match on that original goes to **91.8% [86.4, 96.3]** (3 seeds, 81 originals) while exact match on regenerations stays at 0.8% [0.2, 1.6] (no change from 0.7%). With 20 copies it is 20.6% [13.6, 28.4]; with one copy 0.4% [0.0, 1.2] (no rise over 1.2% with none). The model recalls what it saw and does not carry that over to new instances of the same problem.
- **Exact match did not rise with more regenerations per generator at this scale (the locked prediction of a monotone increase was not observed; intervals overlap, which does not establish equivalence):** 10, 30, 100, 300 and about 800 regenerations per generator give 0.5, 0.6, 0.8, 0.8 and 0.7% on regenerations (all intervals overlap). Width 128, 256 and 512 give 0.5, 0.7 and 0.7%.
- Held-out generators (C and D) have 0.0% exact match in every run; skeleton match is 0.0% except one run (s04_orig100_s1) with 1 of 17 held-out originals (D).

## Tables

Same data, metrics, decoding and intervals as study 03 (`../03_*/results.md`). Model: T-small (d=256, 4+4 layers, 20,000 steps) unless stated. Columns: A = regenerations of seen generators (n = 4,050), B = originals of seen generators (n = 81), C = regenerations of held-out generators (n = 850). `tsmall` rows are the study-03 runs (about 800 training regenerations per generator, no original in training); for `s04_orig*`, B is **trained on**, so it is a memorization measure.

**Study 04a: training regenerations per generator (tsmall = all available, about 800)** (percent, mean over seeds, 95% interval over generators)

| Config | Seeds | A_regen_seen_gen | B_orig_seen_gen | C_regen_heldout_gen |
| --- | ---: | --- | --- | --- |
| s04_n10 | 3 | 0.5 [0.1, 1.1] | 1.2 [0.0, 3.3] | 0.0 [0.0, 0.0] |
| s04_n30 | 3 | 0.6 [0.1, 1.3] | 0.8 [0.0, 2.1] | 0.0 [0.0, 0.0] |
| s04_n100 | 3 | 0.8 [0.2, 1.6] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| s04_n300 | 3 | 0.8 [0.2, 1.7] | 0.8 [0.0, 2.5] | 0.0 [0.0, 0.0] |
| tsmall | 3 | 0.7 [0.2, 1.4] | 1.2 [0.0, 3.7] | 0.0 [0.0, 0.0] |

**Study 04b: width (single seed 0 for 128 and 512; tsmall is the 3-seed mean)** (percent, mean over seeds, 95% interval over generators)

| Config | Seeds | A_regen_seen_gen | B_orig_seen_gen | C_regen_heldout_gen |
| --- | ---: | --- | --- | --- |
| s04_w128 | 1 | 0.5 [0.0, 1.2] | 0.0 [0.0, 0.0] | 0.0 [0.0, 0.0] |
| tsmall | 3 | 0.7 [0.2, 1.4] | 1.2 [0.0, 3.7] | 0.0 [0.0, 0.0] |
| s04_w512 | 1 | 0.7 [0.2, 1.5] | 1.2 [0.0, 3.7] | 0.0 [0.0, 0.0] |

**Study 04c: copies of each original in training (condition B is trained on when copies > 0)** (percent, mean over seeds, 95% interval over generators)

| Config | Seeds | A_regen_seen_gen | B_orig_seen_gen | C_regen_heldout_gen |
| --- | ---: | --- | --- | --- |
| tsmall | 3 | 0.7 [0.2, 1.4] | 1.2 [0.0, 3.7] | 0.0 [0.0, 0.0] |
| s04_orig1 | 3 | 0.7 [0.1, 1.5] | 0.4 [0.0, 1.2] | 0.0 [0.0, 0.0] |
| s04_orig20 | 3 | 0.8 [0.2, 1.5] | 20.6 [13.6, 28.4] | 0.0 [0.0, 0.0] |
| s04_orig100 | 3 | 0.8 [0.2, 1.6] | 91.8 [86.4, 96.3] | 0.0 [0.0, 0.0] |

Figure: `scaling.pdf` (exact match against training regenerations per generator).

## Predictions (written before any run)

| Prediction | Outcome |
| --- | --- |
| P1: EM on A non-decreasing in n_train and all-data at least 2x the n=100 value | Missed: 0.5, 0.6, 0.8, 0.8, 0.7%; all-data 0.7% vs 0.8% at n=100 |
| P2: width 512 not worse than 128 by more than 2 points | Hit: 0.7% vs 0.5% |
| P3: orig_repeat=100 gives B EM at least 90% with A changing by less than 2 points; orig_repeat=1 raises B by less than 20 points | Hit: 91.8% on B; A 0.8% vs 0.7%; one copy 0.4% vs 1.2% |
| P4: C EM below 2% in every run | Hit: 0.0% everywhere |

## Deviations and caveats

- Exact match on regenerations is near zero in every run, so the scaling and width tables cannot rank configurations; skeleton, within-1% and character similarity are in each run's `results.json` and in `numbers.json` of study 03 and were not tabulated here.
- Width 128 and 512 have one seed (protocol), so their intervals are over generators only.
- Two runs of this study (`s04_n10_s1`, `s04_w512_s0`) ran out of GPU memory in evaluation when sharing a GPU and were rerun from scratch alone; see study 03.
- In `s04_orig*` runs condition B is in the training set by design: the 91.8% is memorization, not generalization.
