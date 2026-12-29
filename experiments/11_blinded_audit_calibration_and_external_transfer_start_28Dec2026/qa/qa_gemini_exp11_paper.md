# Independent ICML 2027 Senior Area Chair & Adversarial Quality Assurance Review — Experiment 11 and Rewritten Manuscript (12-28-2026)

**As of:** 12-28-2026  
**Reviewer Role:** Independent, fresh-context International Conference on Machine Learning (ICML) 2027 Senior Area Chair (SAC) and adversarial quality assurance (QA) auditor (Gemini family)  
**Target Repository:** `/Users/brandomiranda/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning`  
**Audited Scope:**
1. `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/` (`PROTOCOL.md`, `results.md`, `prepare_arm11a_packets.py`, `run_arm11a_blind_audit.py`, `analyze11a.py`, `prepare_arm11b_splits.py`, `run_arm11b_calibration.py`, `run_arm11c_gsmsymbolic.py`, `analyze11bc.py`, `out/arm11a_summary.json`, `out/arm11b_summary.json`, `out/arm11c_summary.json`, and underlying per-row `.jsonl`/`.json` logs)
2. `paper/00_main_icml2027.tex`, `paper/icml2027_body.tex`, `paper/icml2027_appendix.tex`, `paper/refs.bib`, `paper/make_icml2027_figures.py`, `paper/verify_paper_numbers.py`, `paper/fig1_mathnet_dissociation.pdf`, `paper/fig2_calibration_and_gsmsym.pdf`, and `paper/00_main_icml2027.pdf`
3. Root `README.md` (Ranked Experiment-Impact Guide) and `paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md`

---

## 1. Executive Verdict & Independent Venue Scores

- **Overall QA Verdict:** **`HOLD`** (blocks submission as-is due to 3 Critical and 5 Major findings; every blocker is deterministically repairable at `$0.00` paid API spend in ~2–3 hours, and fixing Critical-1 and Critical-2 together actually *improves* the internal coherence of the Qwen3-8B null/collapse result).
- **Independent ICML 2027 Score:**
  - **As-is (before fixing Critical-1..3 and Major-1..5):** **`4.5 / 10` (Borderline Reject / Reject; `~15%–20%` Accept)** — an attentive reviewer who inspects Table 2 (`paper/icml2027_body.tex` lines 135–158) will immediately spot that temperature-0 greedy Qwen3-8B `ORIG` accuracy drops from `60.00%` (`86.36%` on the 22 clean generators) at 2,048 tokens to `48.89%` (`72.73%` clean) at 4,096 tokens despite zero original responses hitting the 2,048-token limit, alongside visible right-edge clipping in Figure 2(b) and raw Markdown syntax (`**...**`, `` `...` ``) rendered in the compiled Portable Document Format (PDF).
  - **Post-fix (after resolving Critical-1..3, Major-1..5, and a 30–45 min human verification ledger):** **`5.8–6.3 / 10` (Borderline / Weak Accept; `~35%–50%` Accept)** — slightly more conservative than the `6.0–6.8 / 10` (`45%–60%`) estimate in `paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md`, reflecting ICML main-track risk around a 45-generator electricity-and-magnetism-heavy core (`n=22` clean), automated frontier grading rather than multi-human ground truth, low-rank adaptation (LoRA) exposure proxy rather than continued pretraining, and likelihood-only transfer on GSM-Symbolic.
- **Independent Transactions on Machine Learning Research (TMLR) Score:**
  - **As-is:** **`6.5 / 10` (Accept with Mandatory Minor/Major Revision)** once the Table 2 / Arm 11A estimator bugs and typography defects are corrected.
  - **Post-fix:** **`7.8–8.3 / 10` (`~85%` Accept)** — strongly aligned with TMLR's emphasis on honest, pre-registered methodological auditing, negative/diagnostic identification results, and transparent reporting of null and fragile baselines.
- **ICML 2027 Award / Oral / Spotlight Realism:**
  - **Best Paper / Outstanding Paper Award:** **`~0%` (`1.5 / 10`, NO)** — completely concurs with `HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md`. Methodological audits that dismantle naive contamination metrics on 45 legacy templates and 100 GSM-Symbolic items without introducing a scalable, theoretically grounded, benchmark-wide debiasing estimator do not compete for ICML awards.
  - **Oral / Spotlight:** **`< 1%` Oral, `~2%–5%` Spotlight** (post-fix).

