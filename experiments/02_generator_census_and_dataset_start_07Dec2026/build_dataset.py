"""Study 02: census the generators and write the dataset. See PROTOCOL.md.

Usage (from the repo root): python experiments/02_*/build_dataset.py --out DATA_DIR [--procs 64]
Needs: python3.12, sympy 1.14, numpy, faker. Writes DATA_DIR/<gen_id with / -> __>.jsonl.gz and census.json.
"""
import argparse, glob, gzip, hashlib, json, multiprocessing as mp, os, signal, sys, time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
MAX_KEPT, MAX_SEEDS, WALL = 1000, 5000, 900


class TO(Exception):
    pass


def _alarm(*a):
    raise TO()


def work(args):
    f, out = args
    sys.path.insert(0, os.path.join(ROOT, 'main_proj_lib'))
    os.chdir(os.path.join(ROOT, 'main_proj_lib'))
    from qagen import utils
    signal.signal(signal.SIGALRM, _alarm)
    gid = os.path.relpath(f, os.path.join(ROOT, 'math_taxonomy'))[:-3]
    rec = {'gen': gid, 'class': None, 'import_error': None, 'original_ok': False, 'original_reproducible': None,
           'regens_kept': 0, 'seeds_tried': 0, 'errors': 0, 'timeouts': 0, 'duplicates': 0, 'wall_s': 0.0, 'last_error': None}
    t0 = time.time()
    try:
        signal.alarm(30)
        cls = utils.get_classes(f)
        signal.alarm(0)
    except BaseException as e:  # noqa
        signal.alarm(0)
        rec['import_error'] = repr(e)[:300]
        return rec
    if not cls:
        rec['import_error'] = 'no QAGen subclass'
        return rec
    C = cls[0]
    rec['class'] = C.__name__
    rows, seen = [], set()
    outs = []
    for _ in range(2):
        try:
            g = C(); g.debug = True
            signal.alarm(20); q, a = g.get_single_qa(0); signal.alarm(0)
            outs.append((q, a))
        except BaseException as e:  # noqa
            signal.alarm(0); rec['last_error'] = 'original: ' + repr(e)[:200]
    if outs:
        rec['original_ok'] = True
        rec['original_reproducible'] = len(outs) == 2 and outs[0] == outs[1]
        q, a = outs[0]
        rows.append({'gen': gid, 'seed': 0, 'kind': 'original', 'question': q, 'answer': a})
        seen.add((q, a))
    kept = 0
    for s in range(1, MAX_SEEDS + 1):
        if kept >= MAX_KEPT or time.time() - t0 > WALL:
            break
        rec['seeds_tried'] = s
        try:
            g = C(); g.debug = False
            signal.alarm(10); q, a = g.get_single_qa(s); signal.alarm(0)
        except TO:
            rec['timeouts'] += 1; continue
        except BaseException as e:  # noqa
            signal.alarm(0); rec['errors'] += 1; rec['last_error'] = repr(e)[:200]; continue
        if not isinstance(q, str) or not isinstance(a, str):
            rec['errors'] += 1; rec['last_error'] = 'non-string output'; continue
        if (q, a) in seen:
            rec['duplicates'] += 1; continue
        seen.add((q, a)); kept += 1
        rows.append({'gen': gid, 'seed': s, 'kind': 'regen', 'question': q, 'answer': a})
    rec['regens_kept'] = kept
    rec['wall_s'] = round(time.time() - t0, 1)
    rec['usable'] = bool(rec['original_ok'] and kept >= 100)
    if rows:
        path = os.path.join(out, gid.replace('/', '__') + '.jsonl.gz')
        with gzip.open(path, 'wt') as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + '\n')
        rec['sha256'] = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        rec['rows'] = len(rows)
    return rec


def work_and_save(args):
    # the pool can hang if a worker dies, so each result is also written to its own part file
    rec = work(args)
    with open(os.path.join(args[1], 'census_parts', rec['gen'].replace('/', '__') + '.json'), 'w') as fh:
        json.dump(rec, fh)
    return rec['gen']


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--procs', type=int, default=64)
    ap.add_argument('--merge_only', action='store_true')  # skip generation; merge existing census_parts (a generator still running is recorded as hung)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(ROOT, 'math_taxonomy')
    files = sorted(f for f in glob.glob(base + '/**/*.py', recursive=True) if not f.endswith(('__init__.py', 'todo.py')))
    os.makedirs(os.path.join(a.out, 'census_parts'), exist_ok=True)
    gid_of = lambda f: os.path.relpath(f, base)[:-3]
    parts = lambda: set(x[:-5] for x in os.listdir(os.path.join(a.out, 'census_parts')))
    if not a.merge_only:
        p = mp.Pool(a.procs, maxtasksperchild=1)
        for f in files:
            p.apply_async(work_and_save, ((f, a.out),))
        deadline = time.time() + 2400
        while time.time() < deadline and len(parts()) < len(files):
            time.sleep(5)
        p.terminate()
    recs = []
    for f in files:
        pf = os.path.join(a.out, 'census_parts', gid_of(f).replace('/', '__') + '.json')
        if os.path.exists(pf):
            recs.append(json.load(open(pf)))
        else:
            recs.append({'gen': gid_of(f), 'import_error': 'worker died, hung in one call (the 10 s alarm did not interrupt it), or exceeded the 2,400 s deadline', 'usable': False})
    recs.sort(key=lambda r: r['gen'])
    json.dump(recs, open(os.path.join(a.out, 'census.json'), 'w'), indent=1)
    print('modules', len(recs), 'usable', sum(bool(r.get('usable')) for r in recs))
