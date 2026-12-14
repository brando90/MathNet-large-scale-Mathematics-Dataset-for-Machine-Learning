"""Study 06 (b): build swap_set.jsonl = same-template, digit-matched swaps of the originals, with certain reference answers, deterministically from the census data (no model output used).
For every usable generator: candidates are its regenerations (seeds 1..5000) that (1) have the same count of numbers and, position by position, the same integer-digit count as the original (the study-05 match),
(2) are not text-identical to the original, and (3) are the same TEMPLATE: question and reference answer equal the original's after masking numbers (-> '#'), every alphabetic run of at most 2 letters (-> '_'; this covers variable renames) and lowercasing.
The first K=10 candidates by seed are kept; a generator needs at least 2.
swap row  : the ORIGINAL question text with the candidate's numbers substituted position by position; reference = the candidate's reference (a real generator output for the same template, so the reference is that of the swapped numbers).
regen row : the candidate's own text (only when it differs from the swap, i.e. tier V; when the texts are equal the swap row is the regeneration, tier S).
Usage: python make_swap_set.py DATA_DIR OUT.jsonl"""
import gzip, json, os, re, sys, collections
NUM = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
K, MIN = 10, 2
def norm2(s):
    s = NUM.sub('#', str(s)); s = re.sub(r'(?<![A-Za-z])[A-Za-z]{1,2}(?![A-Za-z])', '_', s)
    return re.sub(r'\s+', ' ', s).strip().lower()
def profile(q):
    out = []
    for t in NUM.findall(q):
        t2 = t.lstrip('-'); out.append(len(t2.split('.')[0].lower().split('e')[0].lstrip('0') or '0'))
    return tuple(out)
D, OUT = sys.argv[1:3]
census = sorted(r['gen'] for r in json.load(open(os.path.join(D, 'census.json'))) if r.get('usable'))
n = collections.Counter(); gens = collections.defaultdict(set); rows_out = []
for g in census:
    p = os.path.join(D, g.replace('/', '__') + '.jsonl.gz')
    if not os.path.exists(p): continue
    rows = [json.loads(l) for l in gzip.open(p, 'rt')]
    o = [r for r in rows if r['kind'] == 'original'][0]; oq = str(o['question']); regs = sorted([r for r in rows if r['kind'] == 'regen'], key=lambda r: r['seed'])
    po = profile(oq); nq = norm2(oq); na = norm2(o['answer'])
    cand = [r for r in regs if profile(r['question']) == po and r['question'].strip() != oq.strip() and norm2(r['question']) == nq and norm2(r['answer']) == na][:K]
    if len(cand) < MIN: continue
    for r in cand:
        new = iter(NUM.findall(r['question'])); sq = NUM.sub(lambda m: next(new), oq)
        tier = 'S' if sq.strip() == r['question'].strip() else 'V'
        rows_out.append({'id': f"{g}#{r['seed']}#swap", 'gen': g, 'seed': r['seed'], 'kind': 'swap', 'tier': tier, 'question': sq, 'reference': str(r['answer'])})
        n[tier] += 1; gens[tier].add(g); gens['all'].add(g)
        if tier == 'V':
            rows_out.append({'id': f"{g}#{r['seed']}#regen", 'gen': g, 'seed': r['seed'], 'kind': 'regen_same_numbers', 'tier': tier, 'question': r['question'], 'reference': str(r['answer'])})
with open(OUT, 'w') as fh:
    for r in rows_out: fh.write(json.dumps(r, ensure_ascii=False) + '\n')
print('generators', len(gens['all']), 'swap rows tier S', n['S'], 'tier V', n['V'], 'generators with a tier-S swap', len(gens['S']), 'with a tier-V swap', len(gens['V']), 'total rows', len(rows_out))
