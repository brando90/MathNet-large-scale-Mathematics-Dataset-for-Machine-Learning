"""Addendum A1 statistics. Usage: python analyze_a1.py OUT_DIR -> a1_numbers.json, a1_tables.md
D(model) per generator = total NLL (nats) of the original minus the mean total NLL of its number-swapped versions.
M(model) = D(model) - D(GPT-2 XL), generators resampled jointly (2,000 draws, seed 0)."""
import collections, glob, json, os, sys
import numpy as np
od = sys.argv[1]; D = {}
for f in sorted(glob.glob(os.path.join(od, 'swap_*.jsonl'))):
    rows = [json.loads(l) for l in open(f)]; m = rows[0]['model']
    byg = collections.defaultdict(lambda: {'o': None, 'm': []})
    for r in rows:
        tot = r['nll'] * r['n_tok']
        if r['kind'] == 'original': byg[r['gen']]['o'] = tot
        else: byg[r['gen']]['m'].append(tot)
    D[m] = {g: v['o'] - np.mean(v['m']) for g, v in byg.items() if v['o'] is not None and v['m']}
ref = [m for m in D if 'gpt2' in m][0]
gens = sorted(set.intersection(*[set(v) for v in D.values()]))
rng = np.random.default_rng(0); idx = [rng.integers(0, len(gens), len(gens)) for _ in range(2000)]
res = {}
for m, d in D.items():
    x = np.array([d[g] for g in gens]); y = np.array([D[ref][g] for g in gens])
    bd = [x[i].mean() for i in idx]; bm = [(x[i] - y[i]).mean() for i in idx]
    res[m] = {'n_gen': len(gens), 'D': [float(x.mean()), float(np.percentile(bd, 2.5)), float(np.percentile(bd, 97.5))],
              'M': [float((x - y).mean()), float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))],
              'frac_orig_lower': float(np.mean(x < 0))}
json.dump(res, open(os.path.join(od, 'a1_numbers.json'), 'w'), indent=1)
F = lambda t: f"{t[0]:+.2f} [{t[1]:+.2f}, {t[2]:+.2f}]"
L = ['| Model | gens | D: original minus swaps, total nats [95%] | M: D minus D(GPT-2 XL) [95%] | share of generators with original lower |', '| --- | --- | --- | --- | --- |']
for m, r in res.items(): L.append(f"| {m} | {r['n_gen']} | {F(r['D'])} | {F(r['M'])} | {r['frac_orig_lower']:.2f} |")
open(os.path.join(od, 'a1_tables.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
