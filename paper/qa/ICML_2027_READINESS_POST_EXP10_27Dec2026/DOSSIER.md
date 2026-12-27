# Post-Exp-10 ICML 2027 / award readiness dossier (27 Dec 2026)

Question from Brando: honestly, is this project ready to submit to ICML 2027, and could it be an award paper?

Please reassess after Experiment 10. Read:
- `PRIOR_CONSENSUS_26Dec2026.md`: the previous 2-CLI consensus (as-is 3/10 Reject; honest rewrite 5–6/10 Borderline; award not realistic).
- `EXP10_results.md` and `EXP10_QA_CONSENSUS.md`.
- `README.md`, especially "Experiment Impact Ranking for the ICML 2027 Paper".
- The manuscript sources in `../../` (`main.tex`, `body.tex`, and the section files). They were not edited for Exp 10.

What Exp 10 did, relative to the 26 Dec next-step list:
- CPU reanalysis of Exp 05–09 with equal generator weighting and invalid-reference exclusions.
- Repaired ISO_v2: 45/45 validation pass.
- Reran Qwen3-8B and Qwen3-14B non-thinking, one prompt, 2,048 tokens, on ORIG / ISO_v2 / MATCHED.
- Same-pass NLL for 7 models.
- Source-overlap audit: Infini-gram full-question queries for 45/45 originals on Pile-train, Pile-val, RedPajama, Dolma-v1.7 and C4-train; exhaustive sliding windows for 25/45 and lightweight number-bearing 12-grams for 20/45; local OpenWebText scan of 8,013,769 documents.

Not done: blinded human audit; controlled-exposure calibration; GSM-Symbolic / Putnam-AXIOM transfer; manuscript rewrite; ICML 2027 style and anonymization.

Please answer concisely:
1. Score and decision for the paper as it stands today.
2. Score and decision if the manuscript is rewritten honestly around Exp 05–10.
3. Award outlook.
4. What Exp 10 changed relative to the 26 Dec assessment.
5. The single highest-value remaining next step, and the next two after it.
Do not invent numbers. Quote only numbers present in the supplied files.
