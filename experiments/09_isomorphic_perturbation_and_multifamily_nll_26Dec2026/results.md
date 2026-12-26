# Experiment 09 Results: Controlled Isomorphic Perturbation, Independent-Corpus NLL References, and Multi-Family Breadth

**Locked §3 verdict (mechanical output of the pre-registered rule in `PROTOCOL.md`):** `naturalness_and_surface_confound_dominant`
- Naturalness & surface confound conditions met: **4/5** targets (NLL explained by Pythia-6.9B: **5/5**; accuracy gap surface-driven or null: **4/5**).
- Multi-family pretraining memorization confirmed conditions met: **0/5** targets.

**Post-QA scientific reading (2-CLI non-Anthropic audit, see `qa/CONSENSUS.md`): `mixed_or_family_specific_signal`.** The locked label is kept visible because it is what the pre-registered rule returns, but both independent reviewers and our own re-checks found that the rule reaches it through permissive branches: the NLL branch passes on ≥50% shrinkage even when the residual stays significantly negative, and the accuracy branch passes for 4/5 targets only because their ORIG − MATCHED CI is compatible with zero (a low-power null), while **0/5** targets meet the direct criterion that ORIG − ISO explains ≥40% of the ORIG − MATCHED accuracy gap. The defensible findings are: (i) originals get lower NLL than matched regenerations on all 7 models, including both reference models; (ii) renaming variables raises NLL on every model, so surface form contributes to the NLL gap, but ORIG − ISO is only part of ORIG − MATCHED; (iii) renaming does **not** reduce accuracy on any model; (iv) the non-Qwen ORIG − MATCHED accuracy gaps are small and compatible with zero; (v) whether the Qwen accuracy gap reflects memorization, difficulty, or grading remains unresolved.

## 1. Executive Summary
Experiment 09 tests whether the original-vs-regeneration gaps observed in Experiments 05–08 reflect **pretraining memorization of MathNet** or **surface-symbol naturalness and instance-difficulty confounds**, across 4 open-weight model families (`Qwen3`, `Llama-3.1`, `DeepSeek-Math`, `Mistral-7B`) and 2 reference models trained on other corpora (`Pythia-6.9B` on The Pile; `GPT-2-XL` on WebText), with **$0 paid API spend**.

### Key Findings
1. **Arm B, raw NLL is corpus-general:** both reference models show a large negative ΔNLL(ORIG−MATCHED) on full `question+reference`: `pythia-6.9b` = **-0.3631 [-0.4614, -0.2695]** and `gpt2-xl` = **-0.2665 [-0.3632, -0.1699]** nats/token. Renaming variables (ORIG − ISO) shifts NLL even on `pythia-6.9b`: **-0.0906 [-0.1342, -0.0475]** overall, **-0.1329 [-0.1770, -0.0952]** on the 35 `var_rename` generators, vs **+0.0576 [-0.0133, +0.1465]** on the 10 `wording_only` controls. Across all 45 generators, ORIG − ISO is **15.1–32.3%** of ORIG − MATCHED; within the 35 `var_rename` generators it is **31.2–44.8%** (Table 7). Variable names matter for NLL but do not account for most of the gap.
2. **Arm B, reference subtraction depends on the reference and the normalization:** subtracting Pythia-6.9B shrinks the per-token |ΔNLL(ORIG−MATCHED)| by **78.6–98.2%**, and the Pythia residual CI includes 0 for 4/5 targets (Llama-3.1 stays negative). But GPT-2-XL residuals stay significantly negative for 4/5 targets (Table 2), and with NLL normalized per character instead of per token the Pythia-subtracted residual is significantly negative for **5/5** targets (Table 8). Reference subtraction shows that much of the raw NLL gap is shared with models that have no special link to MathNet, but it does not isolate, and cannot rule out, target-specific memorization.
3. **Arms A & C, accuracy:** under `HYB2_phi4` (SymPy v2 first, Phi-4 fallback), ORIG − ISO accuracy is +2.22 pp (Qwen3-8B), −2.22 (Qwen3-14B), −8.89 (Llama-3.1), −4.44 (DeepSeek-Math) and 0.00 (Mistral); no CI lies entirely above 0 (Table 4). Renaming canonical variables did not make the problems harder to solve. Pooled over the 3 non-Qwen families, ORIG − MATCHED = **+1.73 pp [-5.43, +9.14]** and ORIG − ISO = **-4.44 pp [-11.85, +1.48]**.
4. **Arm C, OLS (prompt-clean, generator + model FE):** in the 3 non-Qwen families (n=675), `is_original` = **+1.03 pp** (SE 4.27, t=+0.24), `is_iso` = **+7.03 pp** (SE 4.83, t=+1.46), `q_len_per100` = **-33.16 pp** (t=-3.24). In Qwen3-8B+14B Exp 05 (n=974), `is_original` = **+9.91 pp** (SE 4.90, t=+2.02). `n_numbers` was dropped after QA because it is constant within every generator and perfectly collinear with the generator fixed effects (original designs had rank 51/52 and 49/50), so its earlier coefficient was unidentified.

