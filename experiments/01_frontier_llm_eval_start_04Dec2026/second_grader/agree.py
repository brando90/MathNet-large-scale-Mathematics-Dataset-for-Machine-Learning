"""Agreement of the primary grader (Qwen3-32B) with the second grader (Codex gpt-6-astra ultra) on 100 answered rows per model (v2.1).
Usage: python agree.py QA_DIR OUT.json   (QA_DIR has primary_<m>.json and out_<m>.jsonl)"""
import json, sys, glob, os
d, out = sys.argv[1], sys.argv[2]; R = {}
for f in sorted(glob.glob(d + '/primary_*.json')):
    m = os.path.basename(f)[8:-5]; P = json.load(open(f))
    S = {json.loads(l)['id']: json.loads(l)['verdict'].upper().startswith('CORRECT') for l in open(f'{d}/out_{m}.jsonl')}
    ids = sorted(P); assert set(ids) == set(S), m
    a = sum(P[i] == S[i] for i in ids); pa = sum(P[i] for i in ids) / len(ids); pb = sum(S[i] for i in ids) / len(ids)
    pe = pa * pb + (1 - pa) * (1 - pb); k = (a / len(ids) - pe) / (1 - pe) if pe < 1 else 1.0
    R[m] = {'n': len(ids), 'agree': a, 'primary_correct': sum(P[i] for i in ids), 'second_correct': sum(S[i] for i in ids), 'kappa': k,
            'primary_only': sum(P[i] and not S[i] for i in ids), 'second_only': sum(S[i] and not P[i] for i in ids)}
    print(m, R[m])
json.dump(R, open(out, 'w'), indent=1)
