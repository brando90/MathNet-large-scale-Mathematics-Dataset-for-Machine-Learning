# Experiment 12 Pre-Registration (`PREREG.md` / `PROTOCOL.md`): Deterministic GSM-Symbolic Accuracy-vs-Naturalness Test, Putnam-AXIOM Temporal Replication, and Three-Company Blinded Audit Completion

**Date:** 12-29-2026 (CST)
**Baseline commit:** `origin/main` at `cdfb76b` (Post-QA Uniform Experiment 11)
**Lock status:** Committed and pushed to `origin/main` in its own pre-registration commit **strictly before** any Arm 12A, 12B, or 12C model generation, likelihood scoring, or third-family blind grading output is collected (Scientific Rigor 12, 12-28-2026).
**Budget:** `$0.00` new paid API spend (free Stanford Network Analysis Project [SNAP] compute + included subscription command-line interfaces [CLIs]: Cursor Ultra `grok-4.7-high`, Antigravity `gemini-4-carbon-high`, and Stanford Codex `gpt-6.3-astra`).
**Internet policy:** **No internet** during all solver generations, negative log-likelihood (NLL) scoring, and condition-blinded grading (`HF_HUB_OFFLINE=1` local cached snapshots; blind graders execute in read-only/ask mode inside isolated `/tmp` directories with web search disabled and zero repository access).

---

## 1. Scientific Motivation & Exact Wave-1 Senior Area Chair Gaps Targeted

Independent dual-family Senior Area Chair (SAC) quality-assurance reviews of Study 11 (`experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/qa/CONSENSUS.md`, `paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md`, and root `README.md` Rank 13) identified three decisive `$0.00` empirical closures needed to strengthen the paper for International Conference on Machine Learning (ICML) 2027 and Transactions on Machine Learning Research (TMLR):

