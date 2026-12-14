# Results: study 05, matched regenerations, direct recall tests and a positive control (13 Dec 2026)

Run 13 Dec 2026, 20:48-22:55 PT, on skampere3 (one NVIDIA B200 shared with another user's job; our vLLM instances capped by memory fraction), Brando Miranda's SNAP account. Harness: Brando's Grok Bot (MathNet owner bot) wrote and ran the code. vLLM 0.35.0, PyTorch 2.14.0+cu130, transformers 5.25.1, peft 0.22.0; temperature 0, one sample. Protocol: `PROTOCOL.md` (commit 98aa81d, before any run). Run code: 0df2c3a, b280276. Addendum A1 (post hoc, committed before its run): 89259b2.

**Scope.** Open-weight Qwen3 models only (8B and 14B, bf16), judged by Qwen3-32B (the study-01 judge). No closed frontier model was run.

## Bottom line

- **Positive control (H1) holds.** Qwen3-8B fine-tuned with LoRA on the 98 originals: 97.8% (44/45) on originals against 16.1% (71/442) on matched regenerations, gap **+81.7 [72.7, 89.3]** points; original question text NLL lower than matched by **1.596 nats/token [1.452, 1.746]**; 16-token exact continuation of the original from its first half 0.87 (matched 0.03). The gap and the likelihood tests detect real recall.
- **Registered decision rule: H2 "confirmed".** On number-matched regenerations (45 generators, 442 items, non-thinking, 2,048 tokens, almost no truncation) both pretrained models still score higher on originals: Qwen3-8B **+11.5 [1.4, 22.3]**, Qwen3-14B **+17.9 [6.5, 29.7]**. Under the base models the original question text has lower NLL than matched regenerations: Qwen3-8B-Base **-0.364 [-0.442, -0.283]**, Qwen3-14B-Base **-0.488 [-0.576, -0.403]** nats/token. Both legs of the locked rule are met.
- **But the recall reading is not supported by further checks.** Only A1 is post hoc; verbatim continuation and the automatic-check gap are pre-specified secondary measures.
  1. *Addendum A1 (number-swapped originals, wording fixed, reference model).* Original numbers are far more likely than swapped numbers for **every** model, including GPT-2 XL (D = -26.35 [-44.03, -12.75] nats per question) and Qwen3-0.6B-Base (-26.34). Adjusted for GPT-2 XL (M = D - D(GPT-2 XL)), the specific-number signal is **null for Qwen3-14B-Base (M = +0.63 [-1.61, +3.62])**, small for Qwen3-8B-Base (-5.58 [-8.24, -3.06]) and Qwen3-8B (-1.95 [-3.62, -0.04]), against **-30.03 [-35.38, -24.74] for the positive control**. The B1 likelihood leg is largely shared by a model with no plausible exposure; only Qwen3-8B keeps a small specific-number signal, and the two sizes dissociate (Qwen3-14B has the larger accuracy gap and a null M).
  2. *No verbatim recall.* 16-token exact continuation from the first half of the question: 0 of 45 originals for every pretrained model (0.87 for the positive control).
  3. *The residual accuracy gap is concentrated and grader-dependent.* For Qwen3-14B, 9 generators have the original right and fewer than half of the matched items right (1 the other way); for Qwen3-8B, 5 against 2. With the automatic number check instead of the judge, both gaps include zero (Qwen3-8B 8.3 [-3.8, 19.7]; Qwen3-14B 9.6 [-3.8, 23.3]); judge and check agree on only 60-63% of rows. Inspected top generators show residual difficulty differences the digit-count match does not remove (for example, in efield_nonuniform_spheres the original's constants evaluate to simple values while regenerations give arbitrary reals, and the two regenerations we inspected had no usable answer from Qwen3-8B).
- **Overall reading.** The method is valid for detecting heavy deliberate contamination (H1; 10-epoch fine-tuning on the originals); its power for light exposure is not measured. Digit-count matching does not fix magnitudes: every number is at most 10 in 89% (40/45) of originals, 71% (315/442) of matched and 55% (247/450) of unmatched regenerations (recomputed from matched.jsonl with the analyze05.py small-number rule). For pretrained Qwen3 models the registered rule returns "confirmed", but the evidence that the residual 11-18 point gap is recall is weak: the likelihood leg is largely shared by a reference model with no plausible exposure (A1), there is no verbatim recall, and the gap depends on the grader. **Our overall assessment for recall in pretrained open models is inconclusive.** (QA consensus, 13 Dec 2026: the earlier wording "leaning against recall" was dropped because Qwen3-8B keeps a small reference-adjusted signal.) A number-matched gap of this size should not be reported as contamination evidence without a reference-adjusted recall test.

## Tables (from `analyze05.py` -> `out/tables05.md`, `out/numbers05.json`)

## A. Accuracy (judge) and gaps

| Model | Original k/n | Matched k/n | Unmatched k/n | Gap vs matched [95%] | Gap vs unmatched [95%] | Cut (o/m/u) |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen3-14B | 71.1 [56.6, 82.3] (32/45) | 53.2 [48.5, 57.8] (235/442) | 54.4 [49.8, 59.0] (245/450) | 17.9 [6.5, 29.7] | 16.7 [4.2, 28.4] | 1/14/13 |
| Qwen/Qwen3-8B+lora | 97.8 [88.4, 99.6] (44/45) | 16.1 [12.9, 19.8] (71/442) | 12.2 [9.5, 15.6] (55/450) | 81.7 [72.7, 89.3] | 85.6 [77.6, 92.4] | 0/4/11 |
| Qwen/Qwen3-8B | 62.2 [47.6, 74.9] (28/45) | 50.7 [46.0, 55.3] (224/442) | 49.8 [45.2, 54.4] (224/450) | 11.5 [1.4, 22.3] | 12.4 [2.0, 24.0] | 0/19/28 |

### Secondary

| Model | (i) excl. same answer | (ii) small numbers only (gens) | (iii) answered only | auto-check gap | judge-auto agree |
| --- | --- | --- | --- | --- | --- |
| Qwen/Qwen3-14B | 17.9 [6.5, 29.7] (45) | 23.8 [8.7, 37.4] (35) | 16.5 [5.2, 28.1] (44) | 9.6 [-3.8, 23.3] (45) | 60.4% |
| Qwen/Qwen3-8B+lora | 81.7 [72.7, 89.3] (45) | 82.5 [71.6, 92.2] (35) | 81.6 [72.6, 89.1] (45) | 63.2 [50.4, 75.3] (45) | 80.6% |
| Qwen/Qwen3-8B | 11.5 [1.4, 22.3] (45) | 12.4 [-0.1, 24.8] (35) | 8.6 [-0.7, 19.1] (45) | 8.3 [-3.8, 19.7] (45) | 63.4% |

## B. Recall tests (original minus mean of matched, per generator; bootstrap 95%)

| Model | gens | NLL/token diff | Min-K20 diff | prefix-continuation similarity diff | 16-token exact continuation (o vs m) | mean rank fraction of original NLL |
| --- | --- | --- | --- | --- | --- | --- |
| Qwen/Qwen3-14B-Base | 45 | -0.488 [-0.576, -0.403] | -1.007 [-1.274, -0.747] | +0.052 [+0.016, +0.087] | 0.00 vs 0.00 | 0.02 |
| Qwen/Qwen3-8B-Base | 45 | -0.364 [-0.442, -0.283] | -0.333 [-0.547, -0.104] | +0.042 [-0.005, +0.087] | 0.00 vs 0.00 | 0.14 |
| Qwen/Qwen3-8B+lora | 45 | -1.596 [-1.746, -1.452] | -6.022 [-6.685, -5.368] | +0.340 [+0.280, +0.402] | 0.87 vs 0.03 | 0.00 |
| Qwen/Qwen3-8B | 45 | -0.499 [-0.572, -0.429] | -0.958 [-1.229, -0.695] | +0.042 [+0.014, +0.070] | 0.00 vs 0.00 | 0.02 |

Accuracy in percent with Wilson 95% intervals; gaps in points with the study-01 generator-level paired bootstrap (2,000 draws, seed 0). "Original" = the 45 originals of generators with at least 3 matched regenerations.

## Addendum A1 (post hoc; `ADDENDUM_A1_swapped_13Dec2026.md`; `analyze_a1.py` -> `out/a1_tables.md`)

| Model | gens | D: original minus swaps, total nats [95%] | M: D minus D(GPT-2 XL) [95%] | share of generators with original lower |
| --- | --- | --- | --- | --- |
| openai-community/gpt2-xl | 33 | -26.35 [-44.03, -12.75] | +0.00 [+0.00, +0.00] | 1.00 |
| Qwen/Qwen3-0.6B-Base | 33 | -26.34 [-43.49, -13.67] | +0.00 [-1.43, +1.82] | 0.97 |
| Qwen/Qwen3-14B-Base | 33 | -25.72 [-40.72, -13.73] | +0.63 [-1.61, +3.62] | 0.97 |
| Qwen/Qwen3-8B-Base | 33 | -31.92 [-51.82, -16.17] | -5.58 [-8.24, -3.06] | 0.97 |
| Qwen/Qwen3-8B+lora | 33 | -56.37 [-77.84, -39.14] | -30.03 [-35.38, -24.74] | 1.00 |
| Qwen/Qwen3-8B | 33 | -28.30 [-44.80, -15.70] | -1.95 [-3.62, -0.04] | 0.97 |

33 of 45 generators enter: in the other 12, every matched regeneration has the same numbers as the original (only symbols and wording change), so no swapped version differs from the original.

## Predictions (from `PROTOCOL.md`)

| Prediction | Outcome |
| --- | --- |
| P1: matched gap within +-8, interval including zero; unmatched gap larger than matched | Missed: +11.5 and +17.9, both intervals above zero; unmatched gaps (+12.4, +16.7) are about the same as matched |
| P2: B1 NLL difference includes zero or is smaller than 0.1 nats/token; B2 includes zero | Missed: -0.36 and -0.49 nats/token; B2 similarity +0.042 [-0.005, +0.087] (8B-Base, includes zero) and +0.052 [+0.016, +0.087] (14B-Base) |
| P3: positive-control gap at least +30 with interval above zero; B1 below zero | Hit: +81.7 [72.7, 89.3]; -1.596 [-1.746, -1.452] |

## Deviations and caveats

- Compute moved from the mercury A4000 plan to skampere3 (mercury2 disk 18 GB free; the protocol named SNAP mercury nodes). Python, venv and model cache in /dev/shm (the node's /lfs disk was too slow), CUDA 12.8 nvcc for FlashInfer JIT, FlashInfer sampler off (greedy either way), cuDNN off in LoRA training (library load failure). Two failed launches (19:25, 19:33 PT; no outputs) are logged in `logs_driver.log`.
- The judge's grade of the 8B+LoRA answers was run twice with the same judge and prompt (the second, at a lower memory fraction, is the one reported; the first file was overwritten).
- Matching uses integer-digit counts per number only; it does not equalise symbolic constants, wording or answer complexity. 53 of 98 generators could not be matched (their regenerations never use numbers of the original's size).
- One sample at temperature 0; 45 originals make the gap intervals wide.
- No closed frontier model was run.
