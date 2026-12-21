# Experiment 07: Deterministic SymPy Symbolic Verifier, 3rd Independent Open Judge (Mistral-Small-24B), and Audit of the 607 Disputed Rows

**Date:** 2026-12-20  
**Pre-registration commit:** committed before any Exp 07 grading or analysis run.  
**Repo baseline:** `main` commit `dfcf082` (after Exp 05 and Exp 06).

## 1. Motivation (Reviewer 2 Critique of Exp 05 / Exp 06)
In Exp 05 and Exp 06, the overall contamination verdict remained **inconclusive** in part because:
1. On pooled Qwen3-8B + Qwen3-14B (1,874 rows), the primary judge **J1** (Qwen3-32B) disagreed with the automatic number check **AU** on **607 rows** (292 in 8B, 315 in 14B) and disagreed with the second LLM judge **J2** (Phi-4, 14B) on **223 rows** (111 in 8B, 112 in 14B).
2. Exp 06's strict rule-based grader (**R**) abstained on all symbolic/physics expressions (leaving many generators uncovered) and used no symbolic computer algebra system.
3. No 3rd independent open LLM judge family was run, so when R abstained, ties between J1 and J2 defaulted to J1 — creating circularity in the majority vote.
4. No structured error taxonomy was performed on the 607 J1-vs-AU and 223 J1-vs-J2 disputed rows to measure asymmetric false-positive (FP) or false-negative (FN) grader bias between original and matched-regeneration problems.

## 2. Pre-registered Design

### 2.1 Dataset (Frozen from Exp 05 / Exp 06)
All 2,811 per-row model outputs from Exp 05 across all 45 generators:
- `qwen3-8b`: 937 rows (45 original, 442 matched, 450 unmatched; 883 with extracted `final`)
- `qwen3-14b`: 937 rows (45 original, 442 matched, 450 unmatched; 909 with extracted `final`)
- `qwen3-8b-lora` (positive control): 937 rows (45 original, 442 matched, 450 unmatched; 922 with extracted `final`)

### 2.2 Grader S: Deterministic SymPy + LaTeX/Numeric Symbolic Equivalence Verifier
A fully deterministic, zero-LLM verifier (`sympy_grader.py`) using SymPy 1.14 + regex/LaTeX normalization:
- **Extraction:** Uses the same `final` field extracted by Exp 05 `grade.py` (`final_line(response, finish)`), plus a fallback extractor for `\boxed{...}` inside the visible post-`</think>` text if `final` is present. Rows with `final is None` are marked `False` (unanswered, consistent with J1/J2).
- **Answer types handled deterministically:**
  1. **Boolean / Yes-No** (e.g., `perp_dot_product`): exact polarity match (yes/perpendicular vs no/not perpendicular).
  2. **Vectors / Tuples** (e.g., `normal_vector_plane`): extracts 3D vector components; for normal-vector problems checks exact match OR nonzero collinearity ($\mathbf{u} \times \mathbf{v} = \mathbf{0}$ with $\mathbf{u} \neq \mathbf{0}$).
  3. **Numeric & Closed-Form Constants** (e.g., `2.0*sqrt(51)`, `15000*pi`, `10*sqrt(51)/3`, floats, fractions, scientific notation): parses both reference and candidate via SymPy (`parse_expr` / LaTeX-to-SymPy converter) and checks exact symbolic simplification `simplify(a - b) == 0` OR numerical agreement within 1% relative tolerance (`|a - b| <= 0.01 * abs(b) + 1e-9`, matching Exp 05/06).
  4. **Symbolic Multivariable & Physics Expressions** (polynomials, `Eq(LHS, RHS)`, LaTeX fractions, Greek constants $\mu_0, \varepsilon_0, \pi$): parses both reference and candidate expressions into SymPy, substitutes SI physical constants ($\mu_0 = 4\pi \times 10^{-7}$, $\varepsilon_0 = 8.854187817 \times 10^{-12}$, $k_e = 1/(4\pi\varepsilon_0)$) when one side uses symbolic constants and the other uses numeric coefficients, and tests equivalence via (a) exact symbolic difference `simplify(ref - cand) == 0` or (b) deterministic randomized multi-point numerical evaluation (8 seeded positive test points, all within 1% relative tolerance).
  5. **Piecewise / Multi-part answers** (e.g., coaxial cable fields for $r < a$, $a < r < b$, $r > b$; magnetic fields above/below a sheet; magnitude + direction): checks all parseable sub-expressions/components; if a direction or multi-part clause cannot be parsed reliably, **abstains** (`None`) rather than guessing.
- **Abstention policy:** Returns `True`, `False`, or `None` (abstain) with a structured reason tag (`sympy_mode`). Coverage (fraction of rows with non-None verdict) is reported overall, per model, and per generator.

