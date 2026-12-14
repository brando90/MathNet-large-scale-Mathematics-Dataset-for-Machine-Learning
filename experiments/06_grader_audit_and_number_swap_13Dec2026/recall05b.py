"""Study 05 B: direct recall tests on question text. B1: mean token NLL and Min-K% (K=20%) of the question;
B2: prefix completion (first half of question tokens -> greedy 48 tokens; similarity to the true continuation).
Usage: python recall05.py --model M --problems P.jsonl --out O.jsonl [--lora DIR]"""
import argparse, json, difflib
from vllm import LLM, SamplingParams
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--model', required=True); ap.add_argument('--problems', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--lora', default=None); ap.add_argument('--gpu_util', type=float, default=0.85); ap.add_argument('--tp', type=int, default=1); ap.add_argument('--max_len', type=int, default=2048)
    a = ap.parse_args()
    rows = [json.loads(l) for l in open(a.problems)]
    kw = dict(enable_lora=True, max_lora_rank=16) if a.lora else {}
    llm = LLM(a.model, tensor_parallel_size=a.tp, max_model_len=a.max_len, gpu_memory_utilization=a.gpu_util, trust_remote_code=True, **kw)
    gkw = {}
    if a.lora:
        from vllm.lora.request import LoRARequest
        gkw['lora_request'] = LoRARequest('pc', 1, a.lora)
    tok = llm.get_tokenizer()
    ids = [tok(r['question'].strip(), add_special_tokens=False)['input_ids'] for r in rows]
    bos = tok.bos_token_id if tok.bos_token_id is not None else tok.eos_token_id
    outs = llm.generate([{'prompt_token_ids': [bos] + x} for x in ids], SamplingParams(temperature=0, max_tokens=1, prompt_logprobs=0), **gkw)
    for r, x, o in zip(rows, ids, outs):
        lps = []
        for t, d in zip(x, o.prompt_logprobs[1:]):
            lps.append(d[t].logprob)
        n = len(lps); k = max(1, int(round(0.2 * n)))
        r['n_tok'] = n; r['nll'] = -sum(lps) / n; r['mink20'] = -sum(sorted(lps)[:k]) / k
    half = [x[:len(x) // 2] for x in ids]
    outs = llm.generate([{'prompt_token_ids': [bos] + h} for h in half], SamplingParams(temperature=0, max_tokens=48), **gkw)
    for r, x, h, o in zip(rows, ids, half, outs):
        true = tok.decode(x[len(h):len(h) + 48]); gen = o.outputs[0].text
        r['cont_sim'] = difflib.SequenceMatcher(None, gen[:len(true)], true).ratio()
        g16 = list(o.outputs[0].token_ids[:16]); t16 = x[len(h):len(h) + 16]
        r['cont_em16'] = (g16[:len(t16)] == t16) and len(t16) > 0
    with open(a.out, 'w') as fh:
        for r in rows:
            r = dict(r); r['model'] = a.model + ('+lora' if a.lora else '')
            fh.write(json.dumps(r, ensure_ascii=False) + '\n')
    print('done', len(rows))
if __name__ == '__main__':
    main()
