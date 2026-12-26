# Experiment 08 Results: Multi-Part, Piecewise, and Vector Deterministic SymPy Verifier v2

**Date:** 2026-12-26  
**Baseline:** `main` commit `2091aa2` (post Exp 07)  
**Frozen dataset:** All 2,811 Exp 05 rows across 45 generators (`qwen3-8b`: 937, `qwen3-14b`: 937, `qwen3-8b-lora`: 937).  
**Verification gates:** **23/23** unit & adversarial regression tests passing (including post-QA coaxial region-swap and tight $10^{-6}$ vector-collinearity tests); **0/937** reflexivity failures (`True=651, False=0, None=286`); **$0** paid API spend.  
**Locked Verdict (§2.6):** `grader_objection_inconclusive_s2_and_hyb2_mixed`

---

## Executive Summary

Experiment 08 expands Exp 07's deterministic SymPy verifier (`S1`) with structured handlers for 3D normal vectors, 2- and 3-region piecewise E&M fields, magnitude+direction unit vectors, and extractor wrapper cleanup. All numbers below are post-QA verified (see `qa/CONSENSUS.md`).

1. **Deterministic SymPy coverage clears the 60% eligibility gate on both pretrained models:**
   - **Qwen3-8B:** `S1` **57.52%** → `S2` **68.73%** (strict: 70.65%, **34** common matched/original generators, including **9/20** previously abstained generators).
   - **Qwen3-14B:** `S1` **54.43%** → `S2` **65.31%** (strict: 67.02%, **34** common generators, including **10/20** previously abstained generators).
   - **Qwen3-8B-LoRA (positive control):** `S1` **50.05%** → `S2` **59.77%** (**33** common generators).
   - **4-rater reliability (pooled 8B+14B, n = 1256 S2-defined rows):** Fleiss' $\kappa =$ **0.7831567615225759** (**82.48%** exact all-agree). Pairwise vs `S2`: `J2` (Phi-4) **93.39% ($\kappa=0.8508$)**, `MAJ3` **92.2% ($\kappa=0.8244$)**, `J1` **90.84% ($\kappa=0.7984$)**, `J3` **88.22% ($\kappa=0.736$)**, `AU` **60.99% ($\kappa=0.3068$)**.

2. **Equal-weighted paired `S2` is strictly positive on Qwen3-8B (+12.5 [+4.3, +22.2]) but crosses zero on Qwen3-14B (+2.6 [−5.0, +10.1]) after tightening coaxial region checks:**
   - **Qwen3-8B (`S2`, n=34):** **+12.5 [+4.3, +22.2] pp** (equal-weighted paired, B=10,000, seed=42) vs **-0.1 [-10.3, +11.4] pp** (ratio-of-sums, B=2,000, seed=0). Strict mode `S2_strict`: **+12.7 [+4.3, +22.9] pp**.
   - **Qwen3-14B (`S2`, n=34):** **+2.6 [-5.0, +10.1] pp** (equal-weighted paired) vs **-8.6 [-17.6, +0.3] pp** (ratio-of-sums). Strict mode `S2_strict`: **+3.3 [-2.7, +9.8] pp** (CI crosses zero).
   - **Qwen3-8B-LoRA (`S2`, n=33):** **+83.6 [+72.7, +93.5] pp** (equal-weighted) / **+82.9 [+71.3, +92.7] pp** (ratio-of-sums).
   - **Weighting-sensitivity caveat:** Because `S2` achieves higher per-generator matched coverage on easier scalar generators (8–10/10 matched rows) than on harder symbolic E&M generators (1–7/10 matched rows) while every generator has 1 original row, ratio-of-sums overweights easy generators in `matched` relative to `original`, shifting the point estimate by −11 to −12 pp. Equal-weighted generator pairing removes differential row-count weighting across generators, though outcome-dependent abstention within generators remains possible.

