# MathNet — Evidence Dossier for ICML 2027 / Award-Paper Readiness Audit (26 Dec 2026)

Repository: github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning, branch main (Exp 08 = b01ffcd, Exp 09 = 719c774).

## Manuscript status
- `paper/main.pdf` in the repo: 13 pages, title "MathNet: A Generator-based Mathematics Dataset for Machine Learning, Revisited with Transformers", uses `icml2026.sty`. Last rebuilt at commit dfcf082 (study 06).
- The abstract/body cover: generator census (98/128 usable), character-level seq2seq/Transformer reproduction (studies 03-04), study 01 open-weight original-vs-regeneration gaps (+11 to +27 pts, not read as recall), study 05 matched regenerations + LoRA positive control, study 06 grader audit (phi-4) and number swap. Overall reading in the paper: recall "inconclusive".
- Experiments 07, 08 and 09 are NOT yet in the manuscript. No ICML 2027 formatted rewrite exists in the repo paper folder (an older Dec 17 ICML anon/arXiv build exists outside the repo).
- No closed frontier models (GPT, Claude, Gemini) have been evaluated (study 01: "frontier cells not run"). No human annotation of grades. 45 generators used in studies 05-09, many from repeated E&M templates; 98 usable generators overall.

## Experiments (numbers copied from committed results.md files)

### Exp 01 (study 01) — open-weight LLMs on originals vs regenerations
Five open-weight models score +11 to +27 pts higher on originals than regenerations, but originals use smaller numbers and thinking models were truncated more on regenerations; no recall claim. No frontier closed models.

### Exp 02 — census
98 of 128 generators usable; 98 originals + 98,000 regenerations.

### Exp 03/04 — character models
Exact match on unseen regenerations 0.0-2.9%. Adding 100 copies of each original: original EM 1.2% -> 91.8%, regeneration EM 0.7% -> 0.8% (deliberate-memorization demonstration).

### Exp 05 — matched regenerations, positive control
LoRA positive control on Qwen3-8B: gap +81.7 [72.7, 89.3]. Pretrained Qwen3-8B +11.5 [1.4, 22.3], Qwen3-14B +17.9 [6.5, 29.7] on number-matched regenerations (Qwen3-32B judge). Base-model NLL originals lower: -0.364 and -0.488 nats/token. Number-swap reference-adjusted signal largely shared with GPT-2 XL. No verbatim continuation (0/45). Reading: inconclusive.

### Exp 06 — grader audit
phi-4 judge: gaps +10.1 [-0.0, 21.1] (8B), +10.8 [0.1, 22.1] (14B). Rule-based checks include zero. Overall inconclusive.

### Exp 07 — SymPy verifier + third judge (Mistral-Small-24B)
MAJ3 gaps: 8B +11.0 [+1.6, +20.6]; 14B +17.5 [+5.7, +29.6]; LoRA +82.2. HYB: 8B +11.0 [+1.8, +20.6]; 14B +16.3 [+4.5, +28.5]. 3-judge Fleiss kappa 0.744. SymPy-only subset (25 gens, ~55% coverage) crosses zero: +2.9 [-3.7, +9.8] (8B), +4.4 [-0.4, +10.4] (14B); the gap concentrates in 20 harder generators where SymPy abstained. Verdict: grader_objection_partially_resolved_s_subset_inconclusive.

### Exp 08 — multi-part SymPy v2
S2 coverage 68.7% (8B), 65.3% (14B). Equal-weighted S2 gap: 8B +12.5 [+4.3, +22.2]; 14B +2.6 [-5.0, +10.1]. HYB2: 8B +8.2 [-1.0, +18.4]; 14B +12.3 [+1.1, +24.3]. Found 31/45 generators rename canonical variables in regenerations; 21 invalid/divergent matched/unmatched references. Verdict: grader_objection_inconclusive_s2_and_hyb2_mixed.

### Exp 09 — isomorphic renaming, independent-corpus NLL references, multi-family accuracy (QA-audited)
Arms: ISO = originals with canonical variables renamed (35 var_rename) or wording-only edits (10); NLL on 532 items for Pythia-6.9B, GPT-2-XL and 5 targets; accuracy for Qwen3-8B/14B (ORIG/ISO only in Exp 09; ORIG/MATCHED from Exp 05) and Llama-3.1-8B-Instruct, DeepSeek-Math-7B-Instruct, Mistral-7B-Instruct-v0.2 (ORIG/ISO/MATCHED, 3 matched per generator).

