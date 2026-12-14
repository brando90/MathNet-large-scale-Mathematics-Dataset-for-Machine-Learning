"""Study 06 (c): second reference models for the number-swap likelihood check. Usage: python analyze_c.py OUT_DIR  (reads swap_*.jsonl: the study-05 files plus gpt2-large, gpt2-medium)
D(model) per generator = total NLL (nats) of the original minus the mean total NLL of its number-swapped versions (as addendum A1).
M(model; ref) = D(model) - D(ref) for ref in {gpt2-xl, gpt2-large, gpt2-medium, mean of the three}; generators resampled jointly (2,000 draws, seed 0)."""
import collections, glob, json, os, sys
import numpy as np
od = sys.argv[1]; D = {}
for f in sorted(glob.glob(os.path.join(od, 'swap_*.jsonl'))):
    rows = [json.loads(l) for l in open(f)]; m = rows[0]['model']; byg = collections.defaultdict(lambda: {'o': None, 'm': []})
    for r in rows:
        tot = r['nll'] * r['n_tok']
        if r['kind'] == 'original': byg[r['gen']]['o'] = tot
        else: byg[r['gen']]['m'].append(tot)
    D[m] = {g: v['o'] - np.mean(v['m']) for g, v in byg.items() if v['o'] is not None and v['m']}
refs = [m for m in D if 'gpt2' in m]; assert len(refs) == 3, refs
gens = sorted(set.intersection(*[set(v) for v in D.values()])); rng = np.random.default_rng(0); idx = [rng.integers(0, len(gens), len(gens)) for _ in range(2000)]
vec = {m: np.array([D[m][g] for g in gens]) for m in D}; vec['mean of 3 GPT-2 sizes'] = np.mean([vec[r] for r in refs], axis=0)
ci = lambda x: [float(x.mean())] + [float(np.percentile([x[i].mean() for i in idx], q)) for q in (2.5, 97.5)]
res = {'n_gen': len(gens), 'D': {m: ci(vec[m]) for m in vec}, 'M': {}}
for m in D:
    if m in refs: continue
    res['M'][m] = {r: ci(vec[m] - vec[r]) for r in refs + ['mean of 3 GPT-2 sizes']}
json.dump(res, open(os.path.join(od, 'c_numbers.json'), 'w'), indent=1)
F = lambda t: f"{t[0]:+.2f} [{t[1]:+.2f}, {t[2]:+.2f}]"; cols = refs + ['mean of 3 GPT-2 sizes']
L = [f"Generators: {len(gens)}", '', '| Model | D (original minus swaps, nats/question) | ' + ' | '.join('M vs ' + c for c in cols) + ' |', '| --- | --- | ' + ' | '.join('---' for _ in cols) + ' |']
for m in D:
    L.append(f"| {m} | {F(res['D'][m])} | " + ' | '.join('(reference)' if m in refs else F(res['M'][m][c]) for c in cols) + ' |')
open(os.path.join(od, 'c_tables.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
