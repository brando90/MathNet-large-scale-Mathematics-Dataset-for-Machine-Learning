# Protocol 03: the 2017 character-level seq2seq task, rebuilt, with Transformers

Study start 7 Dec 2026. Locked in its own commit before any model is trained; the dataset (study 02) exists and its census has been read, but no model output has. Run by ub9sc (Brando Miranda's assistant): Claude Code (Sonnet 5.5) wrote the code; PyTorch on skampere1 (NVIDIA GPUs) trains the models. The 2017 numbers are not recoverable (Qianli Liao has no logs or scores), so every number here is new, not a replication of an old value.

## Question

The 2017 experiment trained a character-level recurrent seq2seq model to map a generated problem (text) to its generated solution (text), on a Dropbox folder of generator output (the "algebra1" pilot), and held out the first 10% of files. Does a character-level Transformer solve the same task better, and what does it generalize to?

## Data (from study 02; usable generators only)

- Split rule, fixed by code in `common.py`: a generator is **held out** if `sha256(generator id) mod 5 == 0`. For the other (**seen**) generators, regeneration seed `s` is test if `s mod 10 == 0`, validation if `s mod 10 == 1`, training otherwise (the first `n_train` by seed, default 1,000, capped by what exists). Held-out generators contribute no training rows.
- Four evaluation conditions (up to 50 rows per generator for regenerations):
  - **A**: regenerations, seen generators, unseen seeds.
  - **B**: the original instance (`debug=True`) of each seen generator, never trained on.
  - **C**: regenerations of held-out generators.
  - **D**: the original instance of each held-out generator.
- Input is the question string, target the answer string, both as characters, no truncation (longest question 917 and longest answer 840 characters in the census sample).

## Models (all three seeds 0, 1, 2)

| Id | Model | Setup |
| --- | --- | --- |
| G17-all, G17-alg | The 2017 Keras model rebuilt in PyTorch: GRU(128) encoder to its last state, Dense(128, ReLU), RepeatVector, GRU(128) decoder, linear layer to a one-hot alphabet, MSE loss, Adam (default), batch 128, 50 epochs. Input and target lowercased, restricted to the 2017 alphabet, padded or cut to 72 characters (the 2017 `CHAR_NUM + 1`). | G17-alg: the algebra generators only (the pilot's subject); G17-all: all generators |
| GA | GRU with attention (2 layers, d=512, bidirectional encoder), cross-entropy | 20,000 steps, batch 128, AdamW lr 5e-4, cosine decay |
| T-small | Encoder-decoder Transformer, pre-LN, d=256, 4+4 layers, 8 heads, dropout 0.1 | same schedule |
| T-base | Same, d=512, 6+6 layers | same schedule, 30,000 steps |

Greedy decoding. G17 is scored against the answer after the same lowercasing, alphabet restriction and 72-character cut that its pipeline applies, so its EM is an upper bound of what the 2017 pipeline could represent; the share of answers longer than 72 characters is reported.

## Metrics (per row, then mean; intervals are percentile bootstrap over generators, 2,000 draws)

- **EM** (primary): predicted answer equals the target after strip.
- **Skeleton match**: equal after every number is replaced by `#` (the model got the wording and structure right, whatever the digits).
- **Within 1%**: same count of numbers and each within 1% of the target.
- **Character similarity**: 1 minus Levenshtein distance over the longer length.
- **Number position accuracy**: share of target numbers reproduced exactly at the same position.
- Validation loss and the training curve are logged. The final-step weights are evaluated, with no early stopping or checkpoint choice by test score.
- Baselines computed on the same rows: **copy** (answer = question), **skeleton lookup** (the answer skeleton most common among training rows with the same question skeleton; scored on skeleton match only).

## Predictions, written before any model runs

- P1: G17 (both scopes) EM below 2% on A, because most answers exceed its 72-character window and a one-hot MSE decoder cannot emit exact digits.
- P2: ordering on A by EM: T-base ≥ T-small > GA > G17, with T-base EM between 5% and 50%. Skeleton match for T-base on A at least 70%.
- P3: on C (held-out generators) every model has EM below 2% and skeleton match below 30%.
- P4: original instances are easier than regenerations (small round numbers): EM on B exceeds EM on A by at least 5 points for T-base.
- P5: within-1% match on A exceeds EM on A by at least 10 points for T-base (arithmetic is approximately right more often than digit-exact).

A prediction fails if its stated inequality does not hold. All five are reported, hit or miss.

## Reporting rules

Every accuracy lists the model, seed set, condition, numerator, denominator and the file (`runs/*/results.json`). Intervals over generators; three seeds are reported as mean and range. Examples of failures are shown. "Held-out generators" means unseen generator files; it does not mean unseen mathematics (several generators share a topic).
