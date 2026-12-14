# QA: Gemini via agy -p --effort high (Mac, 13 Dec 2026 ~23:35 PT)

Prompt: qa_prompt.txt. Output verbatim:

**Bottom line:** Study 05 (`experiments/05_matched_recall_positive_control_start_13Dec2026/`) is methodologically honest—reporting missed pre-registered predictions (`P1`, `P2`) and a triggered decision rule (`H2`, the recall hypothesis) rather than hiding them is a real strength—but it has **3 factual/table mismatches** against `results.md`, a **verdict wording mismatch** between the abstract and body, and **major evaluation blockers** (unvalidated judge with 60–63% automatic-check agreement, small scope, and confounded matching) that block main-track International Conference on Machine Learning (ICML) acceptance.

---

### 1. Pre-registered rule & verdict consistency
- **Does the triggered rule follow from `results.md`?** **Yes** (taking the locked rule as stated in `sec_controls.tex`, since `PROTOCOL.md` is not included here). Both pretrained models meet both legs: matched accuracy gaps above zero—Qwen3-8B `+11.5 [1.4, 22.3]` and Qwen3-14B `+17.9 [6.5, 29.7]` percentage points (95% bootstrap confidence interval, CI)—and base-model negative log-likelihood (NLL) differences (original minus matched) below zero—Qwen3-8B-Base `-0.364 [-0.442, -0.283]` and Qwen3-14B-Base `-0.488 [-0.576, -0.403]` nats/token.
- **Is the overall reading honest and non-contradictory?** **Honest, yes; slightly tense on "leaning against."** Overriding a pre-registered decision rule is defensible when a post-hoc diagnostic shows the rule's instrument was confounded—here, GPT-2 XL (no plausible exposure) shows a massive original-minus-swapped NLL difference (`D = -26.35 [-44.03, -12.75]` nats/question on `33/33` generators). However, **"leaning against recall" is slightly too strong** without explaining why Qwen3-8B-Base still has a negative reference-subtracted signal (`M = D - D(GPT-2 XL) = -5.58 [-8.24, -3.06]` nats/question, and Qwen3-8B instruct has `M = -1.95 [-3.62, -0.04]`) while Qwen3-14B-Base is null (`M = +0.63 [-1.61, +3.62]`) despite having the *larger* accuracy gap (`+17.9` vs `+11.5`). Framing this as a **dissociation** (the model with the larger accuracy gap has zero number-specific likelihood signal) is cleaner than claiming naturalness explains everything.
- **Stated the same way across abstract, `sec_controls.tex`, and `results.md`?** **No.** `results.md` (`"inconclusive, leaning against recall"`) and `sec_controls.tex` (`"inconclusive about recall, leaning against it"`) match, but the **abstract drops "leaning against"** and states only `"we read recall in these models as inconclusive."` Align all three—preferring `"inconclusive"` (without `"leaning against"`) so reviewers do not read the override as moving the goalposts.

---

### 2. Exact number mismatches (`sec_controls.tex` and `abstract` vs. `results.md`)
All accuracy percentages, counts (`k/45`, `k/442`), matched gaps, automatic-check gaps, and rounded NLL/`D` values match `results.md`, **except for 3 substantive mismatches** (plus minor formatting/rounding items):

1. **`sec_controls.tex` Table `tab:controls`, row `$M$ (post hoc)` (wrong model mapped to column header):**
   - Column 1 (`Qwen3-8B`) prints **`-5.58 [-8.24, -3.06]`**, which in `results.md` is **`Qwen3-8B-Base`**; `results.md` reports **`-1.95 [-3.62, -0.04]`** for `Qwen3-8B`.
   - Column 2 (`Qwen3-14B`) prints **`+0.63 [-1.61, +3.62]`**, which is **`Qwen3-14B-Base`** (`Qwen3-14B` instruct was not run in Addendum A1).
   - The caption restricts `(base models; the fine-tuned model for the control)` to the `NLL` sentence only and omits that `$M$` uses `n = 33` generators (not 45).