## 2. Prompt-Consistency, Truncation & Extraction Audit
Exp 09 ran Qwen3-8B and Qwen3-14B with `enable_thinking=True, max_tokens=4096`. Length stops: 8B 28/45 ORIG and 31/45 ISO; 14B 29/45 ORIG and 27/45 ISO (60–69%). Unclosed `<think>` blocks: 8B 53/90 (8 credited by the hybrid grader), 14B 50/90 (9 credited), because the extractor only strips closed think blocks. Scoring every unclosed-think response as wrong gives ORIG − ISO = **+2.22 pp [0.00, +6.67]** (8B) and **+4.44 pp [0.00, +11.11]** (14B) (Table 9). Qwen3 ORIG−ISO is compared only within Exp 09 (same prompt and budget), Qwen3 ORIG−MATCHED only within Exp 05/06/08, and the two regimes are never pooled. Non-Qwen length stops: DeepSeek 2/225, Mistral 5/225, Llama-3.1 47/225 (ORIG 11/45, ISO 7/45, MATCHED 29/135).
- `qwen3-8b` Exp 09 ORIG vs Exp 05 ORIG (`HYB2_phi4`): 40.0% vs 62.2% (diff = **-22.22 pp [-37.78, -6.67]**).
- `qwen3-14b` Exp 09 ORIG vs Exp 05 ORIG (`HYB2_phi4`): 42.2% vs 66.7% (diff = **-24.44 pp [-40.00, -8.89]**).

## 3. Per-Target Locked Verdict Audit (§3)
Note: "Acc Surface/Null" is True for 4/5 targets through the CI-compatible-with-zero branch; the ISO-share column shows that no target reaches the ≥40% share criterion. "n/a" means ORIG − MATCHED ≤ 0.

| Target (Acc Model) | Raw ΔNLL | M^(Pythia) (95% CI) | Shrink | NLL Explained? | HYB2 O−M (pp) | HYB2 O−I (pp) | ISO Share | Acc Surface/Null? | Mem Confirmed? |
|---|---:|---|---:|---|---:|---:|---:|---|---|
| `qwen3-8b-base` (`qwen3-8b`) | -0.3759 | -0.0128 [-0.0824, +0.0585] | 96.6% | True | +9.56 [-1.11, +20.89] | +2.22 [-11.11, +15.56] | 23.2% | True | False |
| `qwen3-14b` (`qwen3-14b`) | -0.3697 | -0.0065 [-0.0778, +0.0709] | 98.2% | True | +12.22 [+2.00, +23.11] | -2.22 [-17.78, +11.11] | -18.2% | False | False |
| `llama-3.1-8b-inst` (`llama-3.1-8b-inst`) | -0.4618 | -0.0987 [-0.1291, -0.0710] | 78.6% | True | -3.70 [-14.07, +6.67] | -8.89 [-22.22, +2.22] | n/a | True | False |
| `deepseek-math-7b-inst` (`deepseek-math-7b-inst`) | -0.3884 | -0.0253 [-0.0867, +0.0436] | 93.5% | True | +3.70 [-6.67, +14.81] | -4.44 [-15.56, +6.67] | -120.0% | True | False |
| `mistral-7b-inst-v0.2` (`mistral-7b-inst-v0.2`) | -0.3380 | +0.0251 [-0.0601, +0.1204] | 92.6% | True | +5.19 [-3.70, +15.56] | +0.00 [-8.89, +8.89] | 0.0% | True | False |

