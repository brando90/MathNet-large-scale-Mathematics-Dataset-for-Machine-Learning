# MathNet Wave 4 verification, 12-30-2026

As of 12-30-2026 the single requested review is complete. **1 model, 1 stage.** The Stanford Claude subscription returned a five-hour limit before producing any review. The authorized fallback, Cursor Agent in ask mode with `grok-4.7-high`, reported Grok 4.7 256K High. No second review was requested or run.

## Finding and disposition

The reviewer confirmed the Study 13 stop, the three conflicting repeated vote pairs, one majority change, the Study 12 joins, the two-decision reversal and the positive matched lower bound conditional on fixed inclusion. It reported one critical issue. The manuscript overstated what the dates of the reference corpora imply about exposure to GSM8K.

**Fixed.** Section 5 limits the inference to the benchmark release and allows earlier versions of individual questions. Appendix F distinguishes corpus dates from model release dates for Putnam. The technical report carries the same qualification. A deterministic regression check rejects the overclaim. This is a verified repair by the authoring agent, without a new model verdict.

## Deterministic checks

- Review and preprint built from the same body. The review conclusion ends on page 8. The impact statement opens page 9. The review and preprint have 18 pages each and the chronological report has 17. No overfull boxes or undefined references in any build. The anonymous PDF passed the identifier, metadata and link checks.
- The paper verifier passed 246 checks and detected 11 injected errors. Independent enumeration reproduced all eight marginal bounds and the joint thresholds. The extracted anonymous supplement reproduced all Study 12 summary files and Study 14 bounds byte for byte.
- Repository pytest passed 25 tests with the documented Faker dependency installed temporarily. The separate generator operation suite passed 15 tests. The legacy test runner previously failed collection on an unclosed parenthesis, then required constructor arguments. It now uses the existing example fixture for discovery and accepts a module path for manual checks. No generator or gold answer changed.

[Study 14](../../experiments/14_repeated_vote_sensitivity_start_30Dec2026/results.md) · [Manuscript](../00_main_icml2027.pdf) · [Readiness](READINESS_12-30-2026.md)
