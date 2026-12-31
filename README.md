# MathNet: Large-scale Mathematics Dataset for Machine Learning

MathNet is a 2017 generator of mathematics and physics question-answer pairs for machine learning. A question is a Python program. The program states one original problem, then regenerates it: new names, symbols, numbers, and wording, with the answer computed again by the same program. That split is the point of the project. A model can be scored on the original wording and on fresh regenerations of the same mathematics.

Authors, in order: Brando Miranda, Elahe Ahmadi, Erick Rod, Hairuo Guo, Theodoros Sechopoulos, Yasmin Siahpoosh, DaMarcus Patterson, Skylar Brooks, Qianli Liao.

The 2017 release is the GitHub record cited at the end of this file. It is not a frozen table of rows. The dataset is the set of generators in this repository.

## How the generator works

Each problem is a class that subclasses `QAGen` in `main_proj_lib/qagen/`.

1. `seed_all` seeds Python `random`, NumPy, and Faker. The framework also seeds its own RNG, used by the wording operators.
2. `init_consistent_qa_variables` chooses the symbols and names that the question and the answer must share.
3. `init_qa_variables` chooses the numbers that may differ across multiple-choice distractors.
4. `Q` and `A` build the strings. `seqg` concatenates text and SymPy expressions. `perg` permutes pieces. `choiceg` picks one wording. `interpolate` fills a template. With `debug=True`, those operators stay in the order of the description, so the original problem is reproduced.
5. The answer is computed in Python, usually with SymPy, from the same variables as the question.

`get_single_qa(seed)` returns one pair. `generate_single_qa_MC` builds a multiple-choice item. `generate_many_to_one` builds several phrasings of one answer. `generate_many_to_many` builds several phrasings and several answers. `main_proj_lib/data_set_generator.py` walks a subject folder, skips a pair that throws or repeats, and stops after a bounded number of attempts.

`use_latex` defaults to on, so SymPy is printed as LaTeX text. Leave `latex_visualize` off unless a script is drawing a figure. A whole-number float is printed as an integer. `get_names(1)` and `get_symbols(1)` return the single item, not a one-element tuple.

There is no numeric difficulty field. Keywords on each class name the topic. The implemented problems are undergraduate textbook exercises: algebra, calculus, linear algebra, probability, classical mechanics, and electricity and magnetism.

## What is implemented

`math_taxonomy/` has 128 generator modules (a class that extends `QAGen`). Counts below are those modules, not a count of generated rows.

| Subject | Generators |
| --- | ---: |
| Mathematics / algebra | 8 |
| Mathematics / linear algebra | 5 |
| Mathematics / single-variable calculus | 7 |
| Mathematics / multivariable calculus | 28 |
| Mathematics / probability | 4 |
| Physics / classical mechanics (statics, kinematics, dynamics) | 39 |
| Physics / electricity and magnetism | 37 |
| **Total** | **128** |

These subject folders exist and contain only a `todo.py` placeholder, not a generator: differential equations, number theory, statistics, chemistry, computer science / machine learning, quantum physics, relativity, and statistical physics.

Two original problems, taken from the `description` string that `debug=True` is written to reproduce:

**Plane through three points** (`math_taxonomy/mathematics/multivariable_calculus/equation_of_plane.py`, Ivan Jutamulia). Question: Let P be the plane that goes through (1, 1, 1), (0, 0, 2), and (3, 0, 0) in the x, y, z coordinate plane. Find an equation for the plane P. Answer produced with `debug=True`: an equation for the plane P is `2*x + y + 3*z = 6`.

**Greatest common divisor and Bézout coefficients** (`examples_danharaj/gcd.py`, Dan Haraj). Question: Given integers a = 15 and b = 20, find their greatest common divisor d and integers x and y such that a x + b y = d. Answer produced with `debug=True`: `d = 5`, `x = -1`, `y = 1`.

A non-debug seed changes the symbols or the numbers and computes the answer again. For the plane generator, one such seed asks for the plane through (-63, 40, -28), (37, 33, -21), and (92, 44, 29) in an E_1, E_2, E_3 coordinate system. That pair is one regeneration, not a benchmark score.

## Generate a dataset

Verified with Python 3.12, SymPy 1.14, NumPy, Matplotlib, and Faker:

