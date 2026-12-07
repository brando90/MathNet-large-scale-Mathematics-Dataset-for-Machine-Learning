"""Train and evaluate a character-level question->answer seq2seq model on the MathNet dataset (studies 03 and 04).

Models: gru2017 (the 2017 Keras model rebuilt in PyTorch), gru_attn (GRU with attention, cross-entropy),
tfm (encoder-decoder Transformer, pre-LN). Needs torch, rapidfuzz, numpy; data from experiments/02.
Example: python seq2seq.py --data DIR --model tfm --d_model 256 --layers 4 --scope all --n_train 1000 --steps 20000 --seed 0 --out runs/x
"""
import argparse, json, math, os, random, string, sys, time
import numpy as np
import torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common

PAD, BOS, EOS, UNK = 0, 1, 2, 3


class Vocab:
    def __init__(self, texts, lower=False):
        self.lower = lower
        chars = sorted({c for t in texts for c in (t.lower() if lower else t)})
        self.itos = ['<pad>', '<bos>', '<eos>', '<unk>'] + chars
        self.stoi = {c: i for i, c in enumerate(self.itos)}

    def enc(self, s):
        if self.lower:
            s = s.lower()
        return [self.stoi.get(c, UNK) for c in s]

    def dec(self, ids):
        out = []
        for i in ids:
            if i == EOS:
                break
            if i > UNK:
                out.append(self.itos[i])
        return ''.join(out)


def batches(pairs, bs, shuffle, rng):
    idx = list(range(len(pairs)))
    if shuffle:
        rng.shuffle(idx)
        # bucket by length inside chunks of 50 batches to cut padding
        chunks = [idx[i:i + bs * 50] for i in range(0, len(idx), bs * 50)]
        idx = [j for c in chunks for j in sorted(c, key=lambda k: len(pairs[k][0]))]
        bl = [idx[i:i + bs] for i in range(0, len(idx), bs)]
        rng.shuffle(bl)
    else:
        idx = sorted(idx, key=lambda k: len(pairs[k][0]))
        bl = [idx[i:i + bs] for i in range(0, len(idx), bs)]
    return bl


def pad(seqs, left=None):
    L = max(len(s) for s in seqs)
    return torch.tensor([s + [PAD] * (L - len(s)) for s in seqs], dtype=torch.long)


class TFM(nn.Module):
    def __init__(self, V, d, layers, heads, maxlen, drop):
        super().__init__()
        self.emb = nn.Embedding(V, d, padding_idx=PAD)
        self.pos = nn.Embedding(maxlen, d)
        self.enc = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, heads, 4 * d, drop, batch_first=True, norm_first=True), layers, norm=nn.LayerNorm(d))
        self.dec = nn.TransformerDecoder(nn.TransformerDecoderLayer(d, heads, 4 * d, drop, batch_first=True, norm_first=True), layers, norm=nn.LayerNorm(d))
        self.out = nn.Linear(d, V)
        self.d = d

    def embed(self, x):
        p = torch.arange(x.size(1), device=x.device)
        return self.emb(x) * math.sqrt(self.d) + self.pos(p)[None]

    def encode(self, src):
        m = src.eq(PAD)
        return self.enc(self.embed(src), src_key_padding_mask=m), m

    def decode(self, tgt_in, mem, mmask):
        L = tgt_in.size(1)
        causal = torch.triu(torch.ones(L, L, device=tgt_in.device, dtype=torch.bool), 1)
        h = self.dec(self.embed(tgt_in), mem, tgt_mask=causal, tgt_key_padding_mask=tgt_in.eq(PAD), memory_key_padding_mask=mmask)
        return self.out(h)

    def forward(self, src, tgt_in):
        mem, mm = self.encode(src)
        return self.decode(tgt_in, mem, mm)

    @torch.no_grad()
    def greedy(self, src, max_len):
        mem, mm = self.encode(src)
        ys = torch.full((src.size(0), 1), BOS, dtype=torch.long, device=src.device)
        done = torch.zeros(src.size(0), dtype=torch.bool, device=src.device)
        for _ in range(max_len):
            nxt = self.decode(ys, mem, mm)[:, -1].argmax(-1)
            nxt = torch.where(done, torch.full_like(nxt, PAD), nxt)
            ys = torch.cat([ys, nxt[:, None]], 1)
            done |= nxt.eq(EOS)
            if done.all():
                break
        return ys[:, 1:]