2. **`sec_controls.tex` prose (unbacked numbers absent from `results.md`):**
   - `"share of questions with every number at most 10: 89% of originals, 71% of matched regenerations"` does not appear anywhere in `results.md` (which only reports `(ii) small numbers only (35 gens)`). Either add these counts/denominators to `results.md` or verify and reconcile them with the 35-generator subset.
3. **`abstract` (factual error vs. `results.md`):**
   - `"no model continues an original verbatim"` contradicts `results.md`, where the Low-Rank Adaptation (LoRA) positive-control model (`Qwen3-8B+lora`) continues **`0.87`** (87%) of originals verbatim. Must say `"no pretrained model"`.

*Minor precision/formatting notes (not counted above):*
- Rounding is accurate but inconsistent in decimal places (`NLL` 2 vs 3 d.p.; GPT-2 XL `D` `-26.4 [-44.0, -12.8]` vs `-26.35 [-44.03, -12.75]`).
- Prose says `"11 to 18 points"` (`sec_controls.tex`) / `"11-18"` (`results.md`) for `11.5` and `17.9` (truncating `11.5` to `11`; write `11.5 and 17.9` or `12 to 18`).
- `tab:controls` mixes units in one row (`0/45`, `0/45`, `0.87`) and cites `a1_numbers.json` plus `rank 16, 10 epochs`, neither of which appears in `results.md`.
- `limitation bullet` says `"two Qwen3 models"` when Study 05 actually uses two Qwen3 sizes across base + instruct (`Qwen3-8B`, `Qwen3-14B`, `Qwen3-8B-Base`, `Qwen3-14B-Base`), plus `Qwen3-0.6B-Base` and the `Qwen3-32B` judge.

---

### 3. Overclaims, missing caveats, confusing wording & post-hoc labeling
- **Post-hoc labeling:** **Clearly labelled** as post hoc in `results.md`, `sec_controls.tex` (paragraph heading, table row, caption), `abstract`, and `limitation bullet`.
- **Overclaims & omitted counter-evidence:**
  - **Over-broad naturalness claim:** `"the likelihood evidence is explained by how natural the original numbers are"` ignores `Qwen3-8B-Base` (`M = -5.58 [-8.24, -3.06]`) and `Qwen3-8B` (`M = -1.95 [-3.62, -0.04]`).
  - **Missing secondary results from `results.md` that matter:** `sec_controls.tex` omits (a) **`(iii) answered only`**, where removing truncated items (`0/45` originals vs `19/442` matched for Qwen3-8B) drops Qwen3-8B's gap from `11.5 [1.4, 22.3]` to **`8.6 [-0.7, 19.1]`** (crossing zero); (b) **unmatched gaps** (`+12.4` for 8B, `+16.7` for 14B), showing digit matching barely moved the gap; (c) **`Qwen3-0.6B-Base`'s numbers** (`D = -26.34`, `M = +0.00 [-1.43, +1.82]`), even though the text cites it; and (d) **prefix-continuation similarity (`B2`)** (`+0.052 [+0.016, +0.087]` for 14B-Base) and `Min-K20`.
  - **Unrealistic positive control:** 10-epoch LoRA on 98 originals collapses matched accuracy (`50.7% -> 16.1%`, gap `+81.7`). This proves sensitivity only to *extreme, catastrophic overfitting*—not to subtle pretraining contamination. Qualify `"deliberate contamination"` in the abstract as `"heavy/strong"` (as `sec_controls.tex` does in `Reading`).
  - **Missing caveat in `limitation bullet`:** Add that Addendum A1 covers only **`33/45` matched (`33/98` total) generators**, that judge–auto-check agreement is only **`60.4–63.4%`** with no human audit, and that **no closed frontier model** was tested.
