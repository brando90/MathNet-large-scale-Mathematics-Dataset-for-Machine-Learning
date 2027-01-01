"""Exact four-sign search for Study 16 using anonymous aggregate coefficients."""
import argparse
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

SOURCE = "ebd161e375cce8e7de95bbdd9bc0550cee6c0f63"
ROOT = Path(__file__).resolve().parents[2]
STUDY14 = "experiments/14_repeated_vote_sensitivity_start_30Dec2026/bounds.json"
STUDY12 = ("experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026"
           "/out/arm12c_summary.json")
CELLS = (("iso", "2048"), ("iso", "4096"), ("matched", "2048"), ("matched", "4096"))
COORDINATES = ["renamed_2048", "renamed_4096", "digit_matched_2048", "digit_matched_4096"]
CLASSES = {"mandatory": 22, "optional_one": 3, "optional_two": 7,
           "duplicate": 1, "excluded": 12}
OPTIONAL = {"optional_one", "optional_two"}
FIXED_ONLY = {"duplicate", "excluded", "fixed_only"}
HISTORICAL = Path(__file__).with_name("historical.json")
# Hash the multiset of coupled blocks, independent of ordering and compression.
BLOCK_SHA256 = "315edd4c85a8febf68edd146f52f6adbbaaf0b2f11151a05a3217b2e4db4654d"
ZERO = (0, 0, 0, 0)
Vector = tuple[int, int, int, int]


@dataclass(frozen=True)
class Generator:
    reference_class: str
    majority_units: Vector
    flip_vectors: tuple[Vector, ...]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_receipt(path):
    data = subprocess.check_output(["git", "show", f"{SOURCE}:{path}"], cwd=ROOT)
    return json.loads(data)


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def signs(units):
    return "".join("+" if value > 0 else "-" if value < 0 else "0" for value in units)


def coefficient_vector(values):
    require(isinstance(values, list) and len(values) == 4
            and all(type(v) is int and -3 <= v <= 3 for v in values)
            and all(v % 3 == 0 for v in values[:2]),
            "Expected four integer generator coefficients, each in its allowed range")
    return tuple(values)


def parse_aggregate(doc, *, historical):
    require(isinstance(doc, dict), "Expected an aggregate object")
    pooled = historical and "class_counts" in doc
    fields = {"source", "generators"}
    if pooled:
        fields.add("class_counts")
        require(doc["class_counts"] == CLASSES and
                all(type(n) is int for n in doc["class_counts"].values()),
                "Reference class counts differ from Study 14")
    require(set(doc) == fields, "Unexpected aggregate fields")
    require(doc["source"] == (SOURCE if historical else "synthetic"), "Wrong aggregate source")
    require(isinstance(doc["generators"], list) and doc["generators"],
            "Expected a nonempty generators array")
    classes = CLASSES.copy()
    row_fields = {"reference_class", "majority_units", "flip_vectors"}
    if pooled:
        # Duplicate and zero-vote blocks have exactly the same membership in
        # both panels. The histogram gives their counts, without identifying them.
        classes["fixed_only"] = classes.pop("duplicate") + classes.pop("excluded")
        row_fields.add("count")
    generators = []
    for row in doc["generators"]:
        require(isinstance(row, dict) and set(row) == row_fields,
                "Expected anonymous coefficient fields only")
        status = row["reference_class"]
        require(isinstance(status, str) and status in classes, "Unknown reference class")
        count = row.get("count", 1)
        require(type(count) is int and 1 <= count <= classes[status], "Invalid block count")
        majority = coefficient_vector(row["majority_units"])
        flips = row["flip_vectors"]
        require(isinstance(flips, list), "Expected a flip vector array")
        vectors = tuple(map(coefficient_vector, flips))
        for i, baseline in enumerate(majority):
            lo = baseline + sum(min(0, v[i]) for v in vectors)
            hi = baseline + sum(max(0, v[i]) for v in vectors)
            require(-3 <= lo <= hi <= 3, "A generator gap can exceed its three-unit range")
        block = Generator(status, majority, vectors)
        for units in grade_states(block):
            # Both gaps subtract accuracies from a single binary original.
            # The historical panels also reuse that original across budgets.
            require(all(units[i] * units[i + 2] >= 0 for i in (0, 1)),
                    "Contradictory gaps for a shared original within one budget")
            if historical:
                require(not min(units) < 0 < max(units),
                        "Contradictory gaps for a shared original across budgets")
        generators.extend([block] * count)
    if historical:
        require(Counter(g.reference_class for g in generators) == classes,
                "Reference class counts differ from Study 14")
        require(sum(len(g.flip_vectors) for g in generators) == 29,
                "Expected 29 distinct grade switches")
    require(any(g.reference_class == "mandatory" for g in generators),
            "Reference-sensitive analysis requires a nonempty mandatory panel")
    return generators


