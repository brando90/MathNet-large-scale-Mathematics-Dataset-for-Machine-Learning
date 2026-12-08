"""Write tables.tex for the paper from the committed numbers files. Usage: python make_tables.py
Reads ../experiments/03_*/numbers.json (studies 03, 04) and ../experiments/01_*/numbers.json (study 01 v2)."""
import glob, json

N = json.load(open(glob.glob('../experiments/03_*/numbers.json')[0]))
p = lambda s: f"{100*s['mean']:.1f} [{100*s['lo']:.1f}, {100*s['hi']:.1f}]"
q = lambda x: f"{100*x:.1f}"
names = [('copy', 'Copy the question'), ('lookup', 'Skeleton lookup'), ('g17_alg', '2017 GRU, algebra'), ('g17_all', '2017 GRU, all'), ('ga', 'GRU + attention'), ('tsmall', 'T-small'), ('tbase', 'T-base')]
L = [r'\begin{table*}[t]', r'\caption{Character-level models on MathNet, mean over three seeds (single run for the two baselines). Exact match (EM) and skeleton match (Skel.) in percent with 95\% bootstrap intervals over generators; within-1\% and number-position accuracy are means. A: regenerations of seen generators ($n=4{,}050$ per run); B: original problems of seen generators ($n=81$); C: regenerations of held-out generators ($n=850$). Held-out originals (D, $n=17$) have zero exact match and zero skeleton match for every model (the GRU with attention has nonzero within-1\% match on D, 3.9\%). The algebra-only 2017 GRU row has $n=350/7/50/1$ for A/B/C/D and uses seven seen and one held-out generator. For the 2017 GRU rows all metrics are computed on the transformed target (lowercased, alphabet-restricted, 72 positions); other rows use the full answer, so the rows do not isolate architecture. The protocol specified only skeleton match for the skeleton lookup; its other columns are additional analyses. Source: experiments/03\_char\_seq2seq\_transformer\_reproduction\_start\_07Dec2026.}', r'\label{tab:main}', r'\centering\small',
     r'\begin{tabular}{lcccccc}', r'\toprule', r'Model & EM (A) & Skel. (A) & Within 1\% (A) & Num. pos. (A) & EM (B) & EM, Skel. (C) \\', r'\midrule']
for k, lab in names:
    a = N[k]['A_regen_seen_gen']; b = N[k]['B_orig_seen_gen']; c = N[k]['C_regen_heldout_gen']
    L.append(f"{lab} & {p(a['em'])} & {p(a['skeleton'])} & {q(a['close1pct'])} & {q(a['num_pos_acc'])} & {p(b['em'])} & {q(c['em']['mean'])}, {q(c['skeleton']['mean'])} \\\\")
L += [r'\bottomrule', r'\end{tabular}', r'\end{table*}']
open('tables.tex', 'w').write('\n'.join(L) + '\n')

# scaling table (04a) and contrast (04c)
S = [r'\begin{table}[t]', r'\caption{Exact match (\%) of T-small on regenerations of seen generators (A) against the number of training regenerations per generator (3 seeds, 95\% interval over generators), and width (T-small). The row ``about 800 (all)\textquoteright\textquoteright{} is the width-256 default, a three-seed mean; widths 128 and 512 use seed 0 only, so the width comparison mixes one and three seeds (width 256, seed 0: 0.8). Source: experiments/04\_scaling\_and\_original\_contrast\_start\_07Dec2026.}', r'\label{tab:scaling}', r'\centering\small', r'\begin{tabular}{lc}', r'\toprule', r'Setting & EM (A) \\', r'\midrule']
for k, lab in [('s04_n10', '10 per generator'), ('s04_n30', '30'), ('s04_n100', '100'), ('s04_n300', '300'), ('tsmall', 'about 800 (all)'), ('s04_w128', 'width 128 (all data)'), ('s04_w512', 'width 512 (all data)')]:
    S.append(f"{lab} & {p(N[k]['A_regen_seen_gen']['em'])} \\\\")
