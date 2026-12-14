"""Shared data loading, splits, and metrics for studies 03 and 04. See PROTOCOL.md for the locked definitions."""
import glob, gzip, hashlib, json, os, re

NUM_RE = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')


def heldout_gen(gid):
    """Held-out generator: sha256(gen_id) mod 5 == 0 (about 20% of generators)."""
    return int(hashlib.sha256(gid.encode()).hexdigest(), 16) % 5 == 0


def load(data_dir, scope='all'):
    """Return dict gen_id -> {'original': (q,a) or None, 'regens': [(seed,q,a),...]} for usable generators."""
    census = {r['gen']: r for r in json.load(open(os.path.join(data_dir, 'census.json')))}
    out = {}
    for gid, r in census.items():
        if not r.get('usable'):
            continue
        if scope == 'algebra' and not gid.startswith('mathematics/algebra/'):
            continue
        d = {'original': None, 'regens': []}
        with gzip.open(os.path.join(data_dir, gid.replace('/', '__') + '.jsonl.gz'), 'rt') as fh:
            for line in fh:
                x = json.loads(line)
                if x['kind'] == 'original':
                    d['original'] = (str(x['question']), str(x['answer']))  # a few originals return a number, not a string
                else:
                    d['regens'].append((x['seed'], x['question'], x['answer']))
        d['regens'].sort()
        out[gid] = d
    return out


def make_splits(data, n_train, eval_cap=50):
    """Locked splits. Train generators: seed%10==0 test, seed%10==1 val, others train (first n_train by seed).
    Held-out generators: all of their regenerations are eval only (first eval_cap by seed) and none is trained on."""
    s = {'train': [], 'val': [], 'A_regen_seen_gen': [], 'B_orig_seen_gen': [], 'C_regen_heldout_gen': [], 'D_orig_heldout_gen': []}
    for gid, d in data.items():
        if heldout_gen(gid):
            s['C_regen_heldout_gen'] += [(gid, q, a) for _, q, a in d['regens'][:eval_cap]]
            if d['original']:
                s['D_orig_heldout_gen'].append((gid,) + d['original'])
            continue
        tr = [(gid, q, a) for sd, q, a in d['regens'] if sd % 10 >= 2]
        s['train'] += tr[:n_train]
        s['val'] += [(gid, q, a) for sd, q, a in d['regens'] if sd % 10 == 1][:eval_cap]
        s['A_regen_seen_gen'] += [(gid, q, a) for sd, q, a in d['regens'] if sd % 10 == 0][:eval_cap]
        if d['original']:
            s['B_orig_seen_gen'].append((gid,) + d['original'])
    return s


def skeleton(s):
    return NUM_RE.sub('#', s)


def nums(s):
    return NUM_RE.findall(s)


def close_1pct(p, t):
    """Same count of numbers and every pair within 1% relative (absolute 1e-9 for zeros)."""
    a, b = nums(p), nums(t)
    if len(a) != len(b) or not b:
        return False
    for x, y in zip(a, b):
        try:
            x, y = float(x), float(y)
        except ValueError:
            return False
        if abs(x - y) > 0.01 * abs(y) + 1e-9:
            return False
    return True


def score(preds, targets):
    """Per-example metric rows; EM is exact string match after strip."""
    from rapidfuzz.distance import Levenshtein
    rows = []
    for p, t in zip(preds, targets):
        p, t = p.strip(), t.strip()
        nt, npd = nums(t), nums(p)
        rows.append({
            'em': float(p == t),
            'skeleton': float(skeleton(p) == skeleton(t)),
            'close1pct': float(close_1pct(p, t)),
            'char_sim': 1.0 - Levenshtein.distance(p, t) / max(len(p), len(t), 1),
            'num_pos_acc': (sum(a == b for a, b in zip(npd, nt)) / len(nt)) if nt else float('nan'),
        })
    return rows
