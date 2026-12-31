"""Joint sensitivity to all disagreements and, separately, to canonical splits only."""
import argparse
from collections import defaultdict
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(next(HERE.parent.glob("13_*"))))
import analyze13 as prior  # noqa: E402

# The only conflicts known at registration. Verify the votes as well as the IDs.
EXPECTED = {
    ("BLIND_0025", "BLIND_0119"): ((0, 0, 1), (0, 0, 0)),
    ("BLIND_0059", "BLIND_0162"): ((0, 0, 0), (0, 0, 1)),
    ("BLIND_0050", "BLIND_0250"): ((1, 1, 0), (0, 1, 0)),
}


def reconcile(records):
    history = defaultdict(list)
    chosen = {}
    for batch, key, packet, vote in records:
        history[key].append((packet, vote))
        # Study 12C's initial minimum-ID selection, then extra and fresh overrides.
        if batch != "grade_init" or key not in chosen or packet < chosen[key][0]:
            chosen[key] = (packet, vote)
    conflicts = {tuple(i for i, _ in items): tuple(v for _, v in items)
                 for items in history.values() if len({v for _, v in items}) > 1}
    prior.require(conflicts == EXPECTED, "Conflicts differ from Study 13 stop")
    return {k: v for k, (_, v) in chosen.items()}, dict(history)


def describe(history):
    groups = list(history.values())
    return dict(packets=sum(map(len, groups)), keys=len(groups),
                repeated=sum(len(g) > 1 for g in groups),
                conflicting=sum(len({v for _, v in g}) > 1 for g in groups),
                majority_changed=sum(len({sum(v) >= 2 for _, v in g}) > 1 for g in groups))


def analyze():
    records, new = prior.eligible_votes()
    chosen, history = reconcile(records)
    data, refs, counts, canonical, examples = prior.panels(lambda: (chosen, new))
    used = {k: history[k] for k in examples}
    uncertain = {k for k, g in used.items() if len({x for _, v in g for x in v}) > 1}
    prior.require(canonical <= uncertain, "Missing canonical split")
    owners = defaultdict(set)
    for rows in data.values():
        for gen, _, k, _ in rows:
            if k in uncertain:
                owners[k].add(gen)
    prior.require(all(len(v) == 1 for v in owners.values()), "Shared variable across generators")
    primary, pool = prior.compute(data, refs, counts, uncertain, examples)
    selected, _ = prior.compute(data, refs, counts, canonical, examples)
    # Only the primary rule defines the unassigned packet pool.
    primary["selected_packet_only"] = {k: selected[k] for k in ("iso", "matched")}
    primary["selected_packet_only"]["disputed_keys"] = len(canonical)
    primary["eligible_content"] = describe(history)
    primary["used_content"] = describe(used)
    return primary, pool


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-pool", type=Path, help="New private directory outside repository")
    parser.add_argument("--check", action="store_true", help="Check output without rewriting")
    args = parser.parse_args()
    report, pool = analyze()
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    output = HERE / "bounds.json"
    if args.check:
        prior.require(output.read_text() == text, "Saved report differs")
    else:
        output.write_text(text)
    if args.private_pool:
        prior.export_private(pool, args.private_pool)
    print(text, end="")
