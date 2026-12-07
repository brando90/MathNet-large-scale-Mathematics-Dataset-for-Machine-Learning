"""Study 01 v2: one model answers every problem (temperature 0, one sample). Needs vllm (venv with vllm >= 0.17).
Usage: python solve.py --model Qwen/Qwen3-8B --problems P.jsonl --out O.jsonl --max_tokens 8192 [--tp 1] [--think]
"""
import argparse, json
from vllm import LLM, SamplingParams

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True); ap.add_argument('--problems', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--max_tokens', type=int, default=2048); ap.add_argument('--tp', type=int, default=1)
    ap.add_argument('--max_len', type=int, default=12288); ap.add_argument('--gpu_util', type=float, default=0.88)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.problems)]
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=a.max_len, gpu_memory_utilization=a.gpu_util, dtype='auto', trust_remote_code=True)
    tok = llm.get_tokenizer()
    PROMPT = "{q}\n\nSolve the problem. End with a line `Final answer: <answer>`."
    msgs = [[{'role': 'user', 'content': PROMPT.format(q=r['question'])}] for r in rows]
    texts = [tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True) for m in msgs]
    outs = llm.generate(texts, SamplingParams(temperature=0, max_tokens=a.max_tokens))
    with open(a.out, 'w') as fh:
        for r, o in zip(rows, outs):
            r = dict(r); r['model'] = a.model; r['response'] = o.outputs[0].text; r['finish'] = o.outputs[0].finish_reason
            fh.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('done', len(rows))


if __name__ == '__main__':
    main()
