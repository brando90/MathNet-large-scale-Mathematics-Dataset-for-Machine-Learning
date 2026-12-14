"""Study 06 statistics (see PROTOCOL.md). Usage: python analyze06.py E05_OUT J2_DIR S06_DIR OUT_DIR
E05_OUT : study-05 graded_{qwen3-8b,qwen3-14b,qwen3-8b-lora}.jsonl (Qwen3-32B judge = J1, automatic check = AU)
J2_DIR  : j2_{name}.jsonl, the second grader on the same rows (id, j2_ok)
S06_DIR : s06_{name}.jsonl, solved + graded swap-set rows (full rows with j1_ok, j2_ok, auto_ok, tier, kind)
Grader votes: J1, J2, R (strict rule, may abstain), AU (study-01 number check). MAJ: with 3 votes (J1, J2, R) correct iff at least 2 say correct; when R abstains the two LLM graders vote and a tie is decided by J1. AND = J1 and J2 both say correct (conservative bound).
Bootstrap: generator-level, ratio of sums, 2,000 draws, seed 0 (as study 05)."""
import collections, json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rulegrade
E05, J2D, S06, OUT = sys.argv[1:5]
NAMES = ['qwen3-8b', 'qwen3-14b', 'qwen3-8b-lora']; DELTA = 8.0
def wilson(k, n, z=1.96):
    if n == 0: return [float('nan')] * 3
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [p, c - h, c + h]
def maj(j1, j2, r):
    if r is None: return bool(j1)  # R abstains: J1 and J2 agree, or J1 decides the tie
    return (bool(j1) + bool(j2) + bool(r)) >= 2
def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    pa = sum(a) / n; pb = sum(b) / n; pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else float('nan')
def gapd(A, B, keepg=None):
    """A, B: dict gen -> [k, n]. Returns point [lo, hi] (percentage points) of acc(A) - acc(B), generators resampled."""
    gs = [g for g in A if g in B and A[g][1] > 0 and B[g][1] > 0 and (keepg is None or keepg(g))]
    if not gs: return None
    G = np.array([[A[g][0], A[g][1], B[g][0], B[g][1]] for g in gs], float); rng = np.random.default_rng(0)
    f = lambda S: 100 * (S[:, 0].sum() / S[:, 1].sum() - S[:, 2].sum() / S[:, 3].sum())
    bs = [f(G[rng.integers(0, len(G), len(G))]) for _ in range(2000)]
    return {'gap': [float(f(G)), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))], 'n_gen': len(gs), 'k_a': int(G[:, 0].sum()), 'n_a': int(G[:, 1].sum()), 'k_b': int(G[:, 2].sum()), 'n_b': int(G[:, 3].sum())}
def agg(rows, okf, kind):
    d = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if r['kind'] == kind: d[r['gen']][0] += int(okf(r)); d[r['gen']][1] += 1
    return dict(d)
F = lambda t: f"{t['gap'][0]:+.1f} [{t['gap'][1]:+.1f}, {t['gap'][2]:+.1f}]" if t else 'n/a'
res = {'a': {}, 'b': {}}; L = []
# ---------------- (a) grader audit
GR = ['J1', 'J2', 'R', 'AU', 'MAJ', 'AND']; E = {}
for m in NAMES:
    rows = [json.loads(l) for l in open(os.path.join(E05, f'graded_{m}.jsonl'))]
    j2 = {}
    for l in open(os.path.join(J2D, f'j2_{m}.jsonl')):
        x = json.loads(l); j2[x['id']] = bool(x['j2_ok'])
    for r in rows:
        r['J1'] = bool(r['judge_ok']); r['J2'] = j2[r['id']]; r['AU'] = None if r.get('auto_ok') is None else bool(r['auto_ok'])
        r['R'] = rulegrade.rule_ok(r['question'], r['reference'], r['response'], r['finish']); r['MAJ'] = maj(r['J1'], r['J2'], r['R']); r['AND'] = r['J1'] and r['J2']
    E[m] = rows