```bash
python3 -m pip install sympy numpy matplotlib faker
cd main_proj_lib
PYTHONPATH=. python3 -c "import importlib.util; s=importlib.util.spec_from_file_location('plane','../math_taxonomy/mathematics/multivariable_calculus/equation_of_plane.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); g=m.QA_constraint(); g.debug=True; print(g.get_single_qa(1))"
```

To draw several distinct pairs from one file:

```bash
cd main_proj_lib
PYTHONPATH=. python3 -c "from data_set_generator import make_qa_to_data_set; rows=make_qa_to_data_set('mathematics/multivariable_calculus/equation_of_plane.py', 3, 'single'); print(len(rows)); print(rows[0][0]); print(rows[0][1])"
```

`num_questions.py` imports `math_taxonomy` and counts `QAGen` subclasses that import cleanly. The repository does not store a pre-generated dump, and it does not record a total number of distinct strings the generators can emit.

Worked examples also live in `examples_brando90/`, `examples_danharaj/`, and `examples_theosech/`. Shared name lists live in `main_proj_lib/qagen/utils.py`.

## Previous character-level LSTM

**Scores: to be added.**

Every branch, the git history, and the text files in this repository were searched for a MathNet character-level LSTM accuracy, perplexity, or loss. None is recorded. There is no notebook and no training log.

What is present, which is the setup and not a result:

- `seq2seq_qianli/char_seq2seq/` is a character-level GRU sequence-to-sequence model added by Qianli Liao in commit `2478be5` (2017-04-23), message "added seq2seq model and a demo, including training and testing". The network in `char_seq2seq.py` uses hidden size 128, mean squared error, Adam, and batch size 128. `readme.org` trains with `--epoch 50` (the code default is 100 epochs). The script reads problem and solution text files from a Dropbox path that is not in the repository, and it stops at `MAX_NUMEXAMPLE = 5000` files. `model_weights.h5` and `model_struct.json` are checked in. No metric was written next to those weights.
- `lstm_example/char_by_char/train.py` is only a link to an external char-rnn TensorFlow demo. It contains no MathNet run.
- `lstm_example/word_by_word/` is a word-level language-model skeleton. `originals/ptb_word_lm.py` is the TensorFlow Penn Treebank tutorial and cites Zaremba, Sutskever, and Vinyals, arXiv:1409.2329. The perplexity table in that file is the tutorial's Penn Treebank table. It is not a MathNet measurement.

## Current work (Dec 2026)

Study 13 tests whether disputed automated grades could reverse the original-wording advantage at both token limits. [Locked analysis plan](experiments/13_blind_adjudication_bounds_start_30Dec2026/PREREG.md)

Study 12 tests whether original wording predicts higher accuracy when older reference models prefer a regeneration. Its likelihood checks separate numerical error from evidence about exposure.

MathNet has been audited across eleven completed sequential studies (`experiments/01` through `experiments/11`; seven separately pre-registered: Studies 02–06, 10, and 11) alongside an external replication on `apple/GSM-Symbolic` to test whether original-versus-regeneration accuracy and likelihood gaps reliably identify pretraining memorization. Pre-registered Study 12 (`experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/`, `PREREG.md`, results in progress) directly tests this identification goal across deterministic GSM-Symbolic accuracy-versus-naturalness (`400` items), Olympiad `Putnam-AXIOM` pre-2020 versus post-2021 temporal reference NLL (`400` items), and three-company blind majority grading (`Google + OpenAI + xAI`, `0/30` control reuse). The manuscript preprint (`paper/00_main_arxiv.pdf`, `paper/main.pdf`), chronological technical report (`paper/mega_tech_report/mega_tech_report.pdf`), and honest readiness assessment (`paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md`) all live on `main`.

Here the original problem is the generator's description (`debug=True`). A functional regeneration is a new seed of the same program: new symbols, names, numbers, and wording, with the answer computed again. Our core finding across both MathNet and GSM-Symbolic is that **original-versus-regeneration gaps alone cannot identify pretraining memorization**: reference models trained exclusively on pre-GSM8K corpora (`GPT-2-XL` released 2019; `Pythia-6.9B` trained on the 2020 Pile) exhibit large negative original-minus-regeneration NLL gaps, and MathNet's remaining `ORIG − ISO_v2` accuracy gap (`Qwen3-8B`) collapses under strictly condition-blinded, content-hash-unified dual-family auditing.

### Summary of open-weight LLM results (no closed frontier APIs evaluated)

