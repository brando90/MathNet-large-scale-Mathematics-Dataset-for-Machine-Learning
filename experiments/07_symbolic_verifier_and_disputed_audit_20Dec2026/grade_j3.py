"""Exp 07: 3rd independent open judge (Mistral-Small-24B-Instruct-2501) on all Exp 05 rows.
Uses the exact same JUDGE prompt as Exp 05/06 (grade.JUDGE).
"""
import argparse, json, os, re, sys, time

JUDGE = """You grade a final answer against a reference answer.

Question:
{q}

Reference answer (computed by the problem generator):
{r}

Model's final answer:
{f}

Is the model's final answer mathematically equal to the reference result? Numbers match if within 1% relative error; equivalent symbolic forms are equal; ignore units, wording and sentence form. Reply with exactly one word: CORRECT or INCORRECT."""

def parse_verdict(text: str):
    t = text.strip()
    T = t.upper()
    if re.match(r'^\W*(?:IN)?CORRECT', T):
        return bool(re.match(r'^\W*CORRECT', T)), 'first'
    ms = re.findall(r'\b(INCORRECT|CORRECT)\b', T)
    if ms:
        return (ms[-1] == 'CORRECT'), 'last'
    return False, 'none'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--judge', default='mistralai/Mistral-Small-24B-Instruct-2501')
    ap.add_argument('--tag', default='j3')
    ap.add_argument('--pair', action='append', required=True, help='IN1[,IN2]:OUT')
    ap.add_argument('--max_tokens', type=int, default=16)
    ap.add_argument('--gpu_util', type=float, default=0.88)
    ap.add_argument('--tp', type=int, default=4)
    ap.add_argument('--max_model_len', type=int, default=4096)
    a = ap.parse_args()

    t0 = time.time()
    from vllm import LLM, SamplingParams
    llm = LLM(
        a.judge,
        max_model_len=a.max_model_len,
        tensor_parallel_size=a.tp,
        gpu_memory_utilization=a.gpu_util,
        dtype='bfloat16',
        trust_remote_code=True,
    )
    tok = llm.get_tokenizer()
    print(f"[J3] Model {a.judge} loaded in {time.time()-t0:.1f}s", flush=True)

    sp = SamplingParams(temperature=0.0, max_tokens=a.max_tokens)
    for pr in a.pair:
        inps_str, out_path = pr.split(':')
        inps = inps_str.split(',')
        rows = []
        for p in inps:
            with open(p) as fh:
                rows.extend(json.loads(l) for l in fh)
        todo = [r for r in rows if r.get('final') is not None]
        prompts = []
        for r in todo:
            msg = [{'role': 'user', 'content': JUDGE.format(
                q=str(r['question'])[:3000],
                r=str(r['reference'])[:1500],
                f=str(r['final'])[:600],
            )}]
            try:
                p_str = tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)
            except Exception:
                p_str = f"<s>[INST] {msg[0]['content']} [/INST]"
            prompts.append(p_str)

        t1 = time.time()
        outs = llm.generate(prompts, sp)
        print(f"[J3] Generated {len(outs)} verdicts for {out_path} in {time.time()-t1:.1f}s", flush=True)

        for r in rows:
            r[a.tag + '_ok'] = False
            r[a.tag + '_text'] = ''
            r[a.tag + '_parse'] = 'no_final'
        for r, o in zip(todo, outs):
            txt = o.outputs[0].text.strip()
            ok, pmode = parse_verdict(txt)
            r[a.tag + '_ok'] = ok
            r[a.tag + '_text'] = txt[:300]
            r[a.tag + '_parse'] = pmode

        with open(out_path, 'w') as fh:
            for r in rows:
                d = {
                    'id': r['id'],
                    'kind': r['kind'],
                    a.tag + '_ok': r[a.tag + '_ok'],
                    a.tag + '_text': r[a.tag + '_text'],
                    a.tag + '_parse': r[a.tag + '_parse'],
                }
                fh.write(json.dumps(d, ensure_ascii=False) + '\n')
        n_ok = sum(r[a.tag + '_ok'] for r in rows)
        n_first = sum(r[a.tag + '_parse'] == 'first' for r in rows)
        n_last = sum(r[a.tag + '_parse'] == 'last' for r in rows)
        n_none = sum(r[a.tag + '_parse'] == 'none' for r in rows)
        print(f"[J3] Saved {out_path}: total={len(rows)}, sent={len(todo)}, ok={n_ok}, parse=(first={n_first}, last={n_last}, none={n_none})", flush=True)

if __name__ == '__main__':
    main()
