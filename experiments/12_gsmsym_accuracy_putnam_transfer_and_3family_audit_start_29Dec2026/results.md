# MathNet Study 12 results, 12-30-2026

**Status:** COMPLETE (started 12-29-2026). **Last updated:** 12-30-2026.
As of 12-30-2026 the original and regenerated questions differ in accuracy. The data do not identify the mechanism behind that difference.

| Phase | Status | Evidence |
|---|---|---|
| Lock | DONE | Original plan 5304ef9. Recovery amendment 9a946a2 preceded replacement scoring. |
| 12A | DONE | All 2,400 generations replayed. All 400 Qwen3-8B instruct likelihoods recovered. |
| 12B | DONE | GPT-2-XL and six recovered panels passed. All six first attempts remain separate. |
| 12C | DONE | 45 references, 309 non-control packets, no reuse of the 30 control grades. |

## GSM-Symbolic accuracy

On 12-29-2026, five primary models solved 374/500 originals and 1,034/1,500 symbolic variants. Equal weighting of the 100 templates gives +5.87 percentage points (95% interval +2.40 to +9.67). One of five individual tests passed Holm correction. Llama-3.1-8B-Instruct solved 81/100 versus 211/300, a gap of +10.67 points (adjusted p = 0.034995). Accepting the last number when the strict parser failed reduced its gap to +6.67 points. Across four subsets where an older model assigned the variant at least as high a likelihood, none passed Holm correction. Two intervals excluded zero. Both of the protocol's directional decision rules therefore fail.

None of four likelihood predictors passed Holm correction in 1,500 paired observations clustered by 100 templates. The largest positive coefficient was +13.530 points per nat/token (95% interval −2.929 to +31.079, adjusted p = 0.492352) for the target question-and-answer advantage after subtracting Pythia. The data allow substantial effects. The replacement instruct panel passed the numerical check at 0.000001.

Sources are [the accuracy and regression summary](out/arm12a_summary.json), [response and likelihood rows](out/arm12a/) and Study 11 out/arm11c. Replay with analyze12.analyze_arm12a().

## Putnam-AXIOM temporal control

On 12-30-2026 all seven panels passed the registered numerical check (maximum discrepancy 0.000003 nats per token). Each panel contains 100 originals and 300 variant rows, including a repeated variant wording. The 13 templates from 2021 and 2023 postdate both reference corpora. A negative difference means the reference model assigns lower negative log likelihood to the original. The intervals use 10,000 template bootstrap samples. Two-sided exact sign flips use all 8,192 sign vectors with Holm correction across these four tests.

| Older model | Text | Original minus variant, nats/token (95% interval) | Adjusted p |
|---|---|---|---|
| GPT-2-XL | Question | −0.3094 [−0.4304, −0.1936] | 0.002931 |
| GPT-2-XL | Question and answer | −0.1068 [−0.1455, −0.0678] | 0.002931 |
| Pythia-6.9B | Question | −0.4292 [−0.5771, −0.2788] | 0.002931 |
| Pythia-6.9B | Question and answer | −0.1510 [−0.1993, −0.1042] | 0.000976 |

All four later-exam gaps favor originals. Earlier mathematical versions and shared conventions remain possible. Across all 100 templates, two of five target residuals after subtracting Pythia on question and answer tokens passed Holm correction, in opposite directions. Qwen3-8B-Base gave −0.0285 [−0.0441, −0.0137] (adjusted p = 0.000500) and Qwen3-14B gave +0.0184 [+0.0047, +0.0333] (0.042396). The five-target mean residual difference between 85 early and 13 later templates was −0.0048 [−0.0264, +0.0170] (permutation p = 0.743226, unadjusted). Two 2020 templates enter the overall panel only. This temporal contrast does not isolate exposure.

See [all model, era, normalization and variation tables](out/arm12b_summary.json), [row scores](out/arm12b/), [initial failures](out/initial_parity_failures/) and the [registration history](REGISTRATION_DISCLOSURE.md). From this directory, run `python3 -c 'import analyze12 as a; a.analyze_arm12b()'` without network access.

## MathNet blind audit

The three model families agreed unanimously on 82.20% of 309 non-control responses (Fleiss' kappa 0.7235). They unanimously accepted 22/45 nonduplicate references. Graders saw 242 initial non-control packets, 62 additions and five new replacements among ten decoys. The 30 original diagnostic grades never enter the Study 12 estimates. Symbolic grading remains on rows outside the audited set.

Qwen3-8B at both token budgets scored 27/45 originals versus 26/45 renamed problems (+2.22 points, 95% interval −11.11 to +15.61). Matched regenerations scored 70/135 and 71/135. None of the four contrasts passed Holm correction. Agreement among automated judges cannot establish mathematical correctness. Source file is out/arm12c_summary.json.

## Provenance

No internet was specified for original runs. Network isolation was not recorded independently for prior model calls. Recovery runs block network sockets. The 12-30-2026 CPU jobs use float32 and enforce the original maximum discrepancy below 0.0001 nats/token. Paid API spend was $0.00.

**TLDR-end:** [MathNet: Study 12] The accuracy gap is measurable. Both older models also favor later exam originals, so neither comparison identifies training exposure.
