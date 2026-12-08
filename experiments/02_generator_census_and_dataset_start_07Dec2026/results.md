# Results: generator census and dataset build (study 02)

Run 7 Dec 2026 by ub9sc (Brando Miranda's assistant), Claude Code (Sonnet 5.5) harness; CPU only (skampere1, Python 3.12.3, SymPy 1.14.0). Printed by `summarize_census.py` from `census.json` (both in this folder); the shards are on skampere1 and are not committed (manifest with sha256 in `manifest.json`, a sample of rows in `sample200.jsonl`, which holds 192 rows, not the 200 the protocol names).

## Bottom line

**98 of the 128 generator modules are usable** on current Python and SymPy: 98 of 98 reach 1,000 distinct regenerations, and all 98 original instances are reproducible (two runs identical). The 30 others fail for reasons in the 2017 code (listed in `census.md`): 9 do not import (syntax or indentation errors, a missing import), 3 have no completed record (a hang, worker death or deadline expiry; the census does not distinguish them), 15 import but their original instance throws, 3 import and generate the original but produce fewer than 100 regenerations. This is a count of working generators, not of distinct mathematical problems: a regeneration changes names, symbols, numbers and wording, and 1,000 pairs per generator are 1,000 distinct strings.

The dataset the later studies use: 98 originals and 98,000 regenerations (98,098 rows, plus the rows of the unusable generators that produced some: not used).

| Subject | Modules | Usable |
| --- | ---: | ---: |
| mathematics/algebra | 8 | 8 |
| mathematics/linear_algebra | 5 | 5 |
| mathematics/multivariable_calculus | 28 | 25 |
| mathematics/probability | 4 | 3 |
| mathematics/single_variable_calculus | 7 | 3 |
| physics/classical_mechanics | 39 | 17 |
| physics/electricity_and_magnetism | 37 | 37 |
| **Total** | **128** | **98** |

## Predictions

| Prediction | Outcome |
| --- | --- |
| P1: 90 to 110 usable | Hit: 98 |
| P2: at least 90% of usable reach 1,000 regenerations | Hit: 98 of 98 |
| P3: at least 95% originals reproducible | Hit: 98 of 98 |

## Deviations and caveats

- The first run (64 processes) hung: Python's process pool waits forever when a worker never returns. Three generators (`single_variable_calculus/normal_curve`, `Kinematics/calc_g`, `Kinematics/calc_h`) block inside one call that the 10 s alarm did not interrupt (it only fires between Python bytecodes). The script was changed to write each generator's record to its own file and to merge after a deadline (commit following this one); a generator that never reports counts as unusable. The census was rebuilt from scratch with that script (100 processes), the first run's output was discarded.
- Four originals return a number rather than a string (`algebra/geometric_series`, three in `Kinematics/calc_*_circle`); later studies read them with `str()`.
- The 30-seed probe run the same day found 101 usable generators; the census found 98, because the probe needed only 25 working seeds and did not test 100 distinct regenerations.
- Nothing in the 2017 code was edited. Broken generators stay broken here; repairing them is a separate piece of work.