---

## 2. Three-Line Claim, Test, and Finding Summary (Plus Key Strengths)

- **Central Claim:** Raw original-versus-regeneration negative log-likelihood (NLL) and accuracy gaps on program-generated mathematics benchmarks (`MathNet: Large-scale Mathematics Dataset for Machine Learning` and `GSM-Symbolic: Understanding the Limitations of Mathematical Reasoning in Large Language Models`, arXiv:2410.05229) cannot by themselves identify pretraining memorization because human-authored originals and template regenerations differ systematically in surface naturalness, reference validity, and grading sensitivity.
- **Decisive Tests:** Single-process same-pass NLL scoring across five open-weight target large language models (LLMs) and two independent-corpus / temporally pre-GSM8K reference models (`Pythia-6.9B` 2020, `GPT-2-XL` 2019), paired with `11_blinded_audit_calibration_and_external_transfer_start_28Dec2026` Arms 11A (dual-family condition-blinded reference and response audit), 11B (`ORIG` vs zero-confound `ORIG_fresh` LoRA dose-response calibration), and 11C (100 original GSM8K problems from `Training Verifiers to Solve Math Word Problems`, arXiv:2110.14168 vs 300 symbolic variants).
- **Verified Core Finding & Strengths:**
  1. **Arm 11C temporal impossibility test is genuinely compelling:** Pre-2021 `GPT-2-XL` (`qΔNLL = -0.1748 [-0.2201, -0.1287]`, `qrΔNLL = -0.0931 [-0.1210, -0.0645]`) and `Pythia-6.9B` (`qΔNLL = -0.2268 [-0.2685, -0.1835]`, `qrΔNLL = -0.0918 [-0.1192, -0.0641]`) match or exceed all five post-2021 open-weight LLMs on GSM-Symbolic despite pretraining exposure being temporally impossible. Independent recomputation from `out/arm11c/gsmsym_nll_*.jsonl` matches `out/arm11c_summary.json` within `0.000045` nats/token (pure 4-decimal rounding), and all quoted character lengths (`241.4` vs `243.9`, `250.0` vs `256.6`) and 8 paired text examples exist verbatim in `arm11c_gsmsymbolic_400.jsonl`.
  2. **Arm 11B zero-confound calibration (`ORIG_fresh` vs `ORIG`) is cleanly designed and arithmetically exact:** Independent recomputation from `out/arm11b/cal_*.json` and `10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/out/samepass/` matches `out/arm11b_summary.json` within `0.000050` nats/token, confirming `ORIG_fresh` starts at `-0.0040 [-0.0457, +0.0383]` (`E=0`) and requires between `E=4` (`-0.3614`) and `E=8` (`-0.7452`) epochs to surpass MathNet's `E=0` naturalness floor (`-0.3996 [-0.4682, -0.3316]`).
  3. **Genuine blinding hygiene in Arm 11A:** `prepare_arm11a_packets.py` (lines 125–138) strips all condition/model/prior-grade metadata, and `run_arm11a_blind_audit.py` (lines 166–170) runs both `Gemini Carbon High` and `OpenAI Codex GPT-6.3-Astra` in isolated temporary directories with web search disabled. Across 27 exact-duplicate `(question, reference, response)` triples included separately from the 2,048-token and 4,096-token runs, Codex was `27/27` (`100%`) self-consistent and Gemini was `26/27` (`96.3%`) self-consistent.

---

## 3. Critical Findings (Must Fix Before Any Venue Submission)