## 4. Limitations Found by QA
- **ISO construction defects:** 6/35 renamed items are not clean isomorphisms: airport_temperature (x→p collides with point label p(200, 200)), current_density (mass m→M in the question but m kept in the reference), diff_eq_terminal_velocity (v→u collides with terminal speed u; dv(t)/dt not renamed), differential_equation (dv(t)/dt not renamed), efield_nonuniform_spheres (r→s but r_1, r_2 left), power_flow_coaxial_cable (I→P collides with power P). Excluding them (29 clean generators) leaves ORIG − ISO accuracy ≤ 0 for every model (Table 9).
- **Wording-only controls:** 7/10 only prepend "Solve the following problem:", and several still contain variables, so they are weak negative controls.
- **Qwen regime:** thinking-mode truncation and cross-experiment prompt differences prevent a clean ORIG/ISO/MATCHED decomposition for Qwen; the NLL arm uses Qwen3-8B-Base while the accuracy arm uses Qwen3-8B.
- **Reference models:** no source-overlap audit was run for The Pile or WebText; "independent corpus" does not guarantee no exposure.
- **Scale:** 45 generators (many from repeated E&M templates), 3 matched items per generator for non-Qwen accuracy, no frontier closed models, no human grading.

---

# Experiment 09 Verified Tables (auto-generated from `numbers09.json`)

## Table 1: Arm B — Raw Per-Token NLL (`question + reference`, nats/token, 45 generators)
| Model | Role | ORIG | ISO | MATCHED | ORIG − MATCHED (95% CI) | ORIG − ISO (95% CI) | ISO − MATCHED (95% CI) |
|---|---|---:|---:|---:|---|---|---|
| `pythia-6.9b` | Reference | 2.1871 | 2.2776 | 2.5502 | -0.3631 [-0.4614, -0.2695] | -0.0906 [-0.1342, -0.0475] | -0.2726 [-0.3806, -0.1707] |
| `gpt2-xl` | Reference | 2.7126 | 2.7530 | 2.9792 | -0.2665 [-0.3632, -0.1699] | -0.0403 [-0.0763, -0.0021] | -0.2262 [-0.3307, -0.1220] |
| `qwen3-8b-base` | Target | 1.5388 | 1.6384 | 1.9147 | -0.3759 [-0.4598, -0.2921] | -0.0996 [-0.1313, -0.0710] | -0.2763 [-0.3481, -0.1994] |
| `qwen3-14b` | Target | 1.8053 | 1.9246 | 2.1750 | -0.3697 [-0.4479, -0.2898] | -0.1193 [-0.1551, -0.0853] | -0.2504 [-0.3308, -0.1628] |
| `llama-3.1-8b-inst` | Target | 1.9306 | 2.0230 | 2.3923 | -0.4618 [-0.5702, -0.3611] | -0.0924 [-0.1261, -0.0609] | -0.3694 [-0.4842, -0.2636] |
| `deepseek-math-7b-inst` | Target | 1.8438 | 1.9446 | 2.2322 | -0.3884 [-0.4658, -0.3072] | -0.1008 [-0.1378, -0.0666] | -0.2877 [-0.3604, -0.2074] |
| `mistral-7b-inst-v0.2` | Target | 2.3681 | 2.4331 | 2.7061 | -0.3380 [-0.4316, -0.2412] | -0.0649 [-0.1064, -0.0233] | -0.2731 [-0.3701, -0.1711] |