A = res['a']; L += ['## (a) Grader audit', '', '### Agreement between graders (rows where both define a verdict)', '', '| Model | Pair | n | agreement | kappa |', '| --- | --- | --- | --- | --- |']
pool = []
for m in NAMES + ['pooled 8B+14B']:
    rows = E[m] if m in E else E['qwen3-8b'] + E['qwen3-14b']
    A[m] = {'agree': {}}
    for a, b in [('J1', 'J2'), ('J1', 'AU'), ('J2', 'AU'), ('J1', 'R'), ('J2', 'R'), ('R', 'AU')]:
        z = [r for r in rows if r[a] is not None and r[b] is not None]
        ag = float(np.mean([r[a] == r[b] for r in z])); kp = kappa([r[a] for r in z], [r[b] for r in z])
        A[m]['agree'][f'{a}-{b}'] = {'n': len(z), 'agree': ag, 'kappa': kp}; L.append(f"| {m} | {a} vs {b} | {len(z)} | {100*ag:.1f}% | {kp:.2f} |")
L += ['', '### Rows where the study-05 judge (J1) and the automatic check (AU) disagree', '', '| Model | n disagreements | J1 yes / AU no | J1 no / AU yes | J2 sides with J1 | J2 sides with AU | R defined | R sides with J1 | R sides with AU | MAJ sides with J1 | MAJ sides with AU |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
for m in NAMES + ['pooled 8B+14B']:
    rows = E[m] if m in E else E['qwen3-8b'] + E['qwen3-14b']
    D = [r for r in rows if r['AU'] is not None and r['J1'] != r['AU']]; rr = [r for r in D if r['R'] is not None]
    s = lambda z, a, b: (sum(r[a] == r[b] for r in z), len(z))
    d = {'n': len(D), 'j1yes_auno': sum(r['J1'] and not r['AU'] for r in D), 'j1no_auyes': sum((not r['J1']) and r['AU'] for r in D), 'j2_j1': s(D, 'J2', 'J1'), 'j2_au': s(D, 'J2', 'AU'), 'r_def': len(rr), 'r_j1': s(rr, 'R', 'J1'), 'r_au': s(rr, 'R', 'AU'), 'maj_j1': s(D, 'MAJ', 'J1'), 'maj_au': s(D, 'MAJ', 'AU')}
    A[m]['disagree'] = d; fr = lambda t: f"{t[0]}/{t[1]}"
    L.append(f"| {m} | {d['n']} | {d['j1yes_auno']} | {d['j1no_auyes']} | {fr(d['j2_j1'])} | {fr(d['j2_au'])} | {d['r_def']} | {fr(d['r_j1'])} | {fr(d['r_au'])} | {fr(d['maj_j1'])} | {fr(d['maj_au'])} |")
L += ['', '### Gaps (original minus other), points [95% generator bootstrap]', '', '| Model | Grader | Original k/n | Matched k/n | Gap vs matched | Gap vs unmatched | n gens |', '| --- | --- | --- | --- | --- | --- | --- |']
for m in NAMES:
    A[m]['gap'] = {}
    for g in GR:
        okf = (lambda r, g=g: bool(r[g])); keep = [r for r in E[m] if g != 'R' or r['R'] is not None]
        gm_, gu = gapd(agg(keep, okf, 'original'), agg(keep, okf, 'matched')), gapd(agg(keep, okf, 'original'), agg(keep, okf, 'unmatched'))
        A[m]['gap'][g] = {'matched': gm_, 'unmatched': gu}
        L.append(f"| {m} | {g}{' (R-defined rows only)' if g == 'R' else ''} | {gm_['k_a']}/{gm_['n_a']} | {gm_['k_b']}/{gm_['n_b']} | {F(gm_)} | {F(gu)} | {gm_['n_gen']} |")
L += ['', '### Decision (locked): is the matched gap grader-robust?', '']
for m in ['qwen3-8b', 'qwen3-14b']:
    g = A[m]['gap']; lo = {k: g[k]['matched']['gap'][1] for k in ('J1', 'J2', 'MAJ')}
    st = 'robust' if all(v > 0 for v in lo.values()) else ('grader-dependent' if (lo['MAJ'] <= 0 or lo['J2'] <= 0) else 'mixed')
    A[m]['verdict'] = st; L.append(f"- {m}: lower bounds J1 {lo['J1']:+.1f}, J2 {lo['J2']:+.1f}, MAJ {lo['MAJ']:+.1f} -> **{st}**")
# ---------------- (b) number-swap accuracy
L += ['', '## (b) Number-swap accuracy', '']
S = {}
for m in NAMES:
    rows = [json.loads(l) for l in open(os.path.join(S06, f's06_{m}.jsonl'))]
    p2 = os.path.join(J2D, f's06_j2_{m}.jsonl'); j2s = {json.loads(l)['id']: bool(json.loads(l)['j2_ok']) for l in open(p2)} if os.path.exists(p2) else None  # amendment A1: J2 rerun on the swap rows
    for r in rows:
        r['J1'] = bool(r['j1_ok']); r['J2'] = bool(r['j2_ok']) if j2s is None else j2s[r['id']]; r['R'] = rulegrade.rule_ok(r['question'], r['reference'], r['response'], r['finish']); r['MAJ'] = maj(r['J1'], r['J2'], r['R'])
    S[m] = rows
gens6 = sorted({r['gen'] for r in S[NAMES[0]]}); tierS_gens = {r['gen'] for r in S[NAMES[0]] if r['kind'] == 'swap' and r['tier'] == 'S'}
B = res['b']; L += ['| Model | Grader | Subset | n gens | Original | Swapped | Matched (study 05) | Same-number regen | Original - swapped | Swapped - matched | Swapped - same-number regen | Pattern |', '| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |']
for m in NAMES:
    B[m] = {}
    for g in ['MAJ', 'J1']:
        okf = lambda r, g=g: bool(r[g])
        for sub, keepg in [('all tiers', None), ('tier S gens only', lambda x: x in tierS_gens)]:
            kg = (lambda x, k=keepg: x in gens6 and (k is None or k(x)))
            O = agg(E[m], okf, 'original'); Mp = agg(E[m], okf, 'matched')
            Sw = agg(S[m], okf, 'swap'); Rg = agg([dict(r, kind='regen_same_numbers') for r in S[m] if r['kind'] == 'swap' and r['tier'] == 'S'] + [r for r in S[m] if r['kind'] == 'regen_same_numbers'], okf, 'regen_same_numbers')
            os_, sm, sr = gapd(O, Sw, kg), gapd(Sw, Mp, kg), gapd(Sw, Rg, kg)
            if os_ is None: continue
            recall = os_['gap'][1] > 0 and sm['gap'][1] <= 0 <= sm['gap'][2] and abs(sm['gap'][0]) <= DELTA
            wording = os_['gap'][1] <= 0 <= os_['gap'][2] and abs(os_['gap'][0]) <= DELTA and sm['gap'][1] > 0
            pat = 'number/answer recall pattern' if recall else ('wording/easiness pattern' if wording else 'mixed or underpowered')
            B[m][f'{g}|{sub}'] = {'orig_minus_swap': os_, 'swap_minus_matched': sm, 'swap_minus_regen': sr, 'pattern': pat}
            L.append(f"| {m} | {g} | {sub} | {os_['n_gen']} | {os_['k_a']}/{os_['n_a']} | {os_['k_b']}/{os_['n_b']} | {sm['k_b']}/{sm['n_b']} | {(sr['k_b'], sr['n_b']) if sr else 'n/a'} | {F(os_)} | {F(sm)} | {F(sr)} | {pat} |")
pc = B['qwen3-8b-lora'].get('MAJ|all tiers'); B['positive_control_informative'] = bool(pc and pc['orig_minus_swap']['gap'][1] > 0)
L += ['', f"- Positive control informative (LoRA original minus swapped, interval above zero): **{B['positive_control_informative']}**"]
# unlisted: all-318 sensitivity is not run (tier A references are unverified)
json.dump(res, open(os.path.join(OUT, 'numbers06.json'), 'w'), indent=1, default=lambda o: None)
open(os.path.join(OUT, 'tables06.md'), 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
