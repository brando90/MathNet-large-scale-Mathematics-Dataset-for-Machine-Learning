"""Study 05: build number-profile-matched regenerations (pre-registered rule, see PROTOCOL.md).
Usage: python make_matched.py DATA_DIR REPO_CENSUS_JSON OUT.jsonl
Rule: a regeneration matches the original of its generator if its question has the same count of numbers,
and position by position the same count of integer digits (|x| < 10 -> 1 digit, 10-99 -> 2, ...).
Question text identical to the original is excluded. Per generator, the first K=10 matches by seed are kept
(seeds 1..5000 from the study-02 procedure). Generators with at least 3 matches enter the matched set.
Also writes, for comparison, the study-01 unmatched regenerations (seed % 10 == 0, first 10)."""
import gzip, json, os, re, sys
NUM_RE = re.compile(r'-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')
K, MIN = 10, 3

def profile(q):
    out = []
    for t in NUM_RE.findall(q):
        neg = t.startswith('-'); t2 = t.lstrip('-')
        dec = ('.' in t2) or ('e' in t2.lower())
        ip = t2.split('.')[0].lower().split('e')[0].lstrip('0') or '0'
        out.append(len(ip))  # integer-digit count only (sign and integer/decimal type are not matched)
    return tuple(out)

data_dir, census_path, out_path = sys.argv[1:4]
usable = sorted(r['gen'] for r in json.load(open(census_path)) if r.get('usable'))
n_gen = n_match = 0; stats = []
with open(out_path, 'w') as fh:
    for gid in usable:
        p = os.path.join(data_dir, gid.replace('/', '__') + '.jsonl.gz')
        if not os.path.exists(p):
            stats.append({'gen': gid, 'missing': True}); continue
        rows = [json.loads(l) for l in gzip.open(p, 'rt')]
        orig = [r for r in rows if r['kind'] == 'original'][0]
        regs = sorted([r for r in rows if r['kind'] == 'regen'], key=lambda r: r['seed'])
        po = profile(str(orig['question']))
        m = [r for r in regs if profile(r['question']) == po and r['question'].strip() != str(orig['question']).strip()][:K]
        um = [r for r in regs if r['seed'] % 10 == 0][:10]
        stats.append({'gen': gid, 'n_regens': len(regs), 'n_numbers_orig': len(po), 'n_matched': len(m)})
        if len(m) < MIN:
            continue
        n_gen += 1
        fh.write(json.dumps({'id': gid + '#0', 'gen': gid, 'seed': 0, 'kind': 'original', 'question': str(orig['question']), 'reference': str(orig['answer'])}, ensure_ascii=False) + '\n')
        for r in m:
            n_match += 1
            fh.write(json.dumps({'id': f"{gid}#{r['seed']}", 'gen': gid, 'seed': r['seed'], 'kind': 'matched', 'question': r['question'], 'reference': r['answer']}, ensure_ascii=False) + '\n')
        for r in um:
            fh.write(json.dumps({'id': f"{gid}#u{r['seed']}", 'gen': gid, 'seed': r['seed'], 'kind': 'unmatched', 'question': r['question'], 'reference': r['answer']}, ensure_ascii=False) + '\n')
json.dump(stats, open(out_path + '.stats.json', 'w'), indent=1)
print('usable', len(usable), 'missing', sum(1 for s in stats if s.get('missing')), 'generators_in_matched_set', n_gen, 'matched_regens', n_match)
