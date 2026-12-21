# Experiment 07: Summary Tables

## 1. Deterministic SymPy Verifier Coverage

| Model | Total rows | S defined | Coverage % | S-defined generators | J3 parse=first |
| --- | --- | --- | --- | --- | --- |
| qwen3-8b | 937 | 539 | 57.5% | 38/45 | 883/883 |
| qwen3-14b | 937 | 510 | 54.4% | 35/45 | 909/909 |
| qwen3-8b-lora | 937 | 469 | 50.1% | 29/45 | 922/922 |
| pooled 8B+14B | 1874 | 1049 | 56.0% | 40/45 | 1792/1792 |

## 2. Multi-Rater Agreement and Fleiss' Kappa

| Model | Panel | n | Exact all-agree % | Fleiss kappa |
| --- | --- | --- | --- | --- |
| qwen3-8b | J1, J2, J3 (3-judge) | 937 | 81.1% | 0.747 |
| qwen3-8b | J1, J2, J3, S (S-defined) | 539 | 86.5% | 0.820 |
| qwen3-14b | J1, J2, J3 (3-judge) | 937 | 80.9% | 0.742 |
| qwen3-14b | J1, J2, J3, S (S-defined) | 510 | 83.7% | 0.768 |
| qwen3-8b-lora | J1, J2, J3 (3-judge) | 937 | 91.2% | 0.810 |
| qwen3-8b-lora | J1, J2, J3, S (S-defined) | 469 | 89.1% | 0.742 |
| pooled 8B+14B | J1, J2, J3 (3-judge) | 1874 | 81.0% | 0.744 |
| pooled 8B+14B | J1, J2, J3, S (S-defined) | 1049 | 85.1% | 0.796 |
| all 3 models | J1, J2, J3 (3-judge) | 2811 | 84.4% | 0.788 |
| all 3 models | J1, J2, J3, S (S-defined) | 1518 | 86.4% | 0.848 |

## 3. Pairwise Agreement and Cohen's Kappa (Pooled 8B+14B and Per-Model)

| Model | Pair | n | Agreement % | Cohen kappa |
| --- | --- | --- | --- | --- |
| qwen3-8b | J1 vs J3 | 937 | 87.1% | 0.741 |
| qwen3-8b | J2 vs J3 | 937 | 87.0% | 0.737 |
| qwen3-8b | S vs MAJ3 | 539 | 94.2% | 0.860 |
| qwen3-14b | J1 vs J3 | 937 | 87.7% | 0.751 |
| qwen3-14b | J2 vs J3 | 937 | 86.0% | 0.715 |
| qwen3-14b | S vs MAJ3 | 510 | 92.9% | 0.809 |
| qwen3-8b-lora | J1 vs J3 | 937 | 94.3% | 0.814 |
| qwen3-8b-lora | J2 vs J3 | 937 | 95.0% | 0.839 |
| qwen3-8b-lora | S vs MAJ3 | 469 | 93.8% | 0.725 |
| pooled 8B+14B | J1 vs J2 | 1874 | 88.1% | 0.761 |
| pooled 8B+14B | J1 vs J3 | 1874 | 87.4% | 0.746 |
| pooled 8B+14B | J2 vs J3 | 1874 | 86.5% | 0.726 |
| pooled 8B+14B | J1 vs AU | 1592 | 61.9% | 0.271 |
| pooled 8B+14B | J2 vs AU | 1592 | 63.3% | 0.313 |
| pooled 8B+14B | J3 vs AU | 1592 | 57.0% | 0.204 |
| pooled 8B+14B | J1 vs R | 1138 | 82.5% | 0.636 |
| pooled 8B+14B | J2 vs R | 1138 | 86.6% | 0.716 |
| pooled 8B+14B | J3 vs R | 1138 | 79.2% | 0.559 |
| pooled 8B+14B | AU vs R | 1138 | 70.8% | 0.451 |
| pooled 8B+14B | S vs J1 | 1049 | 91.4% | 0.789 |
| pooled 8B+14B | S vs J2 | 1049 | 95.4% | 0.882 |
| pooled 8B+14B | S vs J3 | 1049 | 90.2% | 0.756 |
| pooled 8B+14B | S vs MAJ3 | 1049 | 93.6% | 0.837 |
| pooled 8B+14B | S vs AU | 995 | 58.5% | 0.253 |
| pooled 8B+14B | S vs R | 719 | 92.5% | 0.751 |
| pooled 8B+14B | MAJ3 vs HYB | 1874 | 96.4% | 0.928 |

## 4. Matched Accuracy Gaps (Original minus Matched/Unmatched, 95% Generator Paired Bootstrap)