### 2.3 Grader J3: 3rd Independent Open Judge Family
- **Model:** `mistralai/Mistral-Small-24B-Instruct-2501` (Mistral AI, 24B parameters, ungated, bf16 on 4× RTX A4000 via vLLM, temperature 0, `max_tokens=16`).
- **Family independence:** J1 = Qwen3-32B (Alibaba), J2 = Phi-4 14B (Microsoft), J3 = Mistral-Small-24B-Instruct-2501 (Mistral AI) — three completely separate model families, pretraining pipelines, and tokenizers.
- **Prompt:** Identical to Exp 05/06 `grade.JUDGE` prompt.
- **Scope:** Run on **all 2,811 rows** (all rows with non-None `final`), covering 100% of the 607 J1-vs-AU disputed rows and 100% of the 223 J1-vs-J2 disputed rows with zero selection bias.

### 2.4 Composite Graders & Metrics
- **MAJ3:** True 3-judge majority vote across (J1, J2, J3) — no tie-breaking bias because 3 independent judges always have a strict majority (`J1 + J2 + J3 >= 2`).
- **HYB (Hybrid SymPy + 3-Judge Adjudication):** Uses deterministic SymPy verdict `S` whenever `S is not None`, falling back to `MAJ3` when `S is None`.
- **HYB-DIS (Conservative Hybrid):** Uses `MAJ3` whenever J1, J2, J3 are unanimous, and uses `S` (when defined) to adjudicate disputed rows.
- **Agreement statistics:** Pairwise raw agreement & Cohen's $\kappa$ for all pairs among {J1, J2, J3, S, AU, R}; 3-way exact agreement & **Fleiss' $\kappa$** across (J1, J2, J3), and 4-way Fleiss' $\kappa$ across (J1, J2, J3, S) on S-defined rows.
- **Matched accuracy gaps:** Original minus Matched (and Original minus Unmatched), in percentage points, with **generator-level paired bootstrap 95% CIs** (2,000 draws, seed 0, ratio-of-sums, identical to Exp 05/06 `analyze06.py`).

### 2.5 Disputed-Row Error Taxonomy
For BOTH disputed sets — **(i) the 607 J1-vs-AU disputed rows** (pooled 8B+14B) and **(ii) the 223 J1-vs-J2 disputed rows** (pooled 8B+14B) — using `HYB` (and cross-checked against `MAJ3` and `S`) as the reference consensus:
- Quantify J1, J2, J3, and AU false-positive (FP) and false-negative (FN) rates separately on **original** vs **matched** vs **unmatched** rows (testing for asymmetric grader bias that could inflate or deflate the original-vs-matched gap).
- Categorize every disputed row into mutually exclusive root-cause buckets:
  1. `auto_numeric_extraction_bug` (AU mis-parsed question numbers, scientific notation, fractions, or units)
  2. `symbolic_or_const_equivalence` (equivalent symbolic form, e.g., $\mu_0$ vs $4\pi\times 10^{-7}$, radicals, $\pi$, factored/expanded polynomials)
  3. `rounding_or_tolerance_edge` (near 1% tolerance boundary or rounding)
  4. `multipart_or_direction_mismatch` (magnitude right but direction/sign/piecewise condition wrong or omitted)
  5. `format_or_unanswered` (missing/truncated `Final answer:`, formatting noise)
  6. `judge_reasoning_error` (LLM judge hallucinated arithmetic or contradicted SymPy/majority)

### 2.6 Locked Verdict Update Rules
- **Grader-robustness of a model's matched gap:** A model's original-minus-matched gap is **grader-robust** iff its 95% generator-bootstrap lower bound is strictly $> 0$ under ALL THREE of: `MAJ3`, `HYB`, and `S` (on S-defined rows, provided S covers $\ge 60\%$ of rows and $\ge 25$ generators).
- **Overall MathNet contamination verdict:**
  - Exp 05/06 already established that recall/NLL (M) is neutral for Qwen3-14B-Base and number-swap was underpowered, so Exp 07 alone **cannot** upgrade the overall verdict to "confirmed contamination" (which would require independent-corpus NLL + larger number-swap).
  - Exp 07 **can downgrade** the verdict to "grader artifact / no robust gap" if NEITHER Qwen3-8B nor Qwen3-14B has a positive 95% CI lower bound under `MAJ3` and `HYB` (i.e. if the Exp 05/06 gap was driven by J1/J2 asymmetric grader error on the disputed rows).
  - Otherwise, if Qwen3-14B (and/or Qwen3-8B) remains strictly positive under `S`, `MAJ3`, and `HYB`, Exp 07 **closes the grader-artifact objection** (upgrading the grader leg from "mixed/disputed" to "resolved: gap is real, not a grader artifact"), while the overall contamination-vs-difficulty verdict remains **inconclusive** pending difficulty/swap controls.