1. **Arm 12A — Deterministic GSM-Symbolic Accuracy vs. Pre-2021 Reference Naturalness (ranked #1 `+0.8–1.0` ICML score-upgrade test by both SAC reviewers):** Study 11 Arm 11C measured likelihood only on `apple/GSM-Symbolic` (`100` Oct-2021 GSM8K originals vs. `300` variants). Scoring greedy solving accuracy across all five primary post-2021 target models (plus a 32B within-family scale check) using **100% deterministic integer/rational equivalence against `#### <number>` (zero LLM judge)** directly tests whether GSM-Symbolic accuracy drops vanish or persist when pre-2021 reference naturalness shift is zero/reversed ($\Delta\text{NLL}_{\text{ref}} \ge 0$), and whether paired accuracy drops track pre-2021 naturalness ($\Delta\text{NLL}_{\text{ref}}$) or reference-subtracted excess likelihood ($M^{(\text{ref})}$).
2. **Arm 12B — Third-Benchmark Olympiad Replication on `Putnam-AXIOM` with a Built-In Pre-2020 vs. Post-2021 Temporal Quasi-Experiment (`README.md` Rank 13):** Extends the cross-benchmark audit from two benchmarks (undergraduate textbook `MathNet` and grade-school `GSM-Symbolic`) to a **third generator benchmark in Olympiad mathematics** (`Putnam-AXIOM`, Gulati et al., ICML 2025, `arXiv:2508.08292`: `100` Putnam originals `1938–2023` paired with `300` strictly string-distinct Python functional variations created in `2024–2025`). Crucially, `Putnam-AXIOM` spans **both** historical problems predating the reference corpora (`year <= 2019`, $n=85$) **and** post-Pile exams (`year >= 2021`, $n=13$: 2021 and 2023 Putnam exams) where exposure of *both* originals and variations is temporally impossible for `GPT-2-XL` (2019 WebText) and `Pythia-6.9B` (2020 Pile)—providing a direct test of **reference-model exposure shift** alongside template naturalness.
3. **Arm 12C — Three-Company Blinded Audit Completion (`Google Gemini + OpenAI Codex + xAI Grok-4.7-High`) & Zero-Control-Reuse Verification on MathNet Arm 11A:** Resolves both remaining reservations in `qa_codex_postfix_confirm.md` (`C3`): (a) introduces an independent **third frontier company** (`xAI Grok-4.7-High` via Cursor Ultra `agent --mode ask`) across all `45` generator references and all `334` blind response packets (plus `15` fresh blind packets) to form an override-free **3-company blind majority vote (`MAJ3_BLIND_MATH`, `MAJ3_BLIND_REF`)** across all 47 two-family grade disagreements and 10 reference disagreements; and (b) freshly blind-grades all `5` `REF_ERROR`-generator content hashes that previously overlapped the 30-row `unanimous_ctrl` stratum across all three companies (`arm12c_fresh_referr_packets.jsonl`), guaranteeing **0/30 `unanimous_ctrl` packets touch any scored row**.

---

## 2. Frozen Input Artifacts & SHA-256 Locks

All input JSONL files exist and are locked prior to data collection:
- `../11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11c_gsmsymbolic_400.jsonl`: `474635072ad904561a7d977f5197f6fc9d0cee5d53ea81b2251f342786873b51` (`400` rows: `100` GSM8K originals + `300` `apple/GSM-Symbolic` variants; `400/400` verified non-negative integer `#### <number>` gold answers)
- `arm12b_putnam_axiom_400.jsonl`: `e0d6ff68e99dc22d543139aa3ab4b63bcde6ee60135a552b182cc3dd55e4d6f4` (`400` rows: `100` `Putnam-AXIOM_Variations_v4` originals [`85` `pre_pile_le2019`, `2` `boundary_2020`, `13` `post_pile_ge2021`] + `300` strictly string-distinct variations [`189` `variable`, `108` `constant`, `3` `significant`], 3 per template, `seed=42`)
- `../11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11a_ref_packets.jsonl`: `9aa9dda9a063f42b4d3b436eae22d41c4d38acd49cedec0b2bd295e8311eddd2` (`45` MathNet generator reference packets)
- `../11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11a_blind_packets.jsonl`: `acb77885215a8c296a0a83ca2cd38a396a04ca7cb6f4b220eb3ea3997b219d3c` (`272` initial blind grade packets)
- `../11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11a_extra_packets.jsonl`: `fdf5bd122ff87ad54644f1ce089c674cc1ddcbac87b73a276331e04de8b42110` (`62` extra completion blind grade packets)
- `arm12c_fresh_referr_packets.jsonl`: `e816666dbbbeb9a2a1bb094c35bb628a09fb9b493156f673c5007db8248519b7` (`15` blind packets: `5` `REF_ERROR` hashes previously covered only by `unanimous_ctrl` + `10` balanced decoys, `seed=42`)

---

## 3. Exact Prompts, Model Variants, Decoding Settings, and Scorers

### 3.1 Arm 12A — Deterministic GSM-Symbolic Accuracy & Paired Naturalness Analysis

- **Primary post-2021 target solver models (`m = 5`, matching Studies 09–10 accuracy panel):**
  1. `qwen3-8b`: `Qwen/Qwen3-8B` (snapshot `b968826d9c46dd6066d109eabc6255188de91218`), non-thinking chat template (`enable_thinking=False`)
  2. `qwen3-14b`: `Qwen/Qwen3-14B` (snapshot `40c069824f4251a91eefaf281ebe4c544efd3e18` / standing local vLLM `Qwen/Qwen3-14B` on `mercury1:18500`), non-thinking (`enable_thinking=False`)
  3. `llama-3.1-8b-inst`: `meta-llama/Llama-3.1-8B-Instruct` (snapshot `0e9e39f249a16976918f6564b8830bc894c89659`)
  4. `deepseek-math-7b-inst`: `deepseek-ai/deepseek-math-7b-instruct` (snapshot `0a5828f800a36df0fd7f0ed581b983246c0677ff`)
  5. `mistral-7b-inst-v0.2`: `mistralai/Mistral-7B-Instruct-v0.2` (snapshot `41b61a33a2483885c981aa79e0df6b32407ed873`)
- **Auxiliary within-family scale anchor (reported separately from the 5-model primary pool):**
  6. `qwen3-32b-awq`: `Qwen/Qwen3-32B-AWQ` (standing local vLLM on `mercury1:18501`), non-thinking (`enable_thinking=False`)
- **Same-pass NLL completion for `qwen3-8b` instruct:** In addition to Arm 11C's 7 saved NLL files (`gpt2-xl`, `pythia-6.9b`, `qwen3-8b-base`, `qwen3-14b`, `llama-3.1-8b-inst`, `deepseek-math-7b-inst`, `mistral-7b-inst-v0.2`), we score `qwen3-8b` instruct (`b968826d9c46dd6066d109eabc6255188de91218`) with the exact same `score_text` routine on all 400 items so every solver in the 5-model primary pool has both exact paired accuracy and its own exact paired NLL (while also reporting `qwen3-8b-base` NLL sensitivity).
- **Exact Solver User Prompt (single-turn chat message `role="user"`):**
  ```text
  Solve the following math word problem concisely step-by-step (in at most 6 short lines). On the final line, write ONLY `#### <number>` with the final numeric answer (digits, optional minus sign and decimal point, no units or currency symbols).

  Problem:
  {question}
  ```
- **Decoding settings:** Greedy (`temperature=0.0` / `do_sample=False`), `max_new_tokens=384` (`512` on vLLM), offline `HF_HUB_OFFLINE=1` / `127.0.0.1` loopback. For batched HuggingFace `AutoModelForCausalLM.generate` (left-padded `bfloat16`), a per-sequence `StoppingCriteria` marks sequence $b$ complete only after it emits a newline-terminated `#### <number>\n` or `eos_token_id` and halts the batch only once all sequences in the batch are complete (or reach `384` tokens), preventing premature stopping of other sequences.
- **Deterministic Zero-Judge Numeric Scorer (`grade_gsm_numeric`):**
  - Gold value $g \in \mathbb{Q}$: parsed from `#### <number>` in `reference` (all 400 verified exact integers).
  - Primary parser (`strict_marker`): strip `<think>...</think>`, then extract the **last** occurrence in priority order of: (1) `####\s*([-+]?\$?\s*[0-9,]+(?:\.[0-9]+)?(?:\s*/\s*[0-9,]+)?)`, (2) `\boxed{...}` (converting `\frac{a}{b}` / `\dfrac{a}{b}` to `a/b`, stripping `\$`, `\%`, `,`, `\text{...}`), or (3) `(?:final answer|the answer is)[:\s=]*([-+]?\$?\s*[0-9,]+(?:\.[0-9]+)?(?:\s*/\s*[0-9,]+)?)`. Convert to `Fraction` (or `Decimal`); score `1` iff `|pred - g| <= 1e-6 * max(1, |g|)`, else `0` (`None`/unparsed scored `0`).
  - Secondary parser sensitivity (`lenient_last_num`): if `strict_marker` finds no marker, extract the last standalone number in the response.

### 3.2 Arm 12B — Putnam-AXIOM Third-Benchmark Same-Pass NLL & Temporal Split

- **Models (`7/7`, matching Study 10 Table 1 and Study 11 Arm 11C Table 4):**
  - Pre-2021 reference models: `gpt2-xl` (`openai-community/gpt2-xl`, 2019 WebText), `pythia-6.9b` (`EleutherAI/pythia-6.9b`, 2020 Pile).
  - Post-2021 target models (`m = 5`): `qwen3-8b-base`, `qwen3-14b`, `llama-3.1-8b-inst`, `deepseek-math-7b-inst`, `mistral-7b-inst-v0.2`.
- **Exact Same-Pass Teacher-Forced Scoring (`run_arm12b_putnam_nll.py`):**
  - Single PyTorch process per model (`AutoModelForCausalLM`, `bfloat16` on Xeon AMX / CUDA, `float32` on Zen 3 CPU if needed; never mixing engines within a model).
  - `q = item["question"]`, `qr = item["question"] + "\n" + item["reference"]`, `max_len = 1024`.
  - Right-padded batched causal cross-entropy (`attention_mask=1` on real tokens, `0` on right-pad tokens; `labels=-100` on pad tokens) with mandatory **10-item internal consistency assertion** confirming `max |batched_nll - single_item_nll| < 1e-4` nats/token on every model run before writing output.

### 3.3 Arm 12C — Three-Company Blinded Audit Completion (`Google + OpenAI + xAI`)

- **Third independent frontier company:** `xAI Grok-4.7-High` invoked headlessly via Cursor Ultra (`agent --mode ask --model grok-4.7-high -p <prompt>`) inside an empty temporary directory `/tmp/exp12c_grok_...` with zero repository files and explicit no-web-search/no-file-read prompt instructions.
- **Exact Prompts:** Verbatim `build_ref_prompt` (`45` generator references in 3 batches of 15) and `build_grade_prompt` (`272` initial + `62` extra + `15` fresh `REF_ERROR`/decoy blind packets = `349` packets, raising the defensive middle-truncation threshold from `12,000` to `25,000` chars so **0/349 packets undergo truncation**!).
- **Fresh 3-Company Grading of the 15 `arm12c_fresh_referr_packets.jsonl` Packets:** Graded independently under blinding by all three companies (`agy` `gemini-4-carbon-high`, `codexd-su` `gpt-6.3-astra`, and `agent` `grok-4.7-high`), replacing all 5 `REF_ERROR` content hashes that previously overlapped `unanimous_ctrl` so **0/30 `unanimous_ctrl` packets touch any scored row**.

---

## 4. Pre-Registered Statistical Hypotheses & Multiple-Comparison Corrections

All template/generator confidence intervals use equal-weighted paired percentile bootstrap (`B = 10,000`, `seed = 42`) resampling the independent template clusters (`G = 100` templates in Arms 12A and 12B; `G = 45` [or clean subset] generators in Arm 12C). Two-sided paired $p$-values use exact/10,000-draw sign-flip permutation across template cluster differences $d_g$ (`seed = 42`, Phipson–Smyth `(1 + #{|T_b| >= |T_obs|}) / (B + 1)`), adjusted within each hypothesis family via the **Holm–Bonferroni step-down procedure** at family-wise error rate $\alpha = 0.05$.

### Family A (Arm 12A — GSM-Symbolic Accuracy vs. Naturalness)
- **`H12A-1` (Per-Model & Pooled Deterministic Accuracy Gaps, Holm $m = 5$ primary models):** Test $H_0: \Delta\text{Acc}_m = \text{Acc}_m(\text{ORIG}) - \text{Acc}_m(\text{SYM}) = 0$ across the 100 templates under `strict_marker` for each of the 5 primary post-2021 models (Holm–Bonferroni $m = 5$), plus report the 5-model pooled equal-weighted template mean and `qwen3-32b-awq`.
- **`H12A-2` (Zero-Naturalness-Advantage Stratum Test, Holm $m = 4$ pre-2021 reference strata):** Restrict paired contrasts $(i, v)$ to symbolic variants that are **at least as natural as the original** to temporally pre-GSM8K reference models ($\Delta\text{NLL}_{\text{ref}}(i,v) = \text{NLL}_{\text{ref}}(\text{ORIG}_i) - \text{NLL}_{\text{ref}}(\text{SYM}_{i,v}) \ge 0$):
  1. `Pythia-6.9B` Q+A $\Delta\text{NLL}_{qr} \ge 0$ (`70/300` pairs, `41` templates),
  2. `GPT-2-XL` Q+A $\Delta\text{NLL}_{qr} \ge 0$ (`74/300` pairs, `45` templates),
  3. `Pythia-6.9B` Q-only $\Delta\text{NLL}_{q} \ge 0$ (`38/300` pairs, `23` templates),
  4. `GPT-2-XL` Q-only $\Delta\text{NLL}_{q} \ge 0$ (`56/300` pairs, `37` templates).
  Test 5-model pooled equal-template-weighted $\Delta\text{Acc}$ in each stratum (Holm–Bonferroni $m = 4$):
  - `accuracy_drop_persists_without_naturalness_gap`: pooled $\Delta\text{Acc} > 0$ with $p_{\text{Holm}} < 0.05$ in at least both Q+A zero-naturalness strata (`#1` and `#2`).
  - `accuracy_drop_collapses_when_naturalness_matched`: 95% template bootstrap CIs include `0` across `#1`–`#4`.
- **`H12A-3` (Clustered Within-Pair Regression of Accuracy Drop on Pre-2021 Naturalness vs. $M^{(\text{Pythia})}$, Holm $m = 4$ focal predictors):** Across `5 primary models × 300 pairs = 1,500` pairs, regress pairwise accuracy advantage $y_{m,i,v} = \mathbb{I}[\text{orig}_{m,i}\text{ ok}] - \mathbb{I}[\text{sym}_{m,i,v}\text{ ok}]$ on model fixed effects, answer-magnitude shift $\Delta\log_{10}(|\text{ans}|+1)$, question character-length shift $\Delta L_q / 100$, and each focal predictor (100-template cluster bootstrap SEs/CIs & cluster-permutation $p$-values, Holm $m = 4$): (1) $-\Delta\text{NLL}_{\text{Pythia}, q}$, (2) $-\Delta\text{NLL}_{\text{GPT-2-XL}, q}$, (3) $-M^{(\text{Pythia})}_{m, qr}$, (4) $-M^{(\text{Pythia})}_{m, q}$ (plus a joint horse-race specification including both pre-2021 naturalness and $M^{(\text{Pythia})}$).

### Family B (Arm 12B — Putnam-AXIOM Olympiad NLL & Temporal Split)
- **`H12B-1` (Pre-2021 Reference Naturalness / Exposure Test on All 100 & Post-Pile `year >= 2021` Templates, Holm $m = 4$):** Test $H_0: \Delta\text{NLL}_{\text{ref}}(\text{ORIG} - \text{VAR}) = 0$ on `qr` and `q` for `GPT-2-XL` and `Pythia-6.9B` on:
  - All 100 templates (`n = 100`), and
  - Strictly post-Pile `post_pile_ge2021` templates (`n = 13`, 2021 & 2023 Putnam exams where pretraining exposure is temporally impossible for both 2019 `GPT-2-XL` and 2020-Pile `Pythia-6.9B`; Holm $m = 4$ across `{GPT-2-XL, Pythia-6.9B} × {q, qr}` on `post_pile_ge2021`).
- **`H12B-2` (Temporal Era Shift & Target Reference-Subtracted Residuals, Holm $m = 5$ targets):**
  1. Two-sample template-bootstrap & 10,000-draw permutation test of $\Delta_{\text{era}} = \Delta\text{NLL}(\text{year} \le 2019, n=85) - \Delta\text{NLL}(\text{year} \ge 2021, n=13)$ for `GPT-2-XL`, `Pythia-6.9B`, and 5-target pooled $M^{(\text{Pythia})}$.
  2. Test Q+A per-token $M^{(\text{Pythia})}$ across all 5 post-2021 target models on all 100 templates (Holm–Bonferroni $m = 5$), alongside the full 4-normalization matrix (`Q+A tok`, `Q+A char`, `Q-only tok`, `Q-only char` vs. `Pythia-6.9B` and `GPT-2-XL`) and `variable` vs. `constant`/`significant` variation-type breakdown.

### Family C (Arm 12C — Three-Company Blinded Audit & Zero-Control-Reuse MathNet Estimators)
- **`H12C-1` (Three-Company Inter-Rater Reliability & Blind Majority MathNet Gaps, Holm $m = 4$):** Report 3-company Fleiss' $\kappa$ and all three pairwise Cohen's $\kappa$ values on the 45 generator references and all 309 strictly non-control blind response packets (`0/30` `unanimous_ctrl` reuse). Test Qwen3-8B `ORIG - ISO_v2` and `ORIG - MATCHED` under override-free **3-company blind majority (`MAJ3_BLIND_MATH`)** at both 2,048 and 4,096 tokens (Holm–Bonferroni $m = 4$ across `{O-I, O-M} × {2048, 4096}`), alongside `AUDITED_MATH_NOCtrlReuse` (2-company intersection with fresh `REF_ERROR` packets), `UNAN3_MATH` (3-of-3 unanimity), `GROK_MATH` (standalone xAI), `S2_FALLBACK_NOCtrl` (Codex post-fix diagnostic), and `MAJ3_CLEAN` (generators rated `VALID` non-duplicate by $\ge 2/3$ and $3/3$ companies).

---

## 5. Ready-to-Paste Anonymous OSF / AsPredicted Pre-Registration Draft (ICML 2027 Rigor 12)

> **Title:** Auditing Original-versus-Regeneration Contamination Diagnostics Across Generator-Based Mathematical Benchmarks (Wave-2 Confirmatory Extension: GSM-Symbolic Accuracy-vs-Naturalness, Putnam-AXIOM Temporal Split, and Three-Family Blinded Grading)
>
> **1. Data collection status:** Have any data for this wave been collected prior to this pre-registration?
> **Answer:** Existing baseline likelihood scores on MathNet (45 generators) and GSM-Symbolic (400 items) and two-auditor blind grades (334 packets) were collected in earlier locked waves. **Zero** data have been collected yet for the three confirmatory extensions registered here: (A) solver accuracy generations on the 400 GSM-Symbolic items, (B) likelihood scores on the 400 Putnam-AXIOM items, and (C) third-family (`grok-4.7-high`) blind reference/response grades and fresh `REF_ERROR` non-control replacement grades.
>
> **2. Hypotheses:**
> - **H-A (GSM-Symbolic Accuracy vs. Pre-2021 Naturalness):** We test (1) whether five post-2021 open-weight LLMs exhibit positive original-minus-symbolic deterministic accuracy gaps on 100 GSM8K originals vs. 300 GSM-Symbolic regenerations; (2) whether pooled accuracy drops vanish or persist in the zero-naturalness-advantage subsample where pre-2021 reference models (`GPT-2-XL` 2019, `Pythia-6.9B` 2020 Pile) assign $\Delta\text{NLL}_{\text{ref}}(\text{ORIG}-\text{SYM}) \ge 0$; and (3) whether paired within-template accuracy drops correlate with pre-2021 naturalness shift $-\Delta\text{NLL}_{\text{ref}}$ or reference-subtracted excess likelihood $-M^{(\text{Pythia})}$.
> - **H-B (Putnam-AXIOM Olympiad Temporal Replication):** Across 100 Putnam originals (`85` from `1938–2019`, `2` from `2020`, `13` from `2021–2023`) vs. 300 string-distinct Python functional variations (`2024–2025`), we test whether pre-2021 reference models (`GPT-2-XL`, `Pythia-6.9B`) assign lower NLL to originals even on the temporally post-Pile `2021–2023` stratum ($n=13$), and whether reference-model historical exposure (`<=2019` vs. `>=2021`) shifts reference-subtracted residuals $M^{(\text{ref})}$.
> - **H-C (Three-Company Blinded Grading on MathNet):** Adding an independent third frontier family (`grok-4.7-high`) under strict condition blinding across all 45 generator references and 309 non-control response packets (with zero control-stratum reuse), we test whether Qwen3-8B's `ORIG - ISO_v2` accuracy gap remains statistically indistinguishable from zero under 3-family majority voting (`MAJ3_BLIND_MATH`) at both 2,048 and 4,096 token budgets.
>
> **3. Dependent variables & exact prompts:**
> - **Arm A:** Deterministic binary exact numeric match (`1/0`, tolerance `1e-6 * max(1, |gold|)`) extracted from greedy (`temperature=0`, `max_new_tokens=384`, non-thinking) responses to: `"Solve the following math word problem concisely step-by-step (in at most 6 short lines). On the final line, write ONLY #### <number> with the final numeric answer (digits, optional minus sign and decimal point, no units or currency symbols).\n\nProblem:\n{question}"` (matching last `#### <number>`, `\boxed{<number>}`, or `Final answer: <number>`).
> - **Arm B:** Single-process teacher-forced per-token and per-character NLL (`q` and `q + "\n" + solution`, `max_len=1024`) and reference-subtracted residuals $M^{(r)} = \Delta\text{NLL}_{\text{target}} - \Delta\text{NLL}_{r}$.
> - **Arm C:** Condition-blinded binary `matches_ref` and `math_correct` (`0/1`) and 3-class reference validity (`VALID`, `REF_ERROR`, `AMBIGUOUS_OR_DUP`) using fixed blinded JSON prompts with all model/condition metadata stripped.
>
> **4. Conditions & sample sizes (frozen by SHA-256 prior to run):**
> - **Arm A:** `N = 400` items (`100` Oct-2021 GSM8K originals, `300` `apple/GSM-Symbolic` variants, 3 per template, `seed=42`) $\times$ `5` primary target models (`Qwen3-8B`, `Qwen3-14B`, `Llama-3.1-8B-Instruct`, `DeepSeek-Math-7B-Instruct`, `Mistral-7B-Instruct-v0.2`) + `1` scale check (`Qwen3-32B-AWQ`).
> - **Arm B:** `N = 400` items (`100` `Putnam-AXIOM` originals, `300` string-distinct variations, 3 per template, `seed=42`) $\times$ `7` models (`GPT-2-XL`, `Pythia-6.9B`, `Qwen3-8B-Base`, `Qwen3-14B`, `Llama-3.1-8B-Instruct`, `DeepSeek-Math-7B-Instruct`, `Mistral-7B-Instruct-v0.2`).
> - **Arm C:** `45` MathNet generator references + `309` strictly non-control blind response packets (`30` control packets held strictly separate as a diagnostic) across `3` independent frontier companies.
>
> **5. Analyses & multiple-comparison corrections:**
> Equal-weighted template-cluster percentile bootstrap 95% CIs (`B = 10,000`, `seed = 42`) and two-sided 10,000-draw template sign-flip permutation $p$-values (`Phipson-Smyth`), adjusted within each hypothesis family via **Holm–Bonferroni** ($\alpha = 0.05$): $m=5$ primary models in H-A1 and H-B2, $m=4$ zero-naturalness strata in H-A2, $m=4$ clustered regression predictors in H-A3, $m=4$ post-2021 reference tests in H-B1, and $m=4$ primary Qwen3-8B contrasts in H-C1.
>
> **6. Outliers and exclusions:**
> Zero post-hoc item exclusions; unparsed/truncated responses in Arm A are scored `0` (with `lenient_last_num` reported as a secondary parser sensitivity). In Arm B, the 3 variations out of 500 in `Putnam-AXIOM_Variations_v4` whose problem text is byte-identical to the original were excluded prior to `seed=42` sampling. In Arm C, all 30 unequal-probability `unanimous_ctrl` packets are strictly excluded from every main estimator.
>
> **7. Sample size rationale:**
> Uses 100% of available `apple/GSM-Symbolic` (`100` templates) and `Putnam-AXIOM_Variations_v4` (`100` templates) paired with 3 deterministic regenerations per template (`400` items per benchmark) and 100% of MathNet's 45 digit-count-matched generators.
>
> **8. Exploratory analyses:**
> Auxiliary `Qwen3-32B-AWQ` scale check, `Qwen3-8B` instruct vs. `Qwen3-8B-Base` NLL comparison on GSM-Symbolic, and Putnam-AXIOM `variable` vs. `constant`/`significant` variation-type breakdowns are labeled exploratory/secondary.

---

## 6. Exact ICML 2027 Submission-Form p-Hacking & Pre-Registration Answer

- **ICML 2027 Form Question:** *"Does the paper contain statistical analyses or hypothesis tests that rely on newly collected data (including human data, LLM-generated annotations or judge scores, or synthetic/simulated benchmark data)?"*
- **Accurate Form Answer:** **Yes.** The paper evaluates newly generated parameterized mathematical problem instances (`MathNet` regenerations and repaired isomorphic perturbations `ISO_v2`), newly collected open-weight LLM generations and same-pass likelihoods across `MathNet`, `GSM-Symbolic`, and `Putnam-AXIOM`, and newly collected condition-blinded three-family frontier LLM reference and grading annotations (`349` blinded response packets and `45` generator reference audits).
- **Pre-Registration Disclosure for the ICML 2027 Form:** Analysis plans specifying exact prompts, frozen item lists (with SHA-256 hashes), model variants, temperature-0 decoding and single-process same-pass NLL settings, template-clustered 10,000-draw bootstrap/permutation tests, and Holm–Bonferroni multiple-comparison adjustments were locked before data collection in eight of twelve sequential studies (Studies 02–06, 10, 11, and 12; Studies 07–09 committed protocols alongside results and are explicitly labeled non-locked in Appendix E Table 10), and all protocol deviations and post-QA revisions are transparently tabulated in Appendix E. (Anonymous OSF/AsPredicted pre-registration draft ready for one-click author deposit in `experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/PREREG.md` §5.)

## 7. Dated recovery amendment (12-30-2026, before replacement scores)

This is a prospective repair of failed numerical checks, after the original outputs and Arm C results existed. Sections 1–6 record the original lock at 5304ef9. No public registry deposit is claimed. Existing initial results must remain available. No new hypothesis or endpoint.

- A failed Qwen3-8B instruct likelihood batch (maximum absolute difference 0.015153) produced no scores. Recover only its 400 prompt-free likelihoods using the §3.2 runner with the same question and solution inputs as §3.1. Never substitute base scores. No solver decoding or judge reruns.
- The original bfloat16 runner accepted errors below 0.015. Keep GPT-2-XL, the sole recorded pass at the locked 0.0001 cutoff. Rescore exactly Pythia-6.9B and the five §3.2 targets on all 400 frozen Putnam items. For both repairs use local float32 on CPU, 1024 tokens, inference only, batches of 16, the original 10-item parity check (two batches of five against singletons, identical token counts and maximum discrepancy below 0.0001). Preserve failures. Require all seven valid models for the repaired panel. No selection by effect size or sign. Treat repaired estimates as amended analyses. If recovery fails, label original estimates exploratory.
- Implement the §4 H12A-3 cluster permutation as a two-sided sign flip of template score contributions under the restricted null. Residualize outcome and focal covariate against the other regressors, sum their products per template, use 10,000 common sign vectors at seed 42, plus-one correction and Holm over four focal predictors. Retain percentile intervals and bootstrap standard errors. Joint estimates are descriptive. Use the original families for all other tests. Interpret intervals spanning zero as inconclusive.
- The anonymous draft in §5 is historical. For any later posting disclose that observations already exist, include this amendment and actual deviations, and describe the posting as retrospective. The submission answer is yes. Do not represent a later upload as prospective registration.