S += [r'\bottomrule', r'\end{tabular}', r'\end{table}']
open('tables.tex', 'a').write('\n'.join(S) + '\n')

C = [r'\begin{table}[t]', r'\caption{Contamination contrast. Copies of each seen generator\textquoteright s original problem added to the training set; exact match (\%) on the original (B, trained on when copies $>0$) and on regenerations (A). 3 seeds, 95\% interval over generators. Source: experiments/04\_scaling\_and\_original\_contrast\_start\_07Dec2026.}', r'\label{tab:contrast}', r'\centering\small', r'\begin{tabular}{lcc}', r'\toprule', r'Copies & EM on original (B) & EM on regenerations (A) \\', r'\midrule']
for k, lab in [('tsmall', '0'), ('s04_orig1', '1'), ('s04_orig20', '20'), ('s04_orig100', '100')]:
    C.append(f"{lab} & {p(N[k]['B_orig_seen_gen']['em'])} & {p(N[k]['A_regen_seen_gen']['em'])} \\\\")
C += [r'\bottomrule', r'\end{tabular}', r'\end{table}']
open('tables.tex', 'a').write('\n'.join(C) + '\n')

# study 01 v2 (own file, input in the language-model section)
f = glob.glob('../experiments/01_*/numbers.json')
if f:
    E = json.load(open(f[0])); m = lambda t: f"{100*t[0]:.1f} [{100*t[1]:.1f}, {100*t[2]:.1f}]"
    T = [r'\begin{table*}[t]', r'\caption{Open-weight models answering MathNet problems (temperature 0, one sample, run offline). Accuracy in percent by a Qwen3-32B judge, with Wilson 95\% intervals; gap is original minus regeneration in points with a generator-level bootstrap interval. Models were stopped at 8,192 tokens (Llama-3.1-8B-Instruct: 2,048); Extract: responses with a usable final-answer extract; Cut: answers stopped at the limit (both out of 1,078). Scores measure agreement with the generated reference answers. Source: experiments/01\_frontier\_llm\_eval\_start\_04Dec2026.}', r'\label{tab:llm}', r'\centering\footnotesize', r'\begin{tabular}{lccccc}', r'\toprule', r'Model & Original ($n=98$) & Regenerations ($n=980$) & Gap & Extract & Cut \\', r'\midrule']
    for k, r in E.items():
        T.append(f"{k.split('/')[-1]} & {m(r['orig'])} & {m(r['regen'])} & {m(r['gap'])} & {r['with_final_line']} & {r['truncated']} \\\\")
    T += [r'\bottomrule', r'\end{tabular}', r'\end{table*}']
    P = glob.glob('../experiments/01_*/posthoc.json')
    if P:
        H = json.load(open(P[0]))
        T += [r'\begin{table}[t]', r'\caption{Post-hoc number-threshold subset analysis: original versus regenerations whose question numbers are all at most 10 in absolute value (30 originals, 251 regenerations, 30 generators). Gap in points with 95\% bootstrap interval over generators, and the gap among questions answered in both conditions (restricted to generators answered in both conditions; denominators as correct/answered, originals then regenerations: gpt-oss-120b 74/98 and 629/973; Llama-3.1-8B-Instruct 33/82 and 196/725; Qwen3.6-27B 25/27 and 163/176; Qwen3-14B 46/59 and 311/419; Qwen3-8B 35/44 and 213/300). Source: experiments/01\_frontier\_llm\_eval\_start\_04Dec2026, posthoc\_counts.md.}', r'\label{tab:llmsize}', r'\centering\footnotesize\setlength{\tabcolsep}{3pt}', r'\begin{tabular}{lcc}', r'\toprule', r'Model & Gap, nums $\le 10$ & Gap, answered \\', r'\midrule']
        for k in E:
            h = H[k]; T.append(f"{k.split('/')[-1]} & {m(h['size']['10']['gap'])} & {m(h['answered_gap']) if h['answered_gap'] else 'n/a'} \\\\")
        T += [r'\bottomrule', r'\end{tabular}', r'\end{table}']
    open('tables_llm.tex', 'w').write('\n'.join(T) + '\n')
