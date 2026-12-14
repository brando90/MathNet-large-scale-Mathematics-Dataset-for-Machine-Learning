"""Study 05 A/C: one model answers every problem (temperature 0, one sample), study-01 prompt.
Usage: python solve05.py --model M --problems P.jsonl --out O.jsonl [--think] [--lora DIR] [--tp 1] [--max_tokens 2048]"""
import argparse, json
from vllm import LLM, SamplingParams
PROMPT = "{q}\n\nSolve the problem. End with a line `Final answer: <answer>`."
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True); ap.add_argument('--problems', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--max_tokens', type=int, default=2048); ap.add_argument('--tp', type=int, default=1)
    ap.add_argument('--max_len', type=int, default=4096); ap.add_argument('--gpu_util', type=float, default=0.85)
    ap.add_argument('--think', action='store_true'); ap.add_argument('--lora', default=None)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.problems)]
    kw = dict(enable_lora=True, max_lora_rank=16) if a.lora else {}
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=a.max_len, gpu_memory_utilization=a.gpu_util, dtype='auto', trust_remote_code=True, **kw)
    tok = llm.get_tokenizer()
    texts = [tok.apply_chat_template([{'role': 'user', 'content': PROMPT.format(q=r['question'])}], tokenize=False, add_generation_prompt=True, enable_thinking=a.think) for r in rows]
    gkw = {}
    if a.lora:
        from vllm.lora.request import LoRARequest
        gkw['lora_request'] = LoRARequest('pc', 1, a.lora)
    outs = llm.generate(texts, SamplingParams(temperature=0, max_tokens=a.max_tokens), **gkw)
    with open(a.out, 'w') as fh:
        for r, o in zip(rows, outs):
            r = dict(r); r['model'] = a.model + ('+lora' if a.lora else ''); r['think'] = a.think
            r['response'] = o.outputs[0].text; r['finish'] = o.outputs[0].finish_reason
            fh.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('done', len(rows))
if __name__ == '__main__':
    main()
