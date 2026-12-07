"""Run a list of training commands in a pool of GPU slots. Usage: python schedule.py RUNS.json SLOTS
RUNS.json: list of {"name": str, "args": [seq2seq.py args without --out]}; SLOTS: comma list of gpu ids, repeat an id for 2 jobs on it.
A run whose runs/<name>/log.txt exists is skipped (started by this or another scheduler; delete the folder to rerun). Logs to runs/<name>/log.txt.
"""
import json, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
PY = os.environ.get('PY', sys.executable)
runs = json.load(open(sys.argv[1])); slots = sys.argv[2].split(',')
out_root = os.environ.get('RUNS', os.path.join(HERE, 'runs'))
only = os.environ.get('ONLY')  # optional name prefix filter
claimed = lambda r: os.path.exists(os.path.join(out_root, r['name'], 'log.txt'))  # started by this or another scheduler
pending = [r for r in runs if not claimed(r) and (not only or r['name'].startswith(only))]
active = {}
free = list(slots)
while pending or active:
    for g, (p, name) in list(active.items()):
        if p.poll() is not None:
            print('finished', name, 'rc', p.returncode, flush=True)
            free.append(g.split('#')[0]); del active[g]
    while pending and free:
        r = pending.pop(0)
        if claimed(r):
            continue
        g = free.pop(0); d = os.path.join(out_root, r['name']); os.makedirs(d, exist_ok=True)
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=g)
        p = subprocess.Popen([PY, '-W', 'ignore', os.path.join(HERE, 'seq2seq.py')] + r['args'] + ['--out', d], stdout=open(os.path.join(d, 'log.txt'), 'w'), stderr=subprocess.STDOUT, env=env)
        active[g + '#' + r['name']] = (p, r['name']); print('started', r['name'], 'gpu', g, flush=True)
    time.sleep(5)
print('all done', flush=True)