### `[CRITICAL-1]` Byte-Identical Grading Contradiction Between `qwen3_8b_2048` and `qwen3_8b_4096` Manufactures an Impossible `-11.11 pp` Drop in `ORIG` Accuracy (`60.00% -> 48.89%`)
- **Cited Files & Lines:**
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/prepare_arm11a_packets.py` lines 103–122
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/analyze11a.py` lines 173–195, 241–246
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/results.md` lines 16, 22, 31–43
  - `paper/icml2027_body.tex` lines 4 (Abstract), 33–36 (Intro), 135–158 (Table 2), 165–170 (Section 4), Figure 1(b)
  - `README.md` lines 95, 136; `paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md` line 21
- **Exact Defect:**
  Comparing `experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/out/gen_qwen3-8b.jsonl` (`2048` tokens) against `out/fallback4096/gen_qwen3-8b.jsonl` (`4096` tokens) shows that **45/45 `original` responses (`100%`), 43/45 `iso` responses (`95.6%`), and 47/135 `matched` responses (`34.8%`) are byte-for-byte identical**, with identical SymPy v2 (`S2`) counts on originals (`21/45` `S2=True`, `0` length stops in both files).
  Yet Table 2 (`paper/icml2027_body.tex` lines 140–150) reports Qwen3-8B `ORIG` accuracy plunging from **`60.00%` (`27/45`) at 2,048 tokens to `48.89%` (`22/45`) at 4,096 tokens** (`-11.11` percentage points (pp)), and on `AUDITED_CLEAN` (`n=22`) plunging from **`86.36%` (`19/22`) to `72.73%` (`16/22`, `-13.63` pp)** on the **exact same 45 strings**!
- **Root Cause:**
  Because Experiment 10 never ran `Phi-4` (`J2`) on `fallback4096`, `prepare_arm11a_packets.py` (line 110) only queued `sv is None` (`S2=None`, `69` rows) for `qwen3_8b_4096` and queued **zero `S2=False` rows**, while `analyze11a.py` (line 177) looked up `adjudicated.get((run_tag, rid))` rather than deduplicating by `(question, reference, response)` content hash. Consequently, **14 byte-for-byte identical `(question, reference, response)` triples received contradictory `AUDITED_MATH` grades between `2048` and `4096`**:
  - **5 `ORIG` rows** scored `1` in `2048` and `0` in `4096`: `angle_2d_vectors#0` (`\boxed{80^\circ}`), `angle_3d_vectors#0` (`\boxed{134.7^\circ}`), `simple_multiply_set_variable#0` (`\boxed{3}`), `efield_nonuniform_spheres#0` (piecewise last-box artifact `\boxed{E(r)=0}`), and `power_flow_coaxial_cable#0` (`\boxed{P = I^2 R}`).
  - **3 `ISO_v2` rows**: `angle_2d_vectors#isov2_0` (`1 -> 0`), `angle_3d_vectors#isov2_0` (`1 -> 0`), and `force_particle_infinite_plate#isov2_0` (`0 -> 1` due to `AGY` flipping on duplicate packets `BLIND_0250` vs `BLIND_0050`).
  - **6 `MATCHED` rows** scored `1` in `2048` and `0` in `4096`: `angle_2d_vectors#{1,2,3}` and `angle_3d_vectors#{1,2,3}`.
  - Furthermore, among the 88 `MATCHED` rows whose responses actually changed at 4,096 tokens, **27 rows with `S2=False` were never audited at all** (unlike `2048`, where `J2=True` triggered audit on `S2=False` rounding/piecewise false negatives).
