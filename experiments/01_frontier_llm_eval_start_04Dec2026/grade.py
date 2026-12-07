"""Study 01 v2.1 grading (v2.0 took the text after the FIRST `Final answer:` in the response, first line only, which for thinking models was usually a quote of the prompt inside the thinking, and ignored </think>; see results.md). Step 1 (CPU): extract the final-answer line and the automatic number check.
Step 2 (GPU, vllm): the primary judge, Qwen/Qwen3-32B at temperature 0.
Usage: python grade.py --inp SOLVED.jsonl --out GRADED.jsonl [--judge Qwen/Qwen3-32B]
"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '03_char_seq2seq_transformer_reproduction_start_07Dec2026'))
import common

FA = re.compile(r'final answer\s*:?\**\s*:?', re.I)


PLACEHOLDER = re.compile(r'^[\W_]*(?:<\s*answer\s*>)?[\W_]*$', re.I)


def final_line(resp, finish='stop'):
    """v2.1 rule (7 Dec 2026): the text after the last `Final answer:` of the visible answer (to the first blank line, at most 600 characters).
    Thinking models: only text after the last </think> counts; a response cut at the token limit before </think> has no answer
    (a `Final answer:` inside the thinking is the model quoting the prompt). A line with no content (for example `<answer>`) is no answer."""
    if '</think>' in resp:
        resp = resp.rsplit('</think>', 1)[1]
    elif finish == 'length':
        return None
    m = list(FA.finditer(resp))
    if not m:
        return None
    rest = resp[m[-1].end():].strip().lstrip('*').strip()
    line = rest.split('\n\n')[0].strip()[:600]
    return None if PLACEHOLDER.match(line) else line


def auto_ok(fin, ref):
    """Every number of the reference appears, within 1%, among the numbers of the final line."""
    if fin is None:
        return False
    rn = [float(x) for x in common.nums(ref)]
    fn = [float(x) for x in common.nums(fin)]
    if not rn:
        return None
    return all(any(abs(x - y) <= 0.01 * abs(y) + 1e-9 for x in fn) for y in rn)


JUDGE = """You grade a final answer against a reference answer.

Question:
{q}

Reference answer (computed by the problem generator):
{r}

Model's final answer:
{f}

Is the model's final answer mathematically equal to the reference result? Numbers match if within 1% relative error; equivalent symbolic forms are equal; ignore units, wording and sentence form. Reply with exactly one word: CORRECT or INCORRECT."""

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--inp', required=True); ap.add_argument('--out', required=True); ap.add_argument('--judge', default='Qwen/Qwen3-32B'); ap.add_argument('--gpu_util', type=float, default=0.88); ap.add_argument('--tp', type=int, default=1)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.inp)]
    for r in rows:
        r['final'] = final_line(r['response'], r.get('finish', 'stop')); r['auto_ok'] = auto_ok(r['final'], r['reference'])
    todo = [r for r in rows if r['final'] is not None]
    from vllm import LLM, SamplingParams
    llm = LLM(a.judge, max_model_len=8192, tensor_parallel_size=a.tp, gpu_memory_utilization=a.gpu_util, trust_remote_code=True)
    tok = llm.get_tokenizer()
    prompts = [tok.apply_chat_template([{'role': 'user', 'content': JUDGE.format(q=r['question'][:3000], r=r['reference'][:1500], f=r['final'])}], tokenize=False, add_generation_prompt=True, enable_thinking=False) for r in todo]
    outs = llm.generate(prompts, SamplingParams(temperature=0, max_tokens=8))
    for r, o in zip(todo, outs):
        t = o.outputs[0].text.strip().upper()
        r['judge_text'] = t; r['judge_ok'] = t.startswith('CORRECT')
    for r in rows:
        r.setdefault('judge_ok', False)
    with open(a.out, 'w') as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('graded', len(rows), 'with final line', len(todo))
