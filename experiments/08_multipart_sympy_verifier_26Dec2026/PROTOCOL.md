# Experiment 08 Protocol: Multi-Part, Piecewise, and Vector Deterministic SymPy Verifier v2

**Date:** 2026-12-26  
**Baseline:** `main` commit `2091aa2` (post Exp 07)  
**Frozen input:** All 2,811 Exp 05 model-output rows across 45 generators (`qwen3-8b`: 937, `qwen3-14b`: 937, `qwen3-8b-lora`: 937), plus Exp 06 `J2` (Phi-4) and Exp 07 `J3` (Mistral-Small-24B) per-row grades.  
**Paid API spend:** $0 (100% deterministic CPU SymPy).

## 1. Scientific Motivation
In Experiment 07, the deterministic SymPy verifier (`S`) covered only 57.5% (Qwen3-8B) and 54.4% (Qwen3-14B) of rows (25 common generators — below the 60% eligibility gate), abstaining on 20 harder multi-part physics, vector, and symbolic generators where the largest original-vs-matched accuracy gaps (+16.1 pp on 8B, +29.1 pp on 14B) concentrated. Experiment 08 closes this abstention gap with a structured deterministic symbolic verifier (`S2`) to test whether the large gaps in those 20 harder generators survive deterministic verification.

## 2. Verifier Design & Hard Invariants
1. **Zero LLM calls.** Pure SymPy 1.14 + deterministic LaTeX/region/vector parsing + SI constant substitution + seeded 8-point randomized equivalence testing.
2. **New structured handlers (building on post-QA Exp 07 `sympy_grader.py`):**
   - **3D Normal Vectors (`normal_vector_plane`):** Parses `(a,b,c)`, `<a,b,c>`, `\langle a,b,c \rangle`, and `a\hat{i}+b\hat{j}+c\hat{k}`; verifies nonzero collinearity ($\vec{r} \times \vec{c} = \vec{0}$, $\vec{c} \neq \vec{0}$).
   - **3-Region Coaxial Cable Piecewise (`b_field`, `energy_flow`, `power_flow`, `poynting_vector`):** Parses inner (`r < a` → 0), middle (`a < r < b` → formula from `Eq(var, expr)` or `Eq(expr, var)`), and outer (`r > b` → 0). Piecewise candidates must match all 3 regions. Single-expression candidates with wrong middle expression grade `False`; single-expression candidates with matching middle expression abstain (`None`) under primary `S2` and grade `False` under strict sensitivity `S2_strict`.
   - **2-Region Piecewise (`magnetic_field_solenoid`, `magnetic_field_toroid`, `magnetic_field_wire`, `efield_nonuniform_spheres`):** Parses both regions (`inside`/`outside` or `d < R`/`d > R` or `r < r_1`/`r_1 < r < r_2`) and checks both deterministically.
   - **Directional & 2-Region Directional (`bfield_plane`, `magnetic_field_sheet`, `current_density`, `force_particle_infinite_plate`, `force_per_unit_length_wire`, `lorentz_force`):** Parses magnitude expression + unit-vector direction (`±i/±j/±k/±x/±y/±z`), folding leading minus signs into direction equivalence (`-expr \hat{z} \equiv +expr \langle -k \rangle`). Wrong magnitude grades `False` regardless of direction; matching magnitude without explicit direction abstains under `S2` and grades `False` under `S2_strict`.
   - **Single-Formula Cleanup:** Strips Exp 05 extractor wrappers (`<answer>...</answer>`, `<...>`, trailing `**`), maps `\mathcal{E}`/`\varepsilon` → `e`, and handles `Eq(lhs, rhs)` in either argument order.
   - **Invalid/Divergent Reference Tagging:** References containing `nan`/`NaN`/`oo`/`\infty`/`False` are explicitly tagged `ref_invalid_nan_or_inf` and abstained from `S2`, with counts reported by split.
3. **Mandatory Verification Gates:**
   - **Reflexivity:** 0 False on all 937 gold references (`sympy_grade_v2(gen, q, ref, ref) != False`).
   - **Regression Suite:** All 5 Exp 07 QA regression tests + 15 new Exp 08 adversarial tests must pass.

## 3. Primary Metrics & Locked Verdict Rule (§2.6)
- All matched gaps (`original − matched`, pp) report both (a) equal-weighted paired generator bootstrap (`B = 10,000, seed = 42`, primary for partial-coverage `S2` to avoid differential per-generator row-count weighting) and (b) Exp 05/06/07 ratio-of-sums generator bootstrap (`B = 2,000, seed = 0`, primary for 100%-coverage `MAJ3`/`HYB2` for apples-to-apples comparison).
- **Locked Verdict:**
  - `grader_objection_fully_resolved_deterministic_positive`: `S2` coverage ≥ 60% on both 8B and 14B AND 95% CI lower bound > 0 on both `S2` and `HYB2` for both models.
  - `grader_objection_resolved_hybrid_s2_inconclusive`: `S2` coverage ≥ 60% on both, `HYB2` lower bound > 0 on both, but `S2` CI crosses 0 on ≥ 1 model.
  - `grader_objection_partially_resolved_s2_under_coverage`: `S2` coverage < 60% on ≥ 1 model while `HYB2` > 0 on both.
  - `grader_objection_s2_positive_hyb2_mixed`: `S2` coverage ≥ 60% on both, `S2` equal-weighted 95% CI lower bound > 0 on both, while `HYB2` CI crosses 0 on ≥ 1 model.
  - `grader_objection_inconclusive_s2_and_hyb2_mixed`: `S2` coverage ≥ 60% on both, but neither `S2` nor `HYB2` has CI lower bound > 0 on both models (nor `S2` upper bound ≤ 0 on both).
  - `grader_artifact_detected`: `S2` coverage ≥ 60% and `S2` upper bound ≤ 0 on both models.

## 4. Pre-Registered Diagnostic Stratifications
1. Exp 07 25-generator subset vs. newly covered generators.
2. Variable-preserved generators (orig-vs-matched variable-set Jaccard ≥ 0.7) vs. variable-renamed generators (Jaccard < 0.7).
3. Clean-reference rows vs. invalid/divergent-reference rows.