## Table 2: Arm B — Independent-Corpus Reference-Subtracted NLL ($M^{(r)}$ on `question + reference`)
| Target Model | Raw ΔNLL (O−M) | $M^{(\text{Pythia-6.9B})}$ (O−M) | Pythia Shrink | $M^{(\text{GPT-2-XL})}$ (O−M) | GPT-2 Shrink | $M^{(\text{Pythia-6.9B})}$ (O−I) |
|---|---:|---|---:|---|---:|---|
| `qwen3-8b-base` | -0.3759 | -0.0128 [-0.0824, +0.0585] | 96.6% | -0.1094 [-0.1750, -0.0419] | 70.9% | -0.0090 [-0.0410, +0.0233] |
| `qwen3-14b` | -0.3697 | -0.0065 [-0.0778, +0.0709] | 98.2% | -0.1031 [-0.1658, -0.0372] | 72.1% | -0.0287 [-0.0652, +0.0109] |
| `llama-3.1-8b-inst` | -0.4618 | -0.0987 [-0.1291, -0.0710] | 78.6% | -0.1952 [-0.2495, -0.1471] | 57.7% | -0.0018 [-0.0227, +0.0187] |
| `deepseek-math-7b-inst` | -0.3884 | -0.0253 [-0.0867, +0.0436] | 93.5% | -0.1219 [-0.1789, -0.0580] | 68.6% | -0.0102 [-0.0399, +0.0182] |
| `mistral-7b-inst-v0.2` | -0.3380 | +0.0251 [-0.0601, +0.1204] | 92.6% | -0.0715 [-0.1563, +0.0172] | 78.9% | +0.0256 [-0.0129, +0.0670] |

## Table 2b: Arm B Sensitivity — Question-Only NLL (`q_nll`, nats/token)
| Target Model | Raw Δq_nll (O−M) | M^(Pythia-6.9B) (O−M) | Pythia Shrink | M^(GPT-2-XL) (O−M) | GPT-2 Shrink |
|---|---:|---|---:|---|---:|
| `qwen3-8b-base` | -0.4809 | -0.0375 [-0.1158, +0.0423] | 92.2% | -0.1450 [-0.2220, -0.0682] | 69.8% |
| `qwen3-14b` | -0.5095 | -0.0662 [-0.1447, +0.0167] | 87.0% | -0.1737 [-0.2489, -0.0946] | 65.9% |
| `llama-3.1-8b-inst` | -0.5241 | -0.0808 [-0.1076, -0.0554] | 84.6% | -0.1883 [-0.2271, -0.1520] | 64.1% |
| `deepseek-math-7b-inst` | -0.5183 | -0.0749 [-0.1419, -0.0001] | 85.5% | -0.1824 [-0.2487, -0.1083] | 64.8% |
| `mistral-7b-inst-v0.2` | -0.5187 | -0.0753 [-0.1405, -0.0037] | 85.5% | -0.1828 [-0.2495, -0.1106] | 64.8% |

## Table 3: Arm B — Variable-Renaming (`var_rename`, 35 gens) vs. Negative Control (`wording_only`, 10 gens) NLL
| Model | `var_rename` ORIG − ISO (35 gens) | `wording_only` ORIG − ISO (10 gens) |
|---|---|---|
| `pythia-6.9b` | -0.1329 [-0.1770, -0.0952] | +0.0576 [-0.0133, +0.1465] |
| `gpt2-xl` | -0.0702 [-0.1040, -0.0391] | +0.0643 [-0.0170, +0.1842] |
| `qwen3-8b-base` | -0.1135 [-0.1507, -0.0795] | -0.0508 [-0.0816, -0.0210] |
| `qwen3-14b` | -0.1246 [-0.1649, -0.0861] | -0.1006 [-0.1566, -0.0350] |
| `llama-3.1-8b-inst` | -0.1151 [-0.1529, -0.0807] | -0.0128 [-0.0605, +0.0360] |
| `deepseek-math-7b-inst` | -0.1246 [-0.1675, -0.0839] | -0.0172 [-0.0456, +0.0082] |
| `mistral-7b-inst-v0.2` | -0.1135 [-0.1497, -0.0801] | +0.1049 [+0.0334, +0.1750] |

