"""Generate publication-grade vector PDF figures for the ICML 2027 MathNet paper (Post-QA Clean Edition).

Fixes all QA visual issues:
  - Zero literal backslash escapes (`ISO_v2`, `ORIG_fresh` rendered cleanly).
  - All legends placed cleanly BELOW panels (zero overlap with plotted markers/CIs).
  - Right-axis label in Fig. 2(b) shortened and padded so zero clipping occurs.
  - Type-42 embedded TrueType fonts (zero Type-3 fonts).
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42
matplotlib.rcParams["font.family"] = "sans-serif"
matplotlib.rcParams["font.size"] = 8
matplotlib.rcParams["axes.spines.top"] = False
matplotlib.rcParams["axes.spines.right"] = False
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E10 = os.path.join(HERE, "..", "experiments", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")
E11 = os.path.join(HERE, "..", "experiments", "11_blinded_audit_calibration_and_external_transfer_start_28Dec2026", "out")

C_BLUE = "#0072B2"
C_ORANGE = "#D55E00"
C_GREEN = "#009E73"
C_PURPLE = "#CC79A7"
C_SKY = "#56B4E9"
C_GRAY = "#555555"


def make_fig1():
    n10 = json.load(open(os.path.join(E10, "numbers10.json")))
    a11 = json.load(open(os.path.join(E11, "arm11a_summary.json")))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 3.15), gridspec_kw={"width_ratios": [1.06, 1.0]})

    # Panel A: Same-pass NLL
    models = [
        ("pythia-6.9b", "Pythia-6.9B (Ref)"),
        ("gpt2-xl", "GPT-2-XL (Ref)"),
        ("qwen3-8b-base", "Qwen3-8B-Base"),
        ("qwen3-14b", "Qwen3-14B"),
        ("llama-3.1-8b-inst", "Llama-3.1-8B"),
        ("deepseek-math-7b-inst", "DeepSeek-Math-7B"),
        ("mistral-7b-inst-v0.2", "Mistral-7B-v0.2"),
    ]
    y = np.arange(len(models))
    ax1.axvline(0.0, color="#222222", lw=0.8, ls="--", zorder=1)
    ax1.axhspan(-0.5, 1.5, color="#f2f2f2", zorder=0)

    nll_raw = n10["nll"]["qr_nll"]["raw"]
    nll_m = n10["nll"]["qr_nll"]["M"]["pythia-6.9b"]
    for idx, (m, _) in enumerate(models):
        om = nll_raw[m]["orig_minus_match_all45"]
        oi = nll_raw[m]["orig_minus_iso_all45"]
        ax1.errorbar(
            om["diff"], idx - 0.22,
            xerr=[[om["diff"] - om["lo"]], [om["hi"] - om["diff"]]],
            fmt="o", color=C_BLUE, ms=4.2, lw=1.1, capsize=2,
            label=r"Raw $\Delta\mathrm{NLL}$ (ORIG$-$MATCHED)" if idx == 0 else None,
        )
        ax1.errorbar(
            oi["diff"], idx + 0.0,
            xerr=[[oi["diff"] - oi["lo"]], [oi["hi"] - oi["diff"]]],
            fmt="s", color=C_SKY, ms=3.8, lw=1.0, capsize=2,
            label="Raw " + r"$\Delta\mathrm{NLL}$" + " (ORIG−ISO_v2)" if idx == 0 else None,
        )
        if m in nll_m:
            mp = nll_m[m]["orig_minus_match_all45"]
            ax1.errorbar(
                mp["m"], idx + 0.22,
                xerr=[[mp["m"] - mp["lo"]], [mp["hi"] - mp["m"]]],
                fmt="^", color=C_ORANGE, ms=4.4, lw=1.1, capsize=2,
                label=r"$M^{(\mathrm{Pythia})}$ (ORIG$-$MATCHED)" if idx == 2 else None,
            )

    ax1.set_yticks(y)
    ax1.set_yticklabels([lab for _, lab in models], fontsize=7.5)
    ax1.invert_yaxis()
    ax1.set_xlabel("Per-token NLL gap (nats/token; negative = orig. more likely)", fontsize=7.5)
    ax1.set_title("(a) MathNet Same-Pass NLL & Reference Subtraction", fontsize=8.3, fontweight="bold")
    ax1.grid(axis="x", alpha=0.25)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, -0.22), ncol=1, fontsize=6.6, frameon=True, edgecolor="#cccccc")

    # Panel B: Accuracy gaps (Uniform Content-Hashed Audit)
    acc10 = n10["accuracy"]
    r8 = a11["runs"]["qwen3_8b_2048"]["metrics"]
    r8fb = a11["runs"]["qwen3_8b_4096"]["metrics"]
    r14 = a11["runs"]["qwen3_14b_2048"]["metrics"]

    rows_b = [
        ("Qwen3-8B (Exp 10 HYB2)", acc10["qwen3-8b"]["HYB2_phi4"]["orig_minus_match_all45"]["equal_weighted"], acc10["qwen3-8b"]["HYB2_phi4"]["orig_minus_iso_all45"]["equal_weighted"]),
        ("Qwen3-8B (Uniform 2048)", r8["AUDITED_MATH"]["orig_minus_matched"], r8["AUDITED_MATH"]["orig_minus_iso_v2"]),
        ("Qwen3-8B (Uniform 4096)", r8fb["AUDITED_MATH"]["orig_minus_matched"], r8fb["AUDITED_MATH"]["orig_minus_iso_v2"]),
        ("Qwen3-14B (Uniform 2048)", r14["AUDITED_MATH"]["orig_minus_matched"], r14["AUDITED_MATH"]["orig_minus_iso_v2"]),
        ("Llama-3.1-8B (Exp 10)", acc10["llama-3.1-8b-inst"]["HYB2_phi4"]["orig_minus_match_all45"]["equal_weighted"], acc10["llama-3.1-8b-inst"]["HYB2_phi4"]["orig_minus_iso_all45"]["equal_weighted"]),
        ("DeepSeek-Math-7B (Exp 10)", acc10["deepseek-math-7b-inst"]["HYB2_phi4"]["orig_minus_match_all45"]["equal_weighted"], acc10["deepseek-math-7b-inst"]["HYB2_phi4"]["orig_minus_iso_all45"]["equal_weighted"]),
        ("Mistral-7B-v0.2 (Exp 10)", acc10["mistral-7b-inst-v0.2"]["HYB2_phi4"]["orig_minus_match_all45"]["equal_weighted"], acc10["mistral-7b-inst-v0.2"]["HYB2_phi4"]["orig_minus_iso_all45"]["equal_weighted"]),
    ]
    yb = np.arange(len(rows_b))
    ax2.axvline(0.0, color="#222222", lw=0.8, ls="--", zorder=1)
    ax2.axhspan(0.5, 3.5, color="#eef6fb", zorder=0)
    for idx, (_, om, oi) in enumerate(rows_b):
        ax2.errorbar(
            om["diff_pp"], idx - 0.14,
            xerr=[[om["diff_pp"] - om["lo"]], [om["hi"] - om["diff_pp"]]],
            fmt="o", color=C_GREEN, ms=4.2, lw=1.1, capsize=2,
            label="ORIG − MATCHED (pp)" if idx == 0 else None,
        )
        ax2.errorbar(
            oi["diff_pp"], idx + 0.14,
            xerr=[[oi["diff_pp"] - oi["lo"]], [oi["hi"] - oi["diff_pp"]]],
            fmt="D", color=C_PURPLE, ms=3.8, lw=1.1, capsize=2,
            label="ORIG − ISO_v2 (pp)" if idx == 0 else None,
        )

    ax2.set_yticks(yb)
    ax2.set_yticklabels([r[0] for r in rows_b], fontsize=7.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("Accuracy gap (pp, 95% generator bootstrap CI)", fontsize=7.5)
    ax2.set_title("(b) Accuracy Gaps: Exp 10 vs. Uniform Audit (Exp 11A)", fontsize=8.3, fontweight="bold")
    ax2.grid(axis="x", alpha=0.25)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=1, fontsize=6.6, frameon=True, edgecolor="#cccccc")

    fig.tight_layout(w_pad=1.5)
    out_p = os.path.join(HERE, "fig1_mathnet_dissociation.pdf")
    fig.savefig(out_p, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("Wrote", out_p)


def make_fig2():
    b11 = json.load(open(os.path.join(E11, "arm11b_summary.json")))
    c11 = json.load(open(os.path.join(E11, "arm11c_summary.json")))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.1, 3.15), gridspec_kw={"width_ratios": [1.0, 1.06]})

    # Panel A: Arm 11B Dose-response calibration
    orig_c = b11["curves"]["orig"]
    fresh_c = b11["curves"]["orig_fresh"]
    ep_o = [c["epochs"] for c in orig_c]
    ep_f = [c["epochs"] for c in fresh_c]

    ax1.axhline(0.0, color="#222222", lw=0.8, ls="--")
    floor = orig_c[0]["qr_nll"]["diff"]
    ax1.axhline(floor, color=C_GRAY, lw=0.9, ls=":", label=f"MathNet E=0 floor ({floor:.2f})")

    def plot_curve(ax, eps, items, key, subkey, col, mk, ls, lab):
        ys = [c[key][subkey] for c in items]
        los = [c[key][subkey] - c[key]["lo"] for c in items]
        his = [c[key]["hi"] - c[key][subkey] for c in items]
        ax.errorbar(eps, ys, yerr=[los, his], marker=mk, color=col, ls=ls, lw=1.3, ms=4.2, capsize=2, label=lab)

    plot_curve(ax1, ep_o, orig_c, "qr_nll", "diff", C_BLUE, "o", "-", "ORIG raw " + r"$\Delta\mathrm{NLL}$")
    plot_curve(ax1, ep_f, fresh_c, "qr_nll", "diff", C_GREEN, "s", "-", "ORIG_fresh raw " + r"$\Delta\mathrm{NLL}$")
    plot_curve(ax1, ep_o, orig_c, "M_pythia_qr", "m", C_ORANGE, "^", "--", "ORIG " + r"$M^{(\mathrm{Pythia})}$")
    plot_curve(ax1, ep_f, fresh_c, "M_pythia_qr", "m", C_PURPLE, "v", "--", "ORIG_fresh " + r"$M^{(\mathrm{Pythia})}$")

    ax1.set_xticks(sorted(set(ep_o) | set(ep_f)))
    ax1.set_xlabel("LoRA exposure dose (epochs on 45 targets, Qwen3-8B)", fontsize=7.5)
    ax1.set_ylabel("Per-token NLL gap (nats/token)", fontsize=7.5)
    ax1.set_title("(a) Controlled-Exposure Calibration (Exp 11B)", fontsize=8.3, fontweight="bold")
    ax1.grid(alpha=0.25)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.48, -0.22), ncol=2, fontsize=6.3, frameon=True, edgecolor="#cccccc")

    # Panel B: Arm 11C External GSM-Symbolic NLL
    order = [
        ("gpt2-xl", "GPT-2-XL (2019 Ref)"),
        ("pythia-6.9b", "Pythia-6.9B (2020 Pile)"),
        ("qwen3-8b-base", "Qwen3-8B-Base"),
        ("qwen3-14b", "Qwen3-14B"),
        ("llama-3.1-8b-inst", "Llama-3.1-8B"),
        ("deepseek-math-7b-inst", "DeepSeek-Math-7B"),
        ("mistral-7b-inst-v0.2", "Mistral-7B-v0.2"),
    ]
    yc = np.arange(len(order))
    ax2.axvline(0.0, color="#222222", lw=0.8, ls="--", zorder=1)
    ax2.axhspan(-0.5, 1.5, color="#fff3e6", zorder=0)

    for idx, (m, _) in enumerate(order):
        q = c11["models"][m]["q_nll"]
        qr = c11["models"][m]["qr_nll"]
        ax2.errorbar(
            q["diff"], idx - 0.18,
            xerr=[[q["diff"] - q["lo"]], [q["hi"] - q["diff"]]],
            fmt="o", color=C_BLUE, ms=4.2, lw=1.1, capsize=2,
            label="Question " + r"$\Delta\mathrm{NLL}$" + " (ORIG−SYM)" if idx == 0 else None,
        )
        ax2.errorbar(
            qr["diff"], idx + 0.04,
            xerr=[[qr["diff"] - qr["lo"]], [qr["hi"] - qr["diff"]]],
            fmt="s", color=C_SKY, ms=3.8, lw=1.0, capsize=2,
            label="Q+A " + r"$\Delta\mathrm{NLL}$" + " (ORIG−SYM)" if idx == 0 else None,
        )
        if m in c11["reference_subtracted"] and "pythia-6.9b" in c11["reference_subtracted"][m]:
            mp = c11["reference_subtracted"][m]["pythia-6.9b"]["qr_nll"]
            ax2.errorbar(
                mp["m"], idx + 0.24,
                xerr=[[mp["m"] - mp["lo"]], [mp["hi"] - mp["m"]]],
                fmt="^", color=C_ORANGE, ms=4.3, lw=1.1, capsize=2,
                label=r"$M^{(\mathrm{Pythia})}$ (Q+A)" if idx == 2 else None,
            )

    ax2.set_yticks(yc)
    ax2.set_yticklabels([lab for _, lab in order], fontsize=7.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("Per-token NLL gap (nats/tok; GSM8K vs. GSM-Symbolic)", fontsize=7.5)
    ax2.set_title("(b) External Transfer: GSM-Symbolic (Exp 11C)", fontsize=8.3, fontweight="bold")
    ax2.grid(axis="x", alpha=0.25)
    ax2.legend(loc="upper center", bbox_to_anchor=(0.48, -0.22), ncol=1, fontsize=6.5, frameon=True, edgecolor="#cccccc")

    fig.tight_layout(w_pad=1.5)
    out_p = os.path.join(HERE, "fig2_calibration_and_gsmsym.pdf")
    fig.savefig(out_p, bbox_inches="tight", pad_inches=0.06)
    plt.close(fig)
    print("Wrote", out_p)


if __name__ == "__main__":
    make_fig1()
    make_fig2()
