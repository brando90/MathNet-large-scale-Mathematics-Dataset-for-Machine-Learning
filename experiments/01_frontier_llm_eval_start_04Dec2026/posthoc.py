"""Study 01 v2, post-hoc checks (not in the protocol; labelled as such in results.md).
(a) answered-only accuracy: rows where the model produced a final-answer line before the token limit.
(b) number-size control: originals use small numbers, so compare originals with regenerations whose question numbers are all small
    (largest absolute value among the numbers in the question text at most T, T = 10 and 20), pooled over generators that have both.
Usage: python posthoc.py GRADED_DIR OUT.md"""
import collections, glob, json, math, os, re, sys
import numpy as np

NUM = re.compile(r'-?\d+(?:\.\d+)?')
rng = np.random.default_rng(0)


def maxabs(q):
    v = [abs(float(x)) for x in NUM.findall(q)]
    return max(v) if v else 0.0


def wilson(k, n, z=1.96):
    if n == 0:
        return 'n/a'
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{100*p:.1f} [{100*(c-h):.1f}, {100*(c+h):.1f}] ({k}/{n})"


def gap(rows, T=None):
    """original minus regeneration over generators having both, bootstrap over generators."""
    by = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        if r['kind'] == 'regen' and T is not None and maxabs(r['question']) > T:
            continue
        if r['kind'] == 'original' and T is not None and maxabs(r['question']) > T:
            continue
        b = by[r['gen']]
        if r['kind'] == 'original':
            b[0] += r['judge_ok']; b[1] += 1
        else:
            b[2] += r['judge_ok']; b[3] += 1
    G = np.array([v for v in by.values() if v[1] > 0 and v[3] > 0], float)
    if len(G) < 5:
        return None
    g = G[:, 0].sum() / G[:, 1].sum() - G[:, 2].sum() / G[:, 3].sum()
    bs = []
    for _ in range(2000):
        s = G[rng.integers(0, len(G), len(G))]
        bs.append(s[:, 0].sum() / s[:, 1].sum() - s[:, 2].sum() / s[:, 3].sum())
    return g, np.percentile(bs, 2.5), np.percentile(bs, 97.5), int(G[:, 1].sum()), int(G[:, 3].sum()), len(G)


J = {}
L = ['| Model | Answered original | Answered regenerations | Gap among answered, points [95%] |', '| --- | --- | --- | --- |']
L2 = ['| Model | T | Original k/n | Regenerations k/n | Gap, points [95%] | Generators |', '| --- | ---: | --- | --- | --- | ---: |']
for f in sorted(glob.glob(os.path.join(sys.argv[1], '*.jsonl'))):
    rows = [json.loads(l) for l in open(f)]; m = rows[0]['model']
    ans = [r for r in rows if r['final'] is not None]
    o = [r for r in ans if r['kind'] == 'original']; g = [r for r in ans if r['kind'] == 'regen']
    gp = gap(ans)
    J[m] = {'answered_gap': [float(x) for x in gp[:3]] if gp else None, 'size': {}}
    L.append(f"| {m} | {wilson(sum(r['judge_ok'] for r in o), len(o))} | {wilson(sum(r['judge_ok'] for r in g), len(g))} | " + (f"{100*gp[0]:.1f} [{100*gp[1]:.1f}, {100*gp[2]:.1f}]" if gp else 'n/a') + ' |')
    for T in (10, 20):
        gp = gap(rows, T)
        if gp:
            J[m]['size'][str(T)] = {'gap': [float(x) for x in gp[:3]], 'n_orig': gp[3], 'n_regen': gp[4], 'gens': gp[5]}
            L2.append(f"| {m} | {T} | {gp[3]} | {gp[4]} | {100*gp[0]:.1f} [{100*gp[1]:.1f}, {100*gp[2]:.1f}] | {gp[5]} |")
rows = [json.loads(l) for l in open(sorted(glob.glob(os.path.join(sys.argv[1], '*.jsonl')))[0])]
share = lambda kind, T: np.mean([maxabs(r['question']) <= T for r in rows if r['kind'] == kind])
S = [f"Share of questions whose numbers are all at most 10 in absolute value: originals {100*share('original', 10):.0f}%, regenerations {100*share('regen', 10):.0f}%; at most 20: originals {100*share('original', 20):.0f}%, regenerations {100*share('regen', 20):.0f}%."]
open(sys.argv[2], 'w').write('**Answered rows only** (final-answer line present)\n\n' + '\n'.join(L) + '\n\n**Number-size control** (rows whose question numbers are all at most T in absolute value; originals vs regenerations)\n\n' + '\n'.join(L2) + '\n\n' + S[0] + '\n')
J['_share'] = {'orig10': float(share('original', 10)), 'regen10': float(share('regen', 10))}
json.dump(J, open(sys.argv[2].replace('.md', '.json'), 'w'), indent=1)
print(open(sys.argv[2]).read())
