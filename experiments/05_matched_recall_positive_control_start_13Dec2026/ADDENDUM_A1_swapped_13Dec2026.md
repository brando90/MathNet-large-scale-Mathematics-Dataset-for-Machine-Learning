# Study 05 addendum A1 (13 Dec 2026, 22:50 PT): number-swapped originals with a reference model (post hoc, labelled)

Written after the registered study-05 runs finished (their results are in `results.md`), **before** any run of this addendum.

## Why
In the registered test B1 the original question text has lower per-token NLL than its matched regenerations under every Qwen3 model (pretrained and instruct). But regenerations also change names, symbols and wording, so lower NLL can come from the originals' more natural text rather than memorization. The prefix test found no verbatim continuation (16-token exact continuation 0 of 45 originals for every pretrained model, against 0.87 for the fine-tuned positive control).

## Design
`make_swapped.py`: for each matched regeneration, the original question with its numbers replaced position by position by that regeneration's numbers (same digit counts by construction). Wording is held fixed; only the specific numbers differ. 45 generators, 318 swapped questions (`swapped.jsonl`, sha256 2c0db641944a821b1802b40a96ea31152ab9dfa0b087f80f8ae4e25c4a580e8d). `recall05b.py` (= recall05.py with a max-length option) scores every question.

Models: Qwen3-8B-Base, Qwen3-14B-Base, Qwen3-8B, Qwen3-8B + the study-05 LoRA (positive control), and two reference models: GPT-2 XL (trained on WebText, collected in 2017-2019 from Reddit links, not a code corpus) and Qwen3-0.6B-Base (same data family, much smaller).

## Statistic
Per generator, D = total NLL (nats, per question) of the original minus the mean total NLL of its swaps; bootstrap over generators (2,000, seed 0). Calibrated memorization score M(model) = D(model) - D(GPT-2 XL), with generators resampled jointly.

## Predictions and reading (decided now)
- Positive control: D(8B+LoRA) < 0 and M(8B+LoRA) < 0, intervals excluding zero.
- If the Qwen3 pretrained models recall the specific original instances, M(Qwen3-14B-Base) and M(Qwen3-8B-Base) are below zero with intervals excluding zero (originals' numbers more likely than a reference model predicts). If M includes zero, the B1 signal is explained by number naturalness that a non-exposed reference model shares, and the specific-number recall evidence is null.
- This addendum is secondary: it does not change the registered verdict rule; it qualifies its interpretation.
