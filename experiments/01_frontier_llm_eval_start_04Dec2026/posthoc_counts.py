"""Study 01 v2.1: counts behind the two post-hoc gap columns (pooled over generators that have both an original and a regeneration).
Answered-and-paired: rows with a final-answer extract. Number-threshold (T = 10): questions whose numbers are all at most 10 in absolute value.
Usage: python posthoc_counts.py GRADED_DIR OUT_PREFIX   (writes OUT_PREFIX.md and OUT_PREFIX.json)"""
import collections, glob, json, os, re, sys
NUM = re.compile(r'-?\d+(?:\.\d+)?')
maxabs = lambda q: max([abs(float(x)) for x in NUM.findall(q)] or [0.0])


def paired(rows):
    by = collections.defaultdict(lambda: [0, 0, 0, 0])
    for r in rows:
        b = by[r['gen']]
        if r['kind'] == 'original':
            b[0] += r['judge_ok']; b[1] += 1
        else:
            b[2] += r['judge_ok']; b[3] += 1
    G = [v for v in by.values() if v[1] > 0 and v[3] > 0]
    return {'orig': [sum(v[0] for v in G), sum(v[1] for v in G)], 'regen': [sum(v[2] for v in G), sum(v[3] for v in G)], 'generators': len(G)}


J = {}; L = ['| Model | Subset | Original k/n | Regenerations k/n | Generators |', '| --- | --- | --- | --- | ---: |']
for f in sorted(glob.glob(sys.argv[1] + '/*.jsonl')):
    R = [json.loads(l) for l in open(f)]; m = R[0]['model']
    J[m] = {'answered': paired([r for r in R if r['final'] is not None]), 'size10': paired([r for r in R if maxabs(r['question']) <= 10])}
    for k, lab in (('answered', 'answered and paired'), ('size10', 'numbers at most 10')):
        p = J[m][k]; L.append(f"| {m} | {lab} | {p['orig'][0]}/{p['orig'][1]} | {p['regen'][0]}/{p['regen'][1]} | {p['generators']} |")
json.dump(J, open(sys.argv[2] + '.json', 'w'), indent=1); open(sys.argv[2] + '.md', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
