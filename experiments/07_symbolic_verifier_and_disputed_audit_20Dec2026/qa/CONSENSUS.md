# Experiment 07 Mega-QA Consensus (`qa/CONSENSUS.md`)

**Date:** 2026-12-20  
**Round-robin account selection (`pick_account.py --snapshot ~/agent-sync/round-robin/accounts.json`):**
1. **Reviewer 1:** `personal-codex` (`codex exec --sandbox read-only`) — primary round-robin pick. Full audit saved in `qa/qa_personal_codex.md`.
2. **Failover:** `stanford-claude` (`clauded-su`) was picked second via `--exclude personal-codex` but hit its 5-hour quota limit (`resets 1:10am America/Chicago`). `personal-claude` returned empty output.
3. **Reviewer 2:** `cursor-ultra` (`agent --trust -p --output-format text`, distinct non-Codex CLI from round-robin fallback list). Full audit saved in `qa/qa_cursor_ultra.md`.

---

## Convergent Findings Across Both Reviewers & Resolution Status

Both independent reviewers audited the initial post-J3 `results.md`, `numbers07.json`, `tables07.md`, `sympy_grader.py`, `analyze07.py`, and raw JSONLs, and converged on the exact same CRITICAL, MAJOR, and numerical findings. **Every real finding has been fixed and re-verified:**

| ID | Severity | Finding (Both Reviewers Agreed) | Fix Applied & Verification |
| --- | --- | --- | --- |
| **N1** | **MAJOR (Numbers)** | Three per-model `MAJ3 sides w/ J1` counts in initial `results.md` disagreed with `numbers07.json` (8B: 272 vs **268**, 14B: 298 vs **302**, LoRA: 126 vs **131**; pooled 570/607 was unaffected because 8B/14B errors canceled). | **FIXED.** Regenerated `results.md` directly from `numbers07.json`: 8B = **268/292 (91.8%)**, 14B = **302/315 (95.9%)**, LoRA = **131/154 (85.1%)**, pooled = **570/607 (93.9%)**. |
| **C1** | **CRITICAL (Code)** | `sympy_grader.py` fell back from parsed structured expressions to bare `\frac` (dropping leading minus) and `NUM_RE`, giving false positives on `-1477/10` vs `+1477/10` (row 277) and `1/2` vs `2`. | **FIXED.** Enforced strict structured-expression precedence (no fallback once structured expressions parse), preserved leading minus signs on `\frac`, and restricted `NUM_RE` fallback to plain numeric prose without fraction/radical/symbolic syntax. Verified with unit regression tests (`-1477/10` vs `147.7` → False; `1/2` vs `2` → False; reflexivity **0/937 False**). |
| **C2** | **CRITICAL (Code)** | `sympy_grader.py` graded 6 multi-region piecewise physics generators (`magnetic_field_solenoid`, `magnetic_field_toroid`, `*_coaxial_cable`) by extracting a single expression and ignoring region boundaries, violating `PROTOCOL.md §2.2`. | **FIXED.** Removed all 6 multi-region piecewise generators from `SINGLE_FORMULA_GENS` so `S` strictly abstains on them. Re-ran `sympy_grader.py` and `analyze07.py`. Agreement jumped to `S vs J2` = **95.4% ($\kappa = 0.882$)**, `S vs MAJ3` = **93.6% ($\kappa = 0.837$)**, 4-rater Fleiss' $\kappa$ = **0.796** (pooled) / **0.848** (all 3 models). |
| **C3** | **CRITICAL (Verdict)** | `analyze07.py` ignored `S` in `overall_call` and declared `grader_objection_closed_overall_still_inconclusive` even though `strict_all3_positive` was `False` for both models. | **FIXED.** Implemented explicit 3-way branch in `analyze07.py`: strict closure only when `any(strict_all3_positive)`; intermediate **`grader_objection_partially_resolved_s_subset_inconclusive`** when `MAJ3` and `HYB` lower bounds are > 0 but `S`-only CI crosses 0; downgrade otherwise. Updated `results.md` accordingly. |
| **M1** | **MAJOR (Stats/Prose)** | Consensus-relative FP/FN vs `HYB` is partly circular on S-abstain rows (`HYB = MAJ3`); AU's −38.5/−33.4 pp is net shift $(FP-FN)/n$, not FN rate; taxonomy is heuristic, not causal; informative-missingness claim overstated within-gen effect on 14B. | **FIXED.** Relabeled Section 5 as consensus-relative discrepancies with explicit circularity caveat, corrected net-shift wording, labeled Section 4 taxonomy as heuristic rule-based attribution, and reframed Section 3.1 honestly around between-generator difficulty heterogeneity (+16.1 / +29.1 pp on the 20 excluded harder generators vs +3.4 / +6.6 pp on the 25 S-defined generators). |
| **M2** | **MINOR (Code)** | `rel_close` arguments reversed at `sympy_grader.py:556`; collinearity `1e-9` absolute floor accepted `(1,0,0)` vs `(0,1e-10,0)`; hardcoded `/workspace/...` `sys.path` in `analyze07.py`; only 8 of 15 pairwise $\kappa$ pairs computed. | **FIXED.** Swapped `rel_close(cv.real, rv.real)`, removed absolute floor in `grade_normal_vector`, replaced hardcoded `sys.path` with relative `os.path.dirname(__file__)`, and computed all 15 pairwise comparisons among `{J1, J2, J3, S, AU, R}`. All 5 regression tests pass. |

---

## Final Post-Fix Verification Summary

- **Reproducibility:** All tables in `results.md` match post-fix `numbers07.json` and `tables07.md` exactly.
- **Post-fix Headline Gaps (Original − Matched, 95% generator paired bootstrap):**
  - `qwen3-8b`: `MAJ3` **+11.0 [+1.6, +20.6]**, `HYB` **+11.0 [+1.8, +20.6]**, `S` **+2.9 [−3.7, +9.8]** (25 gens, 57.5% cov)
  - `qwen3-14b`: `MAJ3` **+17.5 [+5.7, +29.6]**, `HYB` **+16.3 [+4.5, +28.5]**, `S` **+4.4 [−0.4, +10.4]** (25 gens, 54.4% cov)
  - `qwen3-8b-lora`: `MAJ3` **+82.2 [+73.5, +89.5]**, `HYB` **+81.9 [+73.7, +89.5]**, `S` **+86.7 [+75.1, +95.8]** (23 gens, 50.1% cov)
- **Consensus Verdict:** **PASS (post-fix)** — `grader_objection_partially_resolved_s_subset_inconclusive`; overall MathNet contamination-vs-difficulty verdict remains **inconclusive**.
