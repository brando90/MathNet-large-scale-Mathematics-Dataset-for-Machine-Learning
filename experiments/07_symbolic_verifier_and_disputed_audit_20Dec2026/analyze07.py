"""Exp 07: Statistical analysis, Fleiss' kappa, generator-level paired bootstrap 95% CIs,
and error taxonomy of the 607 J1-vs-AU and 223 J1-vs-J2 disputed rows.

Usage:
  python analyze07.py --e05 E05_OUT --e06 E06_OUT --e07 E07_OUT --out OUT_DIR
"""
import argparse
import collections
import json
import math
import os
import re
import sys
import numpy as np

sys.path.insert(0, "/workspace/mathnet-memo/repo_main/experiments/06_grader_audit_and_number_swap_13Dec2026")
import rulegrade

NAMES = ['qwen3-8b', 'qwen3-14b', 'qwen3-8b-lora']


def cohen_kappa(a, b):
    n = len(a)
    if n == 0:
        return float('nan')
    po = sum(x == y for x, y in zip(a, b)) / n
    pa = sum(a) / n
    pb = sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else float('nan')


def fleiss_kappa(matrix):
    """Exact Fleiss' kappa for N items x k binary raters (values 0 or 1)."""
    M = np.asarray(matrix, dtype=float)
    N, k = M.shape
    if N == 0 or k < 2:
        return float('nan'), float('nan')
    n1 = M.sum(axis=1)
    n0 = k - n1
    P_i = (n0 * (n0 - 1) + n1 * (n1 - 1)) / (k * (k - 1))
    P_bar = float(P_i.mean())
    p1 = float(n1.sum() / (N * k))
    p0 = 1.0 - p1
    P_e = p0 * p0 + p1 * p1
    fk = (P_bar - P_e) / (1.0 - P_e) if P_e < 1.0 else float('nan')
    exact_agree = float(np.mean((n1 == 0) | (n1 == k)))
    return fk, exact_agree


