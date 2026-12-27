# Exp 10 QA consensus (2-CLI, non-Anthropic)

**Date:** 2026-12-27 (CT)
**Reviewers:** `personal-codex` (`codex exec`) and `cursor-ultra` (`agent`, grok-4.7-high), run read-only on Brando's Mac in `~/mathnet_qa_tmp/exp10/`. Zero Anthropic/Claude usage. $0 paid API.
**Reviewer files:** `qa_personal_codex.md`, `qa_cursor_ultra.md`.

## Agreement

- Both reviewers independently reproduced the headline accuracy, same-pass NLL, OLS and locked-rule arithmetic from the raw JSONL. cursor-ultra reported 0 mismatches. personal-codex reproduced the principal arithmetic and the published confidence intervals.
- Both say the locked mechanical label `naturalness_and_surface_confound_dominant` is computed correctly and scientifically overclaims. The defensible reading is **mixed / family-specific** (`mixed_or_family_specific_signal`).
- Both say the pre-QA sentence in results.md §2, that renaming did not make the originals harder and that the Qwen3-8B gap is not explained by canonical variable names, misreads the comparison. ORIG is 55.56% and ISO_v2 is 42.22%; all six Qwen3-8B original-over-ISO_v2 wins are `var_rename` items, and the wording-only controls are 0.
- Both note that the Qwen3-8B 4,096-token fallback has no Phi-4 grades, so HYB2_phi4 is unavailable there, and that the SymPy v2 ORIG − MATCHED interval includes 0 at 4,096.
- Both note that non-Qwen ORIG/MATCHED rows are reused from Exp 09 on different hardware, so non-Qwen ORIG − ISO_v2 is a cross-run contrast.

## Findings checked against the saved files, and what changed

| Finding | Check | Action |
|---|---|---|
| Codex MAJOR: 34 Infini-gram records had `count=null` and `error=null`; full-question counts valid for 215/225 | Confirmed: 34 such records. The assembler treated a null count as 0. | Requeried all 34 with curl (`retry_corpus_nulls.py`). All returned integer counts. After the retry, 225/225 full-question counts and 9,825/9,825 queries have integer counts, and full-question hits remain 0 on all 5 indexes. `assemble_corpus_overlap.py` now refuses to assemble if any count is missing. |
| Codex CRITICAL: Qwen3-8B `diff_eq_terminal_velocity#0` answers `u = E/B`, omitting `w`; Phi-4 marked it correct | Confirmed from the saved response. Qwen3-14B's answer includes `w`. | Registered grades unchanged. Illustrative sensitivity in `numbers10.json` → `post_qa_sensitivity`: ORIG − MATCHED +8.89 [−0.74, +19.26]; ORIG − ISO_v2 +11.11 [+0.00, +22.22]. |
| Codex MAJOR: toroid original credited despite coefficient `2e-24 N/d` | Confirmed for Qwen3-8B. | Added to the sensitivity: with both originals flipped, +6.67 [−2.22, +16.30] and +8.89 [+0.00, +20.00]. |
| Codex MAJOR: coaxial-cable ISO_v2 gives all three regions, but only the last box `B = 0` was extracted | Confirmed for Qwen3-8B and Qwen3-14B. | Added: with that ISO_v2 row credited as well, Qwen3-8B is +6.67 [−2.22, +16.30] and +6.67 [−2.22, +15.56]. |
| Codex MAJOR: point-charge reference says the field points towards the particle, but q = +5 nC | Confirmed. Both Qwen models answered "away" and were graded wrong on ORIG and ISO_v2. | Sensitivity if both are credited: Qwen3-8B +13.33 [+3.70, +24.44] and +13.33 [+4.44, +24.44]. This error does not create the gap. |
| Codex: degree notation makes SymPy v2 abstain (`scalar_no_cand_num`) | Confirmed that SymPy abstains, but HYB2_phi4 then uses Phi-4, which marked the angle answers correct. | No HYB2 change. Not treated as a primary-grader error. |
| Codex: 10 of 421 Phi-4 fallbacks unparsed | Not reproduced on the primary files. 2 primary Phi-4 outputs are unparsed and scored incorrect (cursor MINOR 4). | Disclosed the 2 rows. |
| Both MAJOR: §2 Qwen3-8B interpretation | Confirmed. | Sentence replaced with the measured direction, the concentration in `var_rename`, and a statement that the pattern does not identify the cause. Duplicate-aware check added: dropping the Statics copy gives +11.36 [+2.27, +21.21] (ORIG − MATCHED) and +11.36 [+2.27, +20.45] (ORIG − ISO_v2). |
| Codex MAJOR: "4/5 pass only via null O−M" is wrong | Confirmed. 4/5 pass via the null branch, but only 3/5 exclusively; Mistral also passes the share branch. | Corrected. |
| Codex/cursor: fallback grading incomplete | Confirmed. | Disclosed as a protocol deviation from §B4. |
| Codex: unchanged ISO questions differ across runs | Confirmed: responses changed Llama 22/29, DeepSeek 21/29, Mistral 24/29; hybrid grades changed 3, 4 and 2 of 29. | Disclosed. |
| Minors: CPU offload, NLL matched denominator 442 vs accuracy 135, OpenWebText span in 2 documents, `analyze10.py` docstring, missing consensus file, mercury2 vs skampere1 | Confirmed where checked. | Disclosed or fixed in results.md / analyze10.py. Rounded share values (28.5 vs 28.6; 85.5 vs 85.7) were left unchanged; they do not change the locked label. Clean `var35`/`word10` breakdowns and the wording-validator docstring were not changed. |

## Consensus reading

Keep `naturalness_and_surface_confound_dominant` only as the mechanical output of the pre-registered rule. The scientific reading is `mixed_or_family_specific_signal`:

- Originals have lower question+reference NLL than matched regenerations on all 7 models in the same-pass scoring.
- ISO_v2 raises NLL, but ORIG − ISO_v2 is only 21.8–31.7% of ORIG − MATCHED for the five targets.
- Pythia subtraction removes most of the per-token gap for 4/5 targets, but the residual depends on the reference model and on token vs character normalization.
- Under the registered HYB2_phi4 grades, non-thinking Qwen3-8B scores higher on originals than on MATCHED (+11.11 [+2.22, +20.74]) and ISO_v2 (+13.33 [+4.44, +24.44]). Those intervals are sensitive to a few grade corrections, weaker under SymPy v2, and not confirmed under the 4,096-token SymPy fallback.
- Qwen3-14B ORIG − MATCHED is +0.00 [−8.15, +8.89] under the Exp 10 prompt. The earlier Exp 05 gap is confounded by prompt, answer format, grader and hardware.
- Non-Qwen accuracy gaps are compatible with zero, and the non-Qwen ORIG − ISO_v2 comparison is cross-run.
- No exact full-question copy of the 45 originals was found in the five Infini-gram indexes or in OpenWebText. This does not rule out paraphrased or partial exposure.

Neither pretraining memorization nor a dominant surface-form explanation is established.
