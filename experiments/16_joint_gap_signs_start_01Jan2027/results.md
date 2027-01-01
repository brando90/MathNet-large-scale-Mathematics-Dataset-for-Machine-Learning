# Study 16. Joint gap signs, 01-01-2027

**All four gaps reverse together on 160 of the 1,024 eligible reference
subsets with zero grade changes.** On the fixed panel of 45 generators,
even changing all disputed grades cannot make either digit-matched gap
negative. Which references count can therefore change the conclusion
while every response grade stays the same.

[Protocol](PROTOCOL.md) · [Anonymous counts](historical.json) ·
[Exact results](receipt_results.json) · [Project companion](https://docs.google.com/document/d/1_DgUgqdpSC1Trx12VKFXmt2_DCp7RyLPWgNURRr5Gk4/edit)

## Scientific findings from historical receipts

The sign order is original minus renamed at 2,048 and 4,096 tokens,
then original minus digit-matched at 2,048 and 4,096 tokens. Zero means
an exact tie. Each generator contributes three integer units to the common
denominator and receives equal weight. This is retrospective sensitivity
for saved Qwen3-8B responses from the 12-30-2026 Study 14 report.

### Fixed panel

All 45 generators contribute, including the duplicate retained in that
historical panel. The majority grades give original 27/45 and renamed
26/45 at each limit, and digit-matched 70/135 and 71/135 in budget order.
The following is the full attainable sign set with denominator 135.
[Study 14 aggregate bounds](../14_repeated_vote_sensitivity_start_30Dec2026/bounds.json)

| Joint signs | Minimum distinct grade changes from majority |
| --- | ---: |
| `++++` | 0 |
| `00++` | 1 |
| `--++` | 2 |

The published renamed bounds are −3 to +15 integer numerator units at both
limits, starting from +3. Each limit has six influencing grades, and the
union also has six. Each nonzero effect is a multiple of three. The
18-unit span over six switches forces every effect to have magnitude
three. Each limit therefore has exactly two negative effects and four
positive effects. The published two-switch witness attains −3 at both
limits, so the same two effects are negative at both. The two renamed
sums consequently agree under every adjudication. The digit-matched
minimum is +4/135 (+2.96 percentage points) at either budget, so both
matched signs are always positive. The 64 assignments to the six relevant
renamed switches give the table above regardless of the remaining grades.
[Study 14 results](../14_repeated_vote_sensitivity_start_30Dec2026/results.md)

### Reference-sensitive panel

The historical screen retains all 22 three-valid-vote generators, permits
the same subset of 10 one- or two-valid-vote generators across all four
comparisons, and omits the duplicate and 12 zero-valid-vote generators.
The common denominator is 66 through 96 in steps of three. Study 12C
uses the same majority scoring for its two published reference subsets.
Both witnesses below cost zero grade changes, the exact minimum for
their observed patterns. The listed denominators are witnesses.
[Study 12C aggregate summary](../12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/out/arm12c_summary.json) ·
[Study 12C subset definitions](../12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/analyze12.py)

| Eligible selection | Generators | Integer numerators over common denominator | Signs | Minimum grade changes |
| --- | ---: | --- | --- | ---: |
| Three valid votes | 22 | (−3, −3, 0, +1) / 66 | `--0+` | 0 |
| At least two valid votes | 29 | (−6, −6, +1, −1) / 87 | `--+-` | 0 |

At both budgets, the 22-generator panel has 18/22 correct originals and
19/22 correct renamed responses, with 54/66 and 53/66 digit-matched. The
29-generator panel has 21/29 originals and 23/29 renamed at both budgets,
with 62/87 and 64/87 digit-matched. A third selection
adds a single optional generator with contributions (−3, −3, −2, −3)
to the 22 mandatory generators. The result is (−6, −6, −2, −2) / 69,
strictly negative at both token limits for both comparisons.
One common selection and unchanged majority grades suffice.

The following table lists **all 12 attainable patterns**. The cost counts
distinct grade changes from majority. Inclusion is free. Each range covers
every third denominator, inclusive, at any cost. The last column gives one
witness at the minimum cost.

| Signs | Minimum changes | Attainable denominators | Witness at minimum |
| --- | ---: | ---: | --- |
| `++++` | 0 | 72–96 | (3, 3, 6, 7) / 72 |
| `--++` | 0 | 66–96 | (−3, −3, 1, 1) / 72 |
| `--+-` | 0 | 69–93 | (−6, −6, 1, −1) / 75 |
| `--+0` | 1 | 69–96 | (−6, −6, 1, 0) / 75 |
| `---+` | 0 | 69–93 | (−3, −3, −1, 1) / 69 |
| `----` | 0 | 69–93 | (−6, −6, −2, −2) / 69 |
| `---0` | 1 | 69–93 | (−6, −6, −1, 0) / 72 |
| `--0+` | 0 | 66–96 | (−3, −3, 0, 1) / 66 |
| `--0-` | 0 | 69–93 | (−6, −6, 0, −1) / 69 |
| `--00` | 1 | 69–96 | (−6, −6, 0, 0) / 69 |
| `00++` | 0 | 69–96 | (0, 0, 3, 4) / 69 |
| `000+` | 2 | 75–93 | (0, 0, 0, 3) / 75 |

For `--++`, the mandatory subset alone needs exactly one change. Its
majority gives (−3, −3, 0, 1), and one available (0, 0, 1, 0) change
suffices. With optional membership, `--++` costs zero changes.
The 160 strict reversals at majority are counts of possible selections.
No probability distribution over selections is assumed.

### Why simultaneous reversals are possible

Every historical generator uses the same binary original grade for both
comparisons at both budgets. If the original is correct, its contributions
are all nonnegative. If incorrect, they are all nonpositive. A disputed
original can be made incorrect and disputed comparisons correct together
because their grade switches are distinct. Include an optional generator
when its minimum contributions are nonpositive, otherwise omit it. The
code verifies directly that each block has one reachable choice attaining
all four local numerator minima simultaneously, including omission where
allowed. Summing them gives (−9, −9, −4, −5).

Minimizing a **ratio** can require a different selection. The following
exact gap intervals reproduce all eight pairs of Study 14 endpoints.

| Contrast | Tokens | Fixed panel | Reference-sensitive panel |
| --- | ---: | --- | --- |
| Renamed | 2,048 | [−1/45, 1/9] | [−1/8, 3/26] |
| Renamed | 4,096 | [−1/45, 1/9] | [−1/8, 3/26] |
| Digit-matched | 2,048 | [4/135, 26/135] | [−4/75, 5/26] |
| Digit-matched | 4,096 | [4/135, 8/45] | [−1/15, 7/39] |

The renamed minimum of −1/8 allows denominators 72 and 96 by divisibility.
The 2,048-token matched minimum of −4/75 requires 75. Those two minima
cannot coincide, even though all four signs can be negative.
[Study 14 aggregate bounds](../14_repeated_vote_sensitivity_start_30Dec2026/bounds.json) ·
[Exact denominator calculation](receipt_results.json)

These are conditional finite-panel results. There is no sampling
interval or significance test for joint reachability. The historical
Study 12C 95% generator bootstrap interval for renaming on the full panel
was −11.11 to +15.61 percentage points and measures sampling uncertainty.
Shared grader errors, truncation or a mistaken content join can invalidate
the fixed-grade assumptions. Original-reference votes do not establish
variant reference validity. Independent human grades, actual reference
validity and historical evaluation network enforcement remain unmeasured.
[Study 14 limitations](../14_repeated_vote_sensitivity_start_30Dec2026/results.md)

## Provenance and validation

The [original results](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/blob/2caafb94de178ed2323fb0dc38da610a73f79c90/experiments/16_joint_gap_signs_start_01Jan2027/results.md)
used two published summaries. They lacked the joint coefficients. On
01-01-2027 the fourth independent project review supplied an anonymous
frequency table from the public Study 10–12 records at
`ebd161e375cce8e7de95bbdd9bc0550cee6c0f63`. The upstream calculation applied
[Study 14's all-votes rule](../14_repeated_vote_sensitivity_start_30Dec2026/PREREG.md).
It excluded controls and decoys, joined repeated content across budgets,
checked that no disputed key spanned generators, and reconciled all three
Study 12C majority panels. Its 175 distinct audited triples include
29 disputed grades. A separate project review verified a common original
triple across budgets for 45/45 generators and five distinct questions per
generator. Study 16 uses aggregate coefficients and published counts only.
It involved no private intake, human grading, new model evaluation or
internet use. Study 13 remains stopped.

[historical.json](historical.json) groups identical blocks with a count.
Each block gives the reference class, the majority contributions and one
change vector per distinct disputed grade. Repeated equal vectors still
count as separate switches. The original, renamed and digit-matched
weights are +3, −3 and −1 respectively. The 13 fixed-only generators
share an inclusion rule, so the histogram pools them while keeping
the duplicate and 12 zero-vote counts separate. It retains each of the
22 mandatory, seven two-vote and three one-vote choices with its own
effects. Multiplicity expands to independent copies.

The historical search checks all three majority vectors, support sizes,
class totals, the fixed-panel proof and all marginal bounds. It also
checks the SHA-256 digest of the sorted, expanded anonymous blocks,
including the coupling of switches. This detects changes that preserve
marginal totals. It cannot by itself audit the upstream content join.

The previous validator accepted a swap of the first coordinates of
(3, 3, 3, 3) and (−3, −3, −2, −3). It preserved the older checks and
produced 35 patterns. Those blocks would make the same original both
correct and incorrect. We now reject sign conflicts in every reachable
local state, including after multiple changes. Synthetic examples that
allow different originals at the two budgets remain useful for testing
the algorithm. They do not refute the historical joint reversal.

## Implementation verification

The dynamic program enumerates reachable integer vectors for each
generator while keeping each distinct grade switch coupled across all
four coordinates. It then adds mandatory groups and offers each optional
group one common inclusion decision. It retains the minimum grade cost
for each combination of generator count and four sums. At identical
states, any later choices add equal contributions and costs, so keeping
only the cheapest arrival preserves all attainable signs, exact extrema
and minimum costs. A flip on an omitted generator contributes nothing,
so it never reduces a minimum. The search reports aggregate witnesses
with numerator vectors and denominators, without record identifiers.

All 26 deterministic tests passed. An independent search first enumerated
subsets, then enumerated counts of identical change vectors within each
subset. It agreed on every state and minimum cost for 1,765 fixed and
3,542 reference-sensitive states. The exhaustive tiny tests also
agreed on every reachable state and cost for the hand-built fixture and
96 seeded tiny fixtures on both panels (194 panel comparisons). The
suite also checks a synthetic 45-generator, 29-switch case, coupled
grade changes, the asymmetric case where all marginal minima are
negative and a joint reversal is impossible, duplicate and zero-valid
exclusions, and the historical receipt and input checks. The synthetic
fixture demonstrates an attainable all-four reversal at cost two on
its reference-sensitive panel. It provides implementation evidence about
the search only. [Tests](test_joint_signs.py) · [Synthetic input](synthetic.json)

Run from the repository root with standard-library Python 3.10 or later.
The default uses the pinned histogram and reads two published summaries
from local Git objects at the source revision. The explicit aggregate
command checks the same historical input. All calculations run offline
in the foreground.

```sh
study=experiments/16_joint_gap_signs_start_01Jan2027
python3 -B -m unittest discover -s "$study" -p 'test_*.py' -v
python3 -B "$study/joint_signs.py" | diff -u "$study/receipt_results.json" -
python3 -B "$study/joint_signs.py" --aggregate "$study/historical.json" | diff -u "$study/receipt_results.json" -
python3 -B "$study/joint_signs.py" --synthetic "$study/synthetic.json"
```
