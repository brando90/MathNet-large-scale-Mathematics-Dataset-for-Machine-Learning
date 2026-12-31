# Study 15. Blinded adjudication intake, 12-31-2026

This protocol locks intake rules before collection and synthetic verification. The
question is whether the adjudication intake can admit one independent decision
per assigned reviewer and item while detecting defects that could change the
eligible panel or conceal an inconsistent judgment. This is a prerequisite for
a later human check of the original-minus-renamed comparison at both token
limits and the secondary original-minus-digit-matched comparison.

## Scope and evidence

The source is MathNet revision `a2ab2deeb4a829e90085f9f3033ab7c3eee54e88`.
The dated [Study 13 stop](../13_blind_adjudication_bounds_start_30Dec2026/results.md)
records inconsistent automated votes on identical inputs. The
[Study 14 results](../14_repeated_vote_sensitivity_start_30Dec2026/results.md)
and [handoff](../14_repeated_vote_sensitivity_start_30Dec2026/HUMAN_FOLLOWUP.md)
define the unassigned pool of 29 disputed responses, 29 masking responses and
45 original references. Both response types use the same blinded task. The
masking sample conceals selection and cannot estimate population error.
Study 14 uses one shared content key for each response across token limits.
The dated receipts are the evidence for this wave. Live packets, reviewer
identities, independent human decisions and clearances are outside this wave.

## Pre-collection lock

- The collection owner verifies identities, subject expertise, independence,
  prior access to public outputs and applicable clearances. Use the existing
  [collection and import workflow](https://github.com/brando90/trustworthy-theorem-judges/blob/main/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/README.md).
  An eligibility entry is the owner's attestation. Lock the Study 14 export,
  separate coordinator crosswalk, Study 14 reference eligibility map, reviewer
  roster and assignments before any collection. Confirm the frozen input
  fingerprints again at intake. There is one initial round and three distinct,
  eligible reviewer identities per item. The reference and response reviewer
  groups are disjoint. Reviewers see opaque item IDs, the question and the
  candidate or reference for their task. Roles, source keys, conditions, token
  limits, model identities and earlier grades stay with the coordinator.
- The assignment and return schema begins with `rater_name,rater_id`. The
  owner prefills verified names and stable IDs by assignment. A stable ID
  with incompatible names or a normalized name shared between IDs is a hold
  for owner reconciliation before collection. A withdrawn, missing or changed
  assigned identity blocks intake. An alternate ID, new reviewer or assignment
  cannot substitute for the frozen seat.
- Join by initial round, stable reviewer ID and opaque item ID. Require exactly
  one opaque item ID per historical source key. Assign the same visible input
  to a reviewer at most once. An exact repeated submitted record counts once.
  A differing repeat from one reviewer on the same assignment stops intake,
  even when its resolution would leave the majority unchanged. Independent
  reviewers can legitimately disagree. Keep original imports and dissent.
- An absent or blank vote is missing. `ABSTAIN` includes ambiguity and inability
  to judge. A substantive vote requires the reviewer's `none` assistance
  disclosure to count as independent. Missing, abstained and unconfirmed
  independent votes stay unresolved. The software neither supplies votes nor
  treats those cases as incorrect, invalid or silently dropped. A response
  resolves by a two-of-three majority after all three assigned reviewers
  return independent substantive votes.
- A reference resolves as valid only with three independent `VALID` votes
  and invalid only with three independent `INVALID` votes. All other cases
  remain unresolved. For future reference-sensitive analyses the existing
  Study 14 duplicate and 12 zero-valid-vote generators stay excluded.
  Of the 22 previously mandatory and 10 previously optional generators, a
  unanimously valid reference is eligible and a unanimously invalid reference
  is excluded from a future human-reviewed panel. Any unresolved reference
  in that envelope blocks a point comparison using that panel. Track these
  transitions without changing the historical panel, votes or references.
  The intended primary panel remains the frozen 45-generator panel. This
  intake provides neither a full scoring plan nor permission to perform one.

## Verification and decision

Use local deterministic synthetic records only. Require the complete
103-item schema to pass preflight, distinguish a coherent pending intake from
an invalid intake, collapse exact repeats, reject conflicting repeats and
duplicate identities, and hold changed eligibility. Check that missing votes
and split validity cannot silently become decisions, and that unanimous
validity cannot promote a frozen exclusion. Publish aggregate implementation
verification only. Scientific results and human collection are pending.
