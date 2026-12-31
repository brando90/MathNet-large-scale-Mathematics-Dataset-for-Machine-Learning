#!/usr/bin/env python3
"""Validate the blinded Study 15 adjudication intake using local files."""

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import unicodedata


PROTOCOL = "mathnet-study15-2026-12-31"
POOL_COUNTS = {"disputed": 29, "mask": 29, "reference": 45}
BASELINE_COUNTS = {"mandatory": 22, "optional": 10, "excluded": 12, "duplicate": 1}
DUPLICATE_GENERATOR = "physics/classical_mechanics/Statics/velocity_and_acceleration"
IDENTITY_COLUMNS = ("rater_name", "rater_id")
ROSTER_COLUMNS = (*IDENTITY_COLUMNS, "eligible")
REVIEW_COLUMNS = (*IDENTITY_COLUMNS, "round", "item_id", "vote", "assistance")
REFERENCE_COLUMNS = ("source", "generator_id", "study14_status")
RESPONSE_VOTES = {"CORRECT", "INCORRECT"}
REFERENCE_VOTES = {"VALID", "INVALID"}
REVIEWERS_PER_ITEM = 3


class IntakeError(ValueError):
    """A structural or eligibility failure that disallows intake."""


def require(condition, reason):
    if not condition:
        raise IntakeError(reason)


def read_bytes(path, label):
    try:
        return path.read_bytes()
    except OSError:
        raise IntakeError(f"cannot read {label}") from None


def distinct_fields(pairs):
    row = {}
    for key, value in pairs:
        require(key not in row, "duplicate field in JSON")
        row[key] = value
    return row


def json_rows(data, label):
    try:
        lines = data.decode("utf-8").split("\n")
        if lines[-1] == "":
            lines.pop()
        return [json.loads(line, object_pairs_hook=distinct_fields) for line in lines]
    except (UnicodeError, ValueError) as error:
        reason = str(error) if isinstance(error, IntakeError) else "invalid JSON lines"
        raise IntakeError(f"{label}: {reason}") from None


def csv_rows(data, label, columns, identity_first=False):
    try:
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        headers = reader.fieldnames or []
        require(len(headers) == len(columns) and set(headers) == set(columns),
                f"{label}: invalid columns")
        if identity_first:
            require(tuple(headers[:2]) == IDENTITY_COLUMNS,
                    f"{label}: expected rater_name and rater_id as the first two columns")
        for row in reader:
            require(None not in row and None not in row.values(),
                    f"{label}: wrong field count on line {reader.line_num}")
            yield row
    except (UnicodeError, csv.Error):
        raise IntakeError(f"{label}: invalid CSV") from None


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def pool_and_crosswalk(packet_bytes, crosswalk_bytes):
    rows = json_rows(crosswalk_bytes, "crosswalk")
    require(len(rows) == 1 and isinstance(rows[0], dict), "expected one crosswalk object")
    crosswalk = rows[0]
    roles = {}
    sources = set()
    for item, row in crosswalk.items():
        require(re.fullmatch(r"[0-9a-f]{32}", item) is not None, "invalid opaque item ID")
        require(isinstance(row, dict) and set(row) == {"role", "source"},
                "invalid crosswalk fields")
        role, source = row["role"], row["source"]
        require(isinstance(role, str) and role in POOL_COUNTS and nonempty(source),
                "invalid crosswalk role or source")
        require(source not in sources, "duplicate crosswalk source")
        sources.add(source)
        roles[item] = role
    require(Counter(roles.values()) == POOL_COUNTS, "unexpected study pool counts")

    displayed = {}
    for row in json_rows(packet_bytes, "packets"):
        require(isinstance(row, dict), "invalid blind packet")
        item = row.get("item_id")
        require(isinstance(item, str) and item in roles, "packet item missing from crosswalk")
        require(item not in displayed, "duplicate blind item ID")
        field = "reference" if roles[item] == "reference" else "candidate"
        require(set(row) == {"item_id", "question", field}, "unexpected blind packet fields")
        require(nonempty(row["question"]) and isinstance(row[field], str), "invalid packet text")
        displayed[item] = (field, row["question"], row[field])
    require(displayed.keys() == roles.keys(), "packets do not cover the locked crosswalk")
    return crosswalk, displayed