3. **`S2` catches real physics constant/exponent errors on original rows that fooled 2–3 LLM judges, shrinking `HYB2` on 8B:**
   - On Qwen3-8B originals, `S2` overruled `MAJ3` on `force_particle_infinite_plate` (missing factor of $1/2$, fooled all 3 judges) and `magnetic_field_solenoid` ($10^{-25}$ vs $10^{-7}$, fooled J2 and J3). On Qwen3-14B originals, `S2` and J2 caught `poynting_vector_coaxial_cable` (missing $1/\mu_0$ factor, fooled J1 and J3).
   - Full-benchmark `HYB2` (45 gens, ratio-of-sums) is **+8.2 [-1.0, +18.4] pp** on Qwen3-8B (CI crosses zero) and **+12.3 [+1.1, +24.3] pp** on Qwen3-14B (strictly positive). Excluding the 21 invalid/divergent reference rows (`HYB2_clean_refs`): **+7.7 [-1.4, +17.9] pp** (8B) and **+12.0 [+0.7, +24.1] pp** (14B).

4. **Two structural generator-side confounds documented by Exp 08 (motivating Exp 09):**
   - **Asymmetric invalid/divergent references:** `0` original rows vs **`13` matched** and **`8` unmatched** regenerations contain `NaN`/`oo`/`\infty`/`False` references.
   - **Canonical-to-random variable renaming proxy (31/45 generators with single-letter Jaccard < 0.7):** On Qwen3-14B, `HYB2` gap is **+16.8 [+1.6, +32.6] pp** on the 31 variable-renamed generators vs **+5.2 [-4.5, +15.2] pp** on the 14 variable-preserved generators (note: this Jaccard split is a textual proxy, not a causal test; Experiment 09 directly tests causal variable renaming via controlled isomorphic perturbation).

---

## Primary Results Table (from `numbers08.json`)

| Model | S1 Cov | S2 Cov | MAJ3 (45g, ratio) | HYB2 (45g, ratio) | HYB2 clean-refs (ratio) | S2 (eq-wt paired) | S2_strict (eq-wt) | S2 (ratio) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `qwen3-8b` | 57.52% | 68.73% | +11.0 [+1.6, +20.6] | +8.2 [-1.0, +18.4] | +7.7 [-1.4, +17.9] | +12.5 [+4.3, +22.2] (n=34) | +12.7 [+4.3, +22.9] (n=35) | -0.1 [-10.3, +11.4] |
| `qwen3-14b` | 54.43% | 65.31% | +17.4 [+5.7, +29.6] | +12.3 [+1.1, +24.3] | +12.0 [+0.7, +24.1] | +2.6 [-5.0, +10.1] (n=34) | +3.3 [-2.7, +9.8] (n=35) | -8.6 [-17.6, +0.3] |
| `qwen3-8b-lora` | 50.05% | 59.77% | +82.2 [+73.5, +89.5] | +80.6 [+71.7, +88.5] | +80.1 [+71.1, +88.2] | +83.6 [+72.7, +93.5] (n=33) | +84.1 [+73.4, +93.7] (n=34) | +82.9 [+71.3, +92.7] |

## Diagnostic Stratifications (Equal-Weighted Paired Generator Bootstrap, 95% CI)

| Subset | Qwen3-8B (`HYB2`) | Qwen3-8B (`S2`) | Qwen3-14B (`HYB2`) | Qwen3-14B (`S2`) |
| --- | --- | --- | --- | --- |
| Exp 07 25-gen subset | — | +6.3 [+1.2, +12.4] (n=25) | — | +6.3 [+1.3, +12.5] (n=24) |
| Newly covered 20-gen subset | +11.0 [-9.0, +31.5] (n=20) | +29.6 [+0.0, +59.3] (n=9) | +24.5 [+1.5, +48.0] (n=20) | -6.2 [-26.5, +14.7] (n=10) |
| Variable-preserved (14 gens, $J \ge 0.7$) | +9.1 [+1.3, +18.6] | +7.1 [+1.4, +15.0] (n=14) | +5.2 [-4.5, +15.2] | +5.7 [+0.0, +13.6] (n=14) |
| Variable-renamed (31 gens, $J < 0.7$) | +9.0 [-4.2, +22.9] | +16.3 [+3.5, +32.0] (n=20) | +16.8 [+1.6, +32.6] | +0.4 [-11.5, +11.9] (n=20) |
