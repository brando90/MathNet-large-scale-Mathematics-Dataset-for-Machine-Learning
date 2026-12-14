"""Study 05 statistics (see PROTOCOL.md). Usage: python analyze05.py OUT_DIR  -> numbers.json, tables.md
A: per graded file, accuracy on original / matched / unmatched (Wilson 95%), gap original - matched and original - unmatched
with the study-01 generator-level paired bootstrap (2,000 draws, seed 0, ratio of sums). Secondary (i)-(iii) as registered.
B: per recall file, per-generator difference original - mean(matched) of nll, mink20, cont_sim; bootstrap over generators."""
import collections, glob, json, math, os, re, sys
import numpy as np
NUM_RE = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
od = sys.argv[1]
def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'),) * 3
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (p, c - h, c + h)
def small(q): return all(abs(float(t)) <= 10 for t in NUM_RE.findall(q))
def gap(rows, other, okf, keep=lambda r: True):
    rng = np.random.default_rng(0)
    byg = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        if not keep(r): continue
        b = byg[r['gen']]
        if r['kind'] == 'original': b[0] += okf(r); b[1] += 1
        elif r['kind'] == other: b[2] += okf(r); b[3] += 1
    G = np.array([v for v in byg.values() if v[1] > 0 and v[3] > 0], float)
    if len(G) == 0: return None
    pt = G[:, 0].sum() / G[:, 1].sum() - G[:, 2].sum() / G[:, 3].sum()
    gs = []
    for _ in range(2000):
        s = G[rng.integers(0, len(G), len(G))]
        gs.append(s[:, 0].sum() / s[:, 1].sum() - s[:, 2].sum() / s[:, 3].sum())
    return {'gap': [pt, float(np.percentile(gs, 2.5)), float(np.percentile(gs, 97.5))], 'n_gen': len(G),
            'k_orig': int(G[:, 0].sum()), 'n_orig': int(G[:, 1].sum()), 'k_other': int(G[:, 2].sum()), 'n_other': int(G[:, 3].sum())}
res = {'A': {}, 'B': {}}
for f in sorted(glob.glob(os.path.join(od, 'graded_*.jsonl'))):
    rows = [json.loads(l) for l in open(f)]; m = rows[0]['model']
    orig_ref = {r['gen']: r['reference'] for r in rows if r['kind'] == 'original'}
    orig_small = {r['gen']: small(r['question']) for r in rows if r['kind'] == 'original'}
    J = lambda r: bool(r['judge_ok']); AU = lambda r: bool(r.get('auto_ok'))
    d = {}
    for k in ['original', 'matched', 'unmatched']:
        z = [r for r in rows if r['kind'] == k]; kk = sum(J(r) for r in z)
        d[k] = {'acc': wilson(kk, len(z)), 'k': kk, 'n': len(z), 'final': sum(r['final'] is not None for r in z), 'cut': sum(r['finish'] == 'length' for r in z),
                'auto_acc': float(np.mean([AU(r) for r in z]))}
    d['gap_matched'] = gap(rows, 'matched', J)
    d['gap_unmatched'] = gap(rows, 'unmatched', J)
    d['gap_matched_auto'] = gap(rows, 'matched', AU)
    d['sec_i_excl_same_answer'] = gap(rows, 'matched', J, lambda r: r['kind'] == 'original' or r['reference'].strip() != str(orig_ref[r['gen']]).strip())
    d['sec_ii_small_numbers'] = gap(rows, 'matched', J, lambda r: orig_small[r['gen']] and small(r['question']))
    d['sec_iii_answered_only'] = gap(rows, 'matched', J, lambda r: r['final'] is not None)
    d['judge_auto_agree'] = float(np.mean([J(r) == AU(r) for r in rows if r.get('auto_ok') is not None]))
    res['A'][m] = d
