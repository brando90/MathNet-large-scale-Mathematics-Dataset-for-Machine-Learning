# Blinded adjudication intake, 12-31-2026

The [locked protocol](PROTOCOL.md) defines the initial review round and the
missing-vote and reference-validity rules. The Python 3 standard-library
checker uses local files, writes results to standard output and leaves inputs
as supplied. The [results](results.md) cover synthetic verification.

## Reproduce the synthetic checks

Run from the MathNet repository root.

```sh
python3 -B -m unittest discover -s experiments/15_blinded_adjudication_intake_start_31Dec2026 -p test_intake.py
```

## Collection-owner inputs

Use the [existing collection workflow](https://github.com/brando90/trustworthy-theorem-judges/blob/main/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/support/IDENTITY_AND_IMPORT.md).
Keep these files and the preflight receipt in approved private storage outside
the repository. The existing Study 14 export contains
`pool/unassigned/items.jsonl` and `pool/coordinator/items.jsonl`. Use the actual
export that will be assigned. Regenerating the export changes its opaque IDs.
The collection owner shares only the relevant blinded task with each reviewer.
The checker verifies packet fields and joins. It cannot detect prior recognition
of public material, certify reviewer qualifications or verify clearances.

| File | Columns or format |
| --- | --- |
| `pool/unassigned/items.jsonl` | One JSON object per line with `item_id`, `question` and either `candidate` or `reference`. The two response groups have the same fields. |
| `pool/coordinator/items.jsonl` | One JSON object keyed by opaque item ID, with `source` and `role` in each entry. The existing roles are `disputed`, `mask` and `reference`. |
| `reference_map.csv` | `source,generator_id,study14_status`. Use the original reference packet ID from the crosswalk as `source`. Derive the map from the frozen historical reference audit used in Study 14. The historical duplicate is `duplicate`, three valid votes are `mandatory`, one or two are `optional`, and zero is `excluded`. |
| `frozen_roster.csv`, `current_roster.csv` | `rater_name,rater_id,eligible`. Use the verified name, stable ID, and the owner's `yes` or `no` eligibility attestation. The current file records each assigned identity's eligibility at intake. |
| `assignments.csv`, `returned.csv` | `rater_name,rater_id,round,item_id,vote,assistance`. The first two columns appear in this order. Remaining columns are read by name. The round is `initial`. |

Use the same named-column review schema for warm-up and main collection. Only
main assignments and returns enter this checker. Each assignment leaves
`vote` and `assistance` blank. The candidate task uses
`CORRECT`, `INCORRECT` or `ABSTAIN`. The reference task uses
`VALID`, `INVALID` or `ABSTAIN`. A reviewer uses `none` in the
assistance field to attest independent work. Other disclosures and blank
assistance on a substantive vote leave the seat unresolved. Blank vote rows
with blank assistance are placeholders. A blank saved candidate or reference
remains part of the review task. Keep original imports and notes under
the collection owner's retention procedure.

The owner verifies the per-generator historical map against Study 14's frozen
source. The checker verifies its coverage, uniqueness, historical counts and
named duplicate, then binds the exact supplied bytes for later checks. The
public receipts provide aggregate counts and the duplicate identity. This wave
did not validate a live export, per-generator map or reviewer roster.

## Commands for the eventual collection

From the MathNet repository root, set `PRIVATE_STUDY15` to the owner's approved
private directory containing the files above. Before collection, capture a
successful preflight and preserve the receipt with the frozen inputs.

```sh
study=experiments/15_blinded_adjudication_intake_start_31Dec2026
(
  set -C
  python3 -B "$study/check_intake.py" preflight \
    --pool "$PRIVATE_STUDY15/pool" \
    --reference-map "$PRIVATE_STUDY15/reference_map.csv" \
    --roster "$PRIVATE_STUDY15/frozen_roster.csv" \
    --assignments "$PRIVATE_STUDY15/assignments.csv" \
    > "$PRIVATE_STUDY15/preflight.json"
)
```

After the collection owner has an authorized return, run the intake check
against the preserved preflight.

```sh
python3 -B "$study/check_intake.py" check \
  --pool "$PRIVATE_STUDY15/pool" \
  --reference-map "$PRIVATE_STUDY15/reference_map.csv" \
  --roster "$PRIVATE_STUDY15/frozen_roster.csv" \
  --current-roster "$PRIVATE_STUDY15/current_roster.csv" \
  --assignments "$PRIVATE_STUDY15/assignments.csv" \
  --freeze "$PRIVATE_STUDY15/preflight.json" \
  --votes "$PRIVATE_STUDY15/returned.csv"
```

| Exit | Interpretation |
| --- | --- |
| 0 | `preflight_ok` confirms the proposed inputs satisfy the intake schema. `ready` confirms every seat has an independent substantive vote and the potential reference panel has at least one eligible generator and no unresolved eligibility. |
| 2 | `invalid` stops intake on a schema, identity, provenance, eligibility or repeated-submission conflict. The message identifies the type of error. |
| 3 | `pending` preserves missing, abstaining and unconfirmed seats, or an unresolved or empty eligible reference panel. Aggregate counts show which blocks apply. |

Even after intake, the next scientific step requires an independently reviewed
analysis plan for both paired contrasts, shared content decisions and uncertainty.