All evaluations below ran offline with **no internet** during model generation or NLL scoring (except Arm C corpus-overlap queries to Infini-gram in Exp 10). No closed frontier API model has been scored (`$0.00` paid API spend).

| Study | Scope & Grader | Key Verified Result (95% generator bootstrap CI) | Source |
| --- | --- | --- | --- |
| Exp 11A | Qwen3-8B / 14B uniform blind dual-family audit (`334` packets, $\kappa=0.769$ ref / $0.760$ math, `0/135` byte-identical contradictions, 45 gens) | Qwen3-8B `ORIG − ISO_v2` collapses `+13.33 -> +2.22 [-11.11, +15.61]` pp identically at 2,048 & 4,096 tok (`-4.55 [-18.18, +9.09]` pp on 22 clean gens); `ORIG − MATCHED` is policy-dependent (`+11.11` strict intersection vs `+5.19` Codex / `+7.41` Union crossing zero) and shrinks to `+3.03 [+0.00, +7.58]` pp on clean 22; `14/45` legacy refs unanimously defective/ambiguous | `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/results.md` |
| Exp 11B | Qwen3-8B LoRA calibration (`E in {0,1,2,4,8}`, `ORIG` vs synthetic matched `ORIG_fresh`) | `ORIG_fresh` starts at `-0.0040` (`E=0`), matches MathNet's `E=0` naturalness floor (`-0.3996`) at `E=4` (`-0.3614`; paired diff `-0.0382 [-0.1172, +0.0421]`), and significantly exceeds it at `E=8` (`-0.7452`; paired diff `+0.3456 [+0.2471, +0.4540]`) | `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11b_summary.json` |
| Exp 11C | External `apple/GSM-Symbolic` (`100` GSM8K orig vs `300` variants, 7 models) | Pre-GSM8K refs `GPT-2-XL` (2019: `q -0.1748`, `qr -0.0931`) & `Pythia-6.9B` (2020 Pile: `q -0.2268`, `qr -0.0918`) show large negative raw gaps; `0/5` post-2021 targets sig. negative on Q+A `M^(Pythia)` or `M^(GPT-2-XL)` (Q-only `M^(GPT-2-XL)` sig. negative for Llama `-0.0577`; 3/5 Q-only per-char vs GPT-2-XL) | `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11c_summary.json` |
| Exp 10 | MathNet same-pass NLL (7 models), `ISO_v2`, corpus audit | All 7 models raw `ORIG − MATCHED` NLL `<0` (`Pythia -0.3661`, targets `-0.3395` to `-0.4624`); `0/45` exact full-question copies in 5 Infini-gram indexes + 8.01M OpenWebText docs; non-Qwen pooled acc `+1.73 [-5.43, +9.14]` pp | `experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/results.md` |

## Repository layout

| Path | What it is |
| --- | --- |
| `main_proj_lib/qagen/` | Framework: `QAGen`, wording operators, user tests |
| `main_proj_lib/data_set_generator.py` | Build a subject dataset; skip failures and exact repeats |
| `math_taxonomy/` | The 128 generators, by subject |
| `examples_brando90/`, `examples_danharaj/`, `examples_theosech/` | Examples, including the gcd problem and an unsimplified SymPy product |
| `seq2seq_qianli/char_seq2seq/` | 2017 character-level GRU seq2seq and saved weights; no score log |
| `lstm_example/` | 2017 LSTM sketches and the upstream Penn Treebank tutorial |
| `experiments/01_frontier_llm_eval_start_04Dec2026/` .. `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/` | Completed Dec 2026 11-study methodological audit and external GSM-Symbolic replication |
| `paper/` | Rewritten manuscript PDFs, zero-loophole row-and-interval `verify_paper_numbers.py` (`129/129` exact checks, `5/5` mutation tests caught), `mega_tech_report/`, and QA readiness audit |
| `CITATION.cff` | Citation File Format 1.2.0 |
| `AGENTS.md`, `CLAUDE.md`, `.cursor/rules/` | Instructions for agents: experiments on `main`, no invented numbers |

The trunk is `main`.

## Citation

```
@misc{MathNet,
  author = {Brando Miranda and Elahe Ahmadi and Erick Rod and Hairuo Guo and Theodoros Sechopoulos and Yasmin Siahpoosh and DaMarcus Patterson and Skylar Brooks and Qianli Liao},
  title = {MathNet: Large-scale Mathematics Dataset for Machine Learning},
  year = 2017,
  publisher = {GitHub},
  url = {https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning}
}
```

Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