Raw ORIG-MATCHED NLL (nats/token, question+reference): Pythia-6.9B -0.3631 [-0.4614, -0.2695]; GPT-2-XL -0.2665 [-0.3632, -0.1699]; Qwen3-8B-Base -0.3759; Qwen3-14B -0.3697; Llama -0.4618; DeepSeek -0.3884; Mistral -0.3380.
Pythia ORIG-ISO NLL: -0.0906 [-0.1342, -0.0475] overall; -0.1329 [-0.1770, -0.0952] on 35 var_rename; +0.0576 [-0.0133, +0.1465] on 10 wording_only.
Pythia-subtracted M (per token): 8B-Base -0.0128 [-0.0824, +0.0585]; 14B -0.0065 [-0.0778, +0.0709]; Llama -0.0987 [-0.1291, -0.0710]; DeepSeek -0.0253 [-0.0867, +0.0436]; Mistral +0.0251 [-0.0601, +0.1204]. Shrink 78.6-98.2%.
GPT-2-XL-subtracted M (per token): 8B-Base -0.1094 [-0.1750, -0.0419]; 14B -0.1031 [-0.1658, -0.0372]; Llama -0.1952 [-0.2495, -0.1471]; DeepSeek -0.1219 [-0.1789, -0.0580]; Mistral -0.0715 [-0.1563, +0.0172].
Per-character Pythia-subtracted M: significantly negative for 5/5 targets (e.g. 8B-Base -0.0192 [-0.0324, -0.0059]).
ORIG-ISO share of ORIG-MATCHED NLL: 15.1-32.3% over all 45 generators; 31.2-44.8% within the 35 var_rename generators.

Accuracy (HYB2_phi4 = SymPy v2 first, Phi-4 fallback):
| Model | ORIG-MATCHED | ORIG-ISO |
|---|---|---|
| Qwen3-8B | +9.56 [-1.11, +20.89] (Exp 05) | +2.22 [-11.11, +15.56] |
| Qwen3-14B | +12.22 [+2.00, +23.11] (Exp 05) | -2.22 [-17.78, +11.11] |
| Llama-3.1-8B | -3.70 [-14.07, +6.67] | -8.89 [-22.22, +2.22] |
| DeepSeek-Math-7B | +3.70 [-6.67, +14.81] | -4.44 [-15.56, +6.67] |
| Mistral-7B | +5.19 [-3.70, +15.56] | 0.00 [-8.89, +8.89] |
Pooled non-Qwen: ORIG-MATCHED +1.73 [-5.43, +9.14]; ORIG-ISO -4.44 [-11.85, +1.48].
OLS: non-Qwen is_original +1.03 pp (SE 4.27); Qwen Exp 05 is_original +9.91 pp (SE 4.90, t 2.02).
Qwen Exp 09 vs Exp 05 ORIG accuracy: -22.22 [-37.78, -6.67] (8B), -24.44 [-40.00, -8.89] (14B), due to thinking-mode truncation (60-69% length stops).

Locked pre-registered verdict: naturalness_and_surface_confound_dominant (4/5 targets).
2-CLI QA (personal-codex + cursor-ultra/grok-4.7-high) consensus: the locked label overclaims. 0/5 targets meet the direct >=40% ISO-share accuracy criterion; 6/35 ISO items have symbol collisions or incomplete renames; 7/10 wording controls only add a prefix; reference subtraction is reference- and scale-dependent; OLS n_numbers was collinear (fixed). Post-QA scientific reading: mixed_or_family_specific_signal. Defensible: originals have lower NLL on all 7 models including references; renaming raises NLL; renaming does not reduce accuracy; non-Qwen accuracy gaps compatible with zero; Qwen accuracy gap unexplained.

## Known gaps
- Manuscript not updated past study 06; story changed from "memorization/recall" to a methods finding about confounds in original-vs-synthetic comparisons, but QA shows even that must be stated cautiously.
- No frontier closed models; no human grading audit; small generator count; Qwen prompt/budget mismatch in Exp 09; ISO defects; no source-overlap audit for reference corpora; no repaired-ISO rerun.
