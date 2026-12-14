## (a) Grader audit

### Agreement between graders (rows where both define a verdict)

| Model | Pair | n | agreement | kappa |
| --- | --- | --- | --- | --- |
| qwen3-8b | J1 vs J2 | 937 | 88.2% | 0.76 |
| qwen3-8b | J1 vs AU | 797 | 63.4% | 0.29 |
| qwen3-8b | J2 vs AU | 797 | 64.0% | 0.32 |
| qwen3-8b | J1 vs R | 569 | 84.4% | 0.68 |
| qwen3-8b | J2 vs R | 569 | 86.6% | 0.72 |
| qwen3-8b | R vs AU | 569 | 72.1% | 0.46 |
| qwen3-14b | J1 vs J2 | 937 | 88.0% | 0.76 |
| qwen3-14b | J1 vs AU | 795 | 60.4% | 0.26 |
| qwen3-14b | J2 vs AU | 795 | 62.5% | 0.30 |
| qwen3-14b | J1 vs R | 569 | 80.7% | 0.59 |
| qwen3-14b | J2 vs R | 569 | 86.5% | 0.71 |
| qwen3-14b | R vs AU | 569 | 69.6% | 0.44 |
| qwen3-8b-lora | J1 vs J2 | 937 | 93.2% | 0.78 |
| qwen3-8b-lora | J1 vs AU | 794 | 80.6% | 0.45 |
| qwen3-8b-lora | J2 vs AU | 794 | 81.7% | 0.49 |
| qwen3-8b-lora | J1 vs R | 569 | 82.6% | 0.53 |
| qwen3-8b-lora | J2 vs R | 569 | 85.6% | 0.62 |
| qwen3-8b-lora | R vs AU | 569 | 98.6% | 0.97 |
| pooled 8B+14B | J1 vs J2 | 1874 | 88.1% | 0.76 |
| pooled 8B+14B | J1 vs AU | 1592 | 61.9% | 0.27 |
| pooled 8B+14B | J2 vs AU | 1592 | 63.3% | 0.31 |
| pooled 8B+14B | J1 vs R | 1138 | 82.5% | 0.64 |
| pooled 8B+14B | J2 vs R | 1138 | 86.6% | 0.72 |
| pooled 8B+14B | R vs AU | 1138 | 70.8% | 0.45 |

### Rows where the study-05 judge (J1) and the automatic check (AU) disagree

| Model | n disagreements | J1 yes / AU no | J1 no / AU yes | J2 sides with J1 | J2 sides with AU | R defined | R sides with J1 | R sides with AU | MAJ sides with J1 | MAJ sides with AU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | 292 | 252 | 40 | 240/292 | 52/292 | 216 | 143/216 | 73/216 | 256/292 | 36/292 |
| qwen3-14b | 315 | 281 | 34 | 257/315 | 58/315 | 231 | 147/231 | 84/231 | 274/315 | 41/315 |
| qwen3-8b-lora | 154 | 31 | 123 | 121/154 | 33/154 | 105 | 7/105 | 98/105 | 126/154 | 28/154 |
| pooled 8B+14B | 607 | 533 | 74 | 497/607 | 110/607 | 447 | 290/447 | 157/447 | 530/607 | 77/607 |

### Gaps (original minus other), points [95% generator bootstrap]

| Model | Grader | Original k/n | Matched k/n | Gap vs matched | Gap vs unmatched | n gens |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | J1 | 28/45 | 224/442 | +11.5 [+1.4, +22.3] | +12.4 [+2.0, +24.0] | 45 |
| qwen3-8b | J2 | 30/45 | 250/442 | +10.1 [-0.0, +21.1] | +15.3 [+5.1, +26.4] | 45 |
| qwen3-8b | R (R-defined rows only) | 15/26 | 137/241 | +0.8 [-9.6, +9.7] | +3.4 [-9.1, +15.9] | 26 |
| qwen3-8b | AU | 14/45 | 101/442 | +8.3 [-3.8, +19.7] | +10.2 [-2.2, +22.0] | 45 |
| qwen3-8b | MAJ | 28/45 | 228/442 | +10.6 [+0.3, +21.6] | +11.8 [+1.3, +22.9] | 45 |
| qwen3-8b | AND | 26/45 | 210/442 | +10.3 [-0.2, +20.8] | +12.9 [+2.4, +24.0] | 45 |
| qwen3-14b | J1 | 32/45 | 235/442 | +17.9 [+6.5, +29.7] | +16.7 [+4.2, +28.4] | 45 |
| qwen3-14b | J2 | 30/45 | 247/442 | +10.8 [+0.1, +22.1] | +11.3 [+1.8, +21.6] | 45 |
| qwen3-14b | R (R-defined rows only) | 19/26 | 149/241 | +11.3 [-2.4, +24.5] | +12.7 [-1.4, +26.5] | 26 |
| qwen3-14b | AU | 14/45 | 95/442 | +9.6 [-3.8, +23.3] | +10.0 [-3.1, +23.3] | 45 |
| qwen3-14b | MAJ | 32/45 | 244/442 | +15.9 [+5.3, +26.9] | +18.2 [+8.0, +29.3] | 45 |
| qwen3-14b | AND | 29/45 | 211/442 | +16.7 [+5.7, +28.5] | +14.9 [+3.3, +26.7] | 45 |
| qwen3-8b-lora | J1 | 44/45 | 71/442 | +81.7 [+72.7, +89.3] | +85.6 [+77.6, +92.4] | 45 |
| qwen3-8b-lora | J2 | 41/45 | 79/442 | +73.2 [+61.2, +83.8] | +77.8 [+66.9, +87.8] | 45 |
| qwen3-8b-lora | R (R-defined rows only) | 25/26 | 68/241 | +67.9 [+51.2, +83.2] | +70.8 [+55.3, +85.0] | 26 |
| qwen3-8b-lora | AU | 38/45 | 94/442 | +63.2 [+50.4, +75.3] | +64.7 [+52.2, +76.0] | 45 |
| qwen3-8b-lora | MAJ | 44/45 | 74/442 | +81.0 [+72.4, +88.8] | +85.6 [+78.0, +92.0] | 45 |
| qwen3-8b-lora | AND | 41/45 | 59/442 | +77.8 [+66.1, +87.8] | +81.6 [+70.4, +91.1] | 45 |

