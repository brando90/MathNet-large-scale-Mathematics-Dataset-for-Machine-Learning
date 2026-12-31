# Human adjudication handoff, 12-30-2026

As of 12-30-2026 the audit pool is unassigned. No invitations, ratings, assignments or new answer keys exist. The [collection owner](https://github.com/brando90/trustworthy-theorem-judges/blob/main/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/README.md) manages any future collection under its [identity and import procedure](https://github.com/brando90/trustworthy-theorem-judges/blob/main/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/support/IDENTITY_AND_IMPORT.md). No roster from a different study is authorized by this handoff.

## Preparation only

From this directory use `python3 analyze14.py --check --private-pool "$PRIVATE_NEW_DIRECTORY"` with a new private directory outside the repository. The script refuses to overwrite it. Keep the coordinator key separate. The unassigned file contains random item IDs, the question, and either a candidate or a reference. No grade, model, token limit, condition or assignment field appears. The 58 candidates include 29 disagreements and 29 unanimously scored cases. The latter conceal selection and come from an ordered sample, so they cannot estimate population error. All 45 original references enter separately. Rebuilding changes order and IDs. Freeze the actual private export and its hashes before assignment.

## Proposed design for the collection owner

Before recruiting, lock a new plan covering eligibility and subject expertise, independent ratings, handling of ambiguous or missing answers, paired endpoints, uncertainty and corrections. Record prior access to these public responses. Use separate initial reviewers for references and candidates to avoid anchoring. Hide alternate versions from a reviewer where feasible. Preserve dissent and measure agreement before resolving differences. Never turn an abstention into an incorrect answer.

Use the same named-column schema for warm-up and main Sheets and CSV files. Start both with `rater_name,rater_id` and prefill verified identity on every assigned row. Leave assistance disclosures blank. Retain source ranges, hashes, original imports, notes and revisions privately. Deduplicate by round, stable rater ID and item ID. Link decisions back to each shared content key once. Obtain the required human-subjects and communication approvals before dispatch. No such approvals or human accuracy claims are implied here.
