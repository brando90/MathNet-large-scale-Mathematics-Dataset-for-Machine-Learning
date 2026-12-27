# Experiment 10 Protocol: Repaired Isomorphic Perturbations, Prompt- and Budget-Matched Qwen3 Rerun, CPU Cleanup of Exp 05–09, and Corpus-Overlap Audit

**Date:** 2026-12-27 (CT)
**Baseline:** `main` commit `e19cd01` (Exp 09 `719c774` + ICML 2027 readiness audit `e19cd01`)
**Written:** before any Exp 10 GPU run and before any Exp 10 ISO_v2 item was scored.
**Hardware:** free SNAP GPUs, $0 paid API spend. Preferred node `skampere1` (A100-SXM4-80GB, local HF cache). If every `skampere1` GPU is occupied by other users' jobs, a GPU on another SNAP node may be used only if it is free and the same cached snapshots / library versions are available; the node and GPU are recorded in `results.md`. Other users' jobs are never touched.
**Models:** zero Anthropic/Claude usage anywhere (standing rule of 22 Dec 2026).

## 1. Motivation (from Exp 09 QA and the readiness audit)
1. 6 of the 35 Exp 09 `var_rename` items were not valid isomorphisms: `airport_temperature` (x→p collides with the point label p(200, 200)); `current_density` (mass m left unrenamed in the reference); `diff_eq_terminal_velocity` (v→u collides with the terminal speed u, and dv(t)/dt left unrenamed); `differential_equation` (dv(t)/dt left unrenamed); `efield_nonuniform_spheres` (subscripted r_1, r_2 left unrenamed); `power_flow_coaxial_cable` (I→P collides with the requested power P).
2. 7 of the 10 Exp 09 `wording_only` controls only prepended "Solve the following problem:"; the other 3 changed only the leading verb.
3. In Exp 09, Qwen3-8B/14B answered ORIG and ISO in thinking mode (60–69% length stops; 53/90 and 50/90 unclosed `<think>`), while their MATCHED rows came from Exp 05 (non-thinking, max 2,048 tokens, different prompt). ORIG−MATCHED and ORIG−ISO for Qwen were therefore not prompt- or budget-matched.
4. Exp 08 found 21 invalid/divergent reference rows (reference contains NaN / oo / ∞ / False): 13 matched, 8 unmatched, 0 original.
5. It was not checked whether the MathNet originals occur in The Pile (Pythia) or WebText/OpenWebText (GPT-2).

## 2. Arms

### Arm 0 — CPU-only cleanup (`cpu_cleanup.py` → `cpu_cleanup_numbers.json`)
Re-analysis of saved Exp 05–09 outputs only. For each model and grader available:
- ORIG − MATCHED accuracy gaps under **equal-weighted generator pairing** (mean over generators of per-generator means; the Exp 09 bootstrap) and **ratio-of-sums** (pooled correct / pooled rows), each with a generator-level paired bootstrap 95% CI (B = 10,000, seed 42).
- The same after dropping the 21 invalid/divergent reference rows identified by Exp 08 `sympy_v2_mode == "ref_invalid_nan_or_inf"`.
- Exp 09 ORIG − ISO on the full 35 `var_rename` generators and on the clean 29-item subset (35 minus the 6 defective).
- Every gap is labeled by grader: `AU` (Exp 05 automatic number check), `J1` (Exp 05 Qwen judge), `J2` (Phi-4), `J3` (Mistral-Small-24B), `MAJ3` (majority of J1, J2, J3), `S2` (SymPy v2), `HYB2` (S2, else MAJ3), `HYB2_phi4` (S2, else J2).

### Arm A — Repaired ISO_v2 (`build_iso_v2.py` → `iso_dataset_v2.jsonl`, `validate_iso_v2.py`)
- All 35 `var_rename` items must be mathematically valid bijections in question AND reference: no symbol collisions, no unrenamed bound symbols or derivatives, no stale source symbols in references. The 29 items that passed the Exp 09 QA audit are kept byte-identical to Exp 09; the 6 defective items are rebuilt with collision-free maps.
- All 10 `wording_only` controls are replaced by genuine, natural, meaning-preserving textbook rephrasings that keep every number and symbol and add no prefix.
- `validate_iso_v2.py` checks 45/45 items automatically (numeric-literal preservation, bijective round trip under the inverse map, no residual source symbols, no target-symbol collisions, wording controls differ substantially and share numbers/symbols) and includes unit tests.

