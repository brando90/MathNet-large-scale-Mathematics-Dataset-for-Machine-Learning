"""Write tables_supp.tex: per-seed success counts from the run records (../experiments/03_*/runs, 04_*/runs) and retained example failures.
Usage: python make_supp.py. Reads only results.json files; no numbers.json."""
import glob, json, re

R = {}
for f in sorted(glob.glob('../experiments/0[34]_*/runs/*/results.json')):
    name = f.split('/')[-2]
    cfg, seed = re.match(r'(.*)_s(\d+)$', name).groups()
    R.setdefault(cfg, {})[int(seed)] = json.load(open(f))


def counts(cfg, cond, metric):
    out = []
    for s in sorted(R[cfg]):
        c = R[cfg][s]['conditions'][cond]
        out.append((round(sum(g[metric] for g in c['per_gen'].values())), c['n']))
    return out


def cell(cfg, cond, metric):
    c = counts(cfg, cond, metric)
    rates = [100 * a / n for a, n in c]
    txt = ', '.join(f'{a:,}'.replace(',', '{,}') for a, _ in c) + f' of {c[0][1]:,}'.replace(',', '{,}')
    lo, hi = f'{min(rates):.1f}', f'{max(rates):.1f}'
    rng = lo if lo == hi else f'{lo}--{hi}'
    return f'{txt} ({rng}\\%)'


L = [r'\begin{table*}[!htb]', r'\caption{Successes per seed behind Tables~\ref{tab:main}--\ref{tab:contrast} (seeds 0, 1, 2 in order; one value for single runs), with the observed range of the per-run rate in parentheses. Counts are summed over the per-generator counts in each run\textquoteright s \texttt{results.json}. Within-1\% and number-position accuracy have no binomial success count (number-position accuracy is a mean of per-answer fractions). For the 2017 GRU rows the counts are on the transformed target (Table~\ref{tab:main}); their per-run values are in \texttt{results.json} under \texttt{conditions.<condition>.mean}.}', r'\label{tab:supp}', r'\centering\footnotesize',
     r'\begin{tabular}{>{\raggedright\arraybackslash}p{0.13\linewidth}>{\raggedright\arraybackslash}p{0.27\linewidth}>{\raggedright\arraybackslash}p{0.27\linewidth}>{\raggedright\arraybackslash}p{0.2\linewidth}}', r'\toprule',
     r'Configuration & Exact match, A & Skeleton match, A & Exact match, B \\', r'\midrule']
for k, lab in [('copy', 'Copy the question'), ('lookup', 'Skeleton lookup'), ('g17_alg', '2017 GRU, algebra'), ('g17_all', '2017 GRU, all'), ('ga', 'GRU + attention'), ('tsmall', 'T-small'), ('tbase', 'T-base'),
               ('s04_n10', '10 per gen.'), ('s04_n30', '30 per gen.'), ('s04_n100', '100 per gen.'), ('s04_n300', '300 per gen.'), ('s04_w128', 'Width 128'), ('s04_w512', 'Width 512'),
               ('s04_orig1', '1 copy'), ('s04_orig20', '20 copies'), ('s04_orig100', '100 copies')]:
    L.append(f"{lab} & {cell(k, 'A_regen_seen_gen', 'em')} & {cell(k, 'A_regen_seen_gen', 'skeleton')} & {cell(k, 'B_orig_seen_gen', 'em')} \\\\")
L += [r'\bottomrule', r'\end{tabular}', r'\end{table*}']


def ex(cfg, seed, cond, i):
    e = R[cfg][seed]['conditions'][cond]['examples'][i]
    t = lambda s: s.replace('\\', r'\textbackslash{}').replace('_', r'\_').replace('%', r'\%').replace('&', r'\&').replace('#', r'\#').replace('$', r'\$')
    return e['gen'].split('/')[-1], t(e['q']), t(e['pred']), t(e['target'])


rows = [('ga', 0, 'A_regen_seen_gen', 0), ('ga', 0, 'B_orig_seen_gen', 0), ('tbase', 0, 'A_regen_seen_gen', 0)]
L += [r'\begin{table*}[!htb]', r'\caption{Retained failures (first stored example of the named run and condition; strings as stored, cut at 300 characters). All three are wrong by exact match; the first two restate the question correctly and give a wrong number, and the third restates a different question (different vectors). These examples illustrate prediction--target discrepancies and are not an audit of the generated references.}', r'\label{tab:fail}', r'\centering\scriptsize',
      r'\begin{tabular}{>{\raggedright\arraybackslash}p{0.12\linewidth}>{\raggedright\arraybackslash}p{0.2\linewidth}>{\raggedright\arraybackslash}p{0.3\linewidth}>{\raggedright\arraybackslash}p{0.3\linewidth}}', r'\toprule', r'Run, condition & Question & Prediction & Target \\', r'\midrule']
for cfg, s, cond, i in rows:
    g, q, p, t = ex(cfg, s, cond, i)
    L.append(f"{cfg} seed {s}, {cond[0]} ({g.replace('_', chr(92) + '_')}) & {q} & {p} & {t} \\\\")
L += [r'\bottomrule', r'\end{tabular}', r'\end{table*}']
open('tables_supp.tex', 'w').write('\n'.join(L) + '\n')
