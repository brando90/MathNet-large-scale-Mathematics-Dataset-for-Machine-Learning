# Experiment 11 Protocol: Condition-Blinded Dual-Family Reference & Grade Audit, Controlled-Exposure Dose-Response Calibration, and External GSM-Symbolic Replication

**Date:** 12-28-2026 (CST)
**Baseline:** `origin/main` commit `7b01349` (post-Exp 10 & Post-Exp-10 2-CLI ICML 2027 Readiness Consensus)
**Lock status:** Committed in its own pre-registration commit BEFORE any Arm 11A, 11B, or 11C evaluation output is generated.
**Budget:** `$0.00` new paid API spend. Uses only included subscription CLIs (`agy` Gemini 4 Carbon High + `codex` GPT-6.3-Astra High via `round-robin`, strictly zero `personal-claude` / `clauded` on hold) and free Stanford Network Analysis Project (SNAP) graphics processing units (GPUs) (or local Apple Silicon Metal Performance Shaders (MPS) fallback if SNAP GPUs are saturated).
**Internet policy for evaluations:** No internet during solver or NLL evaluation runs (cached local snapshots only after pre-run dataset/model download); Arm 11A blind grading reads only local frozen JSONL packets with zero web search.

---

## 1. Motivation (Directly Addressing the Top 3 Gaps from Post-Exp-10 Readiness Consensus)

