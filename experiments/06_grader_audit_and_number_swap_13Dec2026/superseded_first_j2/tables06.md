## (a) Grader audit

### Agreement between graders (rows where both define a verdict)

| Model | Pair | n | agreement | kappa |
| --- | --- | --- | --- | --- |
| qwen3-8b | J1 vs J2 | 937 | 86.6% | 0.73 |
| qwen3-8b | J1 vs AU | 797 | 63.4% | 0.29 |
| qwen3-8b | J2 vs AU | 797 | 65.4% | 0.29 |
| qwen3-8b | J1 vs R | 569 | 84.4% | 0.68 |
| qwen3-8b | J2 vs R | 569 | 82.8% | 0.65 |
| qwen3-8b | R vs AU | 569 | 72.1% | 0.46 |
| qwen3-14b | J1 vs J2 | 937 | 85.9% | 0.72 |
| qwen3-14b | J1 vs AU | 795 | 60.4% | 0.26 |
| qwen3-14b | J2 vs AU | 795 | 64.0% | 0.27 |
| qwen3-14b | J1 vs R | 569 | 80.7% | 0.59 |
| qwen3-14b | J2 vs R | 569 | 84.4% | 0.68 |
| qwen3-14b | R vs AU | 569 | 69.6% | 0.44 |
| qwen3-8b-lora | J1 vs J2 | 937 | 94.3% | 0.81 |
| qwen3-8b-lora | J1 vs AU | 794 | 80.6% | 0.45 |
| qwen3-8b-lora | J2 vs AU | 794 | 82.1% | 0.48 |
| qwen3-8b-lora | J1 vs R | 569 | 82.6% | 0.53 |
| qwen3-8b-lora | J2 vs R | 569 | 84.5% | 0.58 |
| qwen3-8b-lora | R vs AU | 569 | 98.6% | 0.97 |
| pooled 8B+14B | J1 vs J2 | 1874 | 86.2% | 0.73 |
| pooled 8B+14B | J1 vs AU | 1592 | 61.9% | 0.27 |
| pooled 8B+14B | J2 vs AU | 1592 | 64.7% | 0.28 |
| pooled 8B+14B | J1 vs R | 1138 | 82.5% | 0.64 |
| pooled 8B+14B | J2 vs R | 1138 | 83.6% | 0.66 |
| pooled 8B+14B | R vs AU | 1138 | 70.8% | 0.45 |

### Rows where the study-05 judge (J1) and the automatic check (AU) disagree

| Model | n disagreements | J1 yes / AU no | J1 no / AU yes | J2 sides with J1 | J2 sides with AU | R defined | R sides with J1 | R sides with AU | MAJ sides with J1 | MAJ sides with AU |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | 292 | 252 | 40 | 227/292 | 65/292 | 216 | 143/216 | 73/216 | 263/292 | 29/292 |
| qwen3-14b | 315 | 281 | 34 | 241/315 | 74/315 | 231 | 147/231 | 84/231 | 279/315 | 36/315 |
| qwen3-8b-lora | 154 | 31 | 123 | 125/154 | 29/154 | 105 | 7/105 | 98/105 | 134/154 | 20/154 |
| pooled 8B+14B | 607 | 533 | 74 | 468/607 | 139/607 | 447 | 290/447 | 157/447 | 542/607 | 65/607 |

### Gaps (original minus other), points [95% generator bootstrap]

| Model | Grader | Original k/n | Matched k/n | Gap vs matched | Gap vs unmatched | n gens |
| --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | J1 | 28/45 | 224/442 | +11.5 [+1.4, +22.3] | +12.4 [+2.0, +24.0] | 45 |
| qwen3-8b | J2 | 28/45 | 206/442 | +15.6 [+4.4, +26.7] | +18.7 [+6.7, +30.9] | 45 |
| qwen3-8b | R (R-defined rows only) | 15/26 | 137/241 | +0.8 [-9.6, +9.7] | +3.4 [-9.1, +15.9] | 26 |
| qwen3-8b | AU | 14/45 | 101/442 | +8.3 [-3.8, +19.7] | +10.2 [-2.2, +22.0] | 45 |
| qwen3-8b | MAJ | 27/45 | 222/442 | +9.8 [-0.2, +20.0] | +12.2 [+2.4, +22.2] | 45 |
| qwen3-8b | AND | 24/45 | 185/442 | +11.5 [+0.0, +22.5] | +13.1 [+1.8, +24.9] | 45 |
| qwen3-14b | J1 | 32/45 | 235/442 | +17.9 [+6.5, +29.7] | +16.7 [+4.2, +28.4] | 45 |
| qwen3-14b | J2 | 30/45 | 208/442 | +19.6 [+8.6, +31.2] | +18.7 [+8.4, +29.6] | 45 |
| qwen3-14b | R (R-defined rows only) | 19/26 | 149/241 | +11.3 [-2.4, +24.5] | +12.7 [-1.4, +26.5] | 26 |
| qwen3-14b | AU | 14/45 | 95/442 | +9.6 [-3.8, +23.3] | +10.0 [-3.1, +23.3] | 45 |
| qwen3-14b | MAJ | 32/45 | 233/442 | +18.4 [+8.1, +29.1] | +19.3 [+8.9, +30.4] | 45 |
| qwen3-14b | AND | 29/45 | 188/442 | +21.9 [+10.4, +33.8] | +20.0 [+8.4, +32.0] | 45 |
| qwen3-8b-lora | J1 | 44/45 | 71/442 | +81.7 [+72.7, +89.3] | +85.6 [+77.6, +92.4] | 45 |
| qwen3-8b-lora | J2 | 41/45 | 70/442 | +75.3 [+63.3, +85.6] | +80.0 [+69.1, +89.8] | 45 |
| qwen3-8b-lora | R (R-defined rows only) | 25/26 | 68/241 | +67.9 [+51.2, +83.2] | +70.8 [+55.3, +85.0] | 26 |
| qwen3-8b-lora | AU | 38/45 | 94/442 | +63.2 [+50.4, +75.3] | +64.7 [+52.2, +76.0] | 45 |
| qwen3-8b-lora | MAJ | 44/45 | 70/442 | +81.9 [+73.0, +89.3] | +86.4 [+78.7, +92.9] | 45 |
| qwen3-8b-lora | AND | 41/45 | 58/442 | +78.0 [+66.3, +88.1] | +82.2 [+71.3, +91.8] | 45 |

