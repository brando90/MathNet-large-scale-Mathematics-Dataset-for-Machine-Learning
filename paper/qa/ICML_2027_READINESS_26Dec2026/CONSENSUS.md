# MathNet — ICML 2027 & Award-Paper Readiness: 2-CLI Non-Anthropic Consensus (26 Dec 2026)

**Question from Brando:** "honestly, what is the state of this project? Do you think it's ready to be submitted (given the results, the manuscript might need more work), to ICML 2027? Or be a award paper? Be as honest as possible."

**Reviewers (zero Anthropic/Claude):**
1. `personal-codex` (`codex exec`, gpt-6.3-astra) — `qa_personal_codex.md`
2. `cursor-ultra` (`agent --model grok-4.7-high`) — `qa_cursor_ultra.md`

Both read `DOSSIER.md`, the current manuscript text, Exp 05–09 results, and the Exp 09 QA consensus.

## Consensus answer
**Not ready to submit today, and not an award paper.** The experiments are careful and increasingly informative, but the manuscript stops at study 06, is in ICML 2026 style, is 13 pages and not anonymized, and its headline conclusion is that recall is "inconclusive". Exp 07–09 are not in the paper yet.

| Scenario | personal-codex | cursor-ultra (grok-4.7-high) | Consensus |
|---|---|---|---|
| As-is today | 3/10, **Reject** | 3/10, **Reject** | **3/10, Reject** |
| After honest rewrite including Exp 07–09 | 5/10, **Borderline** (a favorable reviewer could say Weak Accept) | 6/10, **Borderline** (Weak Accept upside if claims stay within the QA reading) | **5–6/10, Borderline**; Weak Accept only with the repair experiments below |
| Award contender | 9/10 conditional, **Oral** at best; needs known-exposure calibration + external replication | 8/10 conditional, **Oral** at best; Best Paper not realistic | **Not realistic for ICML 2027**; Oral is the ceiling even with a much stronger paper |

## Strongest publishable thesis
Original-versus-regenerated comparisons on a generator benchmark do not, by themselves, identify pretraining memorization. On MathNet:
- Originals get lower NLL than matched regenerations on all 7 models in Exp 09, including Pythia-6.9B (−0.3631) and GPT-2-XL (−0.2665), which have no special link to MathNet.
- Renaming canonical variables raises NLL (Pythia −0.1329 on the 35 var_rename generators), accounting for 15.1–32.3% of the ORIG−MATCHED NLL gap over all 45 generators (31.2–44.8% within the 35).
- Renaming does not reduce accuracy on any of the 5 accuracy models (ORIG−ISO from −8.89 to +2.22 pp, no CI entirely above 0).
- Non-Qwen ORIG−MATCHED accuracy gaps are compatible with zero (pooled +1.73 [−5.43, +9.14]).
- The Qwen accuracy gap (+9.56 / +12.22 under HYB2_phi4) remains unexplained.
- Reference subtraction is reference- and scale-dependent (GPT-2-XL residuals negative for 4/5; per-character Pythia residuals negative for 5/5).

Exp 09 moves the story from "memorization gap" to a methods finding about the limits of original-vs-synthetic comparisons. Both reviewers warn against swapping an overconfident memorization claim for an overconfident "naturalness dominates" claim: the locked label `naturalness_and_surface_confound_dominant` overclaims, and the post-QA reading is `mixed_or_family_specific_signal`. Codex's suggested title: "When Regeneration Misleads: Auditing Memorization Claims in Mathematical Reasoning Benchmarks".

## Prioritized next steps (impact per effort)
**Manuscript (all $0):**
1. Rewrite title, abstract, introduction and conclusion around contamination-measurement limits and the likelihood–accuracy dissociation; make Exp 05–09 the core.
2. One central figure: raw NLL, reference-adjusted NLL and accuracy gaps per model, with Qwen regimes separated.
3. Freeze one primary grader and label every gap by grader (e.g. Qwen3-32B +11.5/+17.9 vs HYB2_phi4 +9.56/+12.22).
4. Report each pre-registered verdict next to its later checks and the final interpretation.
5. Move the character-model reconstruction/scaling to the appendix; keep the 100-copy deliberate-exposure control.
6. ICML 2027 style, 8 pages, anonymized; expand related work vs GSM-Symbolic and Putnam-AXIOM; deposit per-row graded outputs.

**Experiments:**
1. CPU reanalysis: consistent generator weighting, valid-reference exclusions (21 invalid/divergent references from Exp 08), clean-ISO subset, template-family sensitivity; analyze the generators whose matched regenerations keep the original numbers.
2. Repair the 6/35 defective ISO items and the 7/10 prefix-only wording controls, then rerun ISO (GPU, $0 API).
3. Rerun Qwen3-8B/14B on ORIG/ISO/MATCHED under one prompt and budget (Exp 05 non-thinking protocol) (GPU, $0 API).
4. Blinded human audit of reference validity and grading on a stratified sample.
5. Source-overlap audit of MathNet originals in The Pile / WebText.
6. Award path: known-exposure calibration (fresh private instances, controlled fine-tuning) and replication on an external benchmark (GSM-Symbolic / Putnam-AXIOM).
7. Closed frontier models: both reviewers rank this below the repairs; Codex advises not spending on APIs yet.

## Main reviewer risks
Causal identification (memorization vs naturalness vs difficulty), defective ISO and Qwen regime mismatch, incremental vs GSM-Symbolic/Putnam-AXIOM, n = 45 generators with repeated E&M templates, no human ground truth, conclusions sensitive to grader, weighting, reference model and normalization, sequential post-hoc narrative risk, missing deposited outputs.
