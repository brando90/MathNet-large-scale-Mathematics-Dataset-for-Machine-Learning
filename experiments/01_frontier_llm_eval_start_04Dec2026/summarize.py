"""Study 01 v2 statistics (see PROTOCOL_v2_07Dec2026.md). Reads GRADED/*.jsonl (one file per model), writes numbers.json and tables.md.
Per model: accuracy on original and on regenerations with Wilson 95% intervals; gap = original - regeneration with a
generator-level paired bootstrap interval (2,000 draws); judge/automatic agreement.
Usage: python summarize.py GRADED_DIR OUT_DIR"""
import collections, glob, json, math, os, sys
import numpy as np

gd, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
rng = np.random.default_rng(0)


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'),) * 3
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h


res = {}
for f in sorted(glob.glob(os.path.join(gd, '*.jsonl'))):
    rows = [json.loads(l) for l in open(f)]
    model = rows[0]['model']
    o = [r for r in rows if r['kind'] == 'original']; g = [r for r in rows if r['kind'] == 'regen']
    ko, kg = sum(r['judge_ok'] for r in o), sum(r['judge_ok'] for r in g)
    byg = collections.defaultdict(lambda: [0, 0, 0, 0])  # orig ok, orig n, regen ok, regen n
    for r in rows:
        b = byg[r['gen']]
        if r['kind'] == 'original':
            b[0] += r['judge_ok']; b[1] += 1
        else:
            b[2] += r['judge_ok']; b[3] += 1
    G = np.array([v for v in byg.values() if v[1] > 0 and v[3] > 0], float)
    gaps = []
    for _ in range(2000):
        s = G[rng.integers(0, len(G), len(G))]
        gaps.append(s[:, 0].sum() / s[:, 1].sum() - s[:, 2].sum() / s[:, 3].sum())
    auto = [r for r in rows if r.get('auto_ok') is not None]
    res[model] = {'n_orig': len(o), 'n_regen': len(g), 'orig': wilson(ko, len(o)), 'regen': wilson(kg, len(g)),
                  'gap': (ko / len(o) - kg / len(g), float(np.percentile(gaps, 2.5)), float(np.percentile(gaps, 97.5))),
                  'k_orig': ko, 'k_regen': kg, 'with_final_line': sum(r['final'] is not None for r in rows), 'n': len(rows),
                  'judge_vs_auto_agree': float(np.mean([bool(r['judge_ok']) == bool(r['auto_ok']) for r in auto])) if auto else None,
                  'auto_regen': float(np.mean([bool(r['auto_ok']) for r in auto if r['kind'] == 'regen'])) if auto else None,
                  'truncated': sum(r['finish'] == 'length' for r in rows)}
json.dump(res, open(os.path.join(out, 'numbers.json'), 'w'), indent=1)
P = lambda t: f"{100*t[0]:.1f} [{100*t[1]:.1f}, {100*t[2]:.1f}]"
L = ['| Model | Original (k/n) | Regenerations (k/n) | Gap, points [95%] | Final line present | Cut at token limit |', '| --- | --- | --- | --- | ---: | ---: |']
for m, r in res.items():
    L.append(f"| {m} | {P(r['orig'])} ({r['k_orig']}/{r['n_orig']}) | {P(r['regen'])} ({r['k_regen']}/{r['n_regen']}) | {P(r['gap'])} | {r['with_final_line']}/{r['n']} | {r['truncated']} |")
open(os.path.join(out, 'tables.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
