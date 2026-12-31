"""Study 13. Exact finite-panel sensitivity to split grades, with no model calls."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import secrets

HERE = Path(__file__).resolve().parent
E10, E11, E12 = (next(HERE.parent.glob(f"{n}_*")) for n in (10, 11, 12))
CAPS = (2048, 4096)
KINDS = ("original", "iso", "matched")
DUPLICATE = "physics/classical_mechanics/Statics/velocity_and_acceleration"


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def indexed(path, field):
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    data = {r[field]: r for r in rows}
    require(len(data) == len(rows), f"Duplicate {field} in {path.name}")
    return data


def content_id(question, ref, answer):
    return hashlib.sha256("\0".join((question, str(ref), answer or "")).encode()).hexdigest()


def eligible_votes():
    """Reconstruct the Study 12C non-control lookup. Never pool votes across versions."""
    base = E12 / "out/arm12c"
    init = json.loads((E11 / "arm11a_blind_key.json").read_text())["mapping"]
    fresh = json.loads((E12 / "arm12c_fresh_referr_key.json").read_text())["mapping"]
    controls = {i for i, r in init.items() if r["stratum"].startswith("unanimous_ctrl_")}
    replacements = {i for i, r in fresh.items() if r["role"] == "fresh_referr_nocontrol"}
    require((len(controls), len(replacements), len(fresh)) == (30, 5, 15), "Wrong exclusions")
    batches = [
        (E11 / "arm11a_blind_packets.jsonl", E11 / "out/arm11a_grade", "grade_init", 242),
        (E11 / "arm11a_extra_packets.jsonl", E11 / "out/arm11a_extra", "grade_extra", 62),
        (E12 / "arm12c_fresh_referr_packets.jsonl", base / "arm12c_fresh15", "fresh15", 5),
    ]
    records, new = [], set()
    for path, stem, batch, expected in batches:
        packets = indexed(path, "blind_id")
        graders = [indexed(f, "blind_id") for f in (
            Path(f"{stem}_agy.jsonl"), Path(f"{stem}_codex.jsonl"),
            base / f"arm12c_{batch}_grok.jsonl")]
        require(all(g.keys() == packets.keys() for g in graders), f"Unpaired {batch}")
        if batch == "grade_init":
            require(packets.keys() == init.keys(), "Initial key mismatch")
        if batch == "fresh15":
            require(packets.keys() == fresh.keys(), "Replacement key mismatch")
        kept = 0
        for i, p in sorted(packets.items()):
            if i in controls or (batch == "fresh15" and i not in replacements):
                continue
            key = content_id(p["question"], p["generator_reference"], p["model_response_full"])
            if batch == "fresh15":
                require(key == fresh[i]["content_hash"], "Replacement content mismatch")
                new.add(key)
            vote = tuple(g[i]["math_correct"] for g in graders)
            require(all(x in (0, 1) for x in vote), "Nonbinary vote")
            records.append((batch, key, i, vote))
            kept += 1
        require(kept == expected, f"Wrong non-control count for {batch}")
    return records, new


def load_votes():
    records, new = eligible_votes()
    votes, first, conflicts = {}, {}, []
    for _, key, i, vote in records:
        if votes.setdefault(key, vote) != vote:
            conflicts.append((first[key], i, votes[key], vote))
        first.setdefault(key, i)
    require(not conflicts, f"Conflicting votes for identical content: {conflicts}")
    return votes, new


def panels(vote_loader=load_votes):
    prior = json.loads((E12 / "out/arm12c_summary.json").read_text())
    refs = prior["ref_audit_3company"]["per_generator"]
    require(len(refs) == 45 and DUPLICATE in refs, "Reference scope")
    votes, new = vote_loader()
    data, counts, used, examples, owners, labels = {}, {}, {}, {}, {}, {}
    for cap in CAPS:
        folder = E10 / "out" / ("fallback4096" if cap == 4096 else "")
        gen = indexed(folder / "gen_qwen3-8b.jsonl", "id")
        sym = indexed(folder / "sympy_v2_qwen3-8b.jsonl", "id")
        require(gen.keys() == sym.keys() and len(gen) == 225, "Unmatched solver records")
        expected = prior["runs"][f"qwen3_8b_{cap}"]
        rows = []
        n_blind = 0
        for i, r in gen.items():
            g = r["gen"]
            key = content_id(r["question"], r["reference"], r["response"])
            ref_error = refs[g]["agy"] == refs[g]["codex"] == "REF_ERROR"
            blind = ref_error or (key in votes and key not in new)
            if blind:
                vote = votes[key]
                n_blind += 1
                used[key] = vote
                examples[key] = {"question": r["question"], "candidate": r["response"]}
                value = int(sum(vote) >= 2)
                if sum(vote) in (1, 2):
                    require(owners.setdefault(key, g) == g, "Split grade spans generators")
            else:
                raw = sym[i]["sympy_v2_ok"]
                require(raw in (0, 1), "Missing symbolic grade")
                value = int(raw)
            require(labels.setdefault(key, (blind, value)) == (blind, value), "Conflicting grade")
            rows.append((g, r["kind"], key, value))
        for g in refs:
            require(Counter(k for h, k, *_ in rows if g == h) ==
                    {"original": 1, "iso": 1, "matched": 3}, "Incomplete generator")
        correct = [sum(y for _, k, _, y in rows if k == kind) for kind in KINDS]
        attempted = [sum(k == kind for _, k, *_ in rows) for kind in KINDS]
        target = expected["metrics"]["MAJ3_BLIND_MATH"]
        require(correct == target["correct"] and attempted == target["attempted"] and
                expected["blind_rows"] == n_blind and expected["symbolic_rows"] == 225 - n_blind
                and expected["zero_ctrl_packets_used"], "Study 12C reconstruction failed")
        counts[str(cap)] = dict(correct=correct, attempted=attempted, audited=n_blind,
                                symbolic=225 - n_blind)
        data[cap] = rows
    disputed = {key for key, vote in used.items() if sum(vote) in (1, 2)}
    return data, refs, counts, disputed, examples


def marginal(rows, disputed, comparison):
    """Return the majority numerator and change per flipped decision, in thirds."""
    weights = {"original": 3, comparison: -3 if comparison == "iso" else -1}
    base, delta = 0, Counter()
    for _, kind, key, y in rows:
        w = weights.get(kind, 0)
        base += w * y
        if key in disputed:
            delta[key] += w * (1 - 2 * y)
    delta = {k: v for k, v in delta.items() if v}
    return base, delta, (base + sum(min(v, 0) for v in delta.values()),
                         base + sum(max(v, 0) for v in delta.values()))


def joint(base, effects):
    """Minimal number of unique flips to reach each possible pair of sums."""
    states = {base: 0}
    for da, db in effects:
        updated = states.copy()
        for (a, b), cost in states.items():
            dest = (a + da, b + db)
            updated[dest] = min(updated.get(dest, cost + 1), cost + 1)
        states = updated
    return states


def sensitivity(required, optional):
    """Optimize the mean over all subset sizes, taking the best prefix at each size."""
    result = []
    for j, optimize in enumerate((min, max)):
        terms = sorted((x[j] for x in optional), reverse=bool(j))
        total = sum(x[j] for x in required)
        result.append(optimize(Fraction(total + sum(terms[:k]), 3 * (len(required) + k))
                               for k in range(len(terms) + 1)))
    return [round(float(x * 100), 6) for x in result]


def audit_pool(refs, disputed, examples):
    """Unassigned material. Keys stay on the coordinator side, never on rating forms."""
    masks = sorted(set(examples) - disputed)[:len(disputed)]
    refs_by_id = indexed(E11 / "arm11a_ref_packets.jsonl", "ref_id")
    require({v["ref_id"] for v in refs.values()} == refs_by_id.keys(), "Reference ID mismatch")
    pool = [(k, "disputed" if k in disputed else "mask", examples[k])
            for k in sorted(disputed) + masks]
    for g, r in sorted(refs.items()):
        p = refs_by_id[r["ref_id"]]
        require(p["gen"] == g, "Wrong reference packet")
        pool.append((p["ref_id"], "reference", {"question": p["question"], "reference": p["reference"]}))
    return pool


def export_private(pool, dest):
    """Create new, separate directories outside the checkout. Never overwrite a prior key."""
    dest = dest.resolve()
    require(not dest.is_relative_to(HERE.parents[1]), "Keep the private pool outside the repo")
    dest.mkdir(mode=0o700)
    records = list(pool)
    secrets.SystemRandom().shuffle(records)
    key, packets = {}, []
    for source, role, payload in records:
        item = secrets.token_hex(16)
        require(item not in key, "Repeated item ID")
        key[item] = {"source": source, "role": role}
        packets.append({"item_id": item, **payload})
    for name, rows in (("unassigned", packets), ("coordinator", [key])):
        folder = dest / name
        folder.mkdir(mode=0o700)
        with (folder / "items.jsonl").open("x") as out:
            for row in rows:
                print(json.dumps(row, ensure_ascii=False), file=out)


def analyze():
    return compute(*panels())


def compute(data, refs, counts, disputed, examples):
    validity = {g: sum(r[f] == "VALID" for f in ("agy", "codex", "grok"))
                for g, r in refs.items() if g != DUPLICATE}
    mandatory = {g for g, n in validity.items() if n == 3}
    optional = {g for g, n in validity.items() if n in (1, 2)}
    pool = audit_pool(refs, disputed, examples)
    report = dict(model="Qwen3-8B", budgets=list(CAPS), generators=len(refs), kinds=list(KINDS),
                  counts=counts, denominator=135, mandatory=len(mandatory), optional=len(optional),
                  pool=dict(Counter(role for _, role, _ in pool)), human_ratings=0)
    for kind in ("iso", "matched"):
        results, starts, changes, ranges = {}, [], [], []
        for cap, rows in data.items():
            start, delta, interval = marginal(rows, disputed, kind)
            starts.append(start)
            changes.append(delta)
            ranges.append(interval)
            by_gen = defaultdict(list)
            for row in rows:
                by_gen[row[0]].append(row)
            def bounds(gens):
                return [marginal(by_gen[g], disputed, kind)[2] for g in sorted(gens)]
            results[str(cap)] = dict(majority_units=start, bounds_units=list(interval),
                                     majority_pp=round(100 * start / 135, 6),
                                     bounds_pp=[round(100 * v / 135, 6) for v in interval],
                                     disputed_keys=len(delta),
                                     reference_bounds_pp=sensitivity(bounds(mandatory), bounds(optional)))
        effects = [(changes[0].get(k, 0), changes[1].get(k, 0)) for k in sorted(disputed)]
        states = joint(tuple(starts), effects)
        for j, column in enumerate(zip(*states)):
            require((min(column), max(column)) == ranges[j], "Joint and marginal extrema differ")
        for threshold, name in ((0, "nonpositive"), (-1, "negative")):
            best = min(((v, x) for x, v in states.items() if max(x) <= threshold), default=None)
            results[name] = None if best is None else dict(flips=best[0], witness_units=list(best[1]))
        results["robust_positive"] = all(lo > 0 for lo, _ in ranges)
        results["unique_impact_keys"] = len(set(changes[0]) | set(changes[1]))
        report[kind] = results
    return report, pool


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private-pool", type=Path, help="New private directory outside repository")
    parser.add_argument("--check", action="store_true", help="Require byte-identical saved report")
    args = parser.parse_args()
    report, pool = analyze()
    output = HERE / "bounds.json"
    text = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.check:
        require(output.read_text() == text, "Saved report differs")
    else:
        output.write_text(text)
    if args.private_pool:
        export_private(pool, args.private_pool)
    print(text, end="")
