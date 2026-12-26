# Experiment 09 Protocol: Controlled Isomorphic Variable-Renaming Perturbation, Independent-Corpus NLL Reference Models, and Multi-Family Open-Weight Breadth

**Date:** 2026-12-26  
**Baseline:** `main` commit `b01ffcd` (post Exp 08)  
**Hardware:** SNAP `skampere1` (NVIDIA A100-SXM4-80GB, GPU 2) — **$0 paid API spend**, 100% local cached open-weight HuggingFace models.

## 1. Scientific Motivation
Experiments 05–08 established that Qwen3-8B and Qwen3-14B show a +11 to +17 pp original-vs-matched accuracy gap under 3-judge `MAJ3` (+8 to +12 pp under SymPy-v2 `HYB2`) and a −0.36 to −0.49 nats/token raw NLL advantage on originals, yet **left pretraining contamination vs. generator/symbol-naturalness difficulty confounds unresolved** because:
1. Exp 05–08 evaluated only one model family (Qwen3) on matched controls.
2. Exp 05–06 NLL reference models (GPT-2, GPT-2-Medium/Large/XL) all shared WebText.
3. Exp 08 discovered that **31/45 generators replace canonical textbook variable names (`r, a, b, I, Q, x, y`) with randomized letters (`D, N, q, P, H, c, s`)** in regenerations, confounding surface-symbol naturalness with pretraining memorization.

## 2. Experimental Design (Three Complementary Arms)

### Arm A — Controlled Isomorphic Surface Perturbation (`ORIG` vs. `ISO` vs. `MATCHED`)
- Take the exact **45 original MathNet problems** (`ORIG`) and construct **45 mathematically isomorphic perturbations (`ISO`)** (`iso_dataset.jsonl`):
  - **35 `var_rename` generators:** Bijective symbol map renaming canonical single-letter math/physics variables to disjoint non-canonical letters in BOTH `question` and `reference`, holding numbers, digit lengths, and mathematical difficulty **100% identical**.
  - **10 `wording_only` generators (internal negative control):** Pure-numeric/no-variable originals with a harmless lead-verb synonym (`Find` → `Compute`, `What is` → `Determine`).
- **Additive Causal Decomposition:**
  $$\underbrace{\text{ORIG} - \text{MATCHED}}_{\text{Total gap}} = \underbrace{(\text{ORIG} - \text{ISO})}_{\text{Pure surface / variable-name effect}} + \underbrace{(\text{ISO} - \text{MATCHED})}_{\text{Instance / difficulty / number effect}}$$

### Arm B — Independent-Corpus Reference-Subtracted NLL ($M$ Statistic) Across 5 Target Models
- Compute per-token NLL (nats/token, bf16 teacher forcing on full `question + "\n" + reference` AND `question`-only) on all 532 items (45 `ORIG`, 45 `ISO`, 442 `MATCHED`) for:
  - **2 Independent-Corpus Reference Models:** `EleutherAI/pythia-6.9b` (The Pile) and `openai-community/gpt2-xl` (WebText).
  - **5 Target Models across 4 Independent Families:** `Qwen/Qwen3-8B-Base`, `Qwen/Qwen3-14B`, `meta-llama/Meta-Llama-3.1-8B-Instruct`, `deepseek-ai/deepseek-math-7b-instruct`, `mistralai/Mistral-7B-Instruct-v0.2`.
- Compute raw $\Delta\text{NLL}$ and reference-subtracted $M^{(r)} = \Delta\text{NLL}_f - \Delta\text{NLL}_r$ with 95% generator paired bootstrap (B = 10,000, seed = 42) for both `ORIG − MATCHED` and `ORIG − ISO`.
- **Interpretation:** If $M^{(r)} \approx 0$ (CI includes 0) on both independent reference corpora while raw $\Delta\text{NLL} < 0$, then the raw NLL advantage of originals is **corpus-general canonical-symbol naturalness**, NOT target-model pretraining memorization of MathNet!

### Arm C — Multi-Family Open-Weight Accuracy & Observable Difficulty Regression
- Greedy (`temperature=0`) generation on `ORIG` (45), `ISO` (45), and `MATCHED` (135 = 3 matched items/gen, seeded deterministically; plus full 442 matched from Exp 05 for Qwen3-8B/14B) across **4 independent model families**:
  - `Qwen/Qwen3-8B` & `Qwen/Qwen3-14B` (`ORIG` + `ISO` newly generated under identical prompt; plus Exp 05 `ORIG`/`MATCHED`)
  - `meta-llama/Meta-Llama-3.1-8B-Instruct` (`ORIG`, `ISO`, `MATCHED`)
  - `deepseek-ai/deepseek-math-7b-instruct` (`ORIG`, `ISO`, `MATCHED`)
  - `mistralai/Mistral-7B-Instruct-v0.2` (`ORIG`, `ISO`, `MATCHED`)
- Grade ALL outputs with **SymPy v2 (`S2`)** + local **Phi-4 (`J2`)** hybrid (`HYB2_phi4`: `S2`-first, Phi-4 fallback).
- Run OLS difficulty regression of `HYB2_phi4` correctness on `is_original`, `is_iso`, `question_len`, `n_numbers`, `max_digits`, and generator fixed effects.

## 3. Pre-Registered Locked Verdict Rule (§3)
- **`naturalness_and_surface_confound_dominant`:** On ≥ 3 of 5 target models, (i) raw $\Delta\text{NLL}(\text{orig}-\text{match}) < 0$ is largely explained by independent-corpus references ($|M^{(\text{Pythia-6.9B})}|$ shrinks by ≥ 50% vs raw $|\Delta\text{NLL}|$ or 95% CI includes 0) AND (ii) `ORIG − ISO` accounts for ≥ 40% of the `ORIG − MATCHED` accuracy gap (or `ORIG − MATCHED` itself crosses zero across non-Qwen families).
- **`pretraining_memorization_confirmed_multifamily`:** On ≥ 3 of 5 target models, BOTH $M^{(\text{Pythia-6.9B})}_{\text{orig}-\text{match}} < 0$ (95% CI upper bound < 0) AND `ORIG − ISO` accuracy gap > 0 (95% CI lower bound > 0) persist after subtracting Pythia-6.9B naturalness.
- **`mixed_or_family_specific_signal`:** Otherwise (e.g., strong signal in only 1–2 families, or NLL and accuracy decouple).
