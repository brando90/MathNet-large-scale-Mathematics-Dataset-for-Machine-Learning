# Experiment 08 2-CLI Non-Anthropic Round-Robin QA Consensus

**Date:** 2026-12-26  
**Reviewers (per round-robin + Dec 22 Anthropic protection rule):**
1. **Reviewer 1:** `personal-codex` (`/opt/homebrew/bin/codex exec`) — full audit in `qa/qa_personal_codex.md`.
2. **Reviewer 2:** `grok-ultra` (`/Users/brandomiranda/.local/bin/grok`) — full post-fix audit in `qa/qa_grok_ultra.md`.

## Key Findings & Fixes Applied
| ID | Source | Severity | Finding | Resolution |
| --- | --- | --- | --- | --- |
| C1 | Codex | CRITICAL | `grade_coaxial_v2` did not verify which region got the nonzero formula (swapped inner/middle could pass). | **FIXED.** Required exactly 1 nonzero region with explicit middle-region inequality bounds (excluding `0 < r < a`), plus `\le`/`\ge` normalization (Grok-Ultra M2). Added adversarial regression test `coax_swapped_inside_middle`. Tightening this moved 14B `S2` equal-weighted gap from +5.7 to **+2.6 [−5.0, +10.1]**. |
| C2 | Codex + Grok-Ultra | CRITICAL / MAJOR | Initial `locked_verdict` string was not in `PROTOCOL.md §2.6`, and `not cov_ok` lacked `hyb_pos` guard. | **FIXED.** Aligned all mutually exclusive verdict branches in `PROTOCOL.md §2.6` and `analyze08.py`; realized verdict is **`grader_objection_inconclusive_s2_and_hyb2_mixed`**. |
| M1 | Codex | MAJOR | Vector collinearity tolerance `0.01` was too loose and zero-check `1e-12` rejected tiny collinear vectors. | **FIXED.** Tightened to `1e-6 * norm_r * norm_c` with `norm_c == 0.0`; added 2 regression tests. |
| M2 | Codex + Grok-Ultra | MAJOR | Invalid-reference stratification missing; `INVALID_REF_RE` ran before `BOOL_GENS`. | **FIXED.** Added `HYB2_clean_refs` stratification and dispatched `BOOL_GENS` before `INVALID_REF_RE`. |
| M3 | Codex | MAJOR | Overclaim of "unbiased" and "Simpson's paradox" on equal-weighted `S2`, and missing caveat that only 9/20 (8B) and 10/20 (14B) previously abstained gens entered `S2`. | **FIXED.** Softened prose in `results.md` to report weighting sensitivity accurately and document within-generator abstention caveats. |

**Final status:** 0 CRITICAL remaining; 23/23 unit tests passing; 0/937 reflexivity failures; all numbers in `results.md` and `tables08.md` verified against `numbers08.json`.