- **Quantitative Impact:**
  If byte-identical `4096` responses simply inherit their `2048` audited grades (holding the current `2048` grades fixed), `qwen3_8b_4096` `AUDITED_MATH` `ORIG - MATCHED` shifts from `+5.93 [-1.48, +14.81]` pp to **`+12.59 [+2.96, +23.70]` pp** (95% confidence interval (CI) strictly `> 0`, overturning the manuscript's claim in Abstract line 4, Intro line 35, and Section 4 line 167 that `ORIG - MATCHED` crosses zero at 4,096 tokens—although `ORIG - ISO_v2` remains null at `+4.44 [-8.89, +17.78]` pp). As `[CRITICAL-2]` shows next, `+12.59` is itself inflated by `+6.67` pp from folding an unequal-probability control sample into `ORIG`.

### `[CRITICAL-2]` Unweighted Folding of the Unequal-Probability 30-Row `unanimous_ctrl` Sample Into `qwen3_8b_2048` + Unexecuted `PROTOCOL.md` `REF_ERROR` Full-Row Audit
- **Cited Files & Lines:**
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/PROTOCOL.md` lines 34–35, 46
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/prepare_arm11a_packets.py` lines 95–102
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/analyze11a.py` lines 6–7, 136–158, 177–195
- **Exact Defect (Part A — Unequal-probability control sample folded unweighted into primary `qwen3_8b_2048` estimator):**
  In `qwen3_8b_2048`, there are `33` unanimous (`S2 == J2`) `ORIG` rows, `28` `ISO_v2` rows, and `80` `MATCHED` rows. Sampling 10 control rows per condition (`prepare_arm11a_packets.py` line 98) audits **`30.3%` (`10/33`)** of unanimous `ORIG` and **`35.7%` (`10/28`)** of unanimous `ISO_v2`, but only **`12.5%` (`10/80`)** of unanimous `MATCHED`—and `0%` of unanimous rows in `qwen3_14b_2048` and `qwen3_8b_4096`. `analyze11a.py` (line 177) folds those 30 diagnostic control rows directly into `AUDITED_REF` and `AUDITED_MATH` without inverse-probability weighting.
  All 3 `math_correct` flips in the 30 control packets (`BLIND_0053` `power_flow_coaxial_cable#0`, `BLIND_0197` `efield_nonuniform_spheres#0`, `BLIND_0215` `simple_multiply_set_variable#0`) landed in `ORIG` (`0 -> 1`, adding `+6.67` pp to `ORIG`), while their unaudited `S2=False, J2=False` sibling rows in `ISO_v2` and `MATCHED` were left at `0`!
  - *Concrete smoking gun (`simple_multiply_set_variable`):* On `#0` (`original`, `x = b c b = a` with `a=3, c=2`), Qwen3-8B answered `\boxed{3}` and scored **`1`** because `#0` was drawn in `unanimous_ctrl_original`. On `#isov2_0` (`iso`, `u = k m k = a` with `a=3, m=2`), Qwen3-8B gave the **exact same mathematical answer `\boxed{3}`** and scored **`0`** because `#isov2_0` was not drawn in `unanimous_ctrl_iso`! On `#1` (`matched`, corrupted SymPy reference `-46665`), Qwen3-8B gave the exact intended answer `\boxed{6}` (`2 * 3 = 6`) and scored **`0`**; on `#3` (`matched`, corrupted reference `617824`), Qwen3-8B gave `\boxed{3}` and scored **`0`**!
- **Exact Defect (Part B — Unexecuted `PROTOCOL.md` `REF_ERROR` completion audit):**
  `PROTOCOL.md` (lines 35 and 46) explicitly pre-registered auditing *"any row belonging to a generator flagged `REF_ERROR` in Step 1 that was not already in the 272 packets (audited identically under blinding so `AUDITED_MATH` is 100% consistent across all 225 rows of each run!)"*. Yet `out/arm11a_extra_ref_error_grades.json` (`analyze11a.py` line 155) was **never created**. Across the 7 unanimous `REF_ERROR` generators (`11` any-auditor `REF_ERROR`), **`16` (`23`) rows in `qwen3_8b_2048`**, **`18` (`24`) rows in `qwen3_14b_2048`**, and **`20` (`27`) rows in `qwen3_8b_4096`** went unaudited and defaulted to `HYB2_phi4` / `S2` against the **known-erroneous generator reference**:
  - *Concrete smoking gun (`electric_force_pointcharge`, the paper's flagship `REF_ERROR` example in `icml2027_body.tex` line 127 and Appendix Table 8):* Qwen3-8B correctly stated that the electric field of a positive charge points **away from the charge** on all 5 rows (`#0`, `#isov2_0` with `11.24 N/C`, `#125`, `#127`, `#178`). Because `#0`, `#isov2_0`, `#125`, and `#127` had `S2=False, J2=False` (both penalizing the physically right direction against the buggy `"towards"` reference!), they were left `UNAUDITED` and scored **`AUDITED_MATH = 0`**, while `#178` happened to have `S2=None` and scored **`AUDITED_MATH = 1`**!
  - *Second smoking gun (`triangle_surface_integral`):* `#0` (`original`) and `#330` (`matched`) both correctly concluded `\boxed{\text{The integral diverges.}}` and were left `UNAUDITED` at **`AUDITED_MATH = 0`**.
- **Constructive Impact of Fixing Critical-1 + Critical-2 Together:**
  Keeping the 30 `unanimous_ctrl` packets strictly as a separate false-consensus diagnostic (so `qwen3_8b_2048` uses the exact same `S2=None or S2!=J2` rule as `qwen3_14b_2048`) and enforcing byte-identical consistency on `qwen3_8b_4096` immediately eliminates the impossible `ORIG` accuracy drop (`53.33%` at both 2,048 and 4,096 tokens!) and yields **`qwen3_8b_2048` `ORIG - MATCHED = +6.67 [-0.74, +15.56]` pp, `ORIG - ISO_v2 = +0.00 [-13.33, +11.11]` pp** and **`qwen3_8b_4096` `ORIG - MATCHED = +5.93 [-1.48, +14.81]` pp, `ORIG - ISO_v2 = -2.22 [-15.56, +11.11]` pp**—making the manuscript's null/collapse conclusion *more* internally consistent once the remaining `REF_ERROR`/ambiguous rows and 27 changed `S2=False` 4,096-token rows are audited cleanly under blinding.

### `[CRITICAL-3]` Visible Right-Edge Text Clipping in `paper/fig2_calibration_and_gsmsym.pdf` Panel (b)
- **Cited Files & Lines:**
  - `paper/make_icml2027_figures.py` line 217
  - `paper/fig2_calibration_and_gsmsym.pdf` (panel b, bottom-right x-axis title)
  - `paper/00_main_icml2027.pdf` page 6 (top figure, right column)
- **Exact Defect:**
  Visual inspection of `paper/fig2_calibration_and_gsmsym.pdf` and compiled page 6 of `paper/00_main_icml2027.pdf` confirms that the panel (b) x-axis label `"Per-token NLL gap (nats/token; GSM8K Oct 2021 vs GSM-Symbolic)"` overflows the figure bounding box on the right and is visibly chopped off mid-glyph as `"... vs GSM-Symbc"`. Shortening the axis label (e.g., `"Per-token NLL gap (nats/token; negative = GSM8K orig. more likely)"`) fixes the clipping cleanly.

---

## 4. Major Findings

### `[MAJOR-1]` Literal Backslash `\_` Rendered in Matplotlib Legends and Legend Boxes Occluding Error Bars Across Both Figures
- **Cited Files & Lines:**
  - `paper/make_icml2027_figures.py` lines 75, 92, 123, 132, 165, 167, 174, 220
  - `paper/fig1_mathnet_dissociation.pdf` panels (a) and (b); `paper/fig2_calibration_and_gsmsym.pdf` panels (a) and (b)
  - `paper/00_main_icml2027.pdf` page 4 (Figure 1) and page 6 (Figure 2)
- **Exact Defect:**
  1. Outside `$...$` math mode, standard matplotlib (`usetex=False`) does not treat `\_` as an escape sequence and prints a literal backslash: `Raw ΔNLL (ORIG−ISO\_v2)` (Fig. 1a), `ORIG − ISO\_v2 (pp)` (Fig. 1b), `ORIG\_fresh raw ΔNLL (0 confound)` and `ORIG\_fresh M^(Pythia)` (Fig. 2a). Replace `\_` with `_` in non-math portions of matplotlib strings.
  2. In all four panels (`Fig. 1a`, `Fig. 1b`, `Fig. 2a`, `Fig. 2b`), the translucent in-axes legends directly overlap plotted data points and 95% CI bars (`DeepSeek-Math-7B` and `Mistral-7B-v0.2` in Figs. 1a, 1b, and 2b; `ORIG raw ΔNLL` at `E=4` in Fig. 2a). Place legends above each panel (`bbox_to_anchor`) or widen axis limits so zero data points sit behind legend boxes.

### `[MAJOR-2]` Raw Markdown Syntax (`**...**` and `` `...` ``) Rendered Verbatim in Compiled `paper/00_main_icml2027.pdf`
- **Cited Files & Lines:**
  - `paper/icml2027_appendix.tex` line 95 (`paper/00_main_icml2027.pdf` page 10, line 539): `found **0/45 exact full-question copies** in every queried corpus` prints literal double asterisks `**0/45 exact full-question copies**` instead of `\textbf{0/45 exact full-question copies}`.
  - `paper/icml2027_body.tex` line 180 (`paper/00_main_icml2027.pdf` page 5, lines 251–252): `\paragraph{Arm 11B: Controlled-exposure calibration (`ORIG` vs zero-confound `ORIG\_fresh`).}` uses Markdown backticks instead of `\texttt{ORIG}` and `\texttt{ORIG\_fresh}`, rendering mismatched opening/closing single quotes (`‘ORIG‘` and `‘ORIG_fresh‘`) in bold serif font and triggering `Package hyperref Warning: Token not allowed in a PDF string` in `paper/_build/00_main_icml2027.log`.

### `[MAJOR-3]` Unqualified `"0/5 targets negative"` Claim Overstates Arm 11C on Question-Only `M^(GPT-2-XL)` and Point Estimates
- **Cited Files & Lines:**
  - `paper/icml2027_body.tex` lines 7 (Abstract), 39 (Intro Contribution 4), 176 (Figure 2b caption) vs line 245 (Section 5 body)
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/results.md` lines 18, 26
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11c_summary.json` lines 296–322
  - `README.md` lines 97, 136; `paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md` line 25
- **Exact Defect:**
  Section 5 (`paper/icml2027_body.tex` line 245) states the result accurately: *"0/5 post-2021 open-weight target models show a **significantly negative Q+A** $M^{(\text{Pythia})}$ or $M^{(\text{GPT-2-XL})}$ on GSM-Symbolic"*. However, the Abstract (line 7, immediately after quoting *question-only* NLLs `-0.1748` and `-0.2268`!), Contribution 4 (line 39), Figure 2(b) caption (line 176), `results.md`, and `README.md` drop both `"significantly"` and `"Q+A"` (`"0/5 targets negative after reference subtraction"`).
  In `out/arm11c_summary.json` (lines 296–322), `llama-3.1-8b-inst` has:
  1. A **statistically significantly negative question-only** $M^{(\text{GPT-2-XL})}_q = -0.0577$ [$-0.0910, -0.0246$] nats/token (95% CI strictly `< 0`; under `Pythia-6.9B`, $M^{(\text{Pythia})}_q = -0.0058$ [$-0.0368, +0.0242$]), and
  2. Negative Q+A *point estimates* ($M^{(\text{Pythia})}_{qr} = -0.0058$ [$-0.0260, +0.0136$]; $M^{(\text{GPT-2-XL})}_{qr} = -0.0046$ [$-0.0254, +0.0157$]) whose 95% CIs include zero.
  Qualify all summary occurrences consistently to `"0/5 targets significantly negative on Q+A M^(ref)"` and note the single question-only `GPT-2-XL` sensitivity cell in Section 5.

### `[MAJOR-4]` Undisclosed Protocol Deviations Between `PROTOCOL.md` and Executed Arms 11A & 11B
- **Cited Files & Lines:**
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/PROTOCOL.md` lines 29, 40–42, 61, 66
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/analyze11a.py` lines 54, 70–82, 124–133
  - `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/run_arm11b_calibration.py` lines 103, 219
  - `paper/icml2027_appendix.tex` Table 9 (lines 146–161)
- **Exact Defect:**
  For a paper whose central methodological credential is pre-registration transparency (Appendix E, Table 9), three deviations from `PROTOCOL.md` (`commit 91946d3`) must be explicitly logged in `results.md` and Appendix E rather than silently absorbed:
  1. **Arm 11A disagreement adjudication:** `PROTOCOL.md` lines 29 and 41–42 pre-registered deterministic/SymPy adjudication of all inter-family disagreements into `out/arm11a_ref_adjudication.jsonl` and `out/arm11a_grade_adjudication.jsonl`. Neither file was generated (`10` reference disagreements and `41` grade disagreements remain `"unresolved_disagreement"` in `out/arm11a_summary.json`, defaulting to `BOTH` intersection for grades and union drop of `23/45` generators for `AUDITED_CLEAN`). Reporting `BOTH`, `OR`, `AGY`, and `CDX` without manual overrides (`icml2027_body.tex` line 121) is scientifically defensible, but must be labeled as a protocol deviation from pre-registered symbolic adjudication.
  2. **Arm 11B greedy accuracy decoding omitted:** `PROTOCOL.md` line 66 pre-registered measuring greedy non-thinking accuracy gaps across all 9 LoRA adapters (`E in {0,1,2,4,8}`), which was skipped (`results.md` line 78 notes this, but `paper/icml2027_body.tex` Section 5 and Appendix E Table 9 omit it).
  3. **Arm 11B batch size:** `PROTOCOL.md` line 61 specified `batch_size=8`; `run_arm11b_calibration.py` lines 103 and 219 ran with `bs=4` (`12` gradient steps/epoch instead of `6` at `lr=2e-4`).

### `[MAJOR-5]` Live Clickable GitHub URL in `paper/00_main_icml2027.pdf` References Points Directly to De-Anonymized ICML 2027 Repo Banner
- **Cited Files & Lines:**
  - `paper/refs.bib` lines 83–89 (`@misc{mathnet2017, ..., url = {https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning}}`)
  - `paper/00_main_icml2027.pdf` page 8, lines 385–387 vs `paper/icml2027_appendix.tex` lines 162–165
  - `README.md` lines 5, 84
- **Exact Defect:**
  `verify_paper_numbers.py` (line 95) strips everything after `\nReferences\n` when scanning for `brando90` and author names, and `icml2027_appendix.tex` (line 162) carefully hides the repository URL behind `\ifanonymous`. However, `refs.bib` line 88 prints the live clickable hyperlink `https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning` on page 8 of `paper/00_main_icml2027.pdf`—and `README.md` on `main` of that exact URL currently announces *"Authors, in order: Brando Miranda..."* (line 5) alongside *"The rewritten ICML 2027 anonymous submission draft (`paper/00_main_icml2027.pdf`)..."* (line 84)! Any reviewer clicking the 2017 benchmark citation immediately sees that the authors of the 2017 repo are the authors of the ICML 2027 submission (and publicizing a specific venue submission on a non-anonymous public banner during review risks violating ICML double-blind instructions). During ICML review, omit the `url` field from `mathnet2017` in the anonymous build (or cite `"2017 public GitHub release"`) and avoid naming `"ICML 2027 submission"` in the public `README.md`.

---

## 5. Minor Findings

- **`[MINOR-1]` Arm 11B chat-template training vs untemplated NLL evaluation and omitted control verbatim column (`run_arm11b_calibration.py` lines 81, 138–153; `paper/icml2027_body.tex` Table 3 lines 202–221):**
  `train_lora_and_eval` fine-tunes on Qwen3 chat-templated `"Solve the problem... Final answer: <ref>"` sequences (lines 138–151) while `eval_model` scores raw untemplated `q + "\n" + reference` (line 81). Furthermore, Table 3 reports `Verb16 (%)` only for the target set (`75.6%` at `E=8`) and omits the `MATCHED_eval` control `Verb16 (%)` column from `results.md` line 61 (`5.6%` on `ORIG` controls and **`17.8%` on `ORIG_fresh` controls** at `E=8`, caused by shared generator opening phrases across matched regenerations). Include `Verb16 Ctrl (%)` in Table 3 and note chat-templated training vs raw NLL scoring in Section 5.
- **`[MINOR-2]` Blind spots in `paper/verify_paper_numbers.py` (lines 5, 36–41, 95–119):**
  1. `require()` checks only unsigned substring presence `f"{abs(val):.4f}"` in `body` (lines 45–88), so a sign flip (`+` vs `-`) or corrupted CI bracket would still pass.
  2. Despite docstring line 5 claiming verification against `(Exp 03, Exp 05, Exp 08, ...)`, no checks load `experiments/03_...`, `experiments/05_...`, or `experiments/08_...` JSONs for Appendix Tables 5–7.
  3. Add regex assertions rejecting raw Markdown (`\*\*`, backtick-quoted identifiers in `.tex`) and checking all signed `mean [lo, hi]` triples.
- **`[MINOR-3]` Stale `README.md` row and unlabeled weighting difference on Study 07 `MAJ3` (`README.md` lines 110, 143, 147 vs `paper/icml2027_appendix.tex` Table 7 line 74):**
  1. `README.md` line 110 still reads ``| `experiments/01_frontier_llm_eval_start_04Dec2026/` | Dec 2026 protocol. Results in progress |`` despite all 11 studies being complete.
  2. `README.md` line 143 (Rank 8, Exp 07) cites `MAJ3` gaps `+11.0 [+1.6,+20.6] (8B) / +17.5 [+5.7,+29.6] (14B)` (Study 07 ratio-of-sums) without labeling the weighting scheme, whereas Appendix Table 7 (`paper/icml2027_appendix.tex` line 74) reports equal-weighted `+11.94 [+2.39, +21.94]` and `+18.22 [+6.89, +30.22]`.
  3. `README.md` line 147 and `HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md` lines 29, 37 refer to *"the 28 flipped rows in Arm 11A"*, which is only the `qwen3_8b_2048` `math_correct` flip count (`qwen3_14b_2048` has `31` additional flips, plus `41` inter-family grade disagreements and `16–27` unaudited `REF_ERROR` rows per run).
- **`[MINOR-4]` Severe LaTeX `Underfull \hbox/\vbox (badness 10000)` warnings (`paper/_build/00_main_icml2027.log`; `paper/icml2027_body.tex` lines 124–133):**
  Long inline `\texttt{...}` generator identifiers in Section 4 (`triangle_surface_integral`, `electric_force_pointcharge`, `force_particle_infinite_plate`, `poynting_vector_coaxial_cable`) trigger 14 `Underfull \hbox (badness 10000)` warnings on page 4 alongside Table 2. Adding `\allowbreak` after underscores in inline generator names eliminates the stretched spacing on page 4.

---

## 6. Decisive Mind-Changing Test & Prioritized Remediation Plan

**What single feasible test would raise the ICML 2027 judgment by `+0.8–1.0` points (from Borderline `5.8–6.3` toward Solid Accept `6.8–7.3`)?**  
After repairing `[CRITICAL-1..3]` and `[MAJOR-1..5]`, score greedy accuracy on the 400 paired `arm11c_gsmsymbolic_400.jsonl` items across the 5 post-2021 target models (deterministic numeric extraction on GSM8K `#### <number>` requires zero LLM judge!) and test whether per-problem pre-2021 reference $\Delta\text{NLL}$ (`Pythia-6.9B` / `GPT-2-XL`) predicts or dissociates from post-2021 original-minus-symbolic accuracy drops on GSM-Symbolic, alongside human author adjudication of all flipped/disputed MathNet rows.

### Ranked Remediation Actions (`[p N/10]`)

1. **`[p 10/10]` Fix Arm 11A's 4,096-token byte-identical grading contradiction (`[CRITICAL-1]`), unweighted `unanimous_ctrl` folding, and unexecuted `REF_ERROR` + `4096` `S2=False` audit (`[CRITICAL-2]`):** Deduplicate blind packets by `(question, reference, response)` hash, blind-audit the missing `REF_ERROR`-generator rows and the 27 changed `S2=False` `qwen3_8b_4096` rows (`~65` packets total, `$0.00` spend), keep the 30 `unanimous_ctrl` rows strictly as a separate false-consensus check, and regenerate `out/arm11a_summary.json`, Table 2, and Figure 1(b).
2. **`[p 10/10]` Fix Figure 2(b) right-edge axis clipping (`[CRITICAL-3]`), literal `\_` legend escapes and legend-data occlusion (`[MAJOR-1]`), and raw Markdown `**...**` / `` `...` `` in LaTeX (`[MAJOR-2]`):** Update `paper/make_icml2027_figures.py`, `paper/icml2027_body.tex` line 180, and `paper/icml2027_appendix.tex` line 95, rebuild `paper/00_main_icml2027.pdf`, and visually re-verify pages 4, 5, 6, and 10.
3. **`[p 9/10]` Qualify `"0/5 targets negative"` to `"0/5 targets significantly negative on Q+A M^(ref)"` (`[MAJOR-3]`), document the three `PROTOCOL.md` deviations (`[MAJOR-4]`), and remove the live `brando90` hyperlink / public ICML-2027 banner cross-link (`[MAJOR-5]`):** Align Abstract, Contribution 4, Figure 2 caption, `results.md`, Appendix E, `refs.bib`, and `README.md`.
4. **`[p 9/10]` Human author verification of all flipped and disputed Arm 11A rows + coauthor affiliation confirmation:** Provides human ground truth on top of the corrected blind dual-family audit before external submission.
5. **`[p 7/10]` Harden `paper/verify_paper_numbers.py` (`[MINOR-2]`) and clean `README.md` + Table 3 (`[MINOR-1]`, `[MINOR-3]`, `[MINOR-4]`):** Enforce signed `mean [lo, hi]` checks, Appendix Tables 5–7 verification, raw-Markdown rejection, and `Verb16 Ctrl (%)` reporting.
6. **`[p 6/10]` Run deterministic GSM-Symbolic accuracy on the 400 Arm 11C items across the 5 post-2021 models:** Connects pre-2021 likelihood naturalness directly to GSM-Symbolic accuracy drops with zero LLM-judge noise.