class GRUAttn(nn.Module):
    def __init__(self, V, d, layers, drop):
        super().__init__()
        self.emb = nn.Embedding(V, d, padding_idx=PAD)
        self.enc = nn.GRU(d, d, layers, batch_first=True, bidirectional=True, dropout=drop if layers > 1 else 0)
        self.bridge = nn.Linear(2 * d, d)
        self.demb = nn.Embedding(V, d, padding_idx=PAD)
        self.dec = nn.GRU(d, d, layers, batch_first=True, dropout=drop if layers > 1 else 0)
        self.q = nn.Linear(d, 2 * d)
        self.comb = nn.Linear(3 * d, d)
        self.out = nn.Linear(d, V)
        self.layers, self.d = layers, d

    def encode(self, src):
        m = src.eq(PAD)
        o, h = self.enc(self.emb(src))
        h0 = torch.tanh(self.bridge(torch.cat([h[-2], h[-1]], -1)))[None].repeat(self.layers, 1, 1).contiguous()
        return o, m, h0

    def attend(self, hd, o, m):
        sc = torch.bmm(self.q(hd), o.transpose(1, 2)).masked_fill(m[:, None], -1e9)
        ctx = torch.bmm(F.softmax(sc, -1), o)
        return self.out(torch.tanh(self.comb(torch.cat([hd, ctx], -1))))

    def forward(self, src, tgt_in):
        o, m, h0 = self.encode(src)
        hd, _ = self.dec(self.demb(tgt_in), h0)
        return self.attend(hd, o, m)

    @torch.no_grad()
    def greedy(self, src, max_len):
        o, m, h = self.encode(src)
        y = torch.full((src.size(0), 1), BOS, dtype=torch.long, device=src.device)
        outs, done = [], torch.zeros(src.size(0), dtype=torch.bool, device=src.device)
        for _ in range(max_len):
            hd, h = self.dec(self.demb(y), h)
            nxt = self.attend(hd, o, m)[:, -1].argmax(-1)
            nxt = torch.where(done, torch.full_like(nxt, PAD), nxt)
            outs.append(nxt); done |= nxt.eq(EOS); y = nxt[:, None]
            if done.all():
                break
        return torch.stack(outs, 1)


class GRU2017(nn.Module):
    """The 2017 Keras model: GRU(128) encoder to its last state, Dense(128, relu), RepeatVector(T), GRU(128) decoder,
    TimeDistributed linear layer to the one-hot alphabet, MSE loss, Adam, batch 128."""
    def __init__(self, V, T, hidden=128):
        super().__init__()
        self.V, self.T = V, T
        self.e = nn.GRU(V, hidden, batch_first=True)
        self.d1 = nn.Linear(hidden, hidden)
        self.dec = nn.GRU(hidden, hidden, batch_first=True)
        self.o = nn.Linear(hidden, V)

    def forward(self, x):
        _, h = self.e(x)
        v = F.relu(self.d1(h[-1]))[:, None].repeat(1, self.T, 1)
        o, _ = self.dec(v)
        return self.o(o)


# characters of the 2017 alphabet: digits, lowercase, '^' '$', punctuation, space
ALPHA = list(string.digits + string.ascii_lowercase + '^$' + string.punctuation + ' ')
A2I = {c: i for i, c in enumerate(ALPHA)}
T2017 = len(ALPHA) + 1  # 2017 code: MAX_INPUT_LEN = MAX_OUTPUT_LEN = CHAR_NUM + 1


def vec2017(s):
    s = '^' + s.lower()
    s = [A2I[c] for c in s if c in A2I][:T2017]
    s = s + [A2I['$']] * (T2017 - len(s))
    return s


