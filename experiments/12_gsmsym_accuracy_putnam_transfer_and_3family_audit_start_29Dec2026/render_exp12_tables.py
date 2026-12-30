"""Deterministically format Study 12 LaTeX & Markdown tables directly from saved summary JSONs.

Eliminates transcription errors across:
  - paper/icml2027_body.tex & paper/icml2027_appendix.tex
  - paper/mega_tech_report/results/12_gsmsym_accuracy_putnam_and_3family_audit.tex
  - experiments/12_.../results.md
  - Companion Google Doc 12-29-2026 dated update (zero raw LaTeX $)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


def fmt_s(val, prec=4):
    s = f"{abs(val):.{prec}f}"
    return f"-{s}" if val < -1e-12 else f"+{s}"


def tex_ci(val, lo, hi, prec=4):
    return f"${fmt_s(val, prec)}$ [${fmt_s(lo, prec)}, {fmt_s(hi, prec)}$]"


def md_ci(val, lo, hi, prec=4):
    return f"{fmt_s(val, prec)} [{fmt_s(lo, prec)}, {fmt_s(hi, prec)}]"


def main():
    c_path = os.path.join(OUT, "arm12c_summary.json")
    a_path = os.path.join(OUT, "arm12a_summary.json")
    b_path = os.path.join(OUT, "arm12b_summary.json")

    if os.path.exists(c_path):
        c12 = json.load(open(c_path))
        print("=== ARM 12C LATEX ROWS ===")
        for rtag in ("qwen3_8b_2048", "qwen3_8b_4096", "qwen3_14b_2048"):
            for col in ("MAJ3_BLIND_MATH", "MAJ3_BLIND_REF", "UNAN3_MATH", "AUDITED_MATH_NOCtrlReuse", "MAJ3_CLEAN_2OF3", "MAJ3_CLEAN_UNAN3"):
                mv = c12["runs"][rtag]["metrics"][col]
                om, oi = mv["orig_minus_matched"], mv["orig_minus_iso_v2"]
                ph_om = f" (p_holm4={om['p_holm4']})" if "p_holm4" in om else ""
                ph_oi = f" (p_holm4={oi['p_holm4']})" if "p_holm4" in oi else ""
                print(
                    f"  {rtag:15s} | {col:24s} (n={mv['n_gens']:2d}): "
                    f"{mv['orig_acc']:.2f} & {mv['iso_acc']:.2f} & {mv['matched_acc']:.2f} & "
                    f"{tex_ci(om['diff_pp'], om['lo'], om['hi'], 2)}{ph_om} & "
                    f"{tex_ci(oi['diff_pp'], oi['lo'], oi['hi'], 2)}{ph_oi} \\\\"
                )

    if os.path.exists(a_path):
        a12 = json.load(open(a_path))
        print("\n=== ARM 12A LATEX ROWS ===")
        for m, md in a12["per_model_accuracy"].items():
            st = md["strict_marker"]
            print(
                f"  {m:24s}: {st['a']:.2f} ({md['orig_ok_num']}/100) & {st['b']:.2f} ({md['sym_ok_num']}/300) & "
                f"{tex_ci(st['diff'], st['lo'], st['hi'], 2)} & p_perm={st['p_perm']} & p_holm5={st.get('p_holm5', '---')}"
            )
        p5 = a12["pooled_5_primary"]
        print(f"  POOLED_5_PRIMARY        : {p5['a']:.2f} & {p5['b']:.2f} & {tex_ci(p5['diff'], p5['lo'], p5['hi'], 2)} & p_perm={p5['p_perm']}")
        print("  H12A-2 Zero-Naturalness Strata:", a12["h12a2_verdict"])
        for k, v in a12["h12a2_zero_naturalness_strata"].items():
            print(f"    {k:16s} (pairs={v['n_pairs']}, tpls={v['n_clusters']}): {tex_ci(v['diff'], v['lo'], v['hi'], 2)} p_holm4={v['p_holm4']} (mean_ref_dnll={v['mean_ref_dnll']:+.4f})")
        print("  H12A-3 Clustered Regressions:")
        for k, v in a12["h12a3_clustered_regressions"].items():
            print(f"    {k:20s}: {tex_ci(v['coef_pp'], v['lo_pp'], v['hi_pp'], 3)} SE={v['se_cr1_pp']:.3f} p_holm4={v['p_holm4']}")
        print("  H12A-3 Joint Horserace:")
        for k, v in a12["h12a3_joint_horserace"].items():
            print(f"    {k:28s}: {tex_ci(v['coef_pp'], v['lo_pp'], v['hi_pp'], 3)} SE={v['se_cr1_pp']:.3f} p_boot={v['p_boot']}")

    if os.path.exists(b_path):
        b12 = json.load(open(b_path))
        print("\n=== ARM 12B PUTNAM-AXIOM LATEX ROWS ===")
        for m, md in b12["models"].items():
            a100 = md["strata"]["all_100"]
            pre = md["strata"]["pre_pile_le2019"]
            post = md["strata"]["post_pile_ge2021"]
            print(
                f"  {m:24s}: all100 q={tex_ci(a100['q_nll']['diff'], a100['q_nll']['lo'], a100['q_nll']['hi'])} "
                f"qr={tex_ci(a100['qr_nll']['diff'], a100['qr_nll']['lo'], a100['qr_nll']['hi'])} | "
                f"<=2019(85) qr={fmt_s(pre['qr_nll']['diff'])} | >=2021(13) qr={tex_ci(post['qr_nll']['diff'], post['qr_nll']['lo'], post['qr_nll']['hi'])}"
            )
        print("  Arm 12B M^(Pythia) all_100 qr_nll:")
        for tm, rd in b12["reference_subtracted"].items():
            mp = rd["pythia-6.9b"]["all_100"]["qr_nll"]
            mpc = rd["pythia-6.9b"]["all_100"]["qr_pc"]
            print(f"    {tm:24s}: M_tok={tex_ci(mp['m'], mp['lo'], mp['hi'])} (p_holm5={mp['p_holm5']}) | M_char={tex_ci(mpc['m'], mpc['lo'], mpc['hi'])}")


if __name__ == "__main__":
    main()
