# Experiment 07 Results: Deterministic SymPy Symbolic Verifier, 3rd Independent Open Judge (Mistral-Small-24B), and Audit of the 607 & 223 Disputed Rows

**Date:** 2026-12-20  
**Repo baseline:** `main` commit `dfcf082` (after Exp 05 and Exp 06)  
**Frozen dataset:** All 2,811 Exp 05 model-output rows across 45 generators (`qwen3-8b`: 937, `qwen3-14b`: 937, `qwen3-8b-lora`: 937).  
**Primary artifacts:** `numbers07.json`, `tables07.md`, `out/sympy_*.jsonl`, `out/j3_*.jsonl`, `qa/CONSENSUS.md`.

---

## Executive Summary

Experiment 07 tests Reviewer 2's grader-artifact objection to Exp 05/06 — whether the original-vs-matched accuracy gap on Qwen3-8B and Qwen3-14B could be driven by LLM-judge noise or asymmetric grading error across the **607 J1-vs-AU** and **223 J1-vs-J2** disputed rows. All numbers below reflect the post-mega-QA verified deterministic SymPy verifier (`sympy_grader.py`, 0/937 reflexivity failures, all 5 QA regression tests passing; see `qa/CONSENSUS.md`).

1. **Full-benchmark gaps remain strongly positive under both 3-judge majority (`MAJ3`) and SymPy + 3-judge hybrid (`HYB`) across all 45 generators:**
   - **Qwen3-8B:** `MAJ3` = **+11.0 pp [+1.6, +20.6]**, `HYB` = **+11.0 pp [+1.8, +20.6]**, `HYB_DIS` = **+10.3 pp [+1.1, +20.0]**.
   - **Qwen3-14B:** `MAJ3` = **+17.5 pp [+5.7, +29.6]**, `HYB` = **+16.3 pp [+4.5, +28.5]**, `HYB_DIS` = **+16.8 pp [+5.0, +28.7]**.
   - **Qwen3-8B-LoRA (positive control):** `MAJ3` = **+82.2 pp [+73.5, +89.5]**, `HYB` = **+81.9 pp [+73.7, +89.5]**, `S` = **+86.7 pp [+75.1, +95.8]**.
2. **Very high inter-rater reliability across three independent open judge families and SymPy:**
   - 3-judge (`J1, J2, J3`) Fleiss' $\kappa$ = **0.744** on pooled 8B+14B (81.0% exact all-agree; **0.788** across all 2,811 rows).
   - 4-rater (`J1, J2, J3, S`) Fleiss' $\kappa$ on S-defined rows = **0.796** on pooled 8B+14B (85.1% exact all-agree; **0.848** across all 1,518 S-defined rows).
   - SymPy agrees with `MAJ3` on **93.6%** of pooled 8B+14B rows ($\kappa = 0.837$) and with `J2` (Phi-4) on **95.4%** ($\kappa = 0.882$), while agreeing with Exp 05's automatic number check `AU` on only **58.5%** ($\kappa = 0.253$).
3. **Audit of the 607 J1-vs-AU and 223 J1-vs-J2 disputed rows (pooled 8B+14B):**
   - On the **607 J1-vs-AU** disputes, `MAJ3` sides with J1 on **570/607 (93.9%)**, `J3` on **543/607 (89.5%)**, `HYB` on **529/607 (87.1%)**, and `S` on **386/441 (87.5%)**. `AU` exhibits a massive net discrepancy $(FP - FN)/n$ vs `HYB` of **−38.5 pp** on originals and **−33.4 pp** on matched rows.
   - On the **223 J1-vs-J2** disputes, `J3` splits nearly evenly (**120/223 = 53.8%** with J1), whereas `S` sides predominantly with **J2** (**71/100 = 71.0%** with J2 vs **29/100 = 29.0%** with J1) and `HYB` sides with J2 on **135/223 (60.5%)**.
