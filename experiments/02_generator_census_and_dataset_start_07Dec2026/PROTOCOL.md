# Protocol 02: generator census and dataset build

Study start 7 Dec 2026. Locked in its own commit before the dataset exists. Run by ub9sc (Brando Miranda's assistant) with Claude Code (Sonnet 5.5) as the harness; the model under test is none (no learning in this study).

## Question

How many of the 128 generator modules in `math_taxonomy/` still produce question-answer pairs on current Python (3.12) and SymPy (1.14), and how much variation does each produce? This fixes the dataset every later study (03, 04, 01 v2) draws from.

## Procedure (deterministic)

1. Walk `math_taxonomy/` for every `*.py` except `__init__.py` and `todo.py`. The generator id is the path under `math_taxonomy/` without `.py`.
2. For each file, load it with `utils.get_classes` and take the first `QAGen` subclass, as `make_qa_to_data_set` does. Record: import error, no class, or class.
3. **Original instance.** A fresh instance with `debug=True`, `get_single_qa(0)`. Run it twice; record whether the two outputs are identical.
4. **Regenerations.** For seeds 1, 2, 3, ... a fresh instance with `debug=False`, `get_single_qa(seed)`. Keep a pair if it did not throw, took under 10 s, and is not an earlier pair of this generator or the original pair. Stop at 1,000 kept pairs, at 5,000 seeds, or after 900 s wall time per generator, whichever comes first.
5. A generator is **usable** if its original instance generated and it has at least 100 kept regenerations. Only usable generators enter studies 03 and 04.
6. Output (not committed, kept on skampere1 under `/lfs/skampere1/0/brando9/at3883/data/`): one gzip JSONL shard per generator with fields `gen`, `seed`, `kind` (`original` or `regen`), `question`, `answer`. Committed: `census.json`, `census.md`, `manifest.json` (sha256 and row count per shard), a 200-row sample, the scripts, and `results.md`.

## Predictions, written before the run

- P1: between 90 and 110 of the 128 modules are usable (the 2017 code was merged from many branches and several files fail to import; a 30-seed probe on 7 Dec found 101 of 128 with a working original and at least 25 working seeds, but it did not test 100 distinct regenerations). A prediction that fails if the count lies outside 90 to 110.
- P2: at least 90% of usable generators reach 1,000 distinct regenerations.
- P3: the original instance is reproducible (two runs identical) for at least 95% of usable generators.

## Reporting rules

Every count names the numerator, denominator and the file that printed it. Failures are listed by generator id with the error text. The 2017 code is not edited by this study; if the census shows a generator broken, that is a result, not something this study repairs.
