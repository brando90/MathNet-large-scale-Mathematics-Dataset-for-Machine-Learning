## Post-Fix QA Verdict: **HOLD**

The manuscript is substantially improved, but **two Critical findings remain partially unresolved**.

| Check | Result |
|---|---|
| Byte-identical grading contradictions | **PASS — 0/135** |
| Unanimous `REF_ERROR` coverage | **PASS — 105/105 rows** |
| Changed 4,096-token `S2=False` coverage | **PASS — 27/27** |
| Additional blind packets | **PASS — 62/62, 334 total** |
| Strict control exclusion | **FAIL — 5 control packets contribute to 9 scored rows** |
| Paper verifier | **179/179 passed**, but incomplete |
| Appendix Tables 5–6 | **PASS — 96/96 values correct** |
| Figures and anonymous PDF | **PASS** |

### Remaining blockers

- **C3 — Audit integrity.** `analyze11a.py:138,184–190` reuses control grades for erroneous-reference generators. Strict exclusion changes the original-minus-isomorphic gap from +2.22 to 0.00 percentage points. The collapse conclusion survives. Additionally, 47 grading disagreements exist, but only 41 are recorded.
- **C6 — Numerical verification.** Table 1 has **43/48 confidence limits** differing from `numbers10.json`. The verifier still returns 179/179 after reversing a Table 2 sign or removing Table 7 entirely in memory.

**Major 3 and 7 remain open.** The calibration filter incorrectly excludes 16 additional references containing “loop” or “coordinates.” Grader isolation and model provenance remain incompletely demonstrated.

### Updated independent scores

| Venue | Score | Assessment |
|---|---:|---|
| ICML 2027 | **5.5/10** | Borderline |
| TMLR | **7.0/10** | Stronger fit, revisions required |
| Best Paper Award | **1/10** | Unlikely |

No files edited. One model, one stage.

**TLDR-end:** [MathNet: post-fix QA] **HOLD.** The central scientific conclusion survives independent recomputation, but zero Critical blockers cannot yet be certified.