def run_gru2017(args, sp, dev, rng):
    V = len(ALPHA)
    def tens(pairs):
        X = torch.tensor([vec2017(q) for _, q, _ in pairs]); Y = torch.tensor([vec2017(a) for _, _, a in pairs])
        return X, Y
    Xtr, Ytr = tens(sp['train']); Xva, Yva = tens(sp['val'])
    m = GRU2017(V, T2017).to(dev); opt = torch.optim.Adam(m.parameters())
    oh = lambda t: F.one_hot(t, V).float()
    log = []
    n = len(Xtr); t0 = time.time()
    for ep in range(args.epochs):
        perm = torch.randperm(n, generator=torch.Generator().manual_seed(args.seed * 1000 + ep))
        tot = 0
        for i in range(0, n, 128):
            b = perm[i:i + 128]
            x, y = oh(Xtr[b]).to(dev), oh(Ytr[b]).to(dev)
            loss = F.mse_loss(m(x), y); opt.zero_grad(); loss.backward(); opt.step(); tot += loss.item() * len(b)
        with torch.no_grad():
            vl = sum(F.mse_loss(m(oh(Xva[i:i + 512]).to(dev)), oh(Yva[i:i + 512]).to(dev)).item() * len(Xva[i:i + 512]) for i in range(0, len(Xva), 512)) / len(Xva)
        log.append({'epoch': ep + 1, 'train_mse': tot / n, 'val_mse': vl, 'sec': round(time.time() - t0)})
    def predict(pairs):
        outs = []
        for i in range(0, len(pairs), 512):
            x = oh(torch.tensor([vec2017(q) for _, q, _ in pairs[i:i + 512]])).to(dev)
            with torch.no_grad():
                ids = m(x).argmax(-1).cpu().tolist()
            for r in ids:  # the 2017 test code printed the argmax string without '^' and '$'
                outs.append(''.join(ALPHA[j] for j in r if ALPHA[j] not in '^$'))
        return outs
    # targets are what the 2017 pipeline could represent: lowercased, in-alphabet, truncated to the window
    def target17(a):
        s = '^' + a.lower(); s = [c for c in s if c in A2I][:T2017]
        return ''.join(c for c in s if c not in '^$')
    return log, predict, target17