def gapd(A, B):
    """Generator-level paired bootstrap (2,000 draws, seed 0, ratio-of-sums, identical to Exp 05/06)."""
    gs = sorted(g for g in A if g in B and A[g][1] > 0 and B[g][1] > 0)
    if not gs:
        return None
    G = np.array([[A[g][0], A[g][1], B[g][0], B[g][1]] for g in gs], float)
    rng = np.random.default_rng(0)
    f = lambda S: 100.0 * (S[:, 0].sum() / S[:, 1].sum() - S[:, 2].sum() / S[:, 3].sum())
    bs = [f(G[rng.integers(0, len(G), len(G))]) for _ in range(2000)]
    return {
        'gap': [float(f(G)), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
        'n_gen': len(gs),
        'k_a': int(G[:, 0].sum()),
        'n_a': int(G[:, 1].sum()),
        'k_b': int(G[:, 2].sum()),
        'n_b': int(G[:, 3].sum()),
        'acc_a': float(100.0 * G[:, 0].sum() / G[:, 1].sum()),
        'acc_b': float(100.0 * G[:, 2].sum() / G[:, 3].sum()),
    }


def agg(rows, okf, kind):
    d = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if r['kind'] == kind:
            d[r['gen']][0] += int(okf(r))
            d[r['gen']][1] += 1
    return dict(d)


def fmt_gap(t):
    if not t:
        return 'n/a'
    return f"{t['gap'][0]:+.1f} [{t['gap'][1]:+.1f}, {t['gap'][2]:+.1f}]"


SYMB_REF_RE = re.compile(r'sqrt|\bpi\b|π|µ_0|μ_0|ϵ_0|ε_0|\\frac|\\cdot|Eq\(|log\(|sin\(|cos\(|\*\*|⟨', re.I)
MULTIPART_GENS = {
    'physics/electricity_and_magnetism/bfield_plane',
    'physics/electricity_and_magnetism/current_density',
    'physics/electricity_and_magnetism/differential_equation',
    'physics/electricity_and_magnetism/efield_nonuniform_spheres',
    'physics/electricity_and_magnetism/electric_force_pointcharge',
    'physics/electricity_and_magnetism/force_particle_infinite_plate',
    'physics/electricity_and_magnetism/force_per_unit_length_wire',
    'physics/electricity_and_magnetism/lorentz_force',
    'physics/electricity_and_magnetism/magnetic_field_sheet',
    'physics/electricity_and_magnetism/magnetic_field_wire',
    'physics/electricity_and_magnetism/b_field_coaxial_cable',
    'physics/electricity_and_magnetism/energy_flow_coaxial_cable',
    'physics/electricity_and_magnetism/power_flow_coaxial_cable',
    'physics/electricity_and_magnetism/poynting_vector_coaxial_cable',
}


def classify_dispute(r, dispute_type):
    """Mutually exclusive root-cause bucket for a disputed row."""
    if r.get('final') is None or not str(r.get('final')).strip():
        return 'format_or_unanswered'

    sdet = r.get('S_detail', '')
    m_err = re.search(r'rel_err=([0-9\.]+)', sdet)
    if m_err:
        re_val = float(m_err.group(1))
        if 0.008 <= re_val <= 0.035:
            return 'rounding_or_tolerance_edge'

    if dispute_type == 'j1_au':
        if r['HYB'] == r['J1'] and r['AU'] != r['HYB']:
            if SYMB_REF_RE.search(str(r['reference'])) or r['gen'] in MULTIPART_GENS:
                return 'symbolic_or_const_equivalence'
            return 'auto_numeric_extraction_bug'
        if r['gen'] in MULTIPART_GENS:
            return 'multipart_or_direction_mismatch'
        return 'judge_reasoning_error'

    if r['gen'] in MULTIPART_GENS:
        return 'multipart_or_direction_mismatch'
    if SYMB_REF_RE.search(str(r['reference'])):
        return 'symbolic_or_const_equivalence'
    if r['S'] is not None:
        return 'judge_reasoning_error'
    return 'format_or_unanswered'


def fp_fn_audit(rows, grader_key, ref_key='HYB'):
    out = {}
    for kind in ('original', 'matched', 'unmatched'):
        sub = [r for r in rows if r['kind'] == kind and r[grader_key] is not None and r[ref_key] is not None]
        n = len(sub)
        fp = sum(bool(r[grader_key]) and not bool(r[ref_key]) for r in sub)
        fn = sum((not bool(r[grader_key])) and bool(r[ref_key]) for r in sub)
        out[kind] = {
            'n': n,
            'fp': fp,
            'fn': fn,
            'fp_rate': 100.0 * fp / n if n else 0.0,
            'fn_rate': 100.0 * fn / n if n else 0.0,
            'net_bias_pp': 100.0 * (fp - fn) / n if n else 0.0,
        }
    out['gap_bias_shift_pp'] = out['original']['net_bias_pp'] - out['matched']['net_bias_pp']
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--e05', required=True)
    ap.add_argument('--e06', required=True)
    ap.add_argument('--e07', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()

    e05_files = {
        'qwen3-8b': [f'{a.e05}/graded_qwen3-8b.part00.jsonl', f'{a.e05}/graded_qwen3-8b.part01.jsonl'],
        'qwen3-14b': [f'{a.e05}/graded_qwen3-14b.part00.jsonl', f'{a.e05}/graded_qwen3-14b.part01.jsonl'],
        'qwen3-8b-lora': [f'{a.e05}/graded_qwen3-8b-lora.jsonl'],
    }

    E = {}
    for m in NAMES:
        rows = []
        for p in e05_files[m]:
            with open(p) as fh:
                rows.extend(json.loads(l) for l in fh)
        j2 = {json.loads(l)['id']: json.loads(l) for l in open(f'{a.e06}/j2_{m}.jsonl')}
        j3 = {json.loads(l)['id']: json.loads(l) for l in open(f'{a.e07}/j3_{m}.jsonl')}
        sp_map = {json.loads(l)['id']: json.loads(l) for l in open(f'{a.e07}/sympy_{m}.jsonl')}

        for r in rows:
            rid = r['id']
            r['J1'] = bool(r['judge_ok'])
            r['J2'] = bool(j2[rid]['j2_ok'])
            r['J3'] = bool(j3[rid]['j3_ok'])
            r['J3_parse'] = j3[rid].get('j3_parse', '')
            r['S'] = sp_map[rid]['sympy_ok']
            r['S_mode'] = sp_map[rid]['sympy_mode']
            r['S_detail'] = sp_map[rid]['sympy_detail']
            r['AU'] = None if r.get('auto_ok') is None else bool(r['auto_ok'])
            r['R'] = rulegrade.rule_ok(r['question'], r['reference'], r['response'], r.get('finish', 'stop'))
            r['MAJ3'] = (int(r['J1']) + int(r['J2']) + int(r['J3'])) >= 2
            r['AND3'] = r['J1'] and r['J2'] and r['J3']
            r['HYB'] = r['S'] if r['S'] is not None else r['MAJ3']
            unanimous3 = (r['J1'] == r['J2'] == r['J3'])
            r['HYB_DIS'] = r['MAJ3'] if unanimous3 else (r['S'] if r['S'] is not None else r['MAJ3'])
        E[m] = rows

    res = {
        'coverage': {},
        'fleiss': {},
        'pairwise': {},
        'gaps': {},
        'disputes_j1_au': {},
        'disputes_j1_j2': {},
        'fp_fn_bias': {},
        'verdict': {},
    }
    L = ['# Experiment 07: Summary Tables', '']

    L += ['## 1. Deterministic SymPy Verifier Coverage', '', '| Model | Total rows | S defined | Coverage % | S-defined generators | J3 parse=first |', '| --- | --- | --- | --- | --- | --- |']
    for m in NAMES + ['pooled 8B+14B']:
        rows = E[m] if m in E else E['qwen3-8b'] + E['qwen3-14b']
        s_def = [r for r in rows if r['S'] is not None]
        n_gens = len({r['gen'] for r in s_def})
        j3_sent = [r for r in rows if r.get('final') is not None]
        j3_first = sum(r['J3_parse'] == 'first' for r in j3_sent)
        res['coverage'][m] = {
            'total': len(rows),
            's_defined': len(s_def),
            's_pct': 100.0 * len(s_def) / len(rows),
            's_gens': n_gens,
            'j3_first': j3_first,
            'j3_sent': len(j3_sent),
        }
        L.append(f"| {m} | {len(rows)} | {len(s_def)} | {100.0*len(s_def)/len(rows):.1f}% | {n_gens}/45 | {j3_first}/{len(j3_sent)} |")

    L += ['', "## 2. Multi-Rater Agreement and Fleiss' Kappa", '', '| Model | Panel | n | Exact all-agree % | Fleiss kappa |', '| --- | --- | --- | --- | --- |']
    for m in NAMES + ['pooled 8B+14B', 'all 3 models']:
        rows = E[m] if m in E else (E['qwen3-8b'] + E['qwen3-14b'] if m == 'pooled 8B+14B' else E['qwen3-8b'] + E['qwen3-14b'] + E['qwen3-8b-lora'])
        mat3 = [[int(r['J1']), int(r['J2']), int(r['J3'])] for r in rows]
        fk3, ex3 = fleiss_kappa(mat3)
        s_rows = [r for r in rows if r['S'] is not None]
        mat4 = [[int(r['J1']), int(r['J2']), int(r['J3']), int(r['S'])] for r in s_rows]
        fk4, ex4 = fleiss_kappa(mat4)
        res['fleiss'][m] = {
            '3judge': {'n': len(rows), 'exact_agree': ex3, 'fleiss_kappa': fk3},
            '4way_with_S': {'n': len(s_rows), 'exact_agree': ex4, 'fleiss_kappa': fk4},
        }
        L.append(f"| {m} | J1, J2, J3 (3-judge) | {len(rows)} | {100*ex3:.1f}% | {fk3:.3f} |")
        L.append(f"| {m} | J1, J2, J3, S (S-defined) | {len(s_rows)} | {100*ex4:.1f}% | {fk4:.3f} |")

    L += ['', "## 3. Pairwise Agreement and Cohen's Kappa (Pooled 8B+14B and Per-Model)", '', '| Model | Pair | n | Agreement % | Cohen kappa |', '| --- | --- | --- | --- | --- |']
    pairs = [('J1', 'J2'), ('J1', 'J3'), ('J2', 'J3'), ('J1', 'AU'), ('J2', 'AU'), ('J3', 'AU'), ('J1', 'R'), ('J2', 'R'), ('J3', 'R'), ('AU', 'R'), ('S', 'J1'), ('S', 'J2'), ('S', 'J3'), ('S', 'MAJ3'), ('S', 'AU'), ('S', 'R'), ('MAJ3', 'HYB')]
    for m in NAMES + ['pooled 8B+14B']:
        rows = E[m] if m in E else E['qwen3-8b'] + E['qwen3-14b']
        res['pairwise'][m] = {}
        for g1, g2 in pairs:
            z = [r for r in rows if r[g1] is not None and r[g2] is not None]
            ag = float(np.mean([r[g1] == r[g2] for r in z])) if z else float('nan')
            kp = cohen_kappa([r[g1] for r in z], [r[g2] for r in z]) if z else float('nan')
            res['pairwise'][m][f'{g1}-{g2}'] = {'n': len(z), 'agree': ag, 'kappa': kp}
            if m == 'pooled 8B+14B' or (g1, g2) in {('J1', 'J3'), ('J2', 'J3'), ('S', 'MAJ3')}:
                L.append(f"| {m} | {g1} vs {g2} | {len(z)} | {100*ag:.1f}% | {kp:.3f} |")

    GRADERS = ['J1', 'J2', 'J3', 'MAJ3', 'S', 'HYB', 'HYB_DIS', 'AND3', 'AU', 'R']
    L += ['', '## 4. Matched Accuracy Gaps (Original minus Matched/Unmatched, 95% Generator Paired Bootstrap)', '', '| Model | Grader | Original k/n (%) | Matched k/n (%) | Gap vs Matched | Gap vs Unmatched | n gens |', '| --- | --- | --- | --- | --- | --- | --- |']
    for m in NAMES:
        res['gaps'][m] = {}
        for g in GRADERS:
            keep = [r for r in E[m] if r[g] is not None]
            okf = lambda r, g=g: bool(r[g])
            gm = gapd(agg(keep, okf, 'original'), agg(keep, okf, 'matched'))
            gu = gapd(agg(keep, okf, 'original'), agg(keep, okf, 'unmatched'))
            res['gaps'][m][g] = {'matched': gm, 'unmatched': gu}
            if gm:
                L.append(f"| {m} | {g} | {gm['k_a']}/{gm['n_a']} ({gm['acc_a']:.1f}%) | {gm['k_b']}/{gm['n_b']} ({gm['acc_b']:.1f}%) | {fmt_gap(gm)} | {fmt_gap(gu)} | {gm['n_gen']} |")

    for label, key, pred, dtype in [
        ('## 5A. Audit of the 607 J1-vs-AU Disputed Rows (Pooled 8B+14B + Per Model)', 'disputes_j1_au', lambda r: r['AU'] is not None and r['J1'] != r['AU'], 'j1_au'),
        ('## 5B. Audit of the 223 J1-vs-J2 Disputed Rows (Pooled 8B+14B + Per Model)', 'disputes_j1_j2', lambda r: r['J1'] != r['J2'], 'j1_j2'),
    ]:
        L += ['', label, '', '| Model | n disputed | J3 sides w/ J1 | S defined | S sides w/ J1 | HYB sides w/ J1 | Root-cause top buckets |', '| --- | --- | --- | --- | --- | --- | --- |']
        for m in NAMES + ['pooled 8B+14B']:
            rows = E[m] if m in E else E['qwen3-8b'] + E['qwen3-14b']
            D = [r for r in rows if pred(r)]
            s_sub = [r for r in D if r['S'] is not None]
            buckets = collections.Counter(classify_dispute(r, dtype) for r in D)
            top_gens = collections.Counter(r['gen'] for r in D).most_common(5)
            d_obj = {
                'n': len(D),
                'j3_sides_j1': sum(r['J3'] == r['J1'] for r in D),
                's_defined': len(s_sub),
                's_sides_j1': sum(r['S'] == r['J1'] for r in s_sub),
                'hyb_sides_j1': sum(r['HYB'] == r['J1'] for r in D),
                'maj3_sides_j1': sum(r['MAJ3'] == r['J1'] for r in D),
                'buckets': dict(buckets),
                'top_gens': top_gens,
            }
            res[key][m] = d_obj
            b_str = ', '.join(f"{k}:{v}" for k, v in buckets.most_common(3))
            L.append(f"| {m} | {d_obj['n']} | {d_obj['j3_sides_j1']}/{d_obj['n']} | {d_obj['s_defined']} | {d_obj['s_sides_j1']}/{d_obj['s_defined']} | {d_obj['hyb_sides_j1']}/{d_obj['n']} | {b_str} |")

    L += ['', '## 6. Asymmetric Grader Error Audit (FP/FN vs HYB Consensus: Original vs Matched)', '', '| Model | Grader | Orig FP/FN (net pp) | Matched FP/FN (net pp) | Gap Bias Shift (Orig - Matched, pp) |', '| --- | --- | --- | --- | --- |']
    for m in ['qwen3-8b', 'qwen3-14b', 'pooled 8B+14B']:
        rows = E[m] if m in E else E['qwen3-8b'] + E['qwen3-14b']
        res['fp_fn_bias'][m] = {}
        for g in ('J1', 'J2', 'J3', 'AU'):
            b = fp_fn_audit(rows, g, ref_key='HYB')
            res['fp_fn_bias'][m][g] = b
            o, ma = b['original'], b['matched']
            L.append(f"| {m} | {g} | {o['fp']}/{o['fn']} ({o['net_bias_pp']:+.1f}) | {ma['fp']}/{ma['fn']} ({ma['net_bias_pp']:+.1f}) | {b['gap_bias_shift_pp']:+.1f} |")

    L += ['', '## 7. Locked Decision Rule (PROTOCOL.md §2.6)', '']
    for m in ['qwen3-8b', 'qwen3-14b']:
        g = res['gaps'][m]
        lo_maj3 = g['MAJ3']['matched']['gap'][1]
        lo_hyb = g['HYB']['matched']['gap'][1]
        lo_s = g['S']['matched']['gap'][1]
        s_cov = res['coverage'][m]['s_pct']
        s_gens = res['coverage'][m]['s_gens']
        s_eligible = (s_cov >= 60.0 and s_gens >= 25)
        robust_all = (lo_maj3 > 0 and lo_hyb > 0 and (lo_s > 0 if s_eligible else True))
        robust_s_too = (lo_maj3 > 0 and lo_hyb > 0 and lo_s > 0)
        res['verdict'][m] = {
            'lo_MAJ3': lo_maj3,
            'lo_HYB': lo_hyb,
            'lo_S': lo_s,
            's_cov_pct': s_cov,
            's_gens': s_gens,
            's_eligible_60pct': s_eligible,
            'grader_robust': robust_all,
            'strict_all3_positive': robust_s_too,
        }
        L.append(f"- **{m}**: 95% CI lower bounds: MAJ3 {lo_maj3:+.1f}, HYB {lo_hyb:+.1f}, S {lo_s:+.1f} (S cov={s_cov:.1f}%, {s_gens}/45 gens) -> **{'GRADER-ROBUST' if robust_all else 'NOT ROBUST'}** (all 3 > 0: {robust_s_too})")

    any_strict_all3 = any(res['verdict'][m]['strict_all3_positive'] for m in ('qwen3-8b', 'qwen3-14b'))
    any_maj_hyb_pos = any(res['verdict'][m]['lo_MAJ3'] > 0 and res['verdict'][m]['lo_HYB'] > 0 for m in ('qwen3-8b', 'qwen3-14b'))
    if any_strict_all3:
        res['verdict']['overall_call'] = 'grader_objection_closed_overall_still_inconclusive'
    elif any_maj_hyb_pos:
        res['verdict']['overall_call'] = 'grader_objection_partially_resolved_s_subset_inconclusive'
    else:
        res['verdict']['overall_call'] = 'downgrade_to_grader_artifact'
    L.append(f"- **Overall Exp 07 call**: {res['verdict']['overall_call']}")

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, 'numbers07.json'), 'w') as fh:
        json.dump(res, fh, indent=2)
    with open(os.path.join(a.out, 'tables07.md'), 'w') as fh:
        fh.write('\n'.join(L) + '\n')
    print('\n'.join(L))


if __name__ == '__main__':
    main()
