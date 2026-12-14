# QA consensus for Study 05 (13 Dec 2026)

Reviewers: Gemini (agy, --effort high) and cursor-agent (grok-4.7-high). Both: VERDICT_CONSISTENT no, NUMBER_MISMATCHES 3.

Agreed by both, applied:
1. Table M row showed base-model values under instruct headers -> rows labelled "base", caption states NLL/M use the base models, n = 33 generators for M; Qwen3-8B (instruct) M -1.95 [-3.62, -0.04] now in text.
2. Abstract "no model continues verbatim" contradicted the control's 0.87 -> "no pretrained model".
3. "Likelihood evidence is explained by naturalness" too strong (8B-Base M -5.58 and 8B M -1.95 exclude zero) -> "largely shared by a reference model with no plausible exposure"; 8B-vs-14B dissociation stated.
4. Verdict wording differed (abstract dropped "leaning against") -> one wording everywhere: registered rule returns "confirmed"; overall assessment "inconclusive". Gemini asked to drop the lean; cursor said the lean is earned only if every reference-adjusted M includes zero, which fails for 8B. Consensus: drop "leaning against".
5. Missing caveats added: unmatched gaps (12.4, 16.7), 8B answered-only 8.6 [-0.7, 19.1] and small-numbers 12.4 [-0.1, 24.8], 8B concentration 5 vs 2, judge-auto agreement 60-63%, Qwen3-0.6B-Base M; positive control called heavy deliberate contamination (power for light exposure unmeasured).
6. 89%/71% small-number shares were not in results.md -> recomputed from matched.jsonl (40/45, 315/442, 247/450) and added; text explains digit-count matching does not fix magnitudes.
7. Post-hoc labelling: only A1 is post hoc; verbatim continuation and the automatic check moved to the pre-specified result.
8. "reference-calibrated" -> "reference-adjusted".

Publishability (both): arXiv after these fixes; ICML 2027 workshop acceptable; main track blocked by an unaudited judge (60-63% agreement with the automatic check), 45 generators / one Qwen family / one sample, no closed frontier model, a heavy-only positive control, and the A1 rebuttal being post hoc.
Suggested next experiments: hand audit of judge-vs-check disagreements (both); accuracy on the A1 number-swapped originals (Gemini); a milder positive control and a second unexposed reference model, pre-registered (cursor).