for f in sorted(glob.glob(os.path.join(od, 'recall_*.jsonl'))):
    rows = [json.loads(l) for l in open(f)]; m = rows[0]['model']
    byg = collections.defaultdict(lambda: {'o': None, 'm': []})
    for r in rows:
        if r['kind'] == 'original': byg[r['gen']]['o'] = r
        elif r['kind'] == 'matched': byg[r['gen']]['m'].append(r)
    gens = [g for g, v in byg.items() if v['o'] and v['m']]
    d = {'n_gen': len(gens)}
    for key in ['nll', 'mink20', 'cont_sim', 'cont_em16']:
        diffs = np.array([float(byg[g]['o'][key]) - np.mean([float(x[key]) for x in byg[g]['m']]) for g in gens])
        rng = np.random.default_rng(0)
        bs = [diffs[rng.integers(0, len(diffs), len(diffs))].mean() for _ in range(2000)]
        d[key] = {'orig_mean': float(np.mean([float(byg[g]['o'][key]) for g in gens])), 'matched_mean': float(np.mean([np.mean([float(x[key]) for x in byg[g]['m']]) for g in gens])),
                  'diff': [float(diffs.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))]}
    # rank of the original among its generator's items (0 = lowest nll), averaged
    d['orig_nll_rank_frac'] = float(np.mean([sum(float(x['nll']) < float(byg[g]['o']['nll']) for x in byg[g]['m']) / len(byg[g]['m']) for g in gens]))
    res['B'][m] = d
json.dump(res, open(os.path.join(od, 'numbers05.json'), 'w'), indent=1)
P = lambda t: f"{100*t[0]:.1f} [{100*t[1]:.1f}, {100*t[2]:.1f}]"
L = ['## A. Accuracy (judge) and gaps', '', '| Model | Original k/n | Matched k/n | Unmatched k/n | Gap vs matched [95%] | Gap vs unmatched [95%] | Cut (o/m/u) |', '| --- | --- | --- | --- | --- | --- | --- |']
for m, d in res['A'].items():
    L.append(f"| {m} | {P(d['original']['acc'])} ({d['original']['k']}/{d['original']['n']}) | {P(d['matched']['acc'])} ({d['matched']['k']}/{d['matched']['n']}) | {P(d['unmatched']['acc'])} ({d['unmatched']['k']}/{d['unmatched']['n']}) | {P(d['gap_matched']['gap'])} | {P(d['gap_unmatched']['gap'])} | {d['original']['cut']}/{d['matched']['cut']}/{d['unmatched']['cut']} |")
L += ['', '### Secondary', '', '| Model | (i) excl. same answer | (ii) small numbers only (gens) | (iii) answered only | auto-check gap | judge-auto agree |', '| --- | --- | --- | --- | --- | --- |']
for m, d in res['A'].items():
    f2 = lambda x: (P(x['gap']) + f" ({x['n_gen']})") if x else 'n/a'
    L.append(f"| {m} | {f2(d['sec_i_excl_same_answer'])} | {f2(d['sec_ii_small_numbers'])} | {f2(d['sec_iii_answered_only'])} | {f2(d['gap_matched_auto'])} | {100*d['judge_auto_agree']:.1f}% |")
L += ['', '## B. Recall tests (original minus mean of matched, per generator; bootstrap 95%)', '', '| Model | gens | NLL/token diff | Min-K20 diff | prefix-continuation similarity diff | 16-token exact continuation (o vs m) | mean rank fraction of original NLL |', '| --- | --- | --- | --- | --- | --- | --- |']
F = lambda t: f"{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]"
for m, d in res['B'].items():
    L.append(f"| {m} | {d['n_gen']} | {F(d['nll']['diff'])} | {F(d['mink20']['diff'])} | {F(d['cont_sim']['diff'])} | {d['cont_em16']['orig_mean']:.2f} vs {d['cont_em16']['matched_mean']:.2f} | {d['orig_nll_rank_frac']:.2f} |")
open(os.path.join(od, 'tables05.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
