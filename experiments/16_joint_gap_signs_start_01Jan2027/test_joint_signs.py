"""Synthetic exhaustive checks and published-receipt regressions for Study 16."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from joint_signs import (
    CLASSES, HISTORICAL, SOURCE, STUDY12, STUDY14, Generator, check_design, fixed_from_receipt,
    majority_receipts, panel_states, parse_aggregate, read_receipt, receipt_result,
    summarize,
)

HERE = Path(__file__).resolve().parent
FIXTURE = json.loads((HERE / "synthetic.json").read_text())
HISTOGRAM = json.loads(HISTORICAL.read_text())


def exhaustive(generators, reference_sensitive):
    """Enumerate all full grade assignments and all optional inclusion masks."""
    choices = [
        (True,) if not reference_sensitive or g.reference_class == "mandatory"
        else (False, True) if g.reference_class.startswith("optional_")
        else (False,)
        for g in generators
    ]
    switches = [(i, v) for i, g in enumerate(generators) for v in g.flip_vectors]
    result = {}
    for inclusion in product(*choices):
        base = [sum(g.majority_units[k] for g, keep in zip(generators, inclusion) if keep)
                for k in range(4)]
        for assignment in product((0, 1), repeat=len(switches)):
            units = base.copy()
            for is_flipped, (i, effect) in zip(assignment, switches):
                if is_flipped and inclusion[i]:
                    for j, value in enumerate(effect):
                        units[j] += value
            state = sum(inclusion), tuple(units)
            result[state] = min(result.get(state, len(switches)), sum(assignment))
    return result


def enumerate_histogram(reference):
    """Independent order: select the subset, then choose counts of identical effects."""
    rows = [row for row in HISTOGRAM["generators"] for _ in range(row["count"])]
    required = [row for row in rows if not reference or row["reference_class"] == "mandatory"]
    optional = [row for row in rows if reference and row["reference_class"].startswith("optional")]
    states = {}
    for flags in product((0, 1), repeat=len(optional)):
        selected = required + [g for g, keep in zip(optional, flags) if keep]
        base = [sum(g["majority_units"][i] for g in selected) for i in range(4)]
        effects = Counter(tuple(v) for g in selected for v in g["flip_vectors"])
        for counts in product(*(range(n + 1) for n in effects.values())):
            units = base.copy()
            for (a, b, c, d), n in zip(effects, counts):
                units[0] += n * a
                units[1] += n * b
                units[2] += n * c
                units[3] += n * d
            key = len(selected), tuple(units)
            states[key] = min(sum(counts), states.get(key, 30))
    return states


def synthetic_generator(rng, reference_class):
    # One key per saved response. Reuse a key across token budgets on the
    # same condition to exercise duplicate response coupling.
    slots = [list(range(5)), [i if rng.randrange(2) else i + 5 for i in range(5)]]
    labels = [rng.randrange(2) for _ in range(10)]
    keys = sorted(set(slots[0] + slots[1]))
    uncertain = rng.sample(keys, rng.randrange(3))

    def score(grades):
        rows = [[grades[key] for key in budget] for budget in slots]
        return tuple(3 * (row[0] - row[1]) for row in rows) + tuple(
            3 * row[0] - sum(row[2:]) for row in rows
        )

    baseline = score(labels)
    effects = []
    for key in uncertain:
        labels[key] ^= 1
        effects.append(tuple(y - x for x, y in zip(baseline, score(labels))))
        labels[key] ^= 1
    return Generator(reference_class, baseline, tuple(effects))


class ExactSearchTests(unittest.TestCase):
    def test_exhaustive_fixture_both_panels(self):
        groups = parse_aggregate(FIXTURE, historical=False)
        for reference in (False, True):
            with self.subTest(reference=reference):
                self.assertEqual(panel_states(groups, reference_sensitive=reference),
                                 exhaustive(groups, reference))

    def test_seeded_exhaustive_panels(self):
        rng = random.Random(160101)
        classes = ("mandatory", "optional_one", "optional_two", "duplicate", "excluded")
        for i in range(96):
            groups = [synthetic_generator(rng, "mandatory")]
            groups += [synthetic_generator(rng, rng.choice(classes)) for _ in range(i % 4)]
            for reference in (False, True):
                with self.subTest(fixture=i, reference=reference):
                    self.assertEqual(panel_states(groups, reference_sensitive=reference),
                                     exhaustive(groups, reference))

    def test_marginal_reversals_do_not_imply_a_joint_reversal(self):
        groups = [
            Generator("mandatory", (0, 0, -1, -1), ()),
            Generator("optional_one", (-3, 3, 0, 0), ()),
            Generator("optional_two", (3, -3, 0, 0), ()),
        ]
        states = panel_states(groups, reference_sensitive=True)
        self.assertEqual(states, exhaustive(groups, True))
        result = summarize(states)
        self.assertTrue(all(Fraction(lo) < 0 for lo, _ in result["marginal_bounds"]))
        self.assertIsNone(result["all_four_negative_minimum_flips"])

    def test_duplicate_and_zero_valid_exclusions_apply_to_reference_only(self):
        groups = parse_aggregate(FIXTURE, historical=False)
        fixed = summarize(panel_states(groups, reference_sensitive=False))
        reference = summarize(panel_states(groups, reference_sensitive=True))
        self.assertNotIn("----", fixed["patterns"])
        self.assertEqual(reference["all_four_negative_minimum_flips"], 2)
        self.assertEqual(reference["patterns"]["----"]["denominators"], [6, 9])
        # Including the known duplicate and zero-valid generator is only
        # permitted on the fixed panel.
        self.assertEqual(fixed["patterns"]["0+++"]["denominators"], [15])

    def test_distinct_grades_with_identical_effects_both_count(self):
        g = Generator("mandatory", (0, 0, 2, 2), ((0, 0, -1, -1), (0, 0, -1, -1)))
        result = summarize(panel_states([g], reference_sensitive=True))
        self.assertEqual(result["patterns"]["0000"]["minimum_flips"], 2)
        self.assertEqual(result["patterns"]["00++"]["minimum_flips"], 0)

    def test_one_shared_grade_changes_all_four_coordinates(self):
        g = Generator("mandatory", (0, 0, 1, 1), ((-3, -3, -3, -3),))
        result = summarize(panel_states([g], reference_sensitive=True))
        self.assertEqual(result["patterns"]["----"]["minimum_flips"], 1)
        self.assertEqual(result["patterns"]["----"]["witness_at_minimum"]["numerators"],
                         [-3, -3, -2, -2])

    def test_full_size_synthetic_panel(self):
        rows = []
        for status, count in CLASSES.items():
            audited = status in {"mandatory", "optional_two"}
            rows.extend({"reference_class": status,
                         "majority_units": [3, 3, 3, 3] if audited else [0, 0, 0, 0],
                         "flip_vectors": [[-3, -3, -3, -3]] if audited else []}
                        for _ in range(count))
        groups = parse_aggregate({"source": "synthetic", "generators": rows}, historical=False)
        self.assertEqual(len(groups), 45)
        self.assertEqual(sum(len(g.flip_vectors) for g in groups), 29)
        fixed = summarize(panel_states(groups, reference_sensitive=False))
        reference = summarize(panel_states(groups, reference_sensitive=True))
        self.assertEqual(fixed["patterns"]["0000"]["minimum_flips"], 29)
        self.assertEqual(reference["patterns"]["0000"]["minimum_flips"], 22)
        self.assertEqual(reference["patterns"]["0000"]["denominators"], list(range(66, 97, 3)))
        self.assertEqual(set(reference["patterns"]), {"++++", "0000"})

    def test_denominator_changes_ratio_extremum(self):
        required = Generator("mandatory", (3, 3, 1, 1), ())
        optional = Generator("optional_two", (0, 0, 1, 1), ())
        result = summarize(panel_states([required, optional], reference_sensitive=True))
        self.assertEqual(result["patterns"]["++++"]["denominators"], [3, 6])
        self.assertEqual(result["marginal_bounds"], [["1/2", "1"], ["1/2", "1"],
                                                    ["1/3", "1/3"], ["1/3", "1/3"]])

    def test_majority_cost_can_be_zero_for_all_four_negative(self):
        groups = [Generator("mandatory", (-3, -3, -1, -1), ()),
                  Generator("optional_two", (3, 3, 1, 1), ())]
        self.assertEqual(summarize(panel_states(groups, reference_sensitive=True))
                         ["all_four_negative_minimum_flips"], 0)


class AggregateTests(unittest.TestCase):
    def test_shared_original_rejects_the_coordinate_swap(self):
        doc = deepcopy(HISTOGRAM)
        a, b = [r["majority_units"] for r in doc["generators"]
                if r["reference_class"] == "optional_two"
                and r["majority_units"] in ([3, 3, 3, 3], [-3, -3, -2, -3])]
        a[0], b[0] = b[0], a[0]
        with self.assertRaisesRegex(ValueError, "within one budget"):
            parse_aggregate(doc, historical=True)

    def test_shared_original_rejects_conflict_only_after_two_flips(self):
        row = {"reference_class": "mandatory", "majority_units": [0, 0, 0, 0],
               "flip_vectors": [[0, 3, 0, 0], [0, 0, 0, -1]]}
        with self.assertRaisesRegex(ValueError, "within one budget"):
            parse_aggregate({"source": "synthetic", "generators": [row]}, historical=False)

    def test_shared_original_across_historical_budgets(self):
        doc = deepcopy(HISTOGRAM)
        doc["generators"][0].update(majority_units=[3, -3, 2, -2], flip_vectors=[])
        with self.assertRaisesRegex(ValueError, "across budgets"):
            parse_aggregate(doc, historical=True)

    def test_pooled_counts_retain_the_duplicate_exclusion(self):
        doc = deepcopy(HISTOGRAM)
        doc["class_counts"].update(duplicate=0, excluded=13)
        with self.assertRaisesRegex(ValueError, "class counts"):
            parse_aggregate(doc, historical=True)
        doc = deepcopy(HISTOGRAM)
        doc["generators"][0]["count"] = True
        with self.assertRaisesRegex(ValueError, "block count"):
            parse_aggregate(doc, historical=True)

    def test_rejects_unknown_fields_including_any_raw_label(self):
        for name in ("answer", "rater_id", "grade_key", "unexpected"):
            with self.subTest(field=name):
                doc = deepcopy(FIXTURE)
                doc["generators"][0][name] = "synthetic"
                with self.assertRaisesRegex(ValueError, "only"):
                    parse_aggregate(doc, historical=False)

    def test_rejects_invalid_vectors(self):
        for vector in ([3, 3, 0], [3, 3, 0, True], [1, 3, 0, 0], [3, 3, 0, 4]):
            with self.subTest(vector=vector):
                doc = deepcopy(FIXTURE)
                doc["generators"][0]["majority_units"] = vector
                with self.assertRaisesRegex(ValueError, "coefficients"):
                    parse_aggregate(doc, historical=False)

    def test_rejects_out_of_range_local_gap(self):
        doc = deepcopy(FIXTURE)
        doc["generators"][0]["flip_vectors"] = [[-3, 0, 0, 0]]
        with self.assertRaisesRegex(ValueError, "three-unit range"):
            parse_aggregate(doc, historical=False)

    def test_historical_class_counts_and_grade_count(self):
        groups = [
            {"reference_class": status, "majority_units": [0, 0, 0, 0], "flip_vectors": []}
            for status, count in CLASSES.items() for _ in range(count)
        ]
        with self.assertRaisesRegex(ValueError, "29 distinct"):
            parse_aggregate({"source": SOURCE, "generators": groups}, historical=True)
        groups[0]["reference_class"] = "excluded"
        with self.assertRaisesRegex(ValueError, "class counts"):
            parse_aggregate({"source": SOURCE, "generators": groups}, historical=True)

    def test_historical_majority_subset_gate(self):
        g = Generator("mandatory", (0, 0, -1, -1), ())
        h = Generator("optional_two", (3, 3, 0, 0), ())
        majorities = {
            "fixed": {"numerators": [3, 3, -1, -1], "denominator": 6},
            "mandatory": {"numerators": [0, 0, -1, -1], "denominator": 3},
            "at_least_two_valid": {"numerators": [0, 0, -1, -1], "denominator": 3},
        }
        with self.assertRaisesRegex(ValueError, "at_least_two_valid"):
            check_design([g, h], majorities, {})

    def test_cli_synthetic_success_and_historical_rejection(self):
        command = [sys.executable, "-B", str(HERE / "joint_signs.py")]
        run = subprocess.run(command + ["--synthetic", str(HERE / "synthetic.json")],
                             capture_output=True, text=True, check=True)
        report = json.loads(run.stdout)
        self.assertEqual(report["evidence"], "synthetic")
        self.assertEqual(report["reference_sensitive"]["all_four_negative_minimum_flips"], 2)
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            aggregate = Path(folder) / "aggregate.json"
            aggregate.write_text(json.dumps(FIXTURE))
            run = subprocess.run(command + ["--aggregate", str(aggregate)],
                                 capture_output=True, text=True)
        self.assertEqual(run.returncode, 2)
        self.assertIn("Wrong aggregate source", run.stderr)
        self.assertEqual(run.stdout, "")


class ReceiptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study14 = read_receipt(STUDY14)
        cls.majorities = majority_receipts(read_receipt(STUDY12), cls.study14)
        cls.groups = parse_aggregate(HISTOGRAM, historical=True)
        cls.report = receipt_result(cls.study14, cls.majorities, cls.groups)

    def test_regenerate_receipt(self):
        self.assertEqual(self.report, json.loads((HERE / "receipt_results.json").read_text()))

    def test_whole_historical_state_spaces_and_all_minimum_costs(self):
        for reference, count in ((False, 1765), (True, 3542)):
            states = enumerate_histogram(reference)
            self.assertEqual(len(states), count)
            self.assertEqual(states, panel_states(self.groups, reference_sensitive=reference))

    def test_unpinned_coupling_rejected_even_with_correct_totals_and_support(self):
        doc = deepcopy(HISTOGRAM)
        a, b = [r for r in doc["generators"] if r["reference_class"] == "optional_two"
                and r["majority_units"] == [0] * 4 and r["flip_vectors"]]
        a["flip_vectors"].extend(b["flip_vectors"])
        b["flip_vectors"] = []
        groups = parse_aggregate(doc, historical=True)
        with self.assertRaisesRegex(ValueError, "pinned anonymous histogram"):
            check_design(groups, self.majorities, self.study14)

    def test_fixed_exact_patterns_and_costs(self):
        result = fixed_from_receipt(self.study14)
        self.assertEqual({p: info["minimum_flips"] for p, info in result["patterns"].items()},
                         {"++++": 0, "00++": 1, "--++": 2})
        self.assertIsNone(result["all_four_negative_minimum_flips"])

    def test_missing_shared_minimum_is_rejected(self):
        receipt = deepcopy(self.study14)
        receipt["iso"]["negative"]["witness_units"] = [-3, 0]
        with self.assertRaisesRegex(ValueError, "shared negative effects"):
            fixed_from_receipt(receipt)

    def test_exact_reference_patterns_and_witness(self):
        result = self.report["reference_sensitive"]
        self.assertEqual(result["all_four_negative_minimum_flips"], 0)
        self.assertEqual(result["possible_panel_denominators"], list(range(66, 97, 3)))
        self.assertEqual({s: p["minimum_flips"] for s, p in result["patterns"].items()}, {
            "++++": 0, "--++": 0, "--+-": 0, "---+": 0, "----": 0, "--0+": 0,
            "--0-": 0, "00++": 0, "--+0": 1, "---0": 1, "--00": 1, "000+": 2,
        })
        self.assertEqual(result["mandatory_only_patterns"]["--++"]["minimum_flips"], 1)
        self.assertEqual(result["patterns"]["----"]["witness_at_minimum"],
                         {"denominator": 69, "numerators": [-6, -6, -2, -2]})
        self.assertEqual(result["patterns"]["----"]["denominators"], list(range(69, 94, 3)))
        self.assertEqual(result["simultaneous_minimum_numerators"], [-9, -9, -4, -5])
        self.assertEqual((result["majority_reversals"], result["majority_subsets"]), (160, 1024))
        self.assertEqual(self.majorities["at_least_two_valid"]["numerators"], [-6, -6, 1, -1])
        self.assertEqual(self.majorities["mandatory"]["numerators"], [-3, -3, 0, 1])

    def test_reference_marginal_minima_at_incompatible_panel_sizes(self):
        ends = self.report["reference_sensitive"]["marginal_endpoint_lattice"]
        self.assertEqual(ends[0][0], {"gap": "-1/8", "denominators": [72, 96]})
        self.assertEqual(ends[2][0], {"gap": "-4/75", "denominators": [75]})
        self.assertFalse(set(ends[0][0]["denominators"]) & set(ends[2][0]["denominators"]))


if __name__ == "__main__":
    unittest.main()
