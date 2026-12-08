"""Build the two paper figures from ../experiments/03_*/numbers.json. Usage: python make_figs.py"""
import glob, json
import matplotlib; matplotlib.use('Agg'); matplotlib.rcParams['pdf.fonttype'] = 42
import matplotlib.pyplot as plt

N = json.load(open(glob.glob('../experiments/03_*/numbers.json')[0]))
C = ['#0072B2', '#D55E00', '#009E73', '#CC79A7']
plt.rcParams.update({'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False})

# Figure 1: three scores on regenerations of seen generators (condition A)
cfgs = [('g17_all', '2017 GRU'), ('ga', 'GRU+attn'), ('tsmall', 'T-small'), ('tbase', 'T-base')]
fig, ax = plt.subplots(figsize=(3.3, 2.3))
w = 0.26
for i, (k, lab, key) in enumerate([('em', 'exact match', 'em'), ('skeleton', 'skeleton match', 'skeleton'), ('close1pct', 'within 1%', 'close1pct')]):
    ys = []; lo = []; hi = []
    for c, _ in cfgs:
        a = N[c]['A_regen_seen_gen']
        if key == 'close1pct':
            ys.append(100 * a['close1pct']); lo.append(0); hi.append(0)
        else:
            s = a[key]; ys.append(100 * s['mean']); lo.append(100 * (s['mean'] - s['lo'])); hi.append(100 * (s['hi'] - s['mean']))
    ax.bar([j + (i - 1) * w for j in range(len(cfgs))], ys, w, yerr=[lo, hi] if any(lo) or any(hi) else None, color=C[i], label=lab, capsize=1.5, error_kw={'lw': 0.7})
ax.set_xticks(range(len(cfgs))); ax.set_xticklabels([l for _, l in cfgs]); ax.set_ylabel('% of rows (condition A)'); ax.grid(axis='y', alpha=.3); ax.legend(frameon=False, fontsize=7)
fig.tight_layout(); fig.savefig('fig_models.pdf')

# Figure 2: copies of the original in training -> exact match on original (B) vs regenerations (A)
ks = [('tsmall', 0), ('s04_orig1', 1), ('s04_orig20', 20), ('s04_orig100', 100)]
fig, ax = plt.subplots(figsize=(3.3, 2.3))
for cond, lab, col, mk in (('B_orig_seen_gen', 'originals', C[1], 'o'), ('A_regen_seen_gen', 'regenerations', C[0], 's')):
    ys = [N[k][cond]['em'] for k, _ in ks]
    ax.errorbar(range(4), [100 * y['mean'] for y in ys], yerr=[[100 * (y['mean'] - y['lo']) for y in ys], [100 * (y['hi'] - y['mean']) for y in ys]], marker=mk, color=col, label=lab, capsize=2, lw=1.2, ms=4)
ax.set_xticks(range(4)); ax.set_xticklabels(['0', '1', '20', '100']); ax.set_xlabel('copies of each original in training (categories, equally spaced)'); ax.set_ylabel('exact match (%)'); ax.grid(alpha=.3); ax.legend(frameon=False, fontsize=7)
fig.tight_layout(); fig.savefig('fig_contrast.pdf')