def grade_states(g):
    """One keep/flip choice per distinct grade, retaining the lowest flip cost."""
    states = {g.majority_units: 0}
    for effect in g.flip_vectors:
        updated = states.copy()
        for units, flips in states.items():
            changed = add(units, effect)
            updated[changed] = min(updated.get(changed, flips + 1), flips + 1)
        states = updated
    return states


def panel_states(generators, *, reference_sensitive):
    """Map (included generator count, four integer sums) to minimum cost."""
    states = {(0, ZERO): 0}
    for g in generators:
        if reference_sensitive and g.reference_class in FIXED_ONLY:
            continue
        local = grade_states(g)
        optional = reference_sensitive and g.reference_class in OPTIONAL
        updated = states.copy() if optional else {}
        for (n, units), cost in states.items():
            for contribution, flips in local.items():
                key = (n + 1, add(units, contribution))
                candidate = cost + flips
                updated[key] = min(updated.get(key, candidate), candidate)
        states = updated
    return states


def summarize(states):
    """Aggregate exact states to sign minima, attainable denominators and bounds."""
    by_sign = {}
    bounds_by_size = {}
    for (n, units), flips in states.items():
        denominator = 3 * n
        sign = signs(units)
        if sign not in by_sign:
            by_sign[sign] = (set(), (flips, denominator, units))
        denominators, witness = by_sign[sign]
        denominators.add(denominator)
        by_sign[sign] = (denominators, min(witness, (flips, denominator, units)))
        if n not in bounds_by_size:
            bounds_by_size[n] = (list(units), list(units))
        lower, upper = bounds_by_size[n]
        for i, value in enumerate(units):
            lower[i], upper[i] = min(lower[i], value), max(upper[i], value)
    bounds = []
    for i in range(4):
        lo = min(Fraction(lower[i], 3 * n) for n, (lower, _) in bounds_by_size.items())
        hi = max(Fraction(upper[i], 3 * n) for n, (_, upper) in bounds_by_size.items())
        bounds.append([str(lo), str(hi)])
    patterns = {}
    for sign, (denominators, (flips, denominator, units)) in sorted(by_sign.items()):
        patterns[sign] = {
            "minimum_flips": flips,
            "denominators": sorted(denominators),
            "witness_at_minimum": {"denominator": denominator, "numerators": list(units)},
        }
    return {
        "state_count": len(states),
        "patterns": patterns,
        "all_four_negative": "----" in patterns,
        "all_four_negative_minimum_flips": patterns.get("----", {}).get("minimum_flips"),
        "marginal_bounds": bounds,
    }


def majority_receipts(study12, study14):
    """Read only the published count triples for the three relevant panels."""
    panels = {"fixed": "MAJ3_BLIND_MATH", "mandatory": "MAJ3_CLEAN_UNAN3",
              "at_least_two_valid": "MAJ3_CLEAN_2OF3"}
    result = {}
    for panel, key in panels.items():
        units = []
        n = {"fixed": study14["generators"], "mandatory": study14["mandatory"],
             "at_least_two_valid": 29}[panel]
        for contrast, cap in CELLS:
            groups = study12["runs"][f"qwen3_8b_{cap}"]["metrics"]
            metric = groups[key]
            require(metric["attempted"] == [n, n, 3 * n] and metric["n_gens"] == n,
                    f"Study 12C denominator differs for {panel}")
            if panel == "fixed":
                require(metric["correct"] == study14["counts"][cap]["correct"],
                        "Study 12C and Study 14 majority counts differ")
            orig, iso, matched = metric["correct"]
            units.append(3 * (orig - iso) if contrast == "iso" else 3 * orig - matched)
        result[panel] = {"denominator": 3 * n, "numerators": units}
    return result