## Table 4: Arm A & C — Multi-Family Accuracy Decomposition (`HYB2_phi4`: SymPy v2 + Phi-4 fallback, 100% cov)
| Model | S2 Cov | S2 vs J2 (κ) | ORIG (O−M) | MATCHED | ORIG − MATCHED (pp) | ORIG (O−I) | ISO | ORIG − ISO (pp) | ISO − MATCHED (pp) |
|---|---:|---|---:|---:|---|---:|---:|---|---|
| `qwen3-8b` | 61.1% | 89.1% (0.778) | 62.2% | 52.7% | +9.56 pp [-1.11, +20.89] | 40.0% | 37.8% | +2.22 pp [-11.11, +15.56] | n/a (cross-prompt) |
| `qwen3-14b` | 62.2% | 92.9% (0.854) | 66.7% | 54.4% | +12.22 pp [+2.00, +23.11] | 42.2% | 44.4% | -2.22 pp [-17.78, +11.11] | n/a (cross-prompt) |
| `llama-3.1-8b-inst` | 56.0% | 92.1% (0.839) | 26.7% | 30.4% | -3.70 pp [-14.07, +6.67] | 26.7% | 35.6% | -8.89 pp [-22.22, +2.22] | +5.19 pp [-7.41, +18.52] |
| `deepseek-math-7b-inst` | 60.9% | 89.8% (0.780) | 28.9% | 25.2% | +3.70 pp [-6.67, +14.81] | 28.9% | 33.3% | -4.44 pp [-15.56, +6.67] | +8.15 pp [-2.22, +19.26] |
| `mistral-7b-inst-v0.2` | 58.7% | 93.9% (0.789) | 15.6% | 10.4% | +5.19 pp [-3.70, +15.56] | 15.6% | 15.6% | 0.00 pp [-8.89, +8.89] | +5.19 pp [-2.96, +14.81] |

## Table 5: Arm A — `HYB2_phi4` Stratified by Perturbation Type (`var_rename` 35 gens vs `wording_only` 10 gens)
| Model | `var_rename` ORIG − ISO (35 gens) | `wording_only` ORIG − ISO (10 gens) | Deterministic `S2`-only ORIG − ISO (n gens) |
|---|---|---|---|
| `qwen3-8b` | -2.86 pp [-17.14, +11.43] | +20.00 pp [0.00, +50.00] | +7.69 pp [-7.69, +23.08] (n=26) |
| `qwen3-14b` | -5.71 pp [-22.86, +11.43] | +10.00 pp [0.00, +30.00] | +3.85 pp [-7.69, +15.38] (n=26) |
| `llama-3.1-8b-inst` | -11.43 pp [-22.86, -2.86] | 0.00 pp [-40.00, +40.00] | -4.35 pp [-21.74, +13.04] (n=23) |
| `deepseek-math-7b-inst` | -8.57 pp [-22.86, +5.71] | +10.00 pp [0.00, +30.00] | -8.00 pp [-24.00, +8.00] (n=25) |
| `mistral-7b-inst-v0.2` | 0.00 pp [-11.43, +11.43] | 0.00 pp [0.00, 0.00] | 0.00 pp [-12.50, +12.50] (n=24) |

## Table 6a: Arm C — Prompt-Clean OLS Observable-Difficulty Regression: 3 Non-Qwen Families (`HYB2_phi4`, Generator-Clustered SEs)
Observations: **675** across **3** models (Llama-3.1-8B, DeepSeek-Math-7B, Mistral-7B) and **45** generators ($R^2 = 0.5429$, model + generator FE).
| Term | Coef (pp) | Clustered SE (pp) | t-stat |
|---|---:|---:|---:|
| `is_original` | +1.03 | 4.27 | +0.24 |
| `is_iso` | +7.03 | 4.83 | +1.46 |
| `q_len_per100` | -33.16 | 10.22 | -3.24 |
| `max_digits` | +0.41 | 0.61 | +0.68 |

## Table 6b: Arm C — Prompt-Clean OLS Observable-Difficulty Regression: Qwen3-8B + 14B Exp 05 (`HYB2_phi4`, Generator-Clustered SEs)
Observations: **974** across **2** models and **45** generators ($R^2 = 0.6648$, model + generator FE).
| Term | Coef (pp) | Clustered SE (pp) | t-stat |
|---|---:|---:|---:|
| `is_original` | +9.91 | 4.90 | +2.02 |
| `q_len_per100` | +0.85 | 8.97 | +0.10 |
| `max_digits` | -0.47 | 1.12 | -0.42 |