4. **Why the SymPy-only (`S`) 25-generator subset is smaller and crosses zero (+2.9 pp [−3.7, +9.8] on 8B; +4.4 pp [−0.4, +10.4] on 14B):**
   - After mega-QA removed multi-region piecewise physics generators from `S` (per `PROTOCOL.md §2.2`), `S` covers **57.5%** of 8B rows and **54.4%** of 14B rows (25 common matched/original generators each — below the 60% eligibility gate).
   - Most of the gap lives in the **20 harder multi-part/symbolic generators** where `S` abstains (original-vs-matched `MAJ3` gap = **+16.1 pp** on 8B and **+29.1 pp** on 14B), whereas on the exact same 25-generator S-defined rows even `MAJ3` drops to **+3.4 pp** (8B) and **+6.6 pp** (14B).
5. **Faithful Locked Verdict (`PROTOCOL.md §2.6`):** **`grader_objection_partially_resolved_s_subset_inconclusive`**.
   - Neither model triggers the downgrade rule (both models' full-benchmark `MAJ3` and `HYB` 95% CIs are strictly > 0, with lower bounds +1.6 to +5.7 pp), and both pass the coverage-gated per-model `grader_robust` check because `S` coverage is < 60%.
   - However, because neither model passes the strict all-three-graders-positive closure clause (`S`-only 95% CI lower bounds are −3.7 pp for 8B and −0.4 pp for 14B), we report the intermediate outcome transparently rather than overclaiming strict 3-grader closure. Overall MathNet contamination-vs-difficulty remains **inconclusive**.

---

## 1. Verifier Coverage, QA Regression Hygiene, and J3 Parse Quality

Following mega-QA (`qa/CONSENSUS.md`), `sympy_grader.py` was audited and hardened with 5 regression tests: (1) reflexivity on all 937 references (**0/937 False**; 458 True, 479 abstain), (2) signed fraction rejection (`-1477/10` vs `+1477/10` → False), (3) structured-expression precedence preventing bare denominator extraction (`1/2` vs `2` → False), (4) exact reference-relative tolerance (`rel_close(cand, ref)`), and (5) strict collinearity without an absolute `1e-9` floor plus strict abstention on multi-region piecewise physics generators (`PROTOCOL.md §2.2`).

`Mistral-Small-24B-Instruct-2501` (J3, bf16, tp=4 on 4× RTX A4000, temperature 0, `max_tokens=16`, identical `grade.JUDGE` prompt) achieved **100.0% `parse=first`** on every non-None model response (2,714/2,714).

| Model | Total rows | S defined | S Coverage % | S-defined generators | J3 `parse=first` |
| --- | ---: | ---: | ---: | ---: | ---: |
| `qwen3-8b` | 937 | 539 | 57.5% | 38/45 | 883/883 |
| `qwen3-14b` | 937 | 510 | 54.4% | 35/45 | 909/909 |
| `qwen3-8b-lora` | 937 | 469 | 50.1% | 29/45 | 922/922 |
| **pooled 8B+14B** | **1,874** | **1,049** | **56.0%** | **40/45** | **1,792/1,792** |

---

## 2. Multi-Rater Agreement, Fleiss' $\kappa$, and Pairwise Cohen's $\kappa$

### 2.1 Multi-Rater Panels (Fleiss' $\kappa$)

| Model | Panel | $n$ | Exact all-agree % | Fleiss' $\kappa$ |
| --- | --- | ---: | ---: | ---: |
| `qwen3-8b` | J1, J2, J3 (3-judge) | 937 | 81.1% | 0.747 |
| `qwen3-8b` | J1, J2, J3, S (S-defined) | 539 | 86.5% | 0.820 |
| `qwen3-14b` | J1, J2, J3 (3-judge) | 937 | 80.9% | 0.742 |
| `qwen3-14b` | J1, J2, J3, S (S-defined) | 510 | 83.7% | 0.768 |
| `qwen3-8b-lora` | J1, J2, J3 (3-judge) | 937 | 91.2% | 0.810 |
| `qwen3-8b-lora` | J1, J2, J3, S (S-defined) | 469 | 89.1% | 0.742 |
| **pooled 8B+14B** | **J1, J2, J3 (3-judge)** | **1,874** | **81.0%** | **0.744** |
| **pooled 8B+14B** | **J1, J2, J3, S (S-defined)** | **1,049** | **85.1%** | **0.796** |
| **all 3 models** | **J1, J2, J3 (3-judge)** | **2,811** | **84.4%** | **0.788** |
| **all 3 models** | **J1, J2, J3, S (S-defined)** | **1,518** | **86.4%** | **0.848** |

### 2.2 All 15 Pairwise Comparisons among {J1, J2, J3, S, AU, R} + Composite Pairs (Pooled 8B+14B & Key Per-Model)

| Model | Pair | $n$ | Agreement % | Cohen's $\kappa$ |
| --- | --- | ---: | ---: | ---: |
| `qwen3-8b` | J1 vs J3 | 937 | 87.1% | 0.741 |
| `qwen3-8b` | J2 vs J3 | 937 | 87.0% | 0.737 |
| `qwen3-8b` | S vs MAJ3 | 539 | 94.2% | 0.860 |
| `qwen3-14b` | J1 vs J3 | 937 | 87.7% | 0.751 |
| `qwen3-14b` | J2 vs J3 | 937 | 86.0% | 0.715 |
| `qwen3-14b` | S vs MAJ3 | 510 | 92.9% | 0.809 |
| `qwen3-8b-lora` | J1 vs J3 | 937 | 94.3% | 0.814 |
| `qwen3-8b-lora` | J2 vs J3 | 937 | 95.0% | 0.839 |
| `qwen3-8b-lora` | S vs MAJ3 | 469 | 93.8% | 0.725 |
| **pooled 8B+14B** | **J1 vs J2** | **1,874** | **88.1%** | **0.761** |
| **pooled 8B+14B** | **J1 vs J3** | **1,874** | **87.4%** | **0.746** |
| **pooled 8B+14B** | **J2 vs J3** | **1,874** | **86.5%** | **0.726** |
| **pooled 8B+14B** | **J1 vs AU** | **1,592** | **61.9%** | **0.271** |
| **pooled 8B+14B** | **J2 vs AU** | **1,592** | **63.3%** | **0.313** |
| **pooled 8B+14B** | **J3 vs AU** | **1,592** | **57.0%** | **0.204** |
| **pooled 8B+14B** | **J1 vs R** | **1,138** | **82.5%** | **0.636** |
| **pooled 8B+14B** | **J2 vs R** | **1,138** | **86.6%** | **0.716** |
| **pooled 8B+14B** | **J3 vs R** | **1,138** | **79.2%** | **0.559** |
| **pooled 8B+14B** | **AU vs R** | **1,138** | **70.8%** | **0.451** |
| **pooled 8B+14B** | **S vs J1** | **1,049** | **91.4%** | **0.789** |
| **pooled 8B+14B** | **S vs J2** | **1,049** | **95.4%** | **0.882** |
| **pooled 8B+14B** | **S vs J3** | **1,049** | **90.2%** | **0.756** |
| **pooled 8B+14B** | **S vs MAJ3** | **1,049** | **93.6%** | **0.837** |
| **pooled 8B+14B** | **S vs AU** | **995** | **58.5%** | **0.253** |
| **pooled 8B+14B** | **S vs R** | **719** | **92.5%** | **0.751** |
| **pooled 8B+14B** | **MAJ3 vs HYB** | **1,874** | **96.4%** | **0.928** |

---

## 3. Matched Accuracy Gaps (Original minus Matched / Unmatched)

All 95% confidence intervals use the Exp 05/06 generator-level paired bootstrap (2,000 draws, seed 0, ratio-of-sums). Both matched and unmatched comparisons for `S` use the exact same generator counts (25 for 8B, 25 for 14B, 23 for LoRA).

| Model | Grader | Original $k/n$ (%) | Matched $k/n$ (%) | Gap vs Matched (pp) | Gap vs Unmatched (pp) | $n$ gens |
| --- | --- | --- | --- | --- | --- | ---: |
| `qwen3-8b` | J1 | 28/45 (62.2%) | 224/442 (50.7%) | +11.5 [+1.4, +22.3] | +12.4 [+2.0, +24.0] | 45 |
| `qwen3-8b` | J2 | 30/45 (66.7%) | 250/442 (56.6%) | +10.1 [−0.0, +21.1] | +15.3 [+5.1, +26.4] | 45 |
| `qwen3-8b` | J3 | 32/45 (71.1%) | 245/442 (55.4%) | +15.7 [+5.0, +26.5] | +17.3 [+5.8, +29.3] | 45 |
| `qwen3-8b` | **MAJ3** | **30/45 (66.7%)** | **246/442 (55.7%)** | **+11.0 [+1.6, +20.6]** | **+14.9 [+5.1, +25.3]** | **45** |
| `qwen3-8b` | S | 21/25 (84.0%) | 180/222 (81.1%) | +2.9 [−3.7, +9.8] | +7.1 [−0.9, +16.3] | 25 |
| `qwen3-8b` | **HYB** | **30/45 (66.7%)** | **246/442 (55.7%)** | **+11.0 [+1.8, +20.6]** | **+14.2 [+4.4, +24.7]** | **45** |
| `qwen3-8b` | HYB_DIS | 30/45 (66.7%) | 249/442 (56.3%) | +10.3 [+1.1, +20.0] | +14.0 [+4.4, +24.5] | 45 |
| `qwen3-8b` | AND3 | 26/45 (57.8%) | 194/442 (43.9%) | +13.9 [+2.8, +25.4] | +15.6 [+4.2, +27.6] | 45 |
| `qwen3-8b` | AU | 14/39 (35.9%) | 101/372 (27.2%) | +8.7 [−4.1, +21.3] | +11.3 [−2.4, +24.4] | 39 |
| `qwen3-8b` | R | 15/26 (57.7%) | 137/241 (56.8%) | +0.8 [−9.6, +9.7] | +3.4 [−9.1, +15.9] | 26 |
| `qwen3-14b` | J1 | 32/45 (71.1%) | 235/442 (53.2%) | +17.9 [+6.5, +29.7] | +16.7 [+4.2, +28.4] | 45 |
| `qwen3-14b` | J2 | 30/45 (66.7%) | 247/442 (55.9%) | +10.8 [+0.1, +22.1] | +11.3 [+1.8, +21.6] | 45 |
| `qwen3-14b` | J3 | 32/45 (71.1%) | 254/442 (57.5%) | +13.6 [+2.9, +24.2] | +15.3 [+5.6, +25.8] | 45 |
| `qwen3-14b` | **MAJ3** | **33/45 (73.3%)** | **247/442 (55.9%)** | **+17.5 [+5.7, +29.6]** | **+17.3 [+6.7, +27.6]** | **45** |
| `qwen3-14b` | S | 22/25 (88.0%) | 184/220 (83.6%) | +4.4 [−0.4, +10.4] | +11.1 [+3.5, +20.6] | 25 |
| `qwen3-14b` | **HYB** | **33/45 (73.3%)** | **252/442 (57.0%)** | **+16.3 [+4.5, +28.5]** | **+18.4 [+8.0, +28.7]** | **45** |
| `qwen3-14b` | HYB_DIS | 33/45 (73.3%) | 250/442 (56.6%) | +16.8 [+5.0, +28.7] | +17.6 [+7.3, +27.6] | 45 |
| `qwen3-14b` | AND3 | 28/45 (62.2%) | 199/442 (45.0%) | +17.2 [+6.9, +28.0] | +16.7 [+6.2, +27.3] | 45 |
| `qwen3-14b` | AU | 14/39 (35.9%) | 95/372 (25.5%) | +10.4 [−4.9, +25.1] | +11.0 [−4.0, +25.5] | 39 |
| `qwen3-14b` | R | 19/26 (73.1%) | 149/241 (61.8%) | +11.3 [−2.4, +24.5] | +12.7 [−1.4, +26.5] | 26 |
| `qwen3-8b-lora` | J1 | 44/45 (97.8%) | 71/442 (16.1%) | +81.7 [+72.7, +89.3] | +85.6 [+77.6, +92.4] | 45 |
| `qwen3-8b-lora` | J2 | 41/45 (91.1%) | 79/442 (17.9%) | +73.2 [+61.2, +83.8] | +77.8 [+66.9, +87.8] | 45 |
| `qwen3-8b-lora` | J3 | 44/45 (97.8%) | 73/442 (16.5%) | +81.3 [+72.0, +89.1] | +83.6 [+75.1, +90.7] | 45 |
| `qwen3-8b-lora` | **MAJ3** | **44/45 (97.8%)** | **69/442 (15.6%)** | **+82.2 [+73.5, +89.5]** | **+85.8 [+78.0, +92.4]** | **45** |
| `qwen3-8b-lora` | **S** | **22/23 (95.7%)** | **19/212 (9.0%)** | **+86.7 [+75.1, +95.8]** | **+86.7 [+76.5, +95.0]** | **23** |
| `qwen3-8b-lora` | **HYB** | **44/45 (97.8%)** | **70/442 (15.8%)** | **+81.9 [+73.7, +89.5]** | **+84.9 [+76.9, +91.6]** | **45** |
| `qwen3-8b-lora` | HYB_DIS | 44/45 (97.8%) | 71/442 (16.1%) | +81.7 [+73.1, +89.4] | +85.6 [+78.0, +92.0] | 45 |
| `qwen3-8b-lora` | AND3 | 41/45 (91.1%) | 57/442 (12.9%) | +78.2 [+66.6, +88.2] | +81.6 [+70.4, +91.1] | 45 |
| `qwen3-8b-lora` | AU | 38/39 (97.4%) | 94/372 (25.3%) | +72.2 [+59.1, +83.2] | +74.2 [+62.6, +84.1] | 39 |
| `qwen3-8b-lora` | R | 25/26 (96.2%) | 68/241 (28.2%) | +67.9 [+51.2, +83.2] | +70.8 [+55.3, +85.0] | 26 |

### 3.1 Decomposing the SymPy-Only (`S`) 25-Generator Subset vs the Full 45-Generator Benchmark

| Subset | `qwen3-8b` (25 S-gens vs 20 other) | `qwen3-14b` (25 S-gens vs 20 other) | `qwen3-8b-lora` (23 S-gens vs 22 other) |
| --- | --- | --- | --- |
| S-defined rows in common S-gens (`S`) | 21/25 (84.0%) vs 180/222 (81.1%) = **+2.9 pp** | 22/25 (88.0%) vs 184/220 (83.6%) = **+4.4 pp** | 22/23 (95.7%) vs 19/212 (9.0%) = **+86.7 pp** |
| **Exact same rows under `MAJ3`** | 21/25 (84.0%) vs 179/222 (80.6%) = **+3.4 pp** | 22/25 (88.0%) vs 179/220 (81.4%) = **+6.6 pp** | 22/23 (95.7%) vs 16/212 (7.5%) = **+88.1 pp** |
| S-abstained matched rows in same S-gens (`MAJ3`) | 10/23 (43.5%) | 17/25 (68.0%) | 0/13 (0.0%) |
| ALL rows in those S-gens (`MAJ3`) | 21/25 (84.0%) vs 189/245 (77.1%) = **+6.9 pp** | 22/25 (88.0%) vs 196/245 (80.0%) = **+8.0 pp** | 22/23 (95.7%) vs 16/225 (7.1%) = **+88.5 pp** |
| ALL rows in the OTHER gens (`MAJ3`) | 9/20 (45.0%) vs 57/197 (28.9%) = **+16.1 pp** | 11/20 (55.0%) vs 51/197 (25.9%) = **+29.1 pp** | 22/22 (100.0%) vs 53/217 (24.4%) = **+75.6 pp** |

This decomposition shows **between-generator difficulty heterogeneity** is the dominant driver of the smaller `S`-only gap: on the 25 mostly scalar/algebraic generators where `S` is defined, base models already score 84–88% on originals and 81–84% on matched rows (and even `MAJ3` on those exact rows gives only +3.4 pp on 8B and +6.6 pp on 14B, closely tracking `S`'s +2.9 and +4.4 pp). By contrast, on the 20 harder multi-part physics and symbolic generators where `S` abstains, base models drop to 45–55% on originals vs 26–29% on matched rows (+16.1 pp on 8B, +29.1 pp on 14B under `MAJ3`).

---

## 4. Audit of the 607 J1-vs-AU and 223 J1-vs-J2 Disputed Rows

### 4.1 The 607 J1-vs-AU Disputed Rows (Pooled 8B+14B)

| Model | $n$ disputed | J3 sides w/ J1 | S defined | S sides w/ J1 | HYB sides w/ J1 | MAJ3 sides w/ J1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `qwen3-8b` | 292 | 252/292 (86.3%) | 214 | 191/214 (89.3%) | 253/292 (86.6%) | 268/292 (91.8%) |
| `qwen3-14b` | 315 | 291/315 (92.4%) | 227 | 195/227 (85.9%) | 276/315 (87.6%) | 302/315 (95.9%) |
| `qwen3-8b-lora` | 154 | 123/154 (79.9%) | 53 | 26/53 (49.1%) | 108/154 (70.1%) | 131/154 (85.1%) |
| **pooled 8B+14B** | **607** | **543/607 (89.5%)** | **441** | **386/441 (87.5%)** | **529/607 (87.1%)** | **570/607 (93.9%)** |

**Heuristic error taxonomy on the 607 J1-vs-AU rows (pooled 8B+14B, rule-based classifier in `analyze07.py`):**
- `auto_numeric_extraction_bug`: **315 (51.9%)**
- `symbolic_or_const_equivalence`: **214 (35.3%)**
- `judge_reasoning_error`: **56 (9.2%)**
- `multipart_or_direction_mismatch`: **22 (3.6%)**
- Note: These categories are heuristic rule-based attributions conditioned on consensus agreement, not blinded human adjudication.

### 4.2 The 223 J1-vs-J2 Disputed Rows (Pooled 8B+14B)

| Model | $n$ disputed | J3 sides w/ J1 | S defined | S sides w/ J1 | HYB sides w/ J1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `qwen3-8b` | 111 | 56/111 (50.5%) | 52 | 16/52 (30.8%) | 40/111 (36.0%) |
| `qwen3-14b` | 112 | 64/112 (57.1%) | 48 | 13/48 (27.1%) | 48/112 (42.9%) |
| `qwen3-8b-lora` | 64 | 29/64 (45.3%) | 31 | 17/31 (54.8%) | 25/64 (39.1%) |
| **pooled 8B+14B** | **223** | **120/223 (53.8%)** | **100** | **29/100 (29.0%)** | **88/223 (39.5%)** |

**Heuristic error taxonomy on the 223 J1-vs-J2 rows (pooled 8B+14B):**
- `multipart_or_direction_mismatch`: **76 (34.1%)**
- `symbolic_or_const_equivalence`: **69 (30.9%)**
- `judge_reasoning_error`: **62 (27.8%)**
- `format_or_unanswered`: **12 (5.4%)**
- `rounding_or_tolerance_edge`: **4 (1.8%)**
- Across all 100 S-defined J1-vs-J2 disputed rows, SymPy sides with **J2 on 71/100 (71.0%)** and with J1 on **29/100 (29.0%)**.

---

## 5. Consensus-Relative Discrepancy Audit (FP/FN vs HYB Consensus)

Below we report each grader's false positives (FP), false negatives (FN), and net accuracy shift $(FP - FN)/n$ relative to `HYB` consensus separately on original vs matched rows. (Caveat noted by mega-QA: on the 44% of pooled rows where `S` abstains, `HYB = MAJ3`, so these are consensus-relative discrepancies rather than errors against an external human oracle.)

| Model | Grader | Orig FP/FN (net pp) | Matched FP/FN (net pp) | Gap Shift (Orig − Matched, pp) |
| --- | --- | --- | --- | ---: |
| `qwen3-8b` | J1 | 1/3 (−4.4) | 8/30 (−5.0) | +0.5 |
| `qwen3-8b` | J2 | 1/1 (+0.0) | 14/10 (+0.9) | −0.9 |
| `qwen3-8b` | J3 | 2/0 (+4.4) | 21/22 (−0.2) | +4.7 |
| `qwen3-8b` | AU | 1/16 (−38.5) | 7/126 (−31.9) | −6.6 |
| `qwen3-14b` | J1 | 0/1 (−2.2) | 14/31 (−3.8) | +1.6 |
| `qwen3-14b` | J2 | 0/3 (−6.7) | 11/16 (−1.1) | −5.5 |
| `qwen3-14b` | J3 | 0/1 (−2.2) | 27/25 (+0.5) | −2.7 |
| `qwen3-14b` | AU | 1/16 (−38.5) | 9/139 (−34.9) | −3.6 |
| **pooled 8B+14B** | **J1** | **1/4 (−3.3)** | **22/61 (−4.4)** | **+1.1** |
| **pooled 8B+14B** | **J2** | **1/4 (−3.3)** | **25/26 (−0.1)** | **−3.2** |
| **pooled 8B+14B** | **J3** | **2/1 (+1.1)** | **48/47 (+0.1)** | **+1.0** |
| **pooled 8B+14B** | **AU** | **2/32 (−38.5)** | **16/265 (−33.4)** | **−5.1** |

After the mega-QA SymPy fixes, all three LLM judges have small, well-behaved consensus-relative gap shifts (+1.1 pp for J1, −3.2 pp for J2, +1.0 pp for J3 pooled), whereas `AU` has a severe −38.5 / −33.4 pp net accuracy deficit across both splits.

---

## 6. Locked Verdict (`PROTOCOL.md §2.6`) and Implications for MathNet

- **`qwen3-8b`:** `MAJ3` lower bound = **+1.6 pp > 0**, `HYB` lower bound = **+1.8 pp > 0**, `S` coverage = **57.5%** (< 60% gate), `S` lower bound = −3.7 pp → coverage-gated `grader_robust = True`, `strict_all3_positive = False`.
- **`qwen3-14b`:** `MAJ3` lower bound = **+5.7 pp > 0**, `HYB` lower bound = **+4.5 pp > 0**, `S` coverage = **54.4%** (< 60% gate), `S` lower bound = −0.4 pp → coverage-gated `grader_robust = True`, `strict_all3_positive = False`.
- **Overall Exp 07 call:** **`grader_objection_partially_resolved_s_subset_inconclusive`**.
  - **What Exp 07 resolves:** The full-benchmark matched accuracy gap (+11.0 pp on Qwen3-8B, +16.3 to +17.5 pp on Qwen3-14B) is **not** an artifact of a single LLM judge or the broken `AU` extractor: it holds strongly across 3 independent open judge families (Fleiss' $\kappa = 0.744$) and the SymPy+3-judge hybrid (`HYB`, agreeing with `S` at $\kappa = 0.837$ and `J2` at $\kappa = 0.882$).
  - **What remains open:** (1) On the 25-generator deterministic-SymPy subset alone, the gap is smaller (+2.9 / +4.4 pp) and its 95% CI crosses zero, because the largest gaps (+16.1 / +29.1 pp) concentrate in the 20 harder multi-part physics/symbolic generators where `S` abstains; (2) separating pretraining contamination from generator/number-naturalness difficulty confounds still requires a full-scale number-swap test, difficulty-regression controls, and independent-corpus NLL reference models.