def reference_baseline(data, crosswalk):
    reference_items = {
        row["source"]: item for item, row in crosswalk.items() if row["role"] == "reference"
    }
    baseline = {}
    generators = set()
    for row in csv_rows(data, "reference map", REFERENCE_COLUMNS):
        source, generator, status = (row[column] for column in REFERENCE_COLUMNS)
        require(source in reference_items, "reference map contains an unknown source")
        item = reference_items[source]
        require(item not in baseline and nonempty(generator) and generator not in generators,
                "duplicate reference mapping or invalid generator")
        require(status in BASELINE_COUNTS, "invalid historical eligibility status")
        require((status == "duplicate") == (generator == DUPLICATE_GENERATOR),
                "historical duplicate exclusion changed")
        baseline[item] = status
        generators.add(generator)
    require(Counter(baseline.values()) == BASELINE_COUNTS, "unexpected historical eligibility counts")
    return baseline


def read_roster(data, label):
    roster = {}
    people = set()
    for row in csv_rows(data, label, ROSTER_COLUMNS, identity_first=True):
        name, reviewer, eligible = (row[column] for column in ROSTER_COLUMNS)
        require(nonempty(name) and reviewer and reviewer == reviewer.strip(),
                f"{label}: invalid reviewer identity")
        normalized = " ".join(unicodedata.normalize("NFKC", name).casefold().split())
        require(reviewer not in roster, f"{label}: duplicate stable reviewer ID")
        require(normalized not in people, f"{label}: one reviewer name has multiple stable IDs")
        require(eligible in {"yes", "no"}, f"{label}: invalid eligibility value")
        roster[reviewer] = (name, eligible == "yes")
        people.add(normalized)
    return roster


def read_assignments(data, roster, displayed):
    seats = set()
    per_item = defaultdict(set)
    groups = defaultdict(set)
    visible_per_reviewer = set()
    for row in csv_rows(data, "assignments", REVIEW_COLUMNS, identity_first=True):
        name, reviewer, round_id, item, vote, assistance = (row[column] for column in REVIEW_COLUMNS)
        require(round_id == "initial", "unexpected assignment round")
        require(not vote and not assistance, "assignment prefills a vote or assistance")
        require(roster.get(reviewer) == (name, True), "assignment reviewer is unknown or ineligible")
        require(item in displayed, "assignment item is unknown")
        seat = (round_id, reviewer, item)
        require(seat not in seats, "duplicate assignment")
        exposure = (reviewer, displayed[item])
        require(exposure not in visible_per_reviewer, "reviewer assigned identical visible input twice")
        visible_per_reviewer.add(exposure)
        seats.add(seat)
        per_item[item].add(reviewer)
        groups[displayed[item][0]].add(reviewer)
    require(not groups["candidate"] & groups["reference"], "reviewer groups overlap")
    require(per_item.keys() == displayed.keys() and
            all(len(group) == REVIEWERS_PER_ITEM for group in per_item.values()),
            "expected three independent assignments for every item")
    return seats


def read_submissions(data, seats, roster, roles):
    submissions = {}
    repeats = 0
    for row in csv_rows(data, "votes", REVIEW_COLUMNS, identity_first=True):
        name, reviewer, round_id, item, vote, assistance = (row[column] for column in REVIEW_COLUMNS)
        seat = (round_id, reviewer, item)
        require(seat in seats and roster[reviewer][0] == name,
                "returned row does not match a frozen assignment and identity")
        allowed = REFERENCE_VOTES if roles[item] == "reference" else RESPONSE_VOTES
        require(vote in allowed or vote in {"", "ABSTAIN"}, "invalid vote for the item task")
        require(vote or not assistance, "blank vote has an assistance disclosure")
        if not vote:
            continue
        submitted = (vote, assistance)
        if seat in submissions:
            require(submissions[seat] == submitted, "conflicting repeated vote or disclosure")
            repeats += 1
        submissions[seat] = submitted
    return submissions, repeats