## Table 7: Post-QA — Share of the ORIG − MATCHED NLL gap accounted for by ORIG − ISO (per-token, question + reference)
| Model | All 45 gens: (O−I)/(O−M) | 35 var_rename gens: (O−I)/(O−M) |
|---|---:|---:|
| `pythia-6.9b` | 25.0% | 44.8% |
| `gpt2-xl` | 15.1% | 34.4% |
| `qwen3-8b-base` | 26.5% | 31.3% |
| `qwen3-14b` | 32.3% | 34.2% |
| `llama-3.1-8b-inst` | 20.0% | 31.2% |
| `deepseek-math-7b-inst` | 26.0% | 32.4% |
| `mistral-7b-inst-v0.2` | 19.2% | 34.0% |

## Table 8: Post-QA — Per-character NLL sensitivity (question + reference, nats/character) and Pythia M by stratum
| Target Model | Raw O−M per char | M^(Pythia) per char (95% CI) | M^(GPT-2-XL) per char (95% CI) | Pythia M per token, 35 var_rename | Pythia M per token, 10 wording_only |
|---|---:|---|---|---|---|
| `qwen3-8b-base` | -0.1322 | -0.0192 [-0.0324, -0.0059] | -0.0457 [-0.0636, -0.0297] | -0.0655 [-0.1255, -0.0066] | +0.1718 [-0.0122, +0.3684] |
| `qwen3-14b` | -0.1313 | -0.0184 [-0.0308, -0.0046] | -0.0449 [-0.0572, -0.0327] | -0.0674 [-0.1224, -0.0084] | +0.2065 [-0.0135, +0.4314] |
| `llama-3.1-8b-inst` | -0.1264 | -0.0135 [-0.0217, -0.0054] | -0.0400 [-0.0532, -0.0280] | -0.0722 [-0.0967, -0.0494] | -0.1913 [-0.2686, -0.1165] |
| `deepseek-math-7b-inst` | -0.1462 | -0.0333 [-0.0443, -0.0219] | -0.0597 [-0.0784, -0.0439] | -0.0874 [-0.1254, -0.0485] | +0.1919 [-0.0136, +0.4114] |
| `mistral-7b-inst-v0.2` | -0.1413 | -0.0284 [-0.0521, -0.0056] | -0.0549 [-0.0856, -0.0287] | -0.0369 [-0.0996, +0.0242] | +0.2424 [-0.0503, +0.5557] |

## Table 9: Post-QA — Accuracy sensitivity: clean var_rename ISO subset (29/35 pass item audit) and unclosed-think-as-wrong
| Model | Clean var_rename ORIG − ISO, HYB2 (pp) | Clean var_rename ORIG − ISO, J2 (pp) | Unclosed think (credited) | Strict unclosed=wrong ORIG − ISO, HYB2 (pp) |
|---|---|---|---|---|
| `qwen3-8b` | -6.90 [-24.14, +10.34] | 0.00 [-17.24, +17.24] | 53 (8) | +2.22 [0.00, +6.67] |
| `qwen3-14b` | -10.34 [-27.59, +6.90] | +3.45 [-17.24, +24.14] | 50 (9) | +4.44 [0.00, +11.11] |
| `llama-3.1-8b-inst` | -10.34 [-20.69, 0.00] | -13.79 [-27.59, -3.45] | 0 (0) | -8.89 [-22.22, +2.22] |
| `deepseek-math-7b-inst` | -10.34 [-27.59, +6.90] | -13.79 [-31.03, +3.45] | 0 (0) | -4.44 [-15.56, +6.67] |
| `mistral-7b-inst-v0.2` | -3.45 [-17.24, +6.90] | -6.90 [-17.24, 0.00] | 0 (0) | 0.00 [-8.89, +8.89] |

Pooled 3 non-Qwen families (equal generator weighting, HYB2): ORIG − MATCHED **+1.73 pp [-5.43, +9.14]**, ORIG − ISO **-4.44 pp [-11.85, +1.48]**, ORIG − ISO on 35 var_rename **-6.67 pp [-15.24, 0.00]**.