### Decision (locked): is the matched gap grader-robust?

- qwen3-8b: lower bounds J1 +1.4, J2 +4.4, MAJ -0.2 -> **grader-dependent**
- qwen3-14b: lower bounds J1 +6.5, J2 +8.6, MAJ +8.1 -> **robust**

## (b) Number-swap accuracy

| Model | Grader | Subset | n gens | Original | Swapped | Matched (study 05) | Same-number regen | Original - swapped | Swapped - matched | Swapped - same-number regen | Pattern |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| qwen3-8b | MAJ | all tiers | 14 | 11/14 | 82/118 | 91/138 | (81, 118) | +9.1 [-7.0, +27.8] | +3.5 [-4.3, +12.9] | +0.8 [+0.0, +2.7] | mixed or underpowered |
| qwen3-8b | MAJ | tier S gens only | 9 | 7/9 | 60/76 | 64/88 | (60, 76) | -1.2 [-16.7, +8.9] | +6.2 [-3.8, +19.1] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-8b | J1 | all tiers | 14 | 10/14 | 77/118 | 85/138 | (76, 118) | +6.2 [-12.9, +26.2] | +3.7 [-3.9, +11.7] | +0.8 [+0.0, +2.7] | mixed or underpowered |
| qwen3-8b | J1 | tier S gens only | 9 | 6/9 | 55/76 | 58/88 | (55, 76) | -5.7 [-25.8, +11.1] | +6.5 [-3.5, +16.8] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | MAJ | all tiers | 14 | 11/14 | 78/118 | 93/138 | (78, 118) | +12.5 [-4.0, +31.1] | -1.3 [-8.0, +7.6] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | MAJ | tier S gens only | 9 | 7/9 | 56/76 | 66/88 | (56, 76) | +4.1 [-12.5, +18.3] | -1.3 [-9.5, +11.2] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | J1 | all tiers | 14 | 10/14 | 72/118 | 87/138 | (72, 118) | +10.4 [-8.4, +30.3] | -2.0 [-7.8, +3.4] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-14b | J1 | tier S gens only | 9 | 6/9 | 50/76 | 60/88 | (50, 76) | +0.9 [-19.5, +18.7] | -2.4 [-8.5, +2.4] | +0.0 [+0.0, +0.0] | mixed or underpowered |
| qwen3-8b-lora | MAJ | all tiers | 14 | 14/14 | 15/118 | 11/138 | (13, 118) | +87.3 [+74.4, +97.4] | +4.7 [-1.7, +14.7] | +1.7 [+0.0, +5.4] | number/answer recall pattern |
| qwen3-8b-lora | MAJ | tier S gens only | 9 | 9/9 | 9/76 | 4/88 | (7, 76) | +88.2 [+73.4, +97.8] | +7.3 [-2.2, +23.2] | +2.6 [+0.0, +7.7] | number/answer recall pattern |
| qwen3-8b-lora | J1 | all tiers | 14 | 14/14 | 26/118 | 16/138 | (22, 118) | +78.0 [+58.6, +94.7] | +10.4 [+0.3, +22.9] | +3.4 [+0.0, +10.9] | mixed or underpowered |
| qwen3-8b-lora | J1 | tier S gens only | 9 | 9/9 | 16/76 | 9/88 | (16, 76) | +78.9 [+51.6, +97.8] | +10.8 [+0.0, +29.3] | +0.0 [+0.0, +0.0] | mixed or underpowered |

- Positive control informative (LoRA original minus swapped, interval above zero): **True**