- **Terminology & wording:**
  - Replace `"reference-calibrated"` / `"Calibrated against GPT-2 XL"` with **`"reference-adjusted"`** or **`"reference-subtracted"`** (in ML, *calibration* refers to probability calibration).
  - Fix ambiguous grammar in `sec_controls.tex`: `"M is null for Qwen3-14B-Base, small for Qwen3-8B-Base, and about one fifth of the positive control's"` reads as if both are one fifth; write `"small for Qwen3-8B-Base (about one fifth of the positive control's)"`.
  - Explain why `"every number at most 10"` is still `89%` vs `71%` *after* digit-count matching (a reviewer will immediately flag this as a matching failure).

---

### 4. Publishability
- **arXiv preprint:** **Ready after fixing the 3 mismatches, table labels, and verdict alignment.** The pre-registered discipline and honest post-hoc audit are above average for arXiv.
- **ICML 2027 workshop:** **Ready after those fixes plus a brief human audit of judge vs. auto-check disagreements** (e.g., 30–50 rows). "Digit-matched regeneration gaps and unadjusted NLL false-positive due to number naturalness" is a sharp workshop contribution.
- **Main-track ICML blockers:**
  1. **Unvalidated grader (`60.4–63.4%` agreement):** Without a human audit of judge vs. automatic-check disagreements, reviewers cannot tell whether the automatic check has false negatives or the Qwen3-32B judge is biased toward originals.
  2. **Narrow model/item coverage & wide CIs:** Only 2 models from one open family (Qwen3 8B/14B; zero closed frontier or second open family), `45/98` generators (`33/98` in A1), and 1 greedy sample.
  3. **No realistic weak-contamination calibration of power:** 10-epoch LoRA collapsing matched accuracy to `16.1%` does not show the test can detect 1–3 exposures during pretraining.
  4. **Unexplained surviving accuracy gap:** Matched gaps (`+11.5`, `+17.9`) equal unmatched gaps (`+12.4`, `+16.7`), so digit matching did not isolate the cause. **One feasible test that would change my mind:** evaluate Qwen3-8B and Qwen3-14B *accuracy* on the **33 A1 number-swapped originals** (same wording/symbols, swapped numbers). If the accuracy gap vanishes on number-swapped originals (original vs. swapped = 0), then wording/symbolic complexity—not memorization—caused the gap; if it persists while `M ≈ 0`, that points to number-magnitude difficulty rather than specific-number recall.

---

### Ranked next steps
- `[p 10/10]` Fix the 3 number/wording mismatches (`tab:controls` `$M$` base-model labels + `n = 33`, `89%/71%` provenance in `results.md`, `"no pretrained model"` in `abstract`) and align the verdict phrasing across all three files.
- `[p 9/10]` Add the omitted secondary numbers (`Qwen3-0.6B-Base`, `Qwen3-8B` answered-only `8.6 [-0.7, 19.1]`, unmatched gaps), explain the 8B-vs-14B `M` dissociation, and replace `"reference-calibrated"` with `"reference-adjusted"`.
- `[p 8/10]` Before workshop/main-track submission, run a small human audit of judge vs. automatic-check disagreements and run accuracy on the 33 A1 number-swapped originals.

**TLDR-end:** [mathnet: study-05-icml-review]

VERDICT_CONSISTENT: no; NUMBER_MISMATCHES: 3; TOP_3_FIXES: (1) Fix tab:controls $M$ row mislabeling (Qwen3-8B column shows Qwen3-8B-Base -5.58 instead of Qwen3-8B -1.95; mark base rows and n=33) and fix abstract "no model" -> "no pretrained model"; (2) Back up or reconcile the unverified "89% / 71%" (numbers <= 10) stats in results.md and report omitted secondary numbers (Qwen3-0.6B-Base, Qwen3-8B answered-only 8.6 [-0.7, 19.1], unmatched gaps); (3) Align the verdict across abstract, sec_controls.tex and results.md (drop "leaning against" or explain the Qwen3-8B-Base M=-5.58 vs Qwen3-14B-Base M=+0.63 dissociation) and replace "reference-calibrated" with "reference-adjusted".
