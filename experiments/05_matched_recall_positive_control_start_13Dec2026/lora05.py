"""Study 05 C (positive control): LoRA fine-tune on the 98 original question -> 'Final answer: <reference>' pairs, loss on all tokens.
Usage: python lora05.py --model Qwen/Qwen3-4B --data orig98.jsonl --out DIR"""
import argparse, json, torch, random
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import LoraConfig, get_peft_model
PROMPT = "{q}\n\nSolve the problem. End with a line `Final answer: <answer>`."
ap = argparse.ArgumentParser(); ap.add_argument('--model', required=True); ap.add_argument('--data', required=True); ap.add_argument('--out', required=True)
ap.add_argument('--epochs', type=int, default=10); ap.add_argument('--lr', type=float, default=2e-4); ap.add_argument('--bs', type=int, default=8)
a = ap.parse_args()
torch.manual_seed(0); random.seed(0)
torch.backends.cudnn.enabled = False; torch.backends.cuda.enable_cudnn_sdp(False)  # cuDNN sublibrary fails to load in this venv (13 Dec run)
tok = AutoTokenizer.from_pretrained(a.model)
model = AutoModelForCausalLM.from_pretrained(a.model, torch_dtype=torch.bfloat16).cuda()
model.gradient_checkpointing_enable(); model.enable_input_require_grads()
model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.0, target_modules=['q_proj','k_proj','v_proj','o_proj','gate_proj','up_proj','down_proj'], task_type='CAUSAL_LM'))
rows = [json.loads(l) for l in open(a.data)]
texts = [tok.apply_chat_template([{'role':'user','content':PROMPT.format(q=r['question'])},{'role':'assistant','content':'Final answer: ' + r['reference']}], tokenize=False, enable_thinking=False) for r in rows]
enc = [tok(t, add_special_tokens=False, truncation=True, max_length=768)['input_ids'] for t in texts]
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=a.lr)
model.train(); step = 0
for ep in range(a.epochs):
    order = list(range(len(enc))); random.shuffle(order); tot = 0.0; nb = 0
    for i in range(0, len(order), a.bs):
        b = [enc[j] for j in order[i:i+a.bs]]; L = max(len(x) for x in b)
        ids = torch.full((len(b), L), tok.pad_token_id or 0); lab = torch.full((len(b), L), -100); att = torch.zeros((len(b), L), dtype=torch.long)
        for k, x in enumerate(b):
            ids[k,:len(x)] = torch.tensor(x); lab[k,:len(x)] = torch.tensor(x); att[k,:len(x)] = 1
        loss = model(input_ids=ids.cuda(), attention_mask=att.cuda(), labels=lab.cuda()).loss
        loss.backward(); opt.step(); opt.zero_grad(); tot += loss.item(); nb += 1; step += 1
    print(f'epoch {ep+1} mean loss {tot/nb:.4f}', flush=True)
model.save_pretrained(a.out); tok.save_pretrained(a.out)
print('saved', a.out, 'steps', step)
