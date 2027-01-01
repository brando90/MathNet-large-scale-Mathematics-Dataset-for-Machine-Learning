# Study 16. Joint gap signs, 01-01-2027

As of 01-01-2027, one adjudication **cannot reverse all four gaps on the
fixed panel**. On the reference-sensitive panel, one eligible selection
already reverses both renamed gaps and the 4,096-token digit-matched gap
with the majority grades. The 2,048-token digit-matched gap is positive
on that selection. The all-four reversal and full pattern table for the
reference-sensitive panel remain **WIP** pending authorized aggregate
coefficients. [Protocol](PROTOCOL.md) · [Computed receipt results](receipt_results.json)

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
with 62/87 and 64/87 digit-matched. The marginal renamed minimum of −1/8
requires denominator 72 or 96 given integer steps of three. The
2,048-token matched minimum of −4/75 requires denominator 75. So those
two marginal minima cannot occur in the same panel. This observation
leaves joint strictly negative gaps open.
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

The 19 deterministic tests passed. A separate exhaustive enumerator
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
The receipt mode reads two published summaries from local Git objects
at the pinned revision. All calculations run offline in the foreground.

```sh
study=experiments/16_joint_gap_signs_start_01Jan2027
python3 -B -m unittest discover -s "$study" -p 'test_*.py' -v
python3 -B "$study/joint_signs.py" | diff -u "$study/receipt_results.json" -
python3 -B "$study/joint_signs.py" --synthetic "$study/synthetic.json"
```

## Remaining input for the exact reference-sensitive table

An authorized anonymous aggregate is required for the historical full
search. The published receipts give marginal bounds, support sizes and
two reference-subset totals. They do not join the four influence
coordinates for the same distinct grade to the anonymous generator's
majority vector and reference class. No raw grades, answers, packets,
reviewer data or private content were used. The pending historical
calculation uses the existing Study 14 eligibility rules and requires
no human intake.

Use the structure of [synthetic.json](synthetic.json) with the following
historical values.

- Set `source` to `ebd161e375cce8e7de95bbdd9bc0550cee6c0f63`.
  Supply one anonymous generator block per historical generator.
- Assign `reference_class` as `mandatory` (22 with three valid votes),
  `optional_two` (7), `optional_one` (3), `duplicate` (1), or
  `excluded` (12 with zero valid votes after removing the duplicate).
  Preserve the fixed panel and the original reference-vote classifications.
- Set `majority_units` to the four integer contributions at the
  Study 12C majority baseline. For each distinct eligible disputed grade,
  sum its `new minus majority` weighted contribution over every occurrence
  into one `flip_vectors` entry. Use +3 for original, −3 for renamed or
  −1 for digit-matched when aggregating scores. One vector can affect all
  four coordinates. Retain separate entries for distinct grades with
  identical vectors and account for all 29 disputed grades, even any with
  zero net effect. The source aggregation must deduplicate triples and
  verify no disputed key spans generators. The anonymous vectors alone
  cannot revalidate the source join.

With that file supplied, run the exact historical search from the
repository root. The command checks the class and switch counts, the
three published majority totals, the disputed support sizes, and the
fixed joint table and both panels' marginal endpoints before printing
the full reference-sensitive table.

```sh
python3 -B experiments/16_joint_gap_signs_start_01Jan2027/joint_signs.py --aggregate /path/to/authorized_study16_aggregate.json
```
