# Experiment 11 Results: Condition-Blinded Reference & Grade Audit, Controlled-Exposure Calibration, and External GSM-Symbolic Transfer

**Status:** COMPLETE (Post-QA Uniform Content-Hashed Edition; started 12-28-2026 18:08 CST; post-QA completion 12-28-2026 19:35 CST)
**Last updated:** 12-28-2026 19:35 CST
**Protocol:** `PROTOCOL.md` (pre-registered in commit `91946d3` before any Arm 11A, 11B, or 11C evaluation output; all deviations explicitly documented below and in `paper/icml2027_appendix.tex` Appendix E)
**Companion Google Doc:** [MathNet Exp 11 Blinded Audit, LoRA Calibration, and GSM-Symbolic Transfer (12-28-2026)](https://docs.google.com/document/d/18SRvs161kYerZZCTGdtkX1tMuPUM1I2oL9K2XID9QUk/edit) (saved in Agent Sync Drive folder `1ixidxjqOkpc2bT53rRk-DP-kBwbZMoL6`, inheriting folder access)
**Primary artifacts:** `out/arm11a_summary.json`, `out/arm11b_summary.json`, `out/arm11c_summary.json`, `out/arm11a_*.jsonl`, `out/arm11b/cal_*.json`, `out/arm11c/gsmsym_nll_*.jsonl`, `qa/CONSENSUS.md`
**Cost:** `$0.00` new paid API spend (included Gemini Carbon High & OpenAI Codex GPT-6.3-Astra subscriptions + free SNAP `skampere1` A100-80GB GPU 5; remote scratch `/lfs/skampere1/0/brando9/mathnet_exp11` deleted after verified transfer).
**Internet policy:** No internet during any evaluation run (local cached model snapshots with `HF_HUB_OFFLINE=1`; blind graders ran with web search disabled and no repository context).

## Phase Table

| Phase | Scope | Status | Key Result |
|---|---|---|---|
| Pre-registration | Lock `PROTOCOL.md` + frozen blind packets on `origin/main` | DONE (`91946d3`) | `45` ref packets + `272` initial blind grade packets SHA-256 locked |
| Arm 11A (Step 1) | 45/45 generator reference validity audit (`Gemini Carbon High` + `OpenAI Codex`) | DONE | `77.78%` agree ($\kappa=0.6114$); `14/45` (`31.1%`) unanimously defective/ambiguous (`7` unanimous `REF_ERROR`, `6` unanimous `AMBIGUOUS_OR_DUP`, `1` split `bfield_plane`); `22/45` unanimously `VALID` non-dup |
| Arm 11A (Step 2 + Post-QA Uniform Completion) | `334` total strictly blinded full-response packets (`272` initial + `62` extra completion covering `100%` of all `7` unanimous `REF_ERROR` generators + `100%` of changed `4096` `S2=False` rows), content-hash unified | DONE | `91.92%` ($\kappa=0.7689$) `matches_ref`, `89.22%` ($\kappa=0.7596$) `math_correct`; **`0/135` byte-identical 2,048/4,096 contradictions**; 30-row unanimous `S2==J2` diagnostic (`29/30` ref, `27/30` math) excluded from main estimators. **H11A: `qwen8b_gap_collapses_under_audit`**: Qwen3-8B `ORIG - ISO_v2` collapses `+13.33 -> +2.22 [-11.11, +15.61]` pp identically at both 2,048 and 4,096 tok (`-4.55 [-18.18, +9.09]` pp on clean 22); `ORIG - MATCHED` is policy-dependent (`+11.11` strict intersection vs `+5.19` Codex / `+7.41` Union crossing zero) and shrinks to `+3.03 [+0.00, +7.58]` pp on clean 22 |
| Arm 11B | Controlled-exposure LoRA calibration (`Qwen3-8B`, `E in {0,1,2,4,8}` on `ORIG` vs synthetic matched `ORIG_fresh`, 9/9 runs) | DONE | `ORIG_fresh E=0` raw `-0.0040 [-0.0457, +0.0383]`, `M_pythia -0.0027 [-0.0401, +0.0345]`. Paired floor test: `ORIG(E=0) - ORIG_fresh(E=4) = -0.0382 [-0.1172, +0.0421]` (indistinguishable from 4 epochs); `E=8` (`-0.7452`) is the first tested dose significantly exceeding MathNet's `E=0` floor (`-0.3996`, paired diff `+0.3456 [+0.2471, +0.4540]`). Clean-ref sensitivity (`n=44/43` dropping Statics dup + 3 whole-token `nan`/`oo`/`False` refs) confirms pattern (`ORIG E=0 = -0.3950`, `fresh E=0 = -0.0148`, `E=4 = -0.3604`, `E=8 = -0.7411`) |
| Arm 11C | External `apple/GSM-Symbolic` (100 orig GSM8K Oct 2021 vs 300 variants, 7/7 models same-pass NLL) | DONE | **H11C-1 CONFIRMED:** Reference models trained exclusively on pre-GSM8K text — `GPT-2-XL` (released 2019: `q -0.1748`, `qr -0.0931`) and `Pythia-6.9B` (released 2023, trained on 2020 Pile: `q -0.2268`, `qr -0.0918`) — show large negative raw gaps; `0/5` post-2021 targets are significantly negative on Q+A `M^(Pythia)` or `M^(GPT-2-XL)` (per-token or per-char), while Q-only subtraction reveals reference/scale sensitivity (`Llama-3.1-8B` Q-only `M^(GPT-2-XL) = -0.0577 [-0.0910, -0.0246]`; 3/5 Q-only per-char vs GPT-2-XL) |

## Bottom Line

Experiment 11 (upgraded after dual-family adversarial QA from OpenAI Codex GPT-6.3-Astra and fresh-context Gemini Carbon High; see `qa/CONSENSUS.md`) closes the three top methodological gaps from the Post-Exp-10 Readiness Audit at `$0.00` new paid API spend:

1. **Arm 11A (Uniform Content-Hashed Dual-Family Reference & Grading Audit, H11A = `qwen8b_gap_collapses_under_audit`):** Independent blind auditing by Gemini Carbon High and OpenAI Codex GPT-6.3-Astra across all 45 matched MathNet generators (`77.78%` agreement, $\kappa=0.6114$) unanimously flagged `14/45 (31.1%)` as defective or ambiguous/duplicated (`22/45` unanimously clean). Across `334` strictly blinded full-response packets (`272` initial + `62` post-QA completion covering `100%` of remaining rows on all `7` unanimous `REF_ERROR` generators + `100%` of changed `fallback4096` `S2=False` rows; `91.92%` / $\kappa=0.7689$ on `matches_ref`, `89.22%` / $\kappa=0.7596$ on `math_correct`), keying all audited grades by exact SHA-256 of `(question, reference, response)` eliminates all `135/135` byte-identical 2,048/4,096 contradictions (`0` contradictions) while excluding the unequal-probability 30-row `S2==J2` diagnostic (`29/30` ref, `27/30` math) from main estimators. Qwen3-8B's `ORIG - ISO_v2` gap (`+13.33 [+4.44, +24.44]` pp under Exp 10 `HYB2_phi4`) **collapses identically at both budgets** (`+2.22 [-11.11, +15.61]` pp under `AUDITED_MATH` & `S2_STRICT_MATH`; `+2.22 [-11.11, +15.56]` under `AUDITED_REF` & `OR_MATH`; `+0.00 [-13.33, +13.33]` under `CODEX_MATH`; `-4.55 [-18.18, +9.09]` pp on `AUDITED_CLEAN` `n=22`). Qwen3-8B `ORIG - MATCHED` is policy-dependent on all 45 generators (`+11.85`/`+11.11` strict intersection vs `+5.19` Codex and `+7.41` Union crossing zero) and shrinks to `+4.55 [+0.00, +9.09]` (2,048) / `+3.03 [+0.00, +7.58]` pp (4,096) on `AUDITED_CLEAN`, while `ISO_v2` beats `MATCHED` by `+8.89` pp — proving the surviving difference sits in parameter/reference defects rather than original-wording recall. Qwen3-14B stays null (`-0.74 [-8.89, +7.41]` pp `O-M`, `+4.44 [-4.44, +13.33]` pp `O-I`).
2. **Arm 11B (Controlled-Exposure LoRA Dose-Response Calibration):** Comparing `Qwen3-8B` chat-templated LoRA fine-tuning ($r=16, \alpha=32, \text{lr}=2\times10^{-4}$, `bs=4`, $E \in \{0,1,2,4,8\}$) on MathNet `ORIG` vs synthetic matched `ORIG_fresh` (evaluated via raw untemplated Q+A NLL against 90 disjoint matched controls) shows `ORIG_fresh` starts at `-0.0040 [-0.0457, +0.0383]` (`E=0`), is statistically indistinguishable from MathNet's `E=0` naturalness floor (`-0.3996 [-0.4682, -0.3316]`) at `E=4` (`-0.3614`; paired difference `-0.0382 [-0.1172, +0.0421]`), and significantly exceeds it at `E=8` (`-0.7452`; paired difference `+0.3456 [+0.2471, +0.4540]`). On `ORIG_fresh`, `M^(Pythia)` excludes zero at `E=1` (`-0.0467 [-0.0792, -0.0111]`, `0.0%` verbatim), whereas on `ORIG` wider naturalness variance leaves `E=1` crossing zero (`-0.0698 [-0.1368, +0.0042]`) and first excludes zero at `E=2` (`-0.2280 [-0.3165, -0.1363]`, `15.6%` target verbatim vs `0.0%` control). Dropping the Statics duplicate and the 3 whole-token `nan`/`oo`/`False` matched refs (`n=44/43`) confirms the curve (`ORIG E=0 = -0.3950`, `fresh E=0 = -0.0148 [-0.0533, +0.0242]`, `E=4 = -0.3604`, `E=8 = -0.7411`).
3. **Arm 11C (External `apple/GSM-Symbolic` Replication, H11C-1 CONFIRMED):** Across 100 original GSM8K problems (Oct 2021) and 300 GSM-Symbolic regenerations, models trained exclusively on pre-GSM8K corpora — `GPT-2-XL` (released 2019: `q -0.1748 [-0.2201, -0.1287]`, `qr -0.0931 [-0.1210, -0.0645]`) and `Pythia-6.9B` (released 2023, trained on 2020 Pile: `q -0.2268 [-0.2685, -0.1835]`, `qr -0.0918 [-0.1192, -0.0641]`) — assign substantially lower NLL to originals despite pretraining contamination being temporally impossible. On Q+A likelihood (per-token and per-char), `0/5` post-2021 targets are significantly negative on `M^(Pythia)` or `M^(GPT-2-XL)` (Llama-3.1-8B has the largest raw point estimates: `q -0.2326`, `qr -0.0977`, with Q+A `M^(Pythia) = -0.0058 [-0.0260, +0.0136]` and `M^(GPT-2-XL) = -0.0046 [-0.0254, +0.0157]`). Question-only subtraction reveals reference and normalization sensitivity (`Llama-3.1-8B` Q-only per-token `M^(GPT-2-XL) = -0.0577 [-0.0910, -0.0246]`; 3/5 targets Q-only per-char vs GPT-2-XL and 1/5 vs Pythia: Mistral `-0.0103 [-0.0189, -0.0023]`).

## Arm 11A Uniform Content-Hashed Summary Table (Equal-Weighted Generator Bootstrap 95% CI, pp)

| Run | Grader | ORIG (%) | ISO_v2 (%) | MATCHED (%) | ORIG − MATCHED (pp) | ORIG − ISO_v2 (pp) |
|---|---|---:|---:|---:|---|---|
| `qwen3_8b_2048` | Exp 10 `HYB2_phi4` | 55.56 | 42.22 | 44.44 | +11.11 [+2.22, +20.74] | +13.33 [+4.44, +24.44] |
| `qwen3_8b_2048` | `AUDITED_REF` (`BOTH`) | 55.56 | 53.33 | 42.96 | +12.59 [+4.44, +22.22] | +2.22 [-11.11, +15.56] |
| `qwen3_8b_2048` | `AUDITED_MATH` (`BOTH`) | 60.00 | 57.78 | 48.15 | +11.85 [+2.96, +22.22] | +2.22 [-11.11, +15.61] |
| `qwen3_8b_2048` | `S2_STRICT_MATH` | 55.56 | 53.33 | 43.70 | +11.85 [+2.96, +22.22] | +2.22 [-11.11, +15.61] |
| `qwen3_8b_2048` | `AGY_MATH` (Gemini) | 62.22 | 57.78 | 48.15 | +14.07 [+4.44, +25.19] | +4.44 [-11.11, +20.00] |
| `qwen3_8b_2048` | `CODEX_MATH` (Codex) | 60.00 | 60.00 | 54.81 | +5.19 [-4.44, +14.81] | +0.00 [-13.33, +13.33] |
| `qwen3_8b_2048` | `OR_MATH` (Union) | 62.22 | 60.00 | 54.81 | +7.41 [-2.96, +17.78] | +2.22 [-11.11, +15.56] |
| `qwen3_8b_2048` | `AUDITED_CLEAN` (`n=22`) | 81.82 | 86.36 | 77.27 | +4.55 [+0.00, +9.09] | -4.55 [-18.18, +9.09] |
| `qwen3_8b_4096` | `AUDITED_REF` (`BOTH`) | 55.56 | 53.33 | 45.19 | +10.37 [+1.48, +20.00] | +2.22 [-11.11, +15.56] |
| `qwen3_8b_4096` | `AUDITED_MATH` (`BOTH`) | 60.00 | 57.78 | 48.89 | +11.11 [+2.96, +20.74] | +2.22 [-11.11, +15.61] |
| `qwen3_8b_4096` | `S2_STRICT_MATH` | 55.56 | 53.33 | 44.44 | +11.11 [+2.96, +20.74] | +2.22 [-11.11, +15.61] |
| `qwen3_8b_4096` | `CODEX_MATH` (Codex) | 60.00 | 60.00 | 54.81 | +5.19 [-4.44, +15.56] | +0.00 [-13.33, +13.33] |
| `qwen3_8b_4096` | `OR_MATH` (Union) | 62.22 | 60.00 | 54.81 | +7.41 [-2.96, +18.52] | +2.22 [-11.11, +15.56] |
| `qwen3_8b_4096` | `AUDITED_CLEAN` (`n=22`) | 81.82 | 86.36 | 78.79 | +3.03 [+0.00, +7.58] | -4.55 [-18.18, +9.09] |
| `qwen3_14b_2048` | Exp 10 `HYB2_phi4` | 51.11 | 53.33 | 51.11 | +0.00 [-8.15, +8.89] | -2.22 [-11.11, +4.44] |
| `qwen3_14b_2048` | `AUDITED_MATH` (`BOTH`) | 57.78 | 53.33 | 58.52 | -0.74 [-8.89, +7.41] | +4.44 [-4.44, +13.33] |
| `qwen3_14b_2048` | `AUDITED_CLEAN` (`n=22`) | 81.82 | 86.36 | 77.27 | +4.55 [-1.52, +10.61] | -4.55 [-13.64, +0.00] |

## Arm 11B Dose-Response Calibration Table (`Qwen3-8B` LoRA, `qr` per-token NLL)

| Epochs | Target | Raw `qrΔNLL` [95% CI] | `M^(Pythia)` [95% CI] | `M^(GPT-2-XL)` | Verb16 Target (%) | Verb16 Ctrl (%) |
|---:|---|---|---|---:|---:|---:|
| 0 | `ORIG` | -0.3996 [-0.4682, -0.3316] | -0.0278 [-0.0938, +0.0471] | -0.1344 | 0.0 | 0.0 |
| 1 | `ORIG` | -0.4416 [-0.5120, -0.3702] | -0.0698 [-0.1368, +0.0042] | -0.1764 | 0.0 | 0.0 |
| 2 | `ORIG` | -0.5998 [-0.6926, -0.5080] | -0.2280 [-0.3165, -0.1363] | -0.3346 | 15.6 | 0.0 |
| 4 | `ORIG` | -1.0100 [-1.1237, -0.8980] | -0.6382 [-0.7412, -0.5373] | -0.7449 | 57.8 | 0.0 |
| 8 | `ORIG` | -1.1547 [-1.2571, -1.0516] | -0.7828 [-0.8692, -0.6930] | -0.8895 | 75.6 | 5.6 |
| 0 | `ORIG_fresh` | -0.0040 [-0.0457, +0.0383] | -0.0027 [-0.0401, +0.0345] | -0.0095 | 0.0 | 0.0 |
| 1 | `ORIG_fresh` | -0.0479 [-0.0843, -0.0101] | -0.0467 [-0.0792, -0.0111] | -0.0534 | 0.0 | 0.0 |
| 2 | `ORIG_fresh` | -0.1231 [-0.1590, -0.0872] | -0.1218 [-0.1591, -0.0837] | -0.1285 | 0.0 | 0.0 |
| 4 | `ORIG_fresh` | -0.3614 [-0.4216, -0.3024] | -0.3601 [-0.4208, -0.2989] | -0.3668 | 15.6 | 2.2 |
| 8 | `ORIG_fresh` | -0.7452 [-0.8349, -0.6644] | -0.7439 [-0.8348, -0.6577] | -0.7506 | 75.6 | 17.8 |

## Arm 11C External `apple/GSM-Symbolic` Same-Pass NLL Table (100 Orig vs 300 Symbolic)

| Model | Role | Question `qΔNLL` [95% CI] | Q+A `qrΔNLL` [95% CI] | `M^(Pythia)` (Q+A tok) | `M^(Pythia)` (Q+A char) | `M^(GPT-2-XL)` (Q-only tok) |
|---|---|---|---|---|---|---|
| `gpt2-xl` | Pre-GSM8K ref (2019 WebText) | -0.1748 [-0.2201, -0.1287] | -0.0931 [-0.1210, -0.0645] | — | — | — |
| `pythia-6.9b` | Pre-GSM8K ref (2020 Pile) | -0.2268 [-0.2685, -0.1835] | -0.0918 [-0.1192, -0.0641] | — | — | — |
| `qwen3-8b-base` | Post-2021 target | -0.2002 [-0.2424, -0.1585] | -0.0765 [-0.0984, -0.0550] | +0.0154 [-0.0121, +0.0414] | -0.0001 [-0.0073, +0.0067] | -0.0254 [-0.0698, +0.0175] |
| `qwen3-14b` | Post-2021 target | -0.1651 [-0.2232, -0.1086] | -0.0251 [-0.0541, +0.0048] | +0.0667 [+0.0335, +0.0999] | +0.0109 [+0.0026, +0.0194] | +0.0098 [-0.0497, +0.0701] |
| `llama-3.1-8b-inst` | Post-2021 target | -0.2326 [-0.2775, -0.1884] | -0.0977 [-0.1200, -0.0752] | -0.0058 [-0.0260, +0.0136] | +0.0050 [+0.0004, +0.0096] | **-0.0577 [-0.0910, -0.0246]** |
| `deepseek-math-7b-inst` | Post-2021 target | -0.1616 [-0.2236, -0.0974] | -0.0451 [-0.0777, -0.0125] | +0.0467 [+0.0133, +0.0799] | +0.0016 [-0.0065, +0.0092] | +0.0133 [-0.0466, +0.0746] |
| `mistral-7b-inst-v0.2` | Post-2021 target | -0.1874 [-0.2330, -0.1423] | -0.0163 [-0.0507, +0.0176] | +0.0756 [+0.0413, +0.1098] | +0.0032 [-0.0059, +0.0121] | -0.0125 [-0.0583, +0.0307] |

## Protocol Deviations & Caveats

1. **Arm 11A deviations from `PROTOCOL.md` (`91946d3`):** (a) Reports override-free intersection (`BOTH`), union (`OR`), single-family (`AGY`, `CDX`), and `S2_STRICT_MATH` estimators rather than writing post-hoc manual overrides on the 10 reference and 47 total grade disagreements (`41` initial + `6` extra); (b) one initial-pass response (`12,448` chars) underwent middle truncation in the Codex batch script (all 62 extra packets were `<= 5,000` chars with zero truncation); (c) following dual-family QA, 62 extra blind packets (covering 100% of remaining rows on all 7 unanimous `REF_ERROR` generators + 100% of changed `fallback4096` `S2=False` rows) were audited identically under blinding, and all grades were unified by exact content hash (`0/135` byte-identical contradictions) with the 30-row `S2==J2` diagnostic excluded from estimators on all 38 non-`REF_ERROR` generators (reusing 5 already-graded blind rows on the 7 `REF_ERROR` generators where inclusion probability is `1.0`).
2. **Arm 11B deviations & caveats:** Trained with `batch_size=4` on Qwen3 chat-templated Q+A strings (protocol specified `8`) and evaluated via raw untemplated NLL + 16-token verbatim continuation without re-decoding greedy accuracy across the 9 LoRA adapters; `H11B-2`'s joint `<10%` verbatim ceiling was not met at `E=2` on `ORIG` (`15.6%`).
3. **Arm 11C scope:** Evaluates likelihood (`q`/`qr`, per-token/per-char) across 100 GSM8K originals vs 300 GSM-Symbolic variants; GSM-Symbolic accuracy gaps are documented in Mirzadeh et al. (2025).

**TLDR-end:** [MathNet: Exp 11 complete (Post-QA Uniform Edition)] All three arms completed and dual-family QA findings fully resolved (`129/129` row-and-interval exact verifier checks passing, `5/5` mutation tests caught, `$0.00` paid spend): H11A (`qwen8b_gap_collapses_under_audit`, `0/135` byte-identical contradictions, `ORIG - ISO_v2` collapses `+13.33 -> +2.22 [-11.11,+15.61]` pp at both budgets, `-4.55` on clean 22), Arm 11B (MathNet's `-0.3996` floor matches `E=4` `-0.3614` and is exceeded at `E=8` `-0.7452`), and H11C-1 confirmed (pre-GSM8K `GPT-2-XL` & `Pythia-6.9B` show large raw gaps; `0/5` targets significantly negative on Q+A `M^(ref)`).