def run_neural(args, sp, dev, rng):
    lower = False
    vocab = Vocab([q + a for _, q, a in sp['train']], lower)
    maxs, maxt = args.max_src, args.max_tgt
    def tens(pairs):
        return [(vocab.enc(q)[:maxs], vocab.enc(a)[:maxt - 1] + [EOS]) for _, q, a in pairs]
    tr = tens(sp['train']); va = tens(sp['val'])
    V = len(vocab.itos)
    if args.model == 'tfm':
        m = TFM(V, args.d_model, args.layers, args.heads, max(maxs, maxt) + 2, args.dropout)
    else:
        m = GRUAttn(V, args.d_model, args.layers, args.dropout)
    m.to(dev)
    nparams = sum(p.numel() for p in m.parameters())
    opt = torch.optim.AdamW(m.parameters(), lr=args.lr, betas=(0.9, 0.98), weight_decay=0.01)
    sched = lambda s: min(1, (s + 1) / args.warmup) * (0.5 * (1 + math.cos(math.pi * min(1, s / args.steps))) * 0.95 + 0.05)
    log = []; step = 0; t0 = time.time(); r = random.Random(args.seed)
    def val_loss():
        m.eval(); tot = 0; cnt = 0
        with torch.no_grad(), torch.autocast('cuda', dtype=torch.bfloat16):
            for bl in batches(va, 128, False, r):
                s = pad([va[i][0] for i in bl]).to(dev); t = pad([[BOS] + va[i][1] for i in bl]).to(dev)
                lg = m(s, t[:, :-1]); l = F.cross_entropy(lg.float().reshape(-1, lg.size(-1)), t[:, 1:].reshape(-1), ignore_index=PAD, reduction='sum')
                tot += l.item(); cnt += (t[:, 1:] != PAD).sum().item()
        m.train(); return tot / max(cnt, 1)
    m.train()
    while step < args.steps:
        for bl in batches(tr, args.bs, True, r):
            if step >= args.steps:
                break
            s = pad([tr[i][0] for i in bl]).to(dev); t = pad([[BOS] + tr[i][1] for i in bl]).to(dev)
            for g in opt.param_groups:
                g['lr'] = args.lr * sched(step)
            with torch.autocast('cuda', dtype=torch.bfloat16):
                lg = m(s, t[:, :-1])
            loss = F.cross_entropy(lg.float().reshape(-1, lg.size(-1)), t[:, 1:].reshape(-1), ignore_index=PAD)
            opt.zero_grad(set_to_none=True); loss.backward(); nn.utils.clip_grad_norm_(m.parameters(), 1.0); opt.step(); step += 1
            if step % args.log_every == 0 or step == args.steps:
                log.append({'step': step, 'train_loss': loss.item(), 'val_loss': val_loss() if step % (args.log_every * 5) == 0 or step == args.steps else None, 'sec': round(time.time() - t0)})
                print(json.dumps(log[-1]), flush=True)
    m.eval()
    def predict(pairs):
        enc = [vocab.enc(q)[:maxs] for _, q, _ in pairs]; order = sorted(range(len(enc)), key=lambda i: len(enc[i])); res = [None] * len(enc)
        cap = min(maxt, max(len(t) for _, t in tr) + 20)  # decode no longer than the longest training answer
        for i in range(0, len(order), 256):  # 512 ran out of memory when two runs share a GPU
            ids = order[i:i + 256]
            s = pad([enc[j] for j in ids]).to(dev)
            with torch.autocast('cuda', dtype=torch.bfloat16):
                out = m.greedy(s, cap).cpu().tolist()
            for j, o in zip(ids, out):
                res[j] = vocab.dec(o)
        return res
    return log, predict, (lambda a: a), nparams, vocab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--data', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--model', choices=['gru2017', 'gru_attn', 'tfm'], default='tfm')
    ap.add_argument('--scope', choices=['all', 'algebra'], default='all')
    ap.add_argument('--n_train', type=int, default=1000)  # training regenerations per training generator
    ap.add_argument('--d_model', type=int, default=256); ap.add_argument('--layers', type=int, default=4); ap.add_argument('--heads', type=int, default=8)
    ap.add_argument('--dropout', type=float, default=0.1); ap.add_argument('--lr', type=float, default=5e-4)
    ap.add_argument('--steps', type=int, default=20000); ap.add_argument('--warmup', type=int, default=1000)
    ap.add_argument('--bs', type=int, default=128); ap.add_argument('--epochs', type=int, default=50)
    ap.add_argument('--max_src', type=int, default=1024); ap.add_argument('--max_tgt', type=int, default=1024)
    ap.add_argument('--log_every', type=int, default=200); ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--orig_repeat', type=int, default=0)  # copies of each training generator's original instance added to training (contamination contrast)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    torch.manual_seed(args.seed); np.random.seed(args.seed); random.seed(args.seed)
    dev = 'cuda'
    data = common.load(args.data, args.scope)
    sp = common.make_splits(data, args.n_train)
    if args.orig_repeat:
        sp['train'] += sp['B_orig_seen_gen'] * args.orig_repeat
    sizes = {k: len(v) for k, v in sp.items()}
    print('sizes', sizes, flush=True)
    rng = random.Random(args.seed)
    t0 = time.time()
    if args.model == 'gru2017':
        log, predict, tgt_map = run_gru2017(args, sp, dev, rng); nparams = None; trunc = None
    else:
        log, predict, tgt_map, nparams, vocab = run_neural(args, sp, dev, rng)
    res = {'args': vars(args), 'sizes': sizes, 'n_params': nparams, 'train_sec': round(time.time() - t0), 'log': log, 'conditions': {}}
    for k in ['A_regen_seen_gen', 'B_orig_seen_gen', 'C_regen_heldout_gen', 'D_orig_heldout_gen']:
        pairs = sp[k]
        if not pairs:
            continue
        preds = predict(pairs)
        targets = [tgt_map(a) for _, _, a in pairs]
        rows = common.score(preds, targets)
        res['conditions'][k] = {'n': len(pairs), 'mean': {m: float(np.nanmean([r[m] for r in rows])) for m in rows[0]},
                                 'per_gen': {}, 'examples': [{'gen': g, 'q': q[:300], 'pred': p[:300], 'target': t[:300]} for (g, q, _), p, t in list(zip(pairs, preds, targets))[:25]]}
        for (g, _, _), r, p, t in zip(pairs, rows, preds, targets):
            d = res['conditions'][k]['per_gen'].setdefault(g, {'n': 0, 'em': 0.0, 'skeleton': 0.0})
            d['n'] += 1; d['em'] += r['em']; d['skeleton'] += r['skeleton']
        print(k, res['conditions'][k]['n'], res['conditions'][k]['mean'], flush=True)
    json.dump(res, open(os.path.join(args.out, 'results.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