### Arm B — GPU runs
- **B1 (Qwen3 unified prompt and budget):** `Qwen/Qwen3-8B` and `Qwen/Qwen3-14B` answer all 225 items (ORIG 45, ISO_v2 45, MATCHED 135 = the same 3 matched items per generator used for non-Qwen models in Exp 09) with the Exp 09 system prompt ("Solve the math or physics problem carefully. Put your final answer inside \\boxed{...}."), Qwen3 chat template with `enable_thinking=False`, `temperature=0`, `max_tokens=2048`. Target: length-stop rate < 5% per model and arm, and zero `<think>` blocks. If a model's length-stop rate is ≥ 5%, one pre-declared fallback rerun with `max_tokens=4096` (still non-thinking) is allowed and both are reported.
- **B2 (non-Qwen ISO_v2):** `Llama-3.1-8B-Instruct`, `DeepSeek-Math-7B-Instruct`, `Mistral-7B-Instruct-v0.2` answer the 45 ISO_v2 items with the exact Exp 09 prompt, chat template, `temperature=0`, `max_tokens=1536`. Exp 09 ORIG and MATCHED generations are reused only after verifying that the prompt text and decoding settings are identical; otherwise all 225 are rerun.
- **B3 (NLL):** exact per-token NLL (teacher forcing, bf16, same `score_text` as `run_nll_09.py`) on the 45 ISO_v2 items for `pythia-6.9b`, `gpt2-xl`, `qwen3-8b-base`, `qwen3-14b`, `llama-3.1-8b-inst`, `deepseek-math-7b-inst`, `mistral-7b-inst-v0.2`. To verify scoring identity, the 45 Exp 09 ISO items are rescored in the same process and compared with the saved Exp 09 NLL rows; ORIG and MATCHED NLL are reused from Exp 09 only if the rescored values match.
- **B4 (grading):** all new generations graded by SymPy v2 (`S2`) and local Phi-4 (`J2`); primary grader `HYB2_phi4` = S2 when defined, else J2.

### Arm C — Corpus overlap (`corpus_overlap_check.py` → `out/corpus_overlap.json`)
For each of the 45 originals, query free public indexes (Infini-gram API if reachable) for exact distinctive 8–15-gram spans of the question, plus the full normalized question. Record which index was queried and its coverage (e.g. Pile validation split vs full Pile; OpenWebText vs WebText). Report hits, misses, and unavailable indexes exactly; no claim beyond the queried coverage.

## 3. Metrics
- Accuracy gaps in percentage points: ORIG − MATCHED, ORIG − ISO_v2, ISO_v2 − MATCHED, for all 45 generators, the 35 `var_rename` generators, and the 10 `wording_only` generators; equal-weighted and ratio-of-sums; full set and clean-reference subset (dropping generators' invalid matched rows).
- NLL gaps (nats/token and nats/char) on question+reference (`qr`) and question only (`q`): ORIG − MATCHED, ORIG − ISO_v2; reference-subtracted M = ΔNLL_target − ΔNLL_reference for Pythia-6.9B and GPT-2-XL.
- Share of the ORIG − MATCHED NLL gap accounted for by ORIG − ISO_v2.
- OLS of `HYB2_phi4` correctness on is_original, is_iso, question length, max digits, model and generator fixed effects; design matrix must be full rank.
- Truncation / length-stop counts per model and arm.

## 4. Locked verdict rule (§4)
Applied to `HYB2_phi4` accuracy from the unified runs (Qwen: Arm B1; non-Qwen: Exp 09 ORIG/MATCHED + Exp 10 ISO_v2) and to `qr` per-token NLL.
For each of the 5 target models:
- `nll_explained`: raw ORIG − MATCHED NLL < 0 AND (Pythia-subtracted M shrinks the gap by ≥ 50% OR its 95% CI contains 0).
- `acc_surface_or_null`: ORIG − MATCHED CI contains 0, OR (ORIG − MATCHED > 0 AND ORIG − ISO_v2 ≥ 40% of ORIG − MATCHED).
- `mem_nll`: Pythia-subtracted M < 0 with CI upper bound < 0.
- `mem_acc`: ORIG − ISO_v2 > 0 with CI lower bound > 0.
Labels:
- `naturalness_and_surface_confound_dominant` if ≥ 3 of 5 models satisfy `nll_explained` AND `acc_surface_or_null`.
- `pretraining_memorization_confirmed_multifamily` if ≥ 3 of 5 satisfy `mem_nll` AND `mem_acc`.
- `mixed_or_family_specific_signal` otherwise.
The mechanical label is reported as computed. A separate post-QA scientific reading is written after the 2-CLI QA and labeled as such. Known weakness carried over from Exp 09 QA: `acc_surface_or_null` passes when ORIG − MATCHED is compatible with zero, so the per-model criteria are always shown.

## 5. Stopping rules
- Stop GPU work when all planned output files exist with the expected row counts (B1: 225 per Qwen model; B2: 45 per non-Qwen model; B3: 45 ISO_v2 + 45 Exp 09 ISO per NLL model; B4: one grade per generation).
- No reruns chosen after looking at accuracy, except the single pre-declared truncation fallback in B1.
- Remote scratch (`/lfs/skampere1/0/brando9/mathnet_exp10/` and any Exp 10 files in `/dev/shm`) is deleted after outputs are copied to the repository.
