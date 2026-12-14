# QA: cursor-agent --model grok-4.7-high --mode ask (Mac, 13 Dec 2026 ~23:45 PT)

The default model was refused ("not included in your weekly usage"), so an included model was used; no credits bought. Output verbatim:

The registered rule really does return “confirmed,” and the positive control shows the tests can catch blatant memorization. The write-up then walks that call back. Those two claims are compatible only when every public sentence keeps both, and the table currently puts some base-model numbers under the instruct-model headers.

## 1. Verdict

The locked rule is: for at least one model, the matched-gap interval lies above zero and the base-model NLL difference (original minus matched) lies below zero. Both families meet it. Qwen3-8B’s gap is 11.5 [1.4, 22.3] and Qwen3-8B-Base’s NLL difference is −0.364 [−0.442, −0.283]. Qwen3-14B’s gap is 17.9 [6.5, 29.7] and Qwen3-14B-Base’s NLL difference is −0.488 [−0.576, −0.403]. **H2 “confirmed” follows from the rule.**

The dual reading is honest in `results.md` and in the section’s Reading paragraph: the rule returns “confirmed,” and the authors’ assessment is inconclusive, leaning against recall. It is not stated the same way in all three places.

- `results.md`: “inconclusive, leaning against recall.”
- Section Reading: “inconclusive about recall, leaning against it.”
- Abstract: “inconclusive” only. The lean is gone.
- The section’s Result paragraph says the recall hypothesis is confirmed and stops there. The walkback is a later paragraph. “By the registered rule” is what keeps those sentences from contradicting each other.

The abstract also treats the 11.5- and 17.9-point gaps as what “meets our registered criterion.” The criterion has two legs. The NLL leg is real in the tables, and it is the leg Addendum A1 undermines.

## 2. Numbers

Primary gaps, counts, and auto-check intervals in the section table match `results.md`: 28/45, 224/442, 32/45, 235/442, 44/45, 71/442; gaps 11.5 [1.4, 22.3], 17.9 [6.5, 29.7], 81.7 [72.7, 89.3]; auto-check 8.3 [−3.8, 19.7], 9.6 [−3.8, 23.3], 63.2 [50.4, 75.3]. Rounded NLL matches the **base** rows, which the caption names: −0.364 [−0.442, −0.283] → −0.36 [−0.44, −0.28]; −0.488 [−0.576, −0.403] → −0.49 [−0.58, −0.40]; −1.596 [−1.746, −1.452] → −1.60 [−1.75, −1.45]. GPT-2 XL −26.35 [−44.03, −12.75] → −26.4 [−44.0, −12.8]. Abstract 81.7, 11.5, and 17.9 match. I did not check the abstract’s other numerals (11 to 27 points, 2.9%, 27.6%, 1.2%, 91.8%, 0.7%, 0.8%). They are not in this `results.md`.

Mismatches, each one:

1. **M under the header Qwen3-8B** is −5.58 [−8.24, −3.06]. In `results.md` that interval is Qwen3-8B-Base. Qwen/Qwen3-8B is −1.95 [−3.62, −0.04]. The caption says the NLL row is base models. It does not say that for M.
2. **M under the header Qwen3-14B** is +0.63 [−1.61, +3.62], which is Qwen3-14B-Base. `results.md` has no M for Qwen/Qwen3-14B, the model that has 71.1% (32/45) in that same column.
3. **16-token cell under Qwen3-14B** is 0/45. Table B reports 0.00 vs 0.00 for Qwen3-14B-Base, Qwen3-8B-Base, and Qwen/Qwen3-8B. It has no continuation row for Qwen/Qwen3-14B. The Qwen3-8B cell 0/45 does match Qwen/Qwen3-8B.

Absent from `results.md`, so unchecked: “89% of originals, 71% of matched regenerations” with every number at most 10, and LoRA “rank 16, 10 epochs.”

## 3. Overclaims, caveats, post hoc

Addendum A1 is clearly post hoc in `results.md` (including “committed before its run”), in the section heading, in the table caption on M, and in the abstract.

