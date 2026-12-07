"""Cut-at-token-limit and final-line rates for originals versus regenerations (post hoc; study 01 v2.1).
Usage: python truncation_by_kind.py GRADED_DIR OUT.md"""
import glob, json, sys
L = ['| Model | Cut, originals | Cut, regenerations | Final line, originals | Final line, regenerations |', '| --- | ---: | ---: | ---: | ---: |']
for f in sorted(glob.glob(sys.argv[1] + '/*.jsonl')):
    R = [json.loads(l) for l in open(f)]; o = [r for r in R if r['kind'] == 'original']; g = [r for r in R if r['kind'] == 'regen']
    c = lambda X: f"{sum(r['finish'] == 'length' for r in X)}/{len(X)}"; a = lambda X: f"{sum(r['final'] is not None for r in X)}/{len(X)}"
    L.append(f"| {R[0]['model']} | {c(o)} | {c(g)} | {a(o)} | {a(g)} |")
open(sys.argv[2], 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
