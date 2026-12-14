"""Study 06: grade solved files with an LLM judge, same prompt as study 05 (grade.JUDGE). One model load for many files.
Usage: python grade_multi.py --judge M --tag j2 --pair IN1:OUT1 --pair IN2:OUT2 ... [--full]
Each IN is a jsonl with fields id, question, reference, response, finish (final / auto_ok are computed when missing). OUT gets, per row, id, kind, <tag>_ok, <tag>_text (and with --full every field of the row plus final and auto_ok).
Rows with no extracted final answer are not sent to the judge and get <tag>_ok = False (as in study 05)."""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grade
ap = argparse.ArgumentParser()
ap.add_argument('--judge', required=True); ap.add_argument('--tag', required=True); ap.add_argument('--pair', action='append', required=True)
ap.add_argument('--max_tokens', type=int, default=8); ap.add_argument('--gpu_util', type=float, default=0.88); ap.add_argument('--tp', type=int, default=1); ap.add_argument('--full', action='store_true')
a = ap.parse_args()
from vllm import LLM, SamplingParams
llm = LLM(a.judge, max_model_len=8192, tensor_parallel_size=a.tp, gpu_memory_utilization=a.gpu_util, trust_remote_code=True)
tok = llm.get_tokenizer()
for pr in a.pair:
    inp, out = pr.split(':')
    rows = [json.loads(l) for l in open(inp)]
    for r in rows:
        if 'final' not in r: r['final'] = grade.final_line(r['response'], r.get('finish', 'stop'))
        if 'auto_ok' not in r: r['auto_ok'] = grade.auto_ok(r['final'], r['reference'])
    todo = [r for r in rows if r['final'] is not None]
    prompts = [tok.apply_chat_template([{'role': 'user', 'content': grade.JUDGE.format(q=r['question'][:3000], r=str(r['reference'])[:1500], f=r['final'])}], tokenize=False, add_generation_prompt=True, enable_thinking=False) for r in todo]
    outs = llm.generate(prompts, SamplingParams(temperature=0, max_tokens=a.max_tokens))
    for r in rows: r[a.tag + '_ok'] = False; r[a.tag + '_text'] = ''
    for r, o in zip(todo, outs):
        t = o.outputs[0].text.strip(); r[a.tag + '_text'] = t[:300]; T = t.upper()
        if re.match(r'^\W*(?:IN)?CORRECT', T): ok = bool(re.match(r'^\W*CORRECT', T)); r[a.tag + '_parse'] = 'first'
        else:  # a verbose answer (study 06 amendment A1, J2 only): the LAST standalone verdict word decides; none -> incorrect
            ms = re.findall(r'\b(INCORRECT|CORRECT)\b', T); ok = bool(ms) and ms[-1] == 'CORRECT'; r[a.tag + '_parse'] = 'last' if ms else 'none'
        r[a.tag + '_ok'] = ok
    with open(out, 'w') as fh:
        for r in rows:
            d = r if a.full else {k: r[k] for k in ('id', 'kind', a.tag + '_ok', a.tag + '_text', a.tag + '_parse') if k in r}
            fh.write(json.dumps(d, ensure_ascii=False) + '\n')
    print('graded', inp, len(rows), 'sent', len(todo), 'correct', sum(r[a.tag + '_ok'] for r in rows), flush=True)
