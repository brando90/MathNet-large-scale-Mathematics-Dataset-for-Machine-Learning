"""Check the saved sensitivity bounds by a second algorithm on the observed panels."""
import itertools
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze14 import HERE, analyze, prior, reconcile

check = prior.require


def verify():
    report = json.loads((HERE / "bounds.json").read_text())
    check(report == analyze()[0], "Saved report mismatch")
    records, new = prior.eligible_votes()
    chosen, history = reconcile(records)
    rows, _, _, selected, examples = prior.panels(lambda: (chosen, new))
    uncertain = {k for k in examples if len(set(itertools.chain.from_iterable(
        v for _, v in history[k]))) > 1}
    for result, keys in ((report, uncertain), (report["selected_packet_only"], selected)):
        for kind in ("iso", "matched"):
            # Evaluate the sum directly at every joint assignment for renaming. For
            # matched responses verify the marginal endpoints separately. Strictly
            # positive minima at either cap rule out any joint nonpositive solution.
            relevant = {cap: [(key, y, 3 if k == "original" else -3 if k == "iso" else -1)
                              for _, k, key, y in group if k in ("original", kind)]
                        for cap, group in rows.items()}
            for cap, items in relevant.items():
                base = sum(w * y for _, y, w in items)
                variable = [(key, y, w) for key, y, w in items if key in keys]
                names = sorted({key for key, _, _ in variable})
                lo = hi = base
                for values in itertools.product((0, 1), repeat=len(names)):
                    assignment = dict(zip(names, values))
                    score = base + sum(w * (assignment[key] - y) for key, y, w in variable)
                    lo, hi = min(lo, score), max(hi, score)
                cell = result[kind][str(cap)]
                check(cell["majority_units"] == base and cell["bounds_units"] == [lo, hi],
                      "Exhaustive endpoints disagree")
                if kind == "matched":
                    check(lo > 0 and all(result[kind][x] is None for x in ("negative", "nonpositive")),
                          "Unverified joint matched bound")
            if kind == "iso":
                originals = {k: y for group in relevant.values() for k, y, _ in group if k in keys}
                pairs = []
                for flags in itertools.product((0, 1), repeat=len(originals)):
                    labels = {k: originals[k] ^ flip for k, flip in zip(originals, flags)}
                    pair = [sum(w * labels.get(k, y) for k, y, w in group) for group in relevant.values()]
                    pairs.append((sum(flags), pair))
                for cutoff, name in ((0, "nonpositive"), (-1, "negative")):
                    best = min(((cost, p) for cost, p in pairs if max(p) <= cutoff), default=None)
                    check(result[kind][name] == (dict(flips=best[0], witness_units=best[1])
                                                  if best else None), "Joint certificate mismatch")
    print("Study 14 verified. Both grading rules, eight marginal ranges and joint thresholds agree.")


if __name__ == "__main__":
    verify()