def fixed_from_receipt(receipt):
    """Identify the fixed signs from Study 14 without loading row-level data."""
    renamed = receipt["iso"]
    cells = [renamed[cap] for _, cap in CELLS[:2]]
    require(cells[0] == cells[1], "Renaming budgets differ")
    baseline = cells[0]["majority_units"]
    lo, hi = cells[0]["bounds_units"]
    # Nonzero effects are multiples of three. If the width is exactly
    # three times the support size, all nonzero effects have magnitude three.
    n = renamed["unique_impact_keys"]
    require(cells[0]["disputed_keys"] == n and hi - lo == 3 * n
            and baseline % 3 == 0 and (baseline - lo) % 3 == 0,
            "The receipt does not establish a common support of unit-sized effects")
    negative_keys = (baseline - lo) // 3
    require(0 < negative_keys <= n and lo < 0 and baseline == 3
            and renamed["negative"] == {"flips": negative_keys, "witness_units": [lo, lo]},
            "The receipt does not establish shared negative effects")
    # Achieving both lower endpoints with exactly that many flips proves
    # the negative supports coincide. The positive supports are complements.
    require(all(receipt["matched"][cap]["bounds_units"][0] > 0 for _, cap in CELLS[2:]),
            "The receipt does not establish a positive matched floor")
    costs = {}
    for flags in product((0, 1), repeat=n):
        flips = sum(flags)
        total = baseline + 3 * (flips - 2 * sum(flags[:negative_keys]))
        pattern = signs((total, total, 1, 1))
        costs[pattern] = min(costs.get(pattern, flips), flips)
    denominator = receipt["denominator"]
    return {
        "patterns": {sign: {"minimum_flips": cost, "denominators": [denominator]}
                     for sign, cost in sorted(costs.items())},
        "all_four_negative_minimum_flips": costs.get("----"),
        "marginal_bounds": [
            [str(Fraction(v, denominator)) for v in receipt[kind][cap]["bounds_units"]]
            for kind, cap in CELLS
        ],
    }


def endpoint_lattice(reference_bounds_pp, denominators):
    """Recover endpoint fractions and compatible denominators from rounded values."""
    resolved = []
    for (kind, _), limits in zip(CELLS, reference_bounds_pp):
        step = 3 if kind == "iso" else 1
        ends = []
        for target in limits:
            matches = [
                (Fraction(units, d), d)
                for d in denominators for units in range(-d, d + 1, step)
                if round(float(Fraction(units, d) * 100), 6) == target
            ]
            require(len({value for value, _ in matches}) == 1,
                    "Published marginal endpoint does not identify one fraction")
            ends.append({"gap": str(matches[0][0]), "denominators": [d for _, d in matches]})
        resolved.append(ends)
    return resolved


def reference_checks(generators, reference):
    """Directly count majority witnesses and check a separate sign construction."""
    required = [g for g in generators if g.reference_class == "mandatory"]
    optional = [g for g in generators if g.reference_class in OPTIONAL]
    baseline = tuple(map(sum, zip(*(g.majority_units for g in required))))
    counts = Counter()
    for mask in product((False, True), repeat=len(optional)):
        total = baseline
        for g, include in zip(optional, mask):
            if include:
                total = add(total, g.majority_units)
        if max(total) < 0:
            counts[3 * (len(required) + sum(mask))] += 1
    require(bool(counts) == (reference["all_four_negative_minimum_flips"] == 0),
            "Direct majority enumeration disagrees with joint optimization")

    # Check that *one* local assignment minimizes all four numerators.
    # Optional omission contributes zero. Ratio minima can use different panels.
    minimum = ZERO
    for g in required + optional:
        options = set(grade_states(g))
        if g.reference_class in OPTIONAL:
            options.add(ZERO)
        lower = tuple(map(min, zip(*options)))
        require(lower in options, "Local minima require incompatible choices")
        minimum = add(minimum, lower)
    require((max(minimum) < 0) == ("----" in reference["patterns"]),
            "Joint sign differs from the simultaneous numerator minimum")
    mandatory = summarize(panel_states(required, reference_sensitive=False))
    return {
        "majority_subsets": 2 ** len(optional),
        "majority_reversals": sum(counts.values()),
        "majority_reversals_by_denominator": {str(d): n for d, n in counts.items()},
        "simultaneous_minimum_numerators": list(minimum),
        "mandatory_only_patterns": mandatory["patterns"],
    }


