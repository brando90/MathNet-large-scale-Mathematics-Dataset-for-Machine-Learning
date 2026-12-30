# MathNet Study 12 results, 12-30-2026

**Status:** RUNNING (started 12-29-2026). **Last updated:** 12-30-2026.
As of 12-30-2026 the original and regenerated questions differ in accuracy. The data do not identify the mechanism behind that difference.

| Phase | Status | Evidence |
|---|---|---|
| Lock | DONE | Original plan 5304ef9. Recovery amendment 9a946a2 preceded replacement scoring. |
| 12A | IN PROGRESS | All 2,400 generations replayed. Awaiting the instruct likelihood panel for regression. |
| 12B | IN PROGRESS | GPT-2-XL alone passed the original cutoff. Six failed panels preserved separately. |
| 12C | DONE | 45 references, 309 non-control packets, no reuse of the 30 control grades. |

## GSM-Symbolic accuracy

On 12-29-2026, five primary models solved 374/500 originals and 1,034/1,500 symbolic variants. Equal weighting of the 100 templates gives +5.87 percentage points (95% interval +2.40 to +9.67). One of five individual tests passed Holm correction. Llama-3.1-8B-Instruct solved 81/100 versus 211/300, a gap of +10.67 points (adjusted p = 0.034995). Accepting the last number when the strict parser failed reduced its gap to +6.67 points. Across four subsets where an older model assigned the variant at least as high a likelihood, none passed Holm correction. Two intervals excluded zero. Both of the protocol's directional decision rules therefore fail.

Source files are out/arm12a/gsmsym_gen_*.jsonl and Study 11 out/arm11c. Replay with analyze12.analyze_arm12a(accuracy_only=True).

## MathNet blind audit

The three model families agreed unanimously on 82.20% of 309 non-control responses (Fleiss' kappa 0.7235). They unanimously accepted 22/45 nonduplicate references. Graders saw 242 initial non-control packets, 62 additions and five new replacements among ten decoys. The 30 original diagnostic grades never enter the Study 12 estimates. Symbolic grading remains on rows outside the audited set.

Qwen3-8B at both token budgets scored 27/45 originals versus 26/45 renamed problems (+2.22 points, 95% interval −11.11 to +15.61). Matched regenerations scored 70/135 and 71/135. None of the four contrasts passed Holm correction. Agreement among automated judges cannot establish mathematical correctness. Source file is out/arm12c_summary.json.

## Provenance

No internet was specified for original runs. Network isolation was not recorded independently for prior model calls. Recovery runs block network sockets. The 12-30-2026 CPU jobs use float32 and enforce the original maximum discrepancy below 0.0001 nats/token. Paid API spend was $0.00.

**TLDR-end:** [MathNet: Study 12] The overall accuracy gap is measurable. Reference-conditioned tests remain inconclusive.
