"""Study 03 baselines on the locked splits: copy (answer = question) and skeleton lookup (the answer skeleton most
common among training rows with the same question skeleton; unseen question skeleton -> empty answer).
Writes OUT/{copy_s0,lookup_s0}/results.json in the same format as seq2seq.py, so aggregate.py reads them.
Usage: python baselines.py --data DATA_DIR --out RUNS_DIR   (needs rapidfuzz, numpy)"""
import argparse, collections, json, os
import numpy as np
import common

ap = argparse.ArgumentParser(); ap.add_argument('--data', required=True); ap.add_argument('--out', required=True)
a = ap.parse_args()
sp = common.make_splits(common.load(a.data, 'all'), 1000)
table = collections.defaultdict(collections.Counter)
for _, q, ans in sp['train']:
    table[common.skeleton(q)][common.skeleton(ans)] += 1
COND = ['A_regen_seen_gen', 'B_orig_seen_gen', 'C_regen_heldout_gen', 'D_orig_heldout_gen']
for name, f in (('copy', lambda q: q), ('lookup', lambda q: (table[common.skeleton(q)].most_common(1) or [('', 0)])[0][0])):
    res = {'args': {'model': name}, 'sizes': {k: len(v) for k, v in sp.items()}, 'n_params': 0, 'train_sec': 0, 'log': [], 'conditions': {}}
    for k in COND:
        pairs = sp[k]
        preds = [f(q) for _, q, _ in pairs]
        targets = [t for _, _, t in pairs]
        rows = common.score(preds, targets)
        c = res['conditions'][k] = {'n': len(pairs), 'mean': {m: float(np.nanmean([r[m] for r in rows])) for m in rows[0]}, 'per_gen': {}, 'examples': []}
        for (g, _, _), r in zip(pairs, rows):
            d = c['per_gen'].setdefault(g, {'n': 0, 'em': 0.0, 'skeleton': 0.0}); d['n'] += 1; d['em'] += r['em']; d['skeleton'] += r['skeleton']
        print(name, k, c['n'], c['mean'])
    os.makedirs(os.path.join(a.out, name + '_s0'), exist_ok=True)
    json.dump(res, open(os.path.join(a.out, name + '_s0', 'results.json'), 'w'), indent=1)