| Model | Grader | Original k/n (%) | Matched k/n (%) | Gap vs Matched | Gap vs Unmatched | n gens |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | J1 | 28/45 (62.2%) | 224/442 (50.7%) | +11.5 [+1.4, +22.3] | +12.4 [+2.0, +24.0] | 45 |
| qwen3-8b | J2 | 30/45 (66.7%) | 250/442 (56.6%) | +10.1 [-0.0, +21.1] | +15.3 [+5.1, +26.4] | 45 |
| qwen3-8b | J3 | 32/45 (71.1%) | 245/442 (55.4%) | +15.7 [+5.0, +26.5] | +17.3 [+5.8, +29.3] | 45 |
| qwen3-8b | MAJ3 | 30/45 (66.7%) | 246/442 (55.7%) | +11.0 [+1.6, +20.6] | +14.9 [+5.1, +25.3] | 45 |
| qwen3-8b | S | 21/25 (84.0%) | 180/222 (81.1%) | +2.9 [-3.7, +9.8] | +7.1 [-0.9, +16.3] | 25 |
| qwen3-8b | HYB | 30/45 (66.7%) | 246/442 (55.7%) | +11.0 [+1.8, +20.6] | +14.2 [+4.4, +24.7] | 45 |
| qwen3-8b | HYB_DIS | 30/45 (66.7%) | 249/442 (56.3%) | +10.3 [+1.1, +20.0] | +14.0 [+4.4, +24.5] | 45 |
| qwen3-8b | AND3 | 26/45 (57.8%) | 194/442 (43.9%) | +13.9 [+2.8, +25.4] | +15.6 [+4.2, +27.6] | 45 |
| qwen3-8b | AU | 14/39 (35.9%) | 101/372 (27.2%) | +8.7 [-4.1, +21.3] | +11.3 [-2.4, +24.4] | 39 |
| qwen3-8b | R | 15/26 (57.7%) | 137/241 (56.8%) | +0.8 [-9.6, +9.7] | +3.4 [-9.1, +15.9] | 26 |
| qwen3-14b | J1 | 32/45 (71.1%) | 235/442 (53.2%) | +17.9 [+6.5, +29.7] | +16.7 [+4.2, +28.4] | 45 |
| qwen3-14b | J2 | 30/45 (66.7%) | 247/442 (55.9%) | +10.8 [+0.1, +22.1] | +11.3 [+1.8, +21.6] | 45 |
| qwen3-14b | J3 | 32/45 (71.1%) | 254/442 (57.5%) | +13.6 [+2.9, +24.2] | +15.3 [+5.6, +25.8] | 45 |
| qwen3-14b | MAJ3 | 33/45 (73.3%) | 247/442 (55.9%) | +17.5 [+5.7, +29.6] | +17.3 [+6.7, +27.6] | 45 |
| qwen3-14b | S | 22/25 (88.0%) | 184/220 (83.6%) | +4.4 [-0.4, +10.4] | +11.1 [+3.5, +20.6] | 25 |
| qwen3-14b | HYB | 33/45 (73.3%) | 252/442 (57.0%) | +16.3 [+4.5, +28.5] | +18.4 [+8.0, +28.7] | 45 |
| qwen3-14b | HYB_DIS | 33/45 (73.3%) | 250/442 (56.6%) | +16.8 [+5.0, +28.7] | +17.6 [+7.3, +27.6] | 45 |
| qwen3-14b | AND3 | 28/45 (62.2%) | 199/442 (45.0%) | +17.2 [+6.9, +28.0] | +16.7 [+6.2, +27.3] | 45 |
| qwen3-14b | AU | 14/39 (35.9%) | 95/372 (25.5%) | +10.4 [-4.9, +25.1] | +11.0 [-4.0, +25.5] | 39 |
| qwen3-14b | R | 19/26 (73.1%) | 149/241 (61.8%) | +11.3 [-2.4, +24.5] | +12.7 [-1.4, +26.5] | 26 |
| qwen3-8b-lora | J1 | 44/45 (97.8%) | 71/442 (16.1%) | +81.7 [+72.7, +89.3] | +85.6 [+77.6, +92.4] | 45 |
| qwen3-8b-lora | J2 | 41/45 (91.1%) | 79/442 (17.9%) | +73.2 [+61.2, +83.8] | +77.8 [+66.9, +87.8] | 45 |
| qwen3-8b-lora | J3 | 44/45 (97.8%) | 73/442 (16.5%) | +81.3 [+72.0, +89.1] | +83.6 [+75.1, +90.7] | 45 |
| qwen3-8b-lora | MAJ3 | 44/45 (97.8%) | 69/442 (15.6%) | +82.2 [+73.5, +89.5] | +85.8 [+78.0, +92.4] | 45 |
| qwen3-8b-lora | S | 22/23 (95.7%) | 19/212 (9.0%) | +86.7 [+75.1, +95.8] | +86.7 [+76.5, +95.0] | 23 |
| qwen3-8b-lora | HYB | 44/45 (97.8%) | 70/442 (15.8%) | +81.9 [+73.7, +89.5] | +84.9 [+76.9, +91.6] | 45 |
| qwen3-8b-lora | HYB_DIS | 44/45 (97.8%) | 71/442 (16.1%) | +81.7 [+73.1, +89.4] | +85.6 [+78.0, +92.0] | 45 |
| qwen3-8b-lora | AND3 | 41/45 (91.1%) | 57/442 (12.9%) | +78.2 [+66.6, +88.2] | +81.6 [+70.4, +91.1] | 45 |
| qwen3-8b-lora | AU | 38/39 (97.4%) | 94/372 (25.3%) | +72.2 [+59.1, +83.2] | +74.2 [+62.6, +84.1] | 39 |
| qwen3-8b-lora | R | 25/26 (96.2%) | 68/241 (28.2%) | +67.9 [+51.2, +83.2] | +70.8 [+55.3, +85.0] | 26 |

