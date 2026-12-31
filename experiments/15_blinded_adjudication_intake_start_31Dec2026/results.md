# Study 15 intake verification, 12-31-2026

## Implementation

As of 12-31-2026, the offline checker passed **36/36** deterministic synthetic
tests using the production command-line entry points. A complete fixture
covered 29 disputed responses, 29 masking responses and 45 references
(103 items, 309 assigned seats). The protocol was committed at `812f42f`
before testing. The tests use Python's standard library and require no network,
packages or model calls. Reproduce the count using the
[runbook command](README.md#reproduce-the-synthetic-checks).

- Identical repeated submissions counted once and could not fill another
  reviewer's missing seat. A conflicting repeat stopped intake in either
  submission order. Independent response reviewers could disagree.
- An ID shared by multiple names, a normalized name assigned multiple IDs,
  unauthorized substitutions and changes in reviewer eligibility stopped
  intake. Replacing the frozen roster or eligibility map after preflight
  also stopped intake.
- Missing, abstaining and unconfirmed independent votes held the intake.
  A split reference remained unresolved despite two valid votes. A formerly
  mandatory reference with three invalid votes was excluded from the
  prospective reference-sensitive panel. Unanimous synthetic validity could
  never promote either type of historically fixed exclusion.

## Scientific status

Study 13 stopped before estimation after inconsistent automated votes on
identical inputs. Study 14's dated receipt defines the unassigned 103-item
pool and records zero human judgments. This wave used those receipts and
synthetic records. No live packet export, per-generator map, roster or human
judgments were inspected. There are no new accuracy, agreement, robustness or
eligibility findings on MathNet items.
[Study 13 stop](../13_blind_adjudication_bounds_start_30Dec2026/results.md) ·
[Study 14 receipt](../14_repeated_vote_sensitivity_start_30Dec2026/results.md)

**Human adjudication remains pending.** The collection owner must verify the
actual export and historical map, attest reviewer eligibility and confirm
clearances before freezing the assignments. Live intake and any outcome
analysis remain separate from this verified prerequisite.
