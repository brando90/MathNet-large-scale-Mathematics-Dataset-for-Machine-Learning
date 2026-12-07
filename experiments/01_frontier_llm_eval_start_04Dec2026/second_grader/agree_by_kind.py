"""Second-grader disagreements split by kind (original vs regeneration), v2.1. Usage: python agree_by_kind.py [DIR]
Original rows are ids ending '#0'."""
import json, sys, glob, os
d = sys.argv[1] if len(sys.argv) > 1 else '.'; tot = {}
for f in sorted(glob.glob(d + '/primary_*.json')):
    m = os.path.basename(f)[8:-5]; P = json.load(open(f))
    S = {json.loads(l)['id']: json.loads(l)['verdict'].upper().startswith('CORRECT') for l in open(f'{d}/out_{m}.jsonl')}
    for i in P:
        k = 'orig' if i.endswith('#0') else 'regen'; t = tot.setdefault(k, [0, 0, 0])
        t[0] += 1; t[1] += P[i] and not S[i]; t[2] += S[i] and not P[i]
for k, (n, po, so) in tot.items(): print(k, 'rows', n, 'primary_only', po, 'second_only', so, 'disagree', po + so)
