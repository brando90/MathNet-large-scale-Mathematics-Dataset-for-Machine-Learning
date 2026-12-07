"""Build second-grader samples for study 01 v2.1: 100 random answered rows per model (seed 0) with the extracted final answer and the tail of the visible response.
Usage: python make_samples.py GRADED_DIR OUT_DIR"""
import json, random, glob, os, sys
G, O = sys.argv[1], sys.argv[2]
os.makedirs(O, exist_ok=True)
for f in sorted(glob.glob(G + '/*.jsonl')):
    name = os.path.basename(f)[:-6]
    rows = [json.loads(l) for l in open(f)]
    rows = [r for r in rows if r['final'] is not None]
    random.Random(0).shuffle(rows)
    s = rows[:100]
    with open(f'{O}/sample_{name}.jsonl', 'w') as fh:
        for r in s:
            vis = r['response'].rsplit('</think>', 1)[-1]
            fh.write(json.dumps({'id': r['id'], 'question': r['question'][:3000], 'reference': r['reference'][:1500], 'final': r['final'], 'response_tail': vis[-1200:]}, ensure_ascii=False) + '\n')
    json.dump({r['id']: bool(r['judge_ok']) for r in s}, open(f'{O}/primary_{name}.json', 'w'))
    print(name, len(rows), len(s), sum(r['judge_ok'] for r in s))