def intake_summary(seats, submissions, repeats, roles, baseline):
    seat_counts = Counter()
    by_item = defaultdict(Counter)
    for seat in seats:
        item = seat[2]
        vote, assistance = submissions.get(seat, ("", ""))
        if not vote:
            seat_counts["missing"] += 1
        elif vote == "ABSTAIN":
            seat_counts["abstained"] += 1
        elif assistance != "none":
            seat_counts["independence_unconfirmed"] += 1
        else:
            seat_counts["independent_substantive"] += 1
            by_item[item][vote] += 1

    responses = Counter()
    references = defaultdict(Counter)
    mixed_references = 0
    for item, role in roles.items():
        counts = by_item[item]
        complete = sum(counts.values()) == REVIEWERS_PER_ITEM
        if role != "reference":
            responses["resolved" if complete else "unresolved"] += 1
            continue
        status = baseline[item]
        mixed_references += len(counts) > 1
        if status in {"excluded", "duplicate"}:
            eligibility = "fixed_exclusion"
        elif counts["VALID"] == REVIEWERS_PER_ITEM:
            eligibility = "eligible"
        elif counts["INVALID"] == REVIEWERS_PER_ITEM:
            eligibility = "excluded_after_review"
        else:
            eligibility = "unresolved"
        references[status][eligibility] += 1

    eligible = sum(group["eligible"] for group in references.values())
    unresolved = sum(group["unresolved"] for group in references.values())
    reference_ready = eligible > 0 and unresolved == 0
    ready = seat_counts["independent_substantive"] == len(seats) and reference_ready
    return {
        "status": "ready" if ready else "pending",
        "pool": POOL_COUNTS,
        "assigned_seats": len(seats),
        "seats": {key: seat_counts[key] for key in
                  ("missing", "abstained", "independence_unconfirmed", "independent_substantive")},
        "exact_repeated_submissions": repeats,
        "responses": {key: responses[key] for key in ("resolved", "unresolved")},
        "mixed_reference_votes": mixed_references,
        "reference_eligibility": dict(references),
        "reference_panel_ready": reference_ready,
    }


def execute(args):
    files = {
        "packets": args.pool / "unassigned" / "items.jsonl",
        "crosswalk": args.pool / "coordinator" / "items.jsonl",
        "reference_map": args.reference_map,
        "roster": args.roster,
        "assignments": args.assignments,
    }
    data = {label: read_bytes(path, label) for label, path in files.items()}
    lock = {
        "protocol": PROTOCOL,
        "inputs": {label: hashlib.sha256(content).hexdigest() for label, content in data.items()},
    }
    if args.command == "check":
        try:
            frozen = json.loads(read_bytes(args.freeze, "preflight receipt"),
                                object_pairs_hook=distinct_fields)
        except (UnicodeError, json.JSONDecodeError):
            raise IntakeError("invalid preflight receipt") from None
        require(isinstance(frozen, dict) and frozen.get("status") == "preflight_ok"
                and frozen.get("lock") == lock, "frozen inputs or protocol changed")

    crosswalk, displayed = pool_and_crosswalk(data["packets"], data["crosswalk"])
    baseline = reference_baseline(data["reference_map"], crosswalk)
    roster = read_roster(data["roster"], "frozen roster")
    seats = read_assignments(data["assignments"], roster, displayed)
    if args.command == "preflight":
        return {"status": "preflight_ok", "pool": POOL_COUNTS,
                "assigned_seats": len(seats), "lock": lock}

    current = read_roster(read_bytes(args.current_roster, "current roster"), "current roster")
    require(all(current.get(reviewer) == roster[reviewer] for _, reviewer, _ in seats),
            "assigned reviewer identity or eligibility changed")
    roles = {item: row["role"] for item, row in crosswalk.items()}
    submissions, repeats = read_submissions(read_bytes(args.votes, "votes"), seats, roster, roles)
    return intake_summary(seats, submissions, repeats, roles, baseline)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for command in ("preflight", "check"):
        sub = commands.add_parser(command)
        for flag in ("pool", "reference-map", "roster", "assignments"):
            sub.add_argument(f"--{flag}", required=True, type=Path)
        if command == "check":
            for flag in ("freeze", "current-roster", "votes"):
                sub.add_argument(f"--{flag}", required=True, type=Path)
    try:
        summary = execute(parser.parse_args())
    except IntakeError as error:
        print(json.dumps({"status": "invalid", "error": str(error)}, sort_keys=True))
        return 2
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 3 if summary["status"] == "pending" else 0


if __name__ == "__main__":
    sys.exit(main())