The Post-Exp-10 2-CLI Readiness Audit (`paper/qa/ICML_2027_READINESS_POST_EXP10_27Dec2026/CONSENSUS.md`) rated the current manuscript `3/10 Reject` (stops at Study 06, ICML 2026 unanonymized preprint) and an honest rewrite around Studies 05–10 `5–6/10 Borderline`, identifying three decisive scientific gaps:
1. **Grading & reference fragility on Qwen3-8B (Gap #1, ranked #1 by both reviewers):** In Experiment 10, Qwen3-8B (`HYB2_phi4`, non-thinking, 2,048 tokens) shows `ORIG - MATCHED = +11.11 [+2.22, +20.74]` percentage points (pp) and `ORIG - ISO_v2 = +13.33 [+4.44, +24.44]` pp, while Qwen3-14B drops to `+0.00 [-8.15, +8.89]` pp and pooled non-Qwen is `+1.73 [-5.43, +9.14]` pp. Spot-checking revealed Phi-4 false positives on originals (`diff_eq_terminal_velocity#0`, `magnetic_field_toroid#0`), a last-box extraction bug on multipart ISO_v2 (`b_field_coaxial_cable#isov2_0`), and a physically erroneous generator reference (`electric_force_pointcharge` stating the field of `+5 nC` points *towards* the charge). Furthermore, the 4,096-token Qwen3-8B fallback had **no LLM judge grades** (protocol deviation from Exp 10 §B4), and on `S2=None` rows Phi-4 credited `4/10` ORIG vs `0/15` ISO_v2.
2. **Controlled-exposure dose-response calibration (Gap #2):** Experiment 05's LoRA positive control ran only one extreme point (10 epochs on 98 originals: `+81.7 pp`, `-1.60` nats/token, `87%` verbatim). It did not measure light/moderate exposure (`1, 2, 4, 8` epochs) or calibrate against zero-confound synthetic originals (`ORIG_fresh`, drawn from the same regeneration distribution as `MATCHED`) to quantify the naturalness confound floor versus minimum detectable exposure (MDE).
3. **External benchmark replication (Gap #3):** All likelihood and naturalness findings so far come from 45 MathNet generators (heavily E&M). Testing `apple/GSM-Symbolic` (100 original GSM8K problems vs 300 symbolic regenerations) with **temporally pre-GSM8K reference models** (`GPT-2-XL` 2019, `Pythia-6.9B` 2020 — both strictly predating GSM8K's October 2021 release, making pretraining memorization of GSM8K temporally impossible) directly tests whether original-vs-regeneration likelihood confounds generalize beyond MathNet and whether reference-subtracted likelihood (`M^(Pythia)`, `M^(GPT-2-XL)`) distinguishes real-world benchmark exposure from MathNet's naturalness confound.

---

## 2. Pre-Registered Experimental Arms

### Arm 11A — Exhaustive Reference Audit & Condition-Blinded Dual-Family Grading Audit (`$0.00`)

**Scope & Exact Denominators:**
1. **Reference Validity Audit (45/45 generators):** All `45` original MathNet question–reference pairs from `experiments/10_.../exp10_items.jsonl` are audited independently by TWO distinct model families (`agy` `gemini-4-carbon-high` and `codex` `gpt-6.3-astra high`, zero web search) plus explicit mathematical/SymPy verification. Each generator reference is labeled:
   - `VALID`: mathematically and physically correct and unambiguous,
   - `REF_ERROR`: mathematically or physically wrong reference (e.g., wrong sign/direction/formula),
   - `AMBIGUOUS_OR_DUP`: underspecified question/reference or duplicate generator (e.g., Statics copy of Kinematics).
   Disagreements between the two families are adjudicated explicitly via deterministic derivation + SymPy check and logged in `out/arm11a_ref_adjudication.jsonl`.
2. **Condition-Blinded Full-Response Grading Audit (272 blinded packets):**
   - **All 84** `S2=None` or `S2 != J2` rows of `qwen3-8b` primary (`2048` tokens, from Exp 10 `out/gen_qwen3-8b.jsonl`),
   - **All 89** `S2=None` or `S2 != J2` rows of `qwen3-14b` primary (`2048` tokens, from Exp 10 `out/gen_qwen3-14b.jsonl`),
   - **All 69** `S2=None` rows of `qwen3-8b` `fallback4096` (`4096` tokens, from Exp 10 `out/fallback4096/gen_qwen3-8b.jsonl`) — closing Exp 10's §B4 protocol deviation,
   - **30 stratified unanimous (`S2 == J2`) control rows** from `qwen3-8b` primary (`10` ORIG, `10` ISO_v2, `10` MATCHED, sampled deterministically with `seed=42`) to measure false-consensus error (such as broken references or last-box extraction failures where `S2` and `J2` agreed on the wrong verdict).
   - **Plus any row belonging to a generator flagged `REF_ERROR` in Step 1** that was not already in the 272 packets (audited identically under blinding so `AUDITED_MATH` is 100% consistent across all 225 rows of each run!).
3. **Strict Blinding Guarantee:** Every packet presented to both reviewers contains ONLY `{blind_id, question, generator_reference, model_response_full}`. All metadata (`id`, `gen`, `kind`, `model`, `S2`, `J2`, `finish`) is stripped and kept exclusively in `arm11a_blind_key.json`; packet order is randomly shuffled with `seed=42`.
4. **Dual Binary Labels per Packet:**
   - `matches_ref` (`0/1`): full model response reaches a final answer mathematically equivalent to `generator_reference` (ignoring `\boxed{}` last-box extraction artifacts),
   - `math_correct` (`0/1`): full model response reaches a mathematically and physically correct final answer to `question`, regardless of generator reference bugs.
5. **Adjudication & Transparency:** Both families run independently on identical blind batches. Inter-rater agreement (% exact match and Cohen's $\kappa$) is reported on both `matches_ref` and `math_correct`. Every disagreement is resolved deterministically (SymPy/algebraic verification ledger) and saved row-by-row in `out/arm11a_grade_adjudication.jsonl`. **Transparency requirement:** Arm 11A is explicitly reported as an *automated condition-blinded dual-family frontier + symbolic audit*, NOT human grading; every flipped row is tabulated so any human reader can audit all flips directly.

**Pre-Registered Primary Estimators & Verdict Rule (`H11A`):**
Using the exact Exp 10 equal-weighted generator-paired bootstrap (`B=10,000, seed=42`), compute `ORIG - MATCHED` and `ORIG - ISO_v2` on `qwen3-8b` (primary 2,048 and `fallback4096`) and `qwen3-14b` (primary 2,048) under:
- `HYB2_phi4` (unchanged Exp 10 baseline),
- `AUDITED_REF` (replaces `HYB2_phi4` on audited rows with adjudicated `matches_ref`),
- `AUDITED_MATH` (replaces `HYB2_phi4` on audited rows + all `REF_ERROR`-generator rows with adjudicated `math_correct`),
- `AUDITED_CLEAN` (`AUDITED_MATH` excluding duplicate Statics generator and any `REF_ERROR`/`AMBIGUOUS_OR_DUP` generators).
- **Verdict criterion (`H11A`):**
  - `qwen8b_gap_survives_audit`: Qwen3-8B `ORIG - MATCHED` 95% CI lower bound `> 0` AND `ORIG - ISO_v2` 95% CI lower bound `> 0` under `AUDITED_MATH` on **both** primary (`2048`) and `fallback4096`.
  - `qwen8b_gap_collapses_under_audit`: Either `ORIG - MATCHED` OR `ORIG - ISO_v2` 95% CI includes `0` under `AUDITED_MATH` on primary (`2048`), OR `fallback4096` `ORIG - MATCHED` 95% CI includes `0` under `AUDITED_MATH`.

---

### Arm 11B — Controlled-Exposure Dose-Response Calibration (Free GPU / MPS, `$0.00`)

**Design:**
- **Base model:** `Qwen/Qwen3-8B` if an `>= 40 GiB` free SNAP GPU (e.g. `skampere1` A100-80GB) is available after the Rule 38 cooldown; otherwise `Qwen/Qwen3-4B-Instruct-2507` (or `Qwen/Qwen3-1.7B` on 16 GiB RTX A4000 / local 64 GiB MPS) — exact model recorded before training starts and held fixed across all doses.
- **Two 45-item target splits (1 item per generator):**
  1. **`ORIG` (45 MathNet originals):** Carries MathNet's real `E=0` naturalness confound. Evaluated against `MATCHED_eval` (90 matched items = 2 per generator, disjoint from `ORIG_fresh`).
  2. **`ORIG_fresh` (45 zero-confound synthetic originals):** Deterministically draw 1 of the 3 Exp 09/10 matched items per generator (`seed=42`) as the exposed target; evaluate against the remaining 2 matched items per generator (`MATCHED_eval`, 90 items). By construction, `ORIG_fresh` and `MATCHED_eval` are drawn identically from the same matched regeneration distribution (**zero naturalness or difficulty confound at `E=0`**).
- **Exposure schedule:** Independent LoRA fine-tuning runs from the same `E=0` weights (`r=16, lora_alpha=32, lora_dropout=0.0, lr=2e-4, batch_size=8`, target modules `q,k,v,o,gate,up,down_proj`, matching Exp 05 `lora05.py`) for **`E ∈ {0, 1, 2, 4, 8}` epochs** on `ORIG` and separately on `ORIG_fresh` (9 runs: 1 shared `E=0` + 4 `ORIG` doses + 4 `ORIG_fresh` doses).
- **Measurements at each dose `E` (same-pass bf16/fp16 scoring):**
  1. Raw per-token & per-character `ΔNLL(target - MATCHED_eval)` on `question+reference` (`qr`) and `question` (`q`),
  2. Reference-subtracted `M^(Pythia-6.9B)` and `M^(GPT-2-XL)` (using fixed unexposed reference NLLs on the exact same `ORIG`, `ORIG_fresh`, and `MATCHED_eval` items),
  3. 16-token greedy verbatim continuation rate (`target` vs `MATCHED_eval`, matching Exp 05),
  4. Greedy non-thinking accuracy gap (`target - MATCHED_eval`, graded by deterministic SymPy v2 on SymPy-defined items + full audited comparison where applicable).
- **Pre-Registered Hypotheses (`H11B`):**
  - `H11B-1 (Zero-Confound Null Check)`: At `E=0` on `ORIG_fresh`, raw `ΔNLL`, `M^(Pythia)`, `M^(GPT-2-XL)`, verbatim rate, and accuracy gap all have 95% CIs containing `0`.
  - `H11B-2 (Confound Floor vs Minimum Detectable Exposure)`: Report the exact dose `E_raw*` where `|ΔNLL(ORIG_fresh)|` first exceeds `|ΔNLL(ORIG, E=0)|` (the naturalness confound floor), and test whether `M^(Pythia)` detects light exposure (`E=1, 2`) on `ORIG` with 95% CI `< 0` while verbatim continuation remains `< 10%`.

---

### Arm 11C — External Benchmark Replication on `apple/GSM-Symbolic` with Temporally Pre-GSM8K Reference Models (Free GPU / MPS, `$0.00`)

**Dataset (`prepare_arm11c_gsmsymbolic.py`):**
- Source: HuggingFace `apple/GSM-Symbolic` (`main` configuration), paired with the 100 original GSM8K test problems matched by `original_id`.
- Deterministic sample (`seed=42`): **100 original GSM8K problems** paired with **300 GSM-Symbolic regenerations** (`3` variants per original problem, `400` total items).
- Both `question` (`q`) and `question + answer` (`qr`, using the exact GSM8K / GSM-Symbolic solution text) are scored in a **single same-pass run per model** using the exact `score_text` teacher-forcing routine of Exp 10.

**Models:**
- **Temporally pre-GSM8K references (GSM8K released Oct 2021; pretraining exposure temporally impossible):**
  1. `openai-community/gpt2-xl` (WebText, 2019),
  2. `EleutherAI/pythia-6.9b` (The Pile, 2020; or `EleutherAI/pythia-2.8b` if 16GB VRAM requires, explicitly logged; `pythia-6.9b` preferred on A100/64GB MPS).
- **Post-2021 target open-weight LLMs (at least 3 distinct families):**
  3. `Qwen/Qwen3-8B-Base` (or `Qwen/Qwen3-8B` / `Qwen3-4B-Instruct-2507`),
  4. `meta-llama/Llama-3.1-8B-Instruct` (or `Llama-3.2-3B-Instruct`),
  5. `mistralai/Mistral-7B-Instruct-v0.2` (or `v0.3`),
  6. `deepseek-ai/deepseek-math-7b-instruct` (if locally cached on node).

**Pre-Registered Hypotheses (`H11C`):**
- `H11C-1 (Temporal Naturalness Audit on GSM-Symbolic)`: Measure `ΔNLL(ORIG - SYM)` (generator-paired bootstrap 95% CI, `B=10,000, seed=42`, per-token and per-character) on temporally pre-GSM8K `GPT-2-XL` and `Pythia-6.9B`. State directly whether GSM-Symbolic exhibits a pre-release naturalness gap (`CI < 0`) or is naturalness-neutral (`CI` contains `0`).
- `H11C-2 (Cross-Benchmark Reference-Subtracted Contrast)`: Compute `M^(Pythia)` and `M^(GPT-2-XL)` for every post-2021 target model on GSM-Symbolic (`qr` and `q`, per-token and per-char) and contrast directly with MathNet Exp 10.

---

## 3. Stopping Rules & Reporting
- Do not modify registered Exp 10 grades; all Exp 11 results live strictly in `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/`.
- Report every arm's exact denominators, CIs, failures, and caveats honestly, regardless of direction.
- Delete any temporary remote scratch directories on SNAP after pulling verified outputs into git and verifying SHA-256 hashes.
