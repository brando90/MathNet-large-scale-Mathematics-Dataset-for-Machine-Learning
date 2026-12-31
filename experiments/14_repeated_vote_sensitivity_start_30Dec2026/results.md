# Study 14. How many decisions can reverse the result? 12-30-2026

[Companion document](https://docs.google.com/document/d/1_DgUgqdpSC1Trx12VKFXmt2_DCp7RyLPWgNURRr5Gk4/edit) · [Analysis lock](PREREG.md) · [All estimates](bounds.json) · [Study 13 stop](../13_blind_adjudication_bounds_start_30Dec2026/results.md)

**As of 12-30-2026, one disputed grade can erase the original advantage over renamed questions at both Qwen3-8B token limits. Two can reverse it.** The matched comparison stays positive under every resolution of the disputed response grades on all 45 generators. Allowing disputed references to change which generators count removes that guarantee. These are possible outcomes on saved responses. No human judgments were collected.

## What changed

Study 13 stopped before estimation. Three repeated packets disagreed on mathematical correctness and one majority changed. Study 14 locked both analyses at 05d09ca after seeing those discrepancies. Of 309 non-control packets, 282 were distinct question, reference and response triples. Among 27 repeated triples, 3 had conflicting votes and 1 changed majority. The two Qwen3-8B panels use 202 packets for 175 distinct audited triples, including all 27 repeats. No original control or fresh decoy grades entered either estimate.

Study 12C selected the first initial packet by ID and applied its extra and replacement joins. That gives 28 disputed triples. Allowing disagreement across every eligible vote gives 29. We varied one binary decision per disputed triple across both budgets and kept unanimous grades and symbolic scores fixed. The original, renamed and matched counts reproduce Study 12C exactly.

| Qwen3-8B limit | Original | Renamed | Digit-matched | Audited / symbolic |
|---|---|---|---|---|
| 2,048 tokens | 27/45 | 26/45 | 70/135 | 105/225 and 120/225 |
| 4,096 tokens | 27/45 | 26/45 | 71/135 | 118/225 and 107/225 |

## Which conclusions depend on grading?

All gaps subtract the comparison from the original, in percentage points. Each generator has weight 1/45 in the first three numeric gap columns. The final column changes the generator set as well as the response grades. The ranges are exact minima and maxima rounded to two decimals. They are **not confidence intervals**. No sampling test or p-value applies.

| Comparison | Limit | Majority | Study 12 packet only | All votes | All votes and uncertain inclusion |
|---|---:|---:|---:|---:|---:|
| Renamed | 2,048 | +2.22 | [0.00, +11.11] | [−2.22, +11.11] | [−12.50, +11.54] |
| Renamed | 4,096 | +2.22 | [0.00, +11.11] | [−2.22, +11.11] | [−12.50, +11.54] |
| Matched | 2,048 | +8.15 | [+2.96, +19.26] | [+2.96, +19.26] | [−5.33, +19.23] |
| Matched | 4,096 | +7.41 | [+2.96, +17.78] | [+2.96, +17.78] | [−6.67, +17.95] |

For renaming, six distinct grades affect the primary bounds at both limits. One change gives simultaneous ties (0/135, 0/135 in common integer units). Two give simultaneous reversals (−3/135, −3/135). The five influential grades under the selected-packet rule permit a tie with one change and cannot reverse the sign. For matching, 16 and 14 disputed grades matter at the two limits (26 distinct across limits). Neither rule permits even a tie on the fixed panel. Both rules give the same reference-sensitive ranges. These limits condition on fixed labels being correct. Correlated errors, unobserved rubric differences and truncation can invalidate that assumption.

For the last column we removed the known duplicate, kept 22 generators with three valid-reference votes and varied the inclusion of 10 with one or two. The rest received no valid vote. This checks a selection assumption about original references. It neither certifies the variants nor implies that any particular exclusion is correct. Sampling uncertainty is separate. The Study 12C generator bootstrap interval for the renaming gap was −11.11 to +15.61 points.

## Reproduction and human follow-up

Run the following from this folder without internet. Each script uses Python 3.11 and the standard library. The tests also require pytest.

```sh
python3 analyze14.py --check
python3 verify_numbers.py
python3 -m pytest -q test_study14.py
```

The verifier enumerates all assignments separately for the marginal bounds and jointly for renaming. Tests compare the joint optimization and optional reference selection with exhaustive toy cases. [Study 12 records](../12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/out/arm12c_summary.json) give the original intervals. Qwen3-8B responses are in Study 10 out/ and out/fallback4096/. The vote files are in Studies 11 and 12. Historical network enforcement was not recorded independently. This analysis used no internet, one local CPU, no new model calls and $0.00 in paid API spend.

We tested an unassigned pool of 29 disputed responses, 29 unanimous responses for masking and 45 original references. See [the collection handoff](HUMAN_FOLLOWUP.md). Existing texts are public, so fresh IDs alone cannot guarantee blinding. No packets were sent. The next experiment requires independent human adjudication. These results quantify what is at stake without predicting how people will decide.