def receipt_result(study14, majorities, generators=None):
    if generators is None:
        generators = parse_aggregate(json.loads(HISTORICAL.read_text()), historical=True)
    check_design(generators, majorities, study14)
    fixed = summarize(panel_states(generators, reference_sensitive=False))
    reference = summarize(panel_states(generators, reference_sensitive=True))
    check_bounds(fixed, reference, study14)
    denominators = [3 * (study14["mandatory"] + added)
                    for added in range(study14["optional"] + 1)]
    bounds_pp = [study14[kind][cap]["reference_bounds_pp"] for kind, cap in CELLS]
    return {
        "evidence": "published_receipts_and_anonymous_histogram",
        "block_sha256": BLOCK_SHA256,
        "majority_panels": majorities,
        "source": SOURCE,
        "coordinates": COORDINATES,
        "fixed": {"status": "exact", **fixed},
        "reference_sensitive": {
            "status": "exact",
            **reference,
            **reference_checks(generators, reference),
            "possible_panel_denominators": denominators,
            "published_marginal_bounds_pp": bounds_pp,
            "marginal_endpoint_lattice": endpoint_lattice(bounds_pp, denominators),
        },
    }


def check_design(generators, majorities, study14):
    panels = {
        "fixed": generators,
        "mandatory": [g for g in generators if g.reference_class == "mandatory"],
        "at_least_two_valid": [
            g for g in generators if g.reference_class in {"mandatory", "optional_two"}
        ],
    }
    for panel, rows in panels.items():
        totals = [sum(g.majority_units[i] for g in rows) for i in range(4)]
        expected = majorities[panel]
        require(3 * len(rows) == expected["denominator"] and totals == expected["numerators"],
                f"Majority differs from receipts for {panel}")
    vectors = [v for g in generators for v in g.flip_vectors]
    for i, (kind, cap) in enumerate(CELLS):
        require(sum(v[i] != 0 for v in vectors) == study14[kind][cap]["disputed_keys"],
                f"Disputed-grade support differs from Study 14 for {kind} at {cap}")
    for kind, columns in (("iso", (0, 1)), ("matched", (2, 3))):
        require(sum(any(v[i] for i in columns) for v in vectors)
                == study14[kind]["unique_impact_keys"],
                f"Disputed-grade union differs from Study 14 for {kind}")
    blocks = sorted(("fixed_only" if g.reference_class in FIXED_ONLY else g.reference_class,
                     g.majority_units, sorted(g.flip_vectors)) for g in generators)
    encoded = json.dumps(blocks, separators=(",", ":")).encode()
    require(hashlib.sha256(encoded).hexdigest() == BLOCK_SHA256,
            "Coupling differs from the pinned anonymous histogram")


def check_bounds(fixed, reference, receipt):
    expected = fixed_from_receipt(receipt)
    require(fixed["marginal_bounds"] == expected["marginal_bounds"],
            "Fixed marginal bounds differ from Study 14")
    observed = {k: {f: v[f] for f in ("minimum_flips", "denominators")}
                for k, v in fixed["patterns"].items()}
    require(observed == expected["patterns"], "Fixed joint result differs from the receipt proof")
    for (kind, cap), row in zip(CELLS, reference["marginal_bounds"]):
        pp = [round(float(Fraction(value) * 100), 6) for value in row]
        require(pp == receipt[kind][cap]["reference_bounds_pp"],
                "Reference-sensitive bounds differ from Study 14")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument("--aggregate", type=Path, help="Authorized historical aggregate JSON")
    inputs.add_argument("--synthetic", type=Path, help="Synthetic aggregate JSON")
    args = parser.parse_args()
    try:
        historical = args.synthetic is None
        if historical:
            study14 = read_receipt(STUDY14)
            majorities = majority_receipts(read_receipt(STUDY12), study14)
            generators = (parse_aggregate(json.loads(args.aggregate.read_text()), historical=True)
                          if args.aggregate else None)
            result = receipt_result(study14, majorities, generators)
        else:
            generators = parse_aggregate(json.loads(args.synthetic.read_text()), historical=False)
            fixed = summarize(panel_states(generators, reference_sensitive=False))
            reference = summarize(panel_states(generators, reference_sensitive=True))
            result = {
                "evidence": "synthetic",
                "source": "synthetic",
                "coordinates": COORDINATES,
                "fixed": {"status": "exact", **fixed},
                "reference_sensitive": {"status": "exact", **reference},
            }
        print(json.dumps(result, indent=2, sort_keys=True))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(f"Study 16 input check failed: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
