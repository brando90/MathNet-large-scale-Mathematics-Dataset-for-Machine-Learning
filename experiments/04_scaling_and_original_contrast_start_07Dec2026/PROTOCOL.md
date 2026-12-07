# Protocol 04: data scaling, model size, and the original-instance contrast

Study start 7 Dec 2026. Locked in its own commit before any study-04 run. Uses the code, splits and metrics of study 03 (`../03_*/seq2seq.py`, `common.py`) unchanged. Run by ub9sc with Claude Code (Sonnet 5.5) as harness; PyTorch on skampere1.

## Questions

1. How does exact-match accuracy on unseen seeds (condition A of study 03) grow with the number of training regenerations per generator?
2. Does model width matter at the full data size?
3. Contamination contrast (the Putnam-AXIOM question, in miniature): if each seen generator's original instance is added to training, does accuracy on that original instance rise while accuracy on regenerations stays flat?

## Runs

| Block | Model | Variable | Values | Seeds |
| --- | --- | --- | --- | --- |
| 04a | T-small (d=256, 4+4, 20,000 steps) | `n_train` regenerations per training generator | 10, 30, 100, 300, all available | 0, 1, 2 |
| 04b | Transformer, 20,000 steps, 4+4 layers | width d | 128, 256, 512 (all available data) | 0 |
| 04c | T-small, all available data | `orig_repeat`: copies of each seen generator's original instance added to training | 0 (the 04a all-data run), 1, 20, 100 | 0, 1, 2 |

Condition definitions, metrics, decoding and the no-early-stopping rule are those of study 03. The training budget in steps is fixed across `n_train` (small data is therefore trained for many epochs; no regularisation is added).

## Predictions, written before any run

- P1: EM on A is monotone non-decreasing in `n_train` (mean over seeds), and the all-data EM is at least twice the `n_train=100` EM.
- P2: width 512 is not worse than width 128 on A EM by more than 2 points (capacity is not the limit; data and character-level arithmetic are).
- P3: with `orig_repeat=100`, EM on B (now trained on) is at least 90%, while EM on A changes by less than 2 points from `orig_repeat=0`. With `orig_repeat=1`, EM on B rises by less than 20 points over `orig_repeat=0`.
- P4: EM on C (held-out generators) stays below 2% in every run.

## Reporting rules

As study 03. In 04c, condition B is *trained on* for `orig_repeat>0`; it is a memorization measure then, not a held-out measure, and the tables say so. A gap between B and A in 04c is the analogue of the original-versus-variation gap, with the cause (training on the original) known by construction.
