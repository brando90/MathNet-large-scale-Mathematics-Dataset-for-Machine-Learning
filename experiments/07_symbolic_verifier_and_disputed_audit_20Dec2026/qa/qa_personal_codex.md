## 1. Number Verification

**FAIL as written.** I independently reproduced all 60 bootstrap confidence intervals, 10 Fleiss’ κ values, 40 saved Cohen’s κ values, coverage statistics and dispute totals using the six local output files and [frozen upstream inputs](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/tree/dfcf082/experiments).

Verified original-minus-matched gaps in percentage points, with 95% confidence intervals.

| Model | Majority (MAJ3) | Hybrid (HYB) | SymPy (S) |
|---|---|---|---|
| 8B | +11.0 [1.6, 20.6] | +10.3 [0.7, 20.9] | +1.8 [−5.3, 9.0] |
| 14B | +17.5 [5.7, 29.6] | +11.4 [0.9, 22.7] | +3.6 [−1.8, 10.1] |
| 8B-LoRA | +82.2 [73.5, 89.5] | +81.9 [73.7, 89.5] | +86.7 [75.1, 95.8] |

`tables07.md:55–84`, `numbers07.json:308–1215`. Pooled Fleiss’ κ **0.744/0.747**, SymPy–MAJ3 κ **0.778**, and **607/223** disputes all reproduce.

**Three incorrect MAJ3-versus-J1 dispute counts:**

| `results.md` | Reported | Correct (`numbers07.json`) |
|---|---:|---:|
| L157, 8B | 272/292 (93.2%) | **268/292 (91.8%)**, L1223 |
| L158, 14B | 298/315 (94.6%) | **302/315 (95.9%)**, L1259 |
| L159, LoRA | 126/154 (81.8%) | **131/154 (85.1%)**, L1295 |

The first two errors cancel, preserving 570/607 pooled. Additionally, `results.md:115` and `tables07.md:69` obscure that 14B SymPy uses **27 matched versus 28 unmatched generators** (`numbers07.json:739–756`).

## 2. Code & Stats Findings

- **CRITICAL — Verdict logic bypasses preregistration.** `analyze07.py:325–326` ignores SymPy entirely when declaring closure. Both models have `strict_all3_positive=false` (`numbers07.json:1852,1862`).

- **MAJOR — Demonstrable SymPy false positives.** `sympy_grader.py:296–307,582–594` searches fallback numbers even after parsing a contradictory expression. Both base models answered **−1477/10** against **+1477/10**. SymPy accepted both, overriding three unanimous negative judges (`out/sympy_qwen3-{8b,14b}.jsonl:277`, corresponding J3 files L277).

- **MAJOR — Piecewise grading is unsound.** `sympy_grader.py:441–474,487–490` discards branches and conditions. Correct 14B solenoid answers at `out/sympy_qwen3-14b.jsonl:812,822` receive `formula_missing_var` because extraction selects the outside-field zero. This violates `PROTOCOL.md:30`.

- **MAJOR — Circular error attribution.** HYB incorporates the judges being evaluated (`analyze07.py:190–194`). On **95/223** J1–J2 disputes where SymPy abstains, HYB necessarily equals J3. The reported +6.5-point shift is real arithmetic, but independent J1 bias remains unestablished.

- **MAJOR — Incorrect error-rate definitions and scope.** `analyze07.py:136–151,293–298` divides false positives and negatives by all eligible rows and audits the full dataset. `PROTOCOL.md:47–48` specifies both dispute subsets separately. The −35.9/−34.0 figures are net score differences, incorrectly described as false-negative bias (`results.md:25`).

- **MAJOR — Speculative taxonomy.** `analyze07.py:106–133` assigns causes through agreement and regex heuristics. All **21 solenoid and 16 toroid** disputes are classified as symbolic equivalence, contradicting their multipart attribution in `results.md:179`.

- **MINOR — Bootstrap dependence.** Kinematics and Statics share essentially identical generator code and 21 numeric references (`out/sympy_qwen3-8b.jsonl:415–456`). Clustering them together retains positive HYB lower bounds of **+0.59/+0.97**. Bootstrap and κ formulas themselves are correct.

## 3. Verdict Assessment

**§2.6 is not faithfully implemented.** `PROTOCOL.md:58–62` explicitly requires positivity under all three graders for closure. The 8B model fails. The 14B model has insufficient SymPy coverage (57.8%), making the S criterion unevaluable under the eligibility clause. Neither establishes strict closure. `results.md:14,31,212–215` overclaims.

**Informative missingness is partially supported.** The decomposition at `results.md:138–142` reproduces exactly. For 8B, restricting MAJ3 to S-defined rows reduces +11.0 to +2.2 points. For 14B, MAJ3 still yields **+10.7 [1.9, 21.2]** on identical rows versus SymPy’s +3.6. Selection alone cannot explain that discrepancy. Moreover, **13/41 and 13/31** abstentions arise from reference-parsing failures, undermining the malformed-response explanation. HYB’s asserted unbiasedness (`results.md:147`) is unsupported.

## 4. Concrete Fixes Recommended

1. **[p 10/10]** Add an unresolved verdict state and enforce the literal three-grader closure condition.
2. **[p 10/10]** Repair signed fractions and piecewise parsing, then rerun the frozen rows. A post hoc sensitivity check correcting just 14B rows 277, 812 and 822 moves its SymPy gap to **+7.3 [1.2, 15.3]**. The inference is materially parser-sensitive.
3. **[p 9/10]** Correct the three dispute counts, generate prose tables automatically, and compute conditional error rates within each dispute set.
4. **[p 8/10]** Independently adjudicate disputed answers before claiming root causes or unbiasedness.

One model, one review stage. No experiment files changed. The read-only session prevented the shared-log append.

**TLDR-end:** [MathNet Experiment 07: Reviewer 2 audit] **REJECT as written.** The full-benchmark gaps reproduce, but the grader-artifact objection remains unresolved and contamination remains inconclusive.
