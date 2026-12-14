"""Study 05 addendum: number-swapped originals. For each matched regeneration, the ORIGINAL question text with its numbers
replaced, position by position, by that regeneration's numbers (same count and digit counts by construction of the match).
Wording, names and symbols stay those of the original, so a likelihood difference between an original and its swaps comes
from the specific numbers only. Usage: python make_swapped.py matched.jsonl swapped.jsonl"""
import json, re, sys
NUM_RE = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
rows = [json.loads(l) for l in open(sys.argv[1])]
orig = {r['gen']: r for r in rows if r['kind'] == 'original'}
n = 0
with open(sys.argv[2], 'w') as fh:
    for g, o in orig.items():
        fh.write(json.dumps(dict(o), ensure_ascii=False) + '\n')
        for r in rows:
            if r['gen'] != g or r['kind'] != 'matched': continue
            new = iter(NUM_RE.findall(r['question']))
            q = NUM_RE.sub(lambda m: next(new), o['question'])
            if q == o['question']: continue
            fh.write(json.dumps({'id': r['id'] + '#swap', 'gen': g, 'seed': r['seed'], 'kind': 'matched', 'question': q, 'reference': ''}, ensure_ascii=False) + '\n'); n += 1
print('swapped', n, 'generators', len(orig))
