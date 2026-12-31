"""Offline regression checks for the halted and repeated-packet analyses."""
import itertools
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze14 import HERE, analyze, prior, reconcile


def test_stop_is_preserved_and_new_conflicts_fail():
    with pytest.raises(ValueError, match="Conflicting votes"):
        prior.analyze()
    records, _ = prior.eligible_votes()
    records.extend([("grade_init", "x", "a", (1, 1, 0)), ("grade_init", "x", "b", (0, 0, 0))])
    with pytest.raises(ValueError, match="Conflicts differ"):
        reconcile(records)
    assert not (prior.HERE / "bounds.json").exists()


@pytest.mark.parametrize("effects", [[], [(3, -3), (-3, 3)], [(0, -1), (-1, 0), (3, 3)],
                                     [(-3, -3), (-3, -3), (-1, 1), (1, 1), (0, 0)]])
def test_dynamic_program_against_exhaustive_search(effects):
    start = (3, 1)
    brute = {}
    for flags in itertools.product([0, 1], repeat=len(effects)):
        point = tuple(start[j] + sum(e[j] * b for e, b in zip(effects, flags)) for j in (0, 1))
        brute[point] = min(brute.get(point, len(flags) + 1), sum(flags))
    assert prior.joint(start, effects) == brute


def test_shared_grade_cancels_before_optimization():
    rows = [("a", "original", "same", 1), ("a", "iso", "same", 1)]
    assert prior.marginal(rows, {"same"}, "iso") == (0, {}, (0, 0))


def test_reference_selection_against_exhaustive_subsets():
    fixed = [(-1, 2), (2, 3)]
    optional = [(-2, -1), (-3, 2), (1, 2), (0, 0)]
    means = []
    for flags in itertools.product([0, 1], repeat=len(optional)):
        selected = fixed + [x for x, flag in zip(optional, flags) if flag]
        for values in itertools.product(*selected):
            means.append(100 * sum(values) / (3 * len(values)))
    assert prior.sensitivity(fixed, optional) == [round(min(means), 6), round(max(means), 6)]


def test_unassigned_pool(tmp_path):
    report, pool = analyze()
    assert report == json.loads((HERE / "bounds.json").read_text())
    assert len({k for k, _, _ in pool}) == len(pool) == sum(report["pool"].values())
    dest = tmp_path / "private"
    prior.export_private(pool, dest)
    items = prior.indexed(dest / "unassigned/items.jsonl", "item_id")
    key = json.loads((dest / "coordinator/items.jsonl").read_text())
    assert len(items) == len(pool) and items.keys() == key.keys()
    for item_id, p in items.items():
        assert len(item_id) == 32
        assert set(p) == {"item_id", "question", "reference" if key[item_id]["role"] == "reference"
                          else "candidate"}
    with pytest.raises(FileExistsError):
        prior.export_private(pool, dest)
    with pytest.raises(ValueError, match="outside"):
        prior.export_private(pool, HERE / "private")


def test_fixed_scope_counts_and_extrema():
    report, _ = analyze()
    assert report["used_content"]["majority_changed"] == 1
    assert report["eligible_content"]["packets"] == 309
    assert report["iso"]["negative"] == {"flips": 2, "witness_units": [-3, -3]}
    assert report["selected_packet_only"]["iso"]["negative"] is None
    assert report["matched"]["nonpositive"] is None
    for cap in ("2048", "4096"):
        assert report["iso"][cap]["bounds_units"] == [-3, 15]
        assert report["matched"][cap]["bounds_units"][0] == 4
        assert report["matched"][cap]["reference_bounds_pp"][0] < 0
