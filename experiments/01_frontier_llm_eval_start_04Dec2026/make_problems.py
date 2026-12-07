"""Study 01 v2: pick the problems (see PROTOCOL_v2_07Dec2026.md). Usage: python make_problems.py DATA_DIR OUT.jsonl"""
import gzip, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_char_seq2seq_transformer_reproduction_start_07Dec2026'))
import common

data = common.load(sys.argv[1], 'all')
n = 0
with open(sys.argv[2], 'w') as fh:
    for gid, d in sorted(data.items()):
        rows = []
        if d['original']:
            rows.append((0, 'original') + d['original'])
        rows += [(s, 'regen', q, a) for s, q, a in d['regens'] if s % 10 == 0][:10]
        for s, kind, q, a in rows:
            fh.write(json.dumps({'id': f'{gid}#{s}', 'gen': gid, 'seed': s, 'kind': kind, 'question': q, 'reference': a}, ensure_ascii=False) + '\n'); n += 1
print('problems', n)
