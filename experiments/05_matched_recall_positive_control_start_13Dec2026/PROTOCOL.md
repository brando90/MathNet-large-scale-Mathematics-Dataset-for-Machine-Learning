# Study 05: matched regenerations, direct recall tests and a positive control (protocol, 13 Dec 2026)

Written and committed **before any model in this study answered or scored a MathNet item**. Author: Brando Miranda's Grok Bot executor (MathNet owner bot), on Brando's instruction of 13 Dec 2026 ("run the experiments needed to reach a clear conclusion on the main hypothesis").

## Why this study

Study 01 (v2.1) found that five open-weight models score 11 to 27 points higher on the 98 original MathNet problems than on 980 regenerations (every 95% interval excludes zero), but the originals use smaller numbers (81% have every number at most 10, against 26% of regenerations). A post-hoc number-size restriction (30 generators) left only Qwen3-14B (+18.7 [3.3, 34.8]) and Qwen3-8B (+18.1 [3.9, 33.1]) with intervals above zero. Study 04 showed that a model trained 100 times on the originals shows a huge gap (91.8% vs 0.8%). The open question is whether the gap in pretrained models is recall or difficulty.

## Hypotheses

- **H-main (the paper's claim, "regenerating MathNet problems separates recall from solving")**: the original-minus-regeneration accuracy gap measures recall of the original items. Operationally it has two parts:
  - **H1 (validity / sensitivity)**: when a model has certainly seen the originals (positive control: fine-tuned on them), the gap on number-matched regenerations is large and positive and the direct recall tests detect it.
  - **H2 (the observed gap in pretrained models is recall)**: in pretrained open models, the gap survives a pre-registered number-matched control and is accompanied by a direct recall signal on the original text.

## Data (fixed now; file `matched.jsonl`, sha256 bdafc427f525ca1d41e12d0b1538a122b041984e96ed9a8e536c3d0a2cf767a8)

Rebuilt with study 02's `build_dataset.py` on 13 Dec 2026 (128 modules, 98 usable: same census as the repo). `make_matched.py` rule: a regeneration *matches* its generator's original if its question has the same count of numbers and, position by position, the same count of integer digits; question text identical to the original is excluded; the first 10 matches by seed are kept; a generator with at least 3 matches enters. Result: 45 generators, 45 originals, 442 matched regenerations, plus for comparison the study-01 regenerations of the same 45 generators (seed mod 10 = 0, first 10; 450 rows, "unmatched"). Share of questions with every number at most 10: originals 89%, matched 71%, unmatched 55%.

## Experiments

- **A. Matched gap (tests H2).** Models: Qwen3-8B and Qwen3-14B (the two models whose post-hoc size-controlled gap excluded zero in study 01), non-thinking mode (`enable_thinking=False`), max 2,048 new tokens (to remove most of the truncation confound of study 01), temperature 0, one sample, the study-01 prompt. Grader: the study-01 judge prompt with a Qwen3 judge (the largest Qwen3 model that fits the available GPUs; recorded in results), plus study 01's automatic number check as secondary. Statistic: per model, gap = accuracy(original) - accuracy(matched) with a generator-level paired bootstrap 95% interval (2,000 draws, seed 0), and the same for unmatched.
- **B. Direct recall tests (tests H2).** Base models Qwen3-8B-Base (and Qwen3-14B-Base if it fits). (B1) Mean per-token negative log-likelihood of the question text, and Min-K% (K = 20%) score, original vs the mean of its matched regenerations; per-generator difference, paired bootstrap 95% interval. (B2) Prefix completion: the first half (by tokens) of the question is given; greedy 48-token continuation; score = character-level similarity (difflib ratio) to the true continuation, and exact match of the first 16 continuation tokens; original vs matched, paired bootstrap.
- **C. Positive control (tests H1).** LoRA (rank 16, alpha 32, all linear layers, lr 2e-4, 10 epochs, batch 8) fine-tune of Qwen3-8B on the 98 original question to reference-answer pairs (chat format). Then rerun A (on the 45 matched generators) and B1 on the fine-tuned model.

## Predictions (written before any run)

- P1 (A): matched gap within +-8 points for both models, interval including zero; unmatched gap on the same generators larger than the matched gap.
- P2 (B1): per-generator NLL difference (original minus matched) interval includes zero, or originals are lower by less than 0.1 nats/token; B2 similarity difference interval includes zero.
- P3 (C): fine-tuned model matched gap at least +30 points with an interval excluding zero; B1 difference negative with an interval excluding zero.

## Decision rule (locked)

- H1 holds if P3 holds.
- **H2 confirmed** if, for at least one of the two models, the matched-gap interval lies above zero **and** the B1 NLL difference interval lies below zero (originals more likely than matched regenerations).
- **H2 refuted** if H1 holds, for both models the matched-gap interval includes zero or lies below zero, its upper end is below the positive-control gap's lower end, and neither recall test (B1, B2) shows originals favoured with an interval excluding zero.
- Otherwise **inconclusive**.
- Overall wording for H-main: "method validated, no recall detected" when H1 holds and H2 is refuted; "recall detected" when H2 is confirmed; otherwise inconclusive with the numbers.

## Secondary (labelled secondary, decided now)

(i) Matched rows whose reference answer string equals the original's reference are excluded and A recomputed. (ii) A restricted to generators whose original has every number at most 10 and to matched rows with every number at most 10. (iii) The answered-only gap (rows with a usable final-answer extract).

## Compute and rules

Brando's own SNAP account (mercury nodes, idle RTX A4000 GPUs; GPU usage checked before launch); no Cursor cloud; other users' jobs untouched. If a model listed above cannot run on the available hardware, the substitution is recorded as a deviation in results.md; numbers are only those produced by the runs.