### Decision (locked): is the matched gap grader-robust?

- qwen3-8b: lower bounds J1 +1.4, J2 -0.0, MAJ +0.3 -> **grader-dependent**
- qwen3-14b: lower bounds J1 +6.5, J2 +0.1, MAJ +5.3 -> **robust**

## (b) Number-swap accuracy

| Model | Grader | Subset | n gens | Original | Swapped | Matched (study 05) | Same-number regen | Original - swapped | Swapped - matched | Swapped - same-number regen | Pattern |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | MAJ | all tiers | 14 | 11/14 | 84/118 | 92/138 | (83, 118) | +7.4 [-9.0, +26.3] | +4.5 [-2.9, +13.6] | +0.8 [+0.0, +2.7] | mixed or underpowered |
| qwen3-8b | MAJ | tier S gens only | 9 | 7/9 | 62/76 | 65/88 | (62, 76) | -3.8 [-19.7, +6.4] | +7.7 [-2.1, +20.6] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-8b | J1 | all tiers | 14 | 10/14 | 77/118 | 85/138 | (76, 118) | +6.2 [-12.9, +26.2] | +3.7 [-3.9, +11.7] | +0.8 [+0.0, +2.7] | mixed or underpowered |
| qwen3-8b | J1 | tier S gens only | 9 | 6/9 | 55/76 | 58/88 | (55, 76) | -5.7 [-25.8, +11.1] | +6.5 [-3.5, +16.8] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | MAJ | all tiers | 14 | 11/14 | 82/118 | 96/138 | (82, 118) | +9.1 [-7.4, +27.8] | -0.1 [-6.9, +8.6] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | MAJ | tier S gens only | 9 | 7/9 | 60/76 | 67/88 | (60, 76) | -1.2 [-16.7, +10.0] | +2.8 [-5.5, +15.3] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | J1 | all tiers | 14 | 10/14 | 72/118 | 87/138 | (72, 118) | +10.4 [-8.4, +30.3] | -2.0 [-7.8, +3.4] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | J1 | tier S gens only | 9 | 6/9 | 50/76 | 60/88 | (50, 76) | +0.9 [-19.5, +18.7] | -2.4 [-8.5, +2.4] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-8b-lora | MAJ | all tiers | 14 | 14/14 | 20/118 | 15/138 | (18, 118) | +83.1 [+70.0, +94.0] | +6.1 [-0.0, +16.2] | +1.7 [+0.0, +5.4] | number/answer recall pattern |
| qwen3-8b-lora | MAJ | tier S gens only | 9 | 9/9 | 14/76 | 8/88 | (12, 76) | +81.6 [+65.6, +93.2] | +9.3 [+0.0, +25.3] | +2.6 [+0.0, +7.7] | mixed or underpowered |
| qwen3-8b-lora | J1 | all tiers | 14 | 14/14 | 26/118 | 16/138 | (22, 118) | +78.0 [+58.6, +94.7] | +10.4 [+0.3, +22.9] | +3.4 [+0.0, +10.9] | mixed or underpowered |
| qwen3-8b-lora | J1 | tier S gens only | 9 | 9/9 | 16/76 | 9/88 | (16, 76) | +78.9 [+51.6, +97.8] | +10.8 [+0.0, +29.3] | +0.0 [+0.0, +0.0] | mixed or underpowered |

- Positive control informative (LoRA original minus swapped, interval above zero): **True**
