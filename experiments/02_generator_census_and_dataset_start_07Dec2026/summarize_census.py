"""Study 02: turn census.json into census.md and manifest.json. Usage: python summarize_census.py census.json"""
import collections, json, sys
c = json.load(open(sys.argv[1]))
u = [r for r in c if r.get('usable')]
sub = lambda g: '/'.join(g.split('/')[:2]) if g.startswith('mathematics') or g.startswith('physics') else g
tab = collections.defaultdict(lambda: [0, 0])
for r in c:
    t = tab[sub(r['gen'])]; t[0] += 1; t[1] += bool(r.get('usable'))
L = ['# Generator census (study 02)', '', f'{len(u)} of {len(c)} generator modules are usable (original instance generated and at least 100 distinct regenerations).', '',
     '| Subject | Modules | Usable |', '| --- | ---: | ---: |']
for k in sorted(tab):
    L.append(f'| {k} | {tab[k][0]} | {tab[k][1]} |')
L += ['', f'| **Total** | {len(c)} | {len(u)} |', '', '## Modules that are not usable', '', '| Generator | Why |', '| --- | --- |']
for r in c:
    if not r.get('usable'):
        why = r.get('import_error') or (f"original failed: {r.get('last_error')}" if not r.get('original_ok') else f"only {r['regens_kept']} regenerations ({r.get('last_error')})")
        L.append(f"| {r['gen']} | {why[:160].replace('|', '/')} |")
open('census.md', 'w').write('\n'.join(L) + '\n')
json.dump({r['gen']: {'rows': r.get('rows'), 'sha256': r.get('sha256')} for r in c if r.get('sha256')}, open('manifest.json', 'w'), indent=1)
print(len(u), len(c))