## Experiment Impact Ranking for the Paper

Sorted highest-to-lowest paper impact guide across all eleven December 2026 studies (updated 12-28-2026 after Experiment 11 and post-QA uniform content-hashed repairs). Gaps are `ORIG − comparison` (percentage points for accuracy, nats/token for NLL) with 95% generator-paired bootstrap intervals. Placement tiers: **Core Main Text**, **Supporting Main Text**, **Appendix**, **Historical**, **Recommended Next**. Honest post-QA readiness verdict (`paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md`): **TMLR `7.0–8.2/10` (`75%–85%` Accept, strongest true target venue)**; **Top Conference Main Track `5.5–6.3/10` (`35%–50%` Accept, Borderline / Weak Accept; rises with human adjudication + GSM-Symbolic accuracy)**; **Best Paper / Award `~0%` (NO)**.

| Rank | Experiment | Placement Tier | Verified Headline | Why It Ranks Here (1–2 Sentences) | Source |
| ---: | --- | --- | --- | --- | --- |
| 1 | `11_blinded_audit_calibration_and_external_transfer_start_28Dec2026` (Blinded dual-family audit, LoRA calibration, & external GSM-Symbolic transfer) | **Core Main Text (Secs. 4–5, Figs. 1–2, Tabs. 2–4)** | **Arm 11A (`334` packets, `0/135` contradictions):** Qwen3-8B `ORIG − ISO_v2` collapses `+13.33 -> +2.22 [-11.11,+15.61]` pp identically at 2,048 & 4,096 tok (`-4.55` on clean 22); `ORIG − MATCHED` (`+11.11` strict intersection vs `+5.19` Codex / `+7.41` Union) shrinks to `+3.03 [+0.00,+7.58]` on clean 22; `14/45` legacy refs unanimously defective/ambiguous ($\kappa=0.6114$; grades $\kappa=0.7689$/$0.7596$). **Arm 11B:** `ORIG_fresh` (`E=0: -0.0040`) matches MathNet's `E=0` floor (`-0.3996`) at `E=4` (`-0.3614`; paired diff `-0.0382 [-0.1172,+0.0421]`) and significantly exceeds it at `E=8` (`-0.7452`). **Arm 11C:** Pre-GSM8K `GPT-2-XL` (2019: `q -0.1748`, `qr -0.0931`) & `Pythia-6.9B` (2020 Pile: `q -0.2268`, `qr -0.0918`) leave `0/5` targets sig. negative on Q+A `M^(ref)` (Q-only `M^(GPT-2-XL)` sig. negative for Llama `-0.0577`; 3/5 Q-only per-char vs GPT-2-XL). | Closes all three top reviewer gaps from the Post-Exp-10 Readiness Audit at `$0.00` spend: settles MathNet's last `ORIG − ISO_v2` accuracy gap with zero budget contradictions, calibrates the naturalness floor via paired exposure tests, and proves cross-benchmark generality on GSM-Symbolic with pre-GSM8K reference corpora. | `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/results.md`, `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11{a,b,c}_summary.json` |
| 2 | `10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026` (Repaired `ISO_v2`, non-thinking Qwen3, same-pass NLL, & corpus-overlap audit) | **Core Main Text (Sec. 3, Fig. 1, Tab. 1)** | Same-pass `ORIG − MATCHED` `qr` NLL `< 0` on all 7 models (`Pythia-6.9B -0.3661`, `GPT-2-XL -0.2665`, targets `-0.3395` to `-0.4624`); `ISO_v2` (45/45 valid) explains `21.8–31.7%` of target NLL gaps; `0/45` exact full-question copies in 5 Infini-gram indexes (`9,825/9,825` queries) + `8.01M` OpenWebText docs; Qwen3-14B acc drops to `+0.00 [-8.15,+8.89]` pp. | Supplies the clean, single-process same-pass MathNet NLL backbone, eliminates Exp 09's ISO defects and Qwen thinking-mode truncation, and establishes zero exact corpus copies across major public pretraining corpora. | `experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/results.md`, `experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/numbers10.json` |
| 3 | `09_isomorphic_perturbation_and_multifamily_nll_26Dec2026` (Isomorphic perturbation & independent-corpus multi-family NLL) | **Core Main Text (Sec. 3, combined with Exp 10)** | Non-Qwen pooled `ORIG − MATCHED` accuracy `+1.73 [-5.43, +9.14]` pp (Llama `-3.70`, DeepSeek-Math `+3.70`, Mistral `+5.19`); first demonstration that `Pythia-6.9B` and `GPT-2-XL` share MathNet's raw NLL gap and that reference subtraction is reference- and per-char-scale dependent. | Provides the multi-family non-Qwen accuracy benchmark and originally uncovered the likelihood–accuracy dissociation; report strictly alongside Exp 10's `ISO_v2` and same-pass NLL repairs. | `experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/results.md`, `experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/numbers09.json` |
| 4 | `05_matched_recall_positive_control_start_13Dec2026` (Digit-matched regenerations, Addendum A1, & LoRA positive control) | **Core Main Text (Secs. 2–3)** | 10-epoch LoRA positive control: `+81.7 [+72.7, +89.3]` pp accuracy gap (ratio-of-sums, `B=2,000`), `-1.596` nats/token NLL, `87%` 16-token verbatim recall (`0%` for all pretrained models); pretrained Qwen3 gaps (`+11.5`/`+17.9` pp under J1) triggered the locked rule before Addendum A1 exposed GPT-2-XL's `-26.35` nats number-naturalness confound. | Establishes that the gap metric detects heavy deliberate memorization and provides the methodological turning point showing how a pre-registered recall rule can fire on naturalness confounds. | `experiments/05_matched_recall_positive_control_start_13Dec2026/results.md`, `experiments/05_matched_recall_positive_control_start_13Dec2026/numbers05.json` |
| 5 | `08_multipart_sympy_verifier_26Dec2026` (Multi-part/piecewise/vector SymPy verifier v2 & weighting audit) | **Supporting Main Text (Sec. 3) + Appendix B** | `S2` coverage `68.73%` (8B) / `65.31%` (14B), 23/23 regression tests, 4-rater Fleiss' $\kappa=0.7832$; equal-weighted `S2` `+12.51 [+4.27,+22.21]` (8B) and `+2.60 [-4.95,+10.10]` (14B) vs ratio-of-sums `-0.13` / `-8.60` (`-11` to `-12` pp shift); uncovered `21` asymmetric invalid/divergent references (`0` orig vs `13` matched and `8` unmatched). | Supplies the deterministic symbolic verifier used in Exps 09–11 and documents two major evaluation pitfalls: coverage-weighted ratio-of-sums distortion and asymmetric broken references. | `experiments/08_multipart_sympy_verifier_26Dec2026/results.md`, `experiments/08_multipart_sympy_verifier_26Dec2026/numbers08.json` |
| 6 | `04_scaling_and_original_contrast_start_07Dec2026` (Scaling & 100-copy original-instance contrast) | **Supporting Main Text (Sec. 2) + Appendix A** | Injecting 100 copies of each original into character-Transformer training raises original exact match `1.2% -> 91.8% [86.4, 96.3]` while unseen regeneration exact match stays `0.8% [0.2, 1.6]` (`20` copies: `20.6% [13.6, 28.4]` vs `0.8%`). | Clean miniature showing heavy repetition manufactures a large original-minus-regeneration gap without generalization; concise paragraph in Sec. 2 with verified table in Appendix A. | `experiments/04_scaling_and_original_contrast_start_07Dec2026/results.md`, `experiments/03_char_seq2seq_transformer_reproduction_start_07Dec2026/numbers.json` |
| 7 | `02_generator_census_and_dataset_start_07Dec2026` (Legacy 2017 generator census & dataset build) | **Supporting Main Text (Sec. 2) + Appendix A** | `98/128` legacy 2017 generator modules run cleanly on Python 3.12 / SymPy 1.14 (`8` alg, `5` lin-alg, `3` 1D-calc, `25` multi-calc, `3` prob, `17` mech, `37` E&M), producing `98` originals and `98,000` regenerations. | Defines the MathNet evaluation pool and highlights that execution usability does not guarantee mathematical reference validity (later proven in Exp 11A). | `experiments/02_generator_census_and_dataset_start_07Dec2026/results.md`, `experiments/02_generator_census_and_dataset_start_07Dec2026/census.json` |
| 8 | `07_symbolic_verifier_and_disputed_audit_20Dec2026` (SymPy v1, Mistral-24B 3rd judge, & dispute audit) | **Appendix B** | Equal-weighted `MAJ3` gaps `+11.94 [+2.39,+21.94]` (8B) / `+18.22 [+6.89,+30.22]` (14B) (ratio-of-sums `+11.0`/`+17.5`); 4-rater Fleiss' $\kappa=0.796$; resolved `607` J1-vs-AU and `223` J1-vs-J2 disputes (`AU` misses correct answers). | Valuable multi-judge reliability evidence superseded for primary grading by Exp 08's `S2` and Exp 11A's uniform blind dual-family audit. | `experiments/07_symbolic_verifier_and_disputed_audit_20Dec2026/results.md`, `experiments/07_symbolic_verifier_and_disputed_audit_20Dec2026/numbers07.json` |
| 9 | `06_grader_audit_and_number_swap_13Dec2026` (Phi-4 grader audit, swap accuracy, & GPT-2 size controls) | **Appendix B** | Phi-4 agrees with Qwen judge on `88.1%` ($\kappa=0.76$); ratio-of-sums gaps `+10.1 [-0.0,+21.1]` (8B) / `+10.8 [+0.1,+22.1]` (14B) (equal-weighted `+11.11`/`+11.78`); GPT-2-large/medium replicate GPT-2-XL; swap accuracy underpowered (`14` gens). | Intermediate robustness check establishing cross-family judge agreement and multi-size GPT-2 consistency; belongs cleanly in Appendix B. | `experiments/06_grader_audit_and_number_swap_13Dec2026/results.md`, `experiments/06_grader_audit_and_number_swap_13Dec2026/numbers06.json` |
| 10 | `03_char_seq2seq_transformer_reproduction_start_07Dec2026` (2017 character seq2seq & Transformer reconstruction) | **Appendix A** | Unseen regeneration exact match `0.0–2.9%` (best: GRU+attention `2.9% [0.9, 5.8]`, skeleton `27.6%`, within-1% `13.3%`), `0.0%` on held-out generators. | Historical baseline filling the missing 2017 evaluation metrics; moved cleanly out of the main body into Appendix A so the paper stays sharply focused on contamination auditing. | `experiments/03_char_seq2seq_transformer_reproduction_start_07Dec2026/results.md`, `experiments/03_char_seq2seq_transformer_reproduction_start_07Dec2026/numbers.json` |
| 11 | `01_frontier_llm_eval_start_04Dec2026` (Initial unmatched open-weight LLM evaluation) | **Historical (Motivation in Sec. 1–2 + Appendix A)** | Raw unmatched gaps `+11.3 [+3.9, +18.4]` (`gpt-oss-120b`), `+13.2` (`Llama-3.1-8B`), `+18.5` (`Qwen3.6-27B`), `+26.2` (`Qwen3-14B`), `+27.1 [+17.1, +36.7]` (`Qwen3-8B`) across `98` originals vs `980` regenerations. | Confounded by smaller original numbers (`81%` vs `26%` $\le 10$) and thinking truncation (`18–60%` vs `47–79%`); cited strictly as motivation for matched controls, never as recall evidence. | `experiments/01_frontier_llm_eval_start_04Dec2026/results.md`, `experiments/01_frontier_llm_eval_start_04Dec2026/numbers.json` |
| 12 | Human adjudication of Arm 11A disagreements & flipped rows + coauthor affiliation confirmation | **Recommended Next (`[p 9/10]`)** | Not run (requires human author). | Provides blinded human ground truth on top of the 334-packet automated dual-family audit and resolves `"Affiliation to be confirmed"` in `paper/00_main_arxiv.tex`. | `experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11a_summary.json` |
| 13 | Deterministic GSM-Symbolic accuracy-vs-naturalness test on the 400 Arm 11C items + Putnam-AXIOM NLL | **Recommended Next (`[p 8/10]`)** | Not run (`$0.00` on free SNAP GPU). | Directly tests whether pre-2021 reference $\Delta\text{NLL}$ predicts post-2021 GSM-Symbolic accuracy drops with deterministic numeric grading (zero LLM judge). | `paper/qa/HONEST_ICML2027_READINESS_AND_AWARD_ASSESSMENT_12-28-2026.md` |

Not recommended before submission: paid closed-frontier API runs (`$0.00` spend policy; the core contribution is methodological identification across open-weight models and pre-release reference controls, not another proprietary leaderboard row).