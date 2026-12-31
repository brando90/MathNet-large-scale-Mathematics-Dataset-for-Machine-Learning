"""Exercise the production entry points using generated, wholly synthetic records."""

import csv
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from check_intake import DUPLICATE_GENERATOR, REFERENCE_COLUMNS, REVIEW_COLUMNS, ROSTER_COLUMNS


HERE = Path(__file__).resolve().parent


def write_csv(path, rows, columns):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def write_jsonl(path, rows):
    path.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")


class IntakeTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory(prefix=".study15-test-", dir=HERE)
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.pool = root / "pool"
        self.packets = self.pool / "unassigned" / "items.jsonl"
        self.key = self.pool / "coordinator" / "items.jsonl"
        self.packets.parent.mkdir(parents=True)
        self.key.parent.mkdir()
        self.reference_map = root / "reference_map.csv"
        self.roster = root / "roster.csv"
        self.current = root / "current.csv"
        self.assignments = root / "assignments.csv"
        self.votes = root / "votes.csv"
        self.freeze = root / "preflight.json"

        self.people = [
            {"rater_name": f"Synthetic Reviewer {n}", "rater_id": f"toy-{n}", "eligible": "yes"}
            for n in range(6)
        ]
        self.packet_rows = []
        self.key_data = {}
        self.mapping = []
        self.seats = []
        self.returns = []
        for n in range(103):
            item = f"{n:032x}"
            role = "disputed" if n < 29 else "mask" if n < 58 else "reference"
            source = f"synthetic-source-{n}"
            self.key_data[item] = {"role": role, "source": source}
            reviewers = self.people[:3]
            field, vote = "candidate", "CORRECT"
            if role == "reference":
                reviewers = self.people[3:]
                field, vote = "reference", "VALID"
                status = ("mandatory" if n < 80 else "optional" if n < 90
                          else "excluded" if n < 102 else "duplicate")
                generator = DUPLICATE_GENERATOR if status == "duplicate" else f"synthetic-gen-{n}"
                self.mapping.append({"source": source, "generator_id": generator,
                                     "study14_status": status})
            self.packet_rows.append({"item_id": item, "question": f"Toy prompt {n}",
                                     field: f"Toy text {n}"})
            for reviewer in reviewers:
                seat = {key: reviewer[key] for key in REVIEW_COLUMNS[:2]}
                seat.update({"round": "initial", "item_id": item, "vote": "", "assistance": ""})
                self.seats.append(seat)
                self.returns.append({**seat, "vote": vote, "assistance": "none"})
        self.write_frozen_inputs()
        write_csv(self.current, self.people, ROSTER_COLUMNS)
        write_csv(self.votes, self.returns, REVIEW_COLUMNS)

    def write_frozen_inputs(self):
        write_jsonl(self.packets, self.packet_rows)
        write_jsonl(self.key, [self.key_data])
        write_csv(self.reference_map, self.mapping, REFERENCE_COLUMNS)
        write_csv(self.roster, self.people, ROSTER_COLUMNS)
        write_csv(self.assignments, self.seats, REVIEW_COLUMNS)

    def invoke(self, mode):
        command = [sys.executable, "-B", str(HERE / "check_intake.py"), mode,
                   "--pool", str(self.pool), "--reference-map", str(self.reference_map),
                   "--roster", str(self.roster), "--assignments", str(self.assignments)]
        if mode == "check":
            command.extend(["--freeze", str(self.freeze), "--current-roster", str(self.current),
                            "--votes", str(self.votes)])
        output = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(output.stderr, "")
        self.assertNotIn("Synthetic Reviewer", output.stdout)
        self.assertNotIn("Toy text", output.stdout)
        self.assertNotIn("synthetic-source", output.stdout)
        return output.returncode, json.loads(output.stdout)

    def preflight(self):
        code, summary = self.invoke("preflight")
        self.assertEqual((code, summary["status"]), (0, "preflight_ok"), summary)
        self.freeze.write_text(json.dumps(summary), encoding="utf-8")
        return summary

    def check_returns(self, expected_code, rows=None):
        self.preflight()
        write_csv(self.votes, self.returns if rows is None else rows, REVIEW_COLUMNS)
        code, summary = self.invoke("check")
        self.assertEqual(code, expected_code, summary)
        return summary

    def assert_invalid(self, mode, message):
        code, summary = self.invoke(mode)
        self.assertEqual((code, summary["status"]), (2, "invalid"))
        self.assertIn(message, summary["error"])

    def test_full_pool_and_assignments(self):
        summary = self.preflight()
        self.assertEqual(summary["pool"], {"disputed": 29, "mask": 29, "reference": 45})
        self.assertEqual(summary["assigned_seats"], 309)

    def test_empty_saved_payload_does_not_supply_a_vote(self):
        self.packet_rows[0]["candidate"] = ""
        self.packet_rows[58]["reference"] = ""
        self.write_frozen_inputs()
        summary = self.check_returns(3, [])
        self.assertEqual(summary["seats"]["missing"], 309)
        self.assertEqual(summary["responses"]["unresolved"], 58)

    def test_complete_intake_and_frozen_exclusions(self):
        summary = self.check_returns(0)
        self.assertEqual(summary["status"], "ready")
        self.assertEqual(summary["seats"]["independent_substantive"], 309)
        self.assertEqual(summary["responses"], {"resolved": 58, "unresolved": 0})
        self.assertEqual(summary["reference_eligibility"], {
            "mandatory": {"eligible": 22}, "optional": {"eligible": 10},
            "duplicate": {"fixed_exclusion": 1}, "excluded": {"fixed_exclusion": 12},
        })

    def test_eligibility_transition_after_unanimous_invalidity(self):
        for row in self.returns[58 * 3:59 * 3]:
            row["vote"] = "INVALID"
        summary = self.check_returns(0)
        self.assertEqual(summary["reference_eligibility"]["mandatory"],
                         {"eligible": 21, "excluded_after_review": 1})

    def test_empty_eligible_reference_panel_holds(self):
        for row in self.returns[58 * 3:90 * 3]:
            row["vote"] = "INVALID"
        summary = self.check_returns(3)
        self.assertFalse(summary["reference_panel_ready"])
        self.assertEqual(summary["seats"]["independent_substantive"], 309)

    def test_split_reference_holds_despite_majority(self):
        self.returns[58 * 3]["vote"] = "INVALID"
        summary = self.check_returns(3)
        self.assertEqual(summary["mixed_reference_votes"], 1)
        self.assertEqual(summary["reference_eligibility"]["mandatory"],
                         {"eligible": 21, "unresolved": 1})
        self.assertFalse(summary["reference_panel_ready"])

    def test_split_fixed_exclusion_does_not_change_eligibility(self):
        self.returns[90 * 3]["vote"] = "INVALID"
        summary = self.check_returns(0)
        self.assertEqual(summary["mixed_reference_votes"], 1)
        self.assertEqual(summary["reference_eligibility"]["excluded"], {"fixed_exclusion": 12})

    def test_missing_reference_vote_holds_despite_two_valid_votes(self):
        index = 80 * 3
        summary = self.check_returns(3, self.returns[:index] + self.returns[index + 1:])
        self.assertEqual(summary["seats"]["missing"], 1)
        self.assertEqual(summary["reference_eligibility"]["optional"],
                         {"eligible": 9, "unresolved": 1})

    def test_missing_and_blank_response_votes_hold(self):
        self.returns[3].update(vote="", assistance="")
        summary = self.check_returns(3, self.returns[1:])
        self.assertEqual(summary["seats"]["missing"], 2)
        self.assertEqual(summary["responses"], {"resolved": 56, "unresolved": 2})

    def test_abstention_and_unconfirmed_independence_hold(self):
        self.returns[0].update(vote="ABSTAIN", assistance="")
        self.returns[3]["assistance"] = ""
        self.returns[6]["assistance"] = "disclosed assistance"
        summary = self.check_returns(3)
        self.assertEqual(summary["seats"], {"missing": 0, "abstained": 1,
                         "independence_unconfirmed": 2, "independent_substantive": 306})
        self.assertEqual(summary["responses"]["unresolved"], 3)

    def test_exact_repeat_cannot_fill_missing_seat(self):
        summary = self.check_returns(3, self.returns[1:] + [self.returns[1]])
        self.assertEqual(summary["exact_repeated_submissions"], 1)
        self.assertEqual(summary["seats"]["missing"], 1)

    def test_exact_repeat_counts_once(self):
        summary = self.check_returns(0, self.returns + [self.returns[0]])
        self.assertEqual(summary["exact_repeated_submissions"], 1)
        self.assertEqual(summary["seats"]["independent_substantive"], 309)

    def test_conflicting_repeat_stops_regardless_of_order(self):
        self.preflight()
        conflict = {**self.returns[0], "vote": "INCORRECT"}
        for rows in ([*self.returns, conflict], [conflict, *reversed(self.returns)]):
            with self.subTest(first=rows[0]["vote"]):
                write_csv(self.votes, rows, REVIEW_COLUMNS)
                self.assert_invalid("check", "conflicting repeated vote")

    def test_identical_verdict_with_conflicting_disclosure_stops(self):
        self.preflight()
        conflict = {**self.returns[0], "assistance": "disclosed assistance"}
        write_csv(self.votes, [*self.returns, conflict], REVIEW_COLUMNS)
        self.assert_invalid("check", "conflicting repeated vote or disclosure")

    def test_independent_response_dissent_is_allowed(self):
        self.returns[0]["vote"] = "INCORRECT"
        summary = self.check_returns(0)
        self.assertEqual(summary["responses"]["resolved"], 58)

    def test_duplicate_stable_identity(self):
        self.people.append({**self.people[0], "rater_name": "Synthetic Different Name"})
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "duplicate stable reviewer ID")

    def test_duplicate_person_under_normalized_alias(self):
        self.people.append({"rater_name": "  SYNTHETIC   reviewer ０ ",
                            "rater_id": "toy-alias", "eligible": "yes"})
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "has multiple stable IDs")

    def test_duplicate_assignment(self):
        self.seats.append(self.seats[0])
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "duplicate assignment")

    def test_ineligible_assignment(self):
        self.people[0]["eligible"] = "no"
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "unknown or ineligible")

    def test_eligibility_withdrawal_is_a_hard_hold(self):
        self.preflight()
        self.people[0]["eligible"] = "no"
        write_csv(self.current, self.people, ROSTER_COLUMNS)
        self.assert_invalid("check", "identity or eligibility changed")

    def test_removed_or_renamed_reviewer_is_a_hard_hold(self):
        self.preflight()
        variants = (self.people[1:], [{**self.people[0], "rater_name": "Renamed"}, *self.people[1:]])
        for roster in variants:
            with self.subTest(size=len(roster)):
                write_csv(self.current, roster, ROSTER_COLUMNS)
                self.assert_invalid("check", "identity or eligibility changed")

    def test_frozen_roster_cannot_be_replaced_after_lock(self):
        self.preflight()
        self.people[0]["eligible"] = "no"
        self.write_frozen_inputs()
        self.assert_invalid("check", "frozen inputs or protocol changed")

    def test_frozen_reference_map_cannot_be_replaced_after_lock(self):
        self.preflight()
        first, last = self.mapping[0], self.mapping[32]
        first["study14_status"], last["study14_status"] = last["study14_status"], first["study14_status"]
        self.write_frozen_inputs()
        self.assert_invalid("check", "frozen inputs or protocol changed")

    def test_duplicate_exclusion_cannot_be_reassigned_at_preflight(self):
        self.mapping[-1]["generator_id"] = "other-synthetic-generator"
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "historical duplicate exclusion changed")

    def test_returned_identity_must_match_frozen_assignment(self):
        self.preflight()
        self.returns[0]["rater_name"] = self.people[1]["rater_name"]
        write_csv(self.votes, self.returns, REVIEW_COLUMNS)
        self.assert_invalid("check", "does not match a frozen assignment and identity")

    def test_unassigned_reviewer_cannot_replace_seat(self):
        self.preflight()
        self.returns[0].update(rater_id="toy-new", rater_name="Synthetic New Reviewer")
        write_csv(self.votes, self.returns, REVIEW_COLUMNS)
        self.assert_invalid("check", "does not match a frozen assignment")

    def test_duplicate_source_alias_rejected(self):
        first, second = list(self.key_data)[:2]
        self.key_data[second]["source"] = self.key_data[first]["source"]
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "duplicate crosswalk source")

    def test_repeated_display_does_not_get_two_seats_per_reviewer(self):
        self.packet_rows[1].update(question=self.packet_rows[0]["question"],
                                   candidate=self.packet_rows[0]["candidate"])
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "assigned identical visible input twice")

    def test_duplicate_item_id_and_metadata_leak_rejected(self):
        self.packet_rows.append(self.packet_rows[0])
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "duplicate blind item ID")
        self.packet_rows.pop()
        self.packet_rows[0]["model"] = "synthetic-tag"
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "unexpected blind packet fields")

    def test_wrong_pool_size_and_missing_packet_rejected(self):
        item = self.packet_rows.pop()["item_id"]
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "packets do not cover")
        del self.key_data[item]
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "unexpected study pool counts")

    def test_missing_assignment_and_overlapping_reviewers_rejected(self):
        seat = self.seats.pop(0)
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "three independent assignments")
        seat.update(rater_name=self.people[3]["rater_name"], rater_id=self.people[3]["rater_id"])
        self.seats.append(seat)
        self.write_frozen_inputs()
        self.assert_invalid("preflight", "reviewer groups overlap")

    def test_invalid_vote_for_task(self):
        self.preflight()
        self.returns[0]["vote"] = "VALID"
        write_csv(self.votes, self.returns, REVIEW_COLUMNS)
        self.assert_invalid("check", "invalid vote for the item task")

    def test_return_schema_imports_by_name(self):
        self.preflight()
        columns = REVIEW_COLUMNS[:2] + tuple(reversed(REVIEW_COLUMNS[2:]))
        write_csv(self.votes, self.returns, columns)
        code, summary = self.invoke("check")
        self.assertEqual((code, summary["status"]), (0, "ready"))
        write_csv(self.votes, self.returns, tuple(reversed(REVIEW_COLUMNS)))
        self.assert_invalid("check", "first two columns")

    def test_duplicate_json_field_and_bad_csv_row_rejected(self):
        text = self.packets.read_text(encoding="utf-8")
        self.packets.write_text(text.replace('"question":', '"question": "duplicate", "question":', 1),
                                encoding="utf-8")
        self.assert_invalid("preflight", "duplicate field in JSON")
        self.packets.write_text(text, encoding="utf-8")
        self.preflight()
        with self.votes.open("a", encoding="utf-8") as out:
            out.write("partial,record\n")
        self.assert_invalid("check", "wrong field count")

    def test_empty_return_is_pending(self):
        summary = self.check_returns(3, [])
        self.assertEqual(summary["seats"]["missing"], 309)
        self.assertEqual(summary["responses"]["unresolved"], 58)
        self.assertEqual(summary["reference_eligibility"]["mandatory"]["unresolved"], 22)

    def test_assignment_cannot_prefill_assistance_or_vote(self):
        for field, value in (("assistance", "none"), ("vote", "CORRECT")):
            with self.subTest(field=field):
                self.seats[0][field] = value
                self.write_frozen_inputs()
                self.assert_invalid("preflight", "prefills a vote or assistance")
                self.seats[0][field] = ""


if __name__ == "__main__":
    unittest.main()