## 5A. Audit of the 607 J1-vs-AU Disputed Rows (Pooled 8B+14B + Per Model)

| Model | n disputed | J3 sides w/ J1 | S defined | S sides w/ J1 | HYB sides w/ J1 | Root-cause top buckets |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | 292 | 252/292 | 214 | 191/214 | 253/292 | auto_numeric_extraction_bug:160, symbolic_or_const_equivalence:93, judge_reasoning_error:28 |
| qwen3-14b | 315 | 291/315 | 227 | 195/227 | 276/315 | auto_numeric_extraction_bug:155, symbolic_or_const_equivalence:121, judge_reasoning_error:28 |
| qwen3-8b-lora | 154 | 123/154 | 53 | 26/53 | 108/154 | symbolic_or_const_equivalence:83, judge_reasoning_error:27, auto_numeric_extraction_bug:25 |
| pooled 8B+14B | 607 | 543/607 | 441 | 386/441 | 529/607 | auto_numeric_extraction_bug:315, symbolic_or_const_equivalence:214, judge_reasoning_error:56 |

## 5B. Audit of the 223 J1-vs-J2 Disputed Rows (Pooled 8B+14B + Per Model)

| Model | n disputed | J3 sides w/ J1 | S defined | S sides w/ J1 | HYB sides w/ J1 | Root-cause top buckets |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | 111 | 56/111 | 52 | 16/52 | 40/111 | symbolic_or_const_equivalence:38, multipart_or_direction_mismatch:34, judge_reasoning_error:33 |
| qwen3-14b | 112 | 64/112 | 48 | 13/48 | 48/112 | multipart_or_direction_mismatch:42, symbolic_or_const_equivalence:31, judge_reasoning_error:29 |
| qwen3-8b-lora | 64 | 29/64 | 31 | 17/31 | 25/64 | multipart_or_direction_mismatch:25, judge_reasoning_error:22, symbolic_or_const_equivalence:14 |
| pooled 8B+14B | 223 | 120/223 | 100 | 29/100 | 88/223 | multipart_or_direction_mismatch:76, symbolic_or_const_equivalence:69, judge_reasoning_error:62 |

## 6. Asymmetric Grader Error Audit (FP/FN vs HYB Consensus: Original vs Matched)

| Model | Grader | Orig FP/FN (net pp) | Matched FP/FN (net pp) | Gap Bias Shift (Orig - Matched, pp) |
| --- | --- | --- | --- | --- |
| qwen3-8b | J1 | 1/3 (-4.4) | 8/30 (-5.0) | +0.5 |
| qwen3-8b | J2 | 1/1 (+0.0) | 14/10 (+0.9) | -0.9 |
| qwen3-8b | J3 | 2/0 (+4.4) | 21/22 (-0.2) | +4.7 |
| qwen3-8b | AU | 1/16 (-38.5) | 7/126 (-31.9) | -6.6 |
| qwen3-14b | J1 | 0/1 (-2.2) | 14/31 (-3.8) | +1.6 |
| qwen3-14b | J2 | 0/3 (-6.7) | 11/16 (-1.1) | -5.5 |
| qwen3-14b | J3 | 0/1 (-2.2) | 27/25 (+0.5) | -2.7 |
| qwen3-14b | AU | 1/16 (-38.5) | 9/139 (-34.9) | -3.6 |
| pooled 8B+14B | J1 | 1/4 (-3.3) | 22/61 (-4.4) | +1.1 |
| pooled 8B+14B | J2 | 1/4 (-3.3) | 25/26 (-0.1) | -3.2 |
| pooled 8B+14B | J3 | 2/1 (+1.1) | 48/47 (+0.1) | +1.0 |
| pooled 8B+14B | AU | 2/32 (-38.5) | 16/265 (-33.4) | -5.1 |

## 7. Locked Decision Rule (PROTOCOL.md §2.6)

- **qwen3-8b**: 95% CI lower bounds: MAJ3 +1.6, HYB +1.8, S -3.7 (S cov=57.5%, 38/45 gens) -> **GRADER-ROBUST** (all 3 > 0: False)
- **qwen3-14b**: 95% CI lower bounds: MAJ3 +5.7, HYB +4.5, S -0.4 (S cov=54.4%, 35/45 gens) -> **GRADER-ROBUST** (all 3 > 0: False)
- **Overall Exp 07 call**: grader_objection_partially_resolved_s_subset_inconclusive