The overclaim is the verb **explained**. A1’s calibrated M is null for Qwen3-14B-Base (+0.63 [−1.61, +3.62]). It excludes zero for Qwen3-8B-Base (−5.58 [−8.24, −3.06]) and for Qwen/Qwen3-8B (−1.95 [−3.62, −0.04]), against −30.03 [−35.38, −24.74] for the control. “Small” in the A1 bullet is right. “The likelihood evidence is explained” in the overall reading, and the same idea in the section Reading and the abstract, is too strong for the 8B rows.

`results.md` calls three checks post hoc. Only A1 is an addendum (`analyze_a1.py`). Verbatim continuation and the auto-check gap are in the main tables. The section then puts verbatim and the auto-check inside the post-hoc paragraph. Split those labels.

The abstract’s “no model continues an original verbatim” contradicts the control’s 0.87. The section correctly says no pretrained model. The control cell should be 0.87 vs 0.03, which is what `results.md` reports.

Caveats present in `results.md` and missing from the section: judge–auto agreement 60.4% (14B) and 63.4% (8B); for Qwen3-8B the small-numbers gap 12.4 [−0.1, 24.8] and the answered-only gap 8.6 [−0.7, 19.1] include zero; 5 vs 2 generators for the 8B concentration (the section gives only 14B’s 9 vs 1); residual difficulty after digit-count matching; the LoRA judge was run twice and the reported file is the rerun. P2 is marked Missed even though B2 for Qwen3-8B-Base includes zero (+0.042 [−0.005, +0.087]).

## 4. Publishability

**arXiv:** one revision away. Fix the three table attributions, put the same overall sentence in the abstract, and stop saying the 8B likelihood leg is explained. The limitation bullet already matches the real design limits (digit counts, 45 of 98, one sample, GPT-2 XL post hoc).

**ICML 2027 workshop:** acceptable after that revision. A locked rule, a positive control that hits (81.7 [72.7, 89.3]; NLL −1.596 [−1.746, −1.452]; continuation 0.87 vs 0.03), and a public walkback is what a workshop on evaluation wants.

**Main-track ICML** is blocked by the result you actually have. The confirmatory call is “confirmed,” and the conclusion you stand behind is inconclusive, with the rebuttal of the NLL leg coming from a post-hoc addendum on 33 generators. The gap rests on 45 originals, one temperature-0 sample, a same-family judge that agrees with the automatic check on 60.4–63.4% of rows, and a digit-count match that leaves difficulty and the ≤10 share unbalanced. The control is LoRA on the same 98 originals, so it shows the battery detects strong memorization. It does not show that an 11–18 point residual is the same phenomenon. Scope is open Qwen3 only.

The experiment that would change my mind: pre-register the swap calibration against GPT-2 XL and one further reference model with no plausible exposure, on these generators, and add a milder positive control (short LoRA, or LoRA on a subset of the originals) aimed at a gap near 11–18 points. I would treat recall as supported if, for a pretrained model, the auto-check gap interval lies above zero and the calibrated M interval lies below zero at a magnitude comparable to that milder control. I would treat the lean against recall as earned if both reference models give an M interval that includes zero and both auto-check intervals include zero.

I used only the text in your message. I did not open `numbers05.json`, `PROTOCOL.md`, or the rest of the paper.

VERDICT_CONSISTENT: no; NUMBER_MISMATCHES: 3; TOP_3_FIXES: (1) Give base and instruct models separate columns, and print Qwen/Qwen3-8B’s M as −1.95 [−3.62, −0.04] rather than the 8B-Base value −5.58 [−8.24, −3.06]. (2) Use one sentence in the abstract, the Result paragraph, and results.md: the registered rule returns confirmed, and the overall assessment is inconclusive, leaning against recall; say the 14B-Base likelihood leg is null and the 8B calibrated M intervals still exclude zero. (3) Label only Addendum A1 as post hoc, and move verbatim continuation, the auto-check gaps, the 60.4%/63.4% agreement, and the 8B secondary intervals that include zero into the pre-specified result.
