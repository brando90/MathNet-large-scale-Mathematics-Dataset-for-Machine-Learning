# Study 16. Joint gap signs, 01-01-2027

As of 01-01-2027 this plan locks a retrospective analysis of the published
[Study 14 receipt](../14_repeated_vote_sensitivity_start_30Dec2026/results.md)
and [aggregate bounds](../14_repeated_vote_sensitivity_start_30Dec2026/bounds.json)
at source revision `ebd161e375cce8e7de95bbdd9bc0550cee6c0f63`. The earlier
marginal results were visible when this plan was written. Use only published
or project-authorized aggregates. If the receipt lacks the joint inputs,
report all exact conclusions it implies and implement and verify the exact
search on ordinary synthetic fixtures. Keep missing scientific results
explicitly pending. Do not reopen Study 13 or change Study 15's intake.

## Estimand and decisions

For saved Qwen3-8B responses, use the equally weighted generator-average
difference in accuracy between original and renamed questions and between
original and digit-matched regenerations. Order the four coordinates as
renamed at 2,048 and 4,096 tokens, then digit-matched at 2,048 and 4,096
tokens. Each generator contributes one original, one renamed and three
digit-matched attempts at each limit. With integer weights of +3 per
original, −3 per renamed or −1 per digit-matched attempt, the common
denominator is three times the number of included generators. A strict
reversal means that all four numerators are negative. Report ties separately.

Use the Study 12C chosen majority as the baseline. Vary one binary grade
per distinct disputed triple in Study 14's all-votes rule (29 total),
coupled across repeated responses, budgets and contrasts. Hold unanimous
grades and symbolic fallbacks fixed. Give each distinct grade change cost
one. Keep all 45 original generators on the fixed panel (denominator 135).
On the reference-sensitive panel use one common inclusion choice per
optional reference across all four comparisons. Keep 22 mandatory
generators, vary 10 optional generators, and omit the one known duplicate
and 12 zero-valid-vote generators (denominators 66 through 96 in steps of
three). Inclusion changes have zero grade cost. Study 14 verified that no
disputed variable spans generators, so generator-level search may exploit
that separation.

Report all attainable strict sign patterns (including exact zero signs) and
minimum distinct grade changes from the majority for each; absent patterns
are unattainable for a complete input. With a complete input also report
attainable denominators by pattern and exact marginal extrema and require
reconciliation with the published Study 14 baselines and bounds. If the
receipt alone identifies a pattern or its minimum, give the proof and check
its arithmetic. Otherwise report the missing coupling explicitly. Do not
take the Cartesian product of marginal signs or infer a joint witness
from four separate extrema. Compare the exact optimizer with exhaustive
enumeration on small synthetic inputs, including conflicting budget effects,
optional membership, variable denominators and the frozen exclusions.

These are deterministic finite-panel identification results on existing
grades. No sampling interval, significance test or confirmatory claim
applies. Shared grader errors and truncation can invalidate the fixed-grade
assumption. The original-reference screen cannot certify variant references.
Independent human judgments, true reference validity and historical model
network enforcement remain unmeasured. Use foreground standard-library
Python. No external evaluation, private intake, human judgments, roster,
packet or raw benchmark labels enter this study.
