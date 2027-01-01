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

## Current work, 01-01-2027

[Study 16](experiments/16_joint_gap_signs_start_01Jan2027/results.md) tested whether one adjudication could reverse Qwen3-8B’s original-wording accuracy gaps against both matched regenerations and renamed questions at both token limits. **All four gaps reverse together on 160 of 1,024 eligible reference subsets with unchanged majority grades.** On all 45 generators, both matched gaps stay positive under every resolution of the 29 disputed grades. This offline sensitivity analysis measures what reference selection can change. It gives no probability that any particular selection is correct.

[Study 15](experiments/15_blinded_adjudication_intake_start_31Dec2026/PROTOCOL.md) checks whether blinded human-review records can be joined consistently before testing whether the original-wording advantage survives independent adjudication and reference eligibility checks.

**Two disputed grading decisions can reverse the original-wording advantage over renamed questions at both token limits.** In [Study 14](experiments/14_repeated_vote_sensitivity_start_30Dec2026/results.md), Qwen3-8B answered 27/45 originals and 26/45 renamed questions correctly at both 2,048 and 4,096 tokens under the Study 12 rule. Resolving disagreements can move the gap from +2.22 percentage points to as low as −2.22 or as high as +11.11. The digit-matched comparison stays positive on this panel but can reverse if disputed reference validity changes generator inclusion.

A MathNet original uses the generator's description mode. A regeneration uses another seed. Changing the seed can change numbers, phrasing and grading difficulty. A gap alone cannot identify pretraining exposure. On 13 problems from the 2021 and 2023 Putnam exams, both reference models favored the original wording even though the exams postdate the corpora. On GSM-Symbolic, the five primary solvers got 374/500 originals and 1,034/1,500 variants correct. [Study 12](experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/results.md) reports all corrected tests.

[Anonymous manuscript](paper/00_main_icml2027.pdf) · [Preprint](paper/00_main_arxiv.pdf) · [Technical report](paper/mega_tech_report/mega_tech_report.pdf) · [Readiness assessment](paper/qa/READINESS_12-30-2026.md) · [Companion document](https://docs.google.com/document/d/1_DgUgqdpSC1Trx12VKFXmt2_DCp7RyLPWgNURRr5Gk4/edit)

The policy is no internet. Enforcement for earlier evaluations was not independently recorded. Study 10 performed separate corpus searches. Numerical recovery and Studies 13–14 ran with network access blocked. No new model calls or human ratings entered Wave 4. Paid API spend was $0.00.

## Repository layout

| Path | What it is |
| --- | --- |
| `main_proj_lib/qagen/` | Framework: `QAGen`, wording operators, user tests |
| `main_proj_lib/data_set_generator.py` | Build a subject dataset; skip failures and exact repeats |
| `math_taxonomy/` | The 128 generators, by subject |
| `examples_brando90/`, `examples_danharaj/`, `examples_theosech/` | Examples, including the gcd problem and an unsimplified SymPy product |
| `seq2seq_qianli/char_seq2seq/` | 2017 character-level GRU seq2seq and saved weights; no score log |
| `lstm_example/` | 2017 LSTM sketches and the upstream Penn Treebank tutorial |
| `experiments/01_frontier_llm_eval_start_04Dec2026/` .. `experiments/14_repeated_vote_sensitivity_start_30Dec2026/` | December 2026 audit, including the stopped Study 13 |
| `paper/` | Review PDF, preprint, number checks, technical report and readiness assessment |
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

## Ranked evidence for the paper

As of 12-30-2026 the ordering reflects the importance of each reviewer objection to the measurement claim. Gaps subtract the comparison from the original. Accuracy gaps are percentage points and likelihood differences are negative log likelihood in nats per token. Unless labeled otherwise, brackets give 95% generator or template bootstrap confidence intervals (CI). Each folder links to its dated results and source data.

| Rank | Experiment Folder & Commit | Reviewer Objection Tested | Measured Result (n, CI/p) | Section/Appendix Placement |
| ---: | --- | --- | --- | --- |
| 1 | [14_repeated_vote_sensitivity_start_30Dec2026](experiments/14_repeated_vote_sensitivity_start_30Dec2026/results.md) [`7c09221`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/7c09221) | Could the same judgments reverse both renaming gaps? | Qwen3-8B, 45 generators. Two changes suffice at both limits. Exact range −2.22 to +11.11. Fixed-panel matched minimum +2.96. No sampling test. | §4, Fig. 2, App. G |
| 2 | [12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026](experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/results.md) [`43f0ae8`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/43f0ae8) | Could both older models favor problems from later exams? | 13 templates, four of four Holm tests pass. GPT-2-XL −0.1068 [−0.1455, −0.0678], Pythia −0.1510 [−0.1993, −0.1042] on questions with answers. | §§4–5, App. F |
| 3 | [11_blinded_audit_calibration_and_external_transfer_start_28Dec2026](experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/results.md) [`cdfb76b`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/cdfb76b) | Does the grader determine the renaming gap? | 334 blind packets. Qwen3-8B gap falls from +13.33 to +2.22 [−11.11, +15.61] across 45 generators. | §§4–5, Apps. D–E |
| 4 | [10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026](experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/results.md) [`d08ae42`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/d08ae42) | Do repaired variants remove the likelihood difference? | All seven models favor originals on 45 generators. Pythia −0.3661 [−0.4647, −0.2725] against 442 matched variants. | §3, Table 1 |
| 5 | [05_matched_recall_positive_control_start_13Dec2026](experiments/05_matched_recall_positive_control_start_13Dec2026/results.md) [`caef58c`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/caef58c) | Can the comparison detect known exposure? | Fine-tuned Qwen3-8B, 44/45 originals vs 71/442 matched, +81.7 [+72.7, +89.3]. | §2, App. B |
| 6 | [13_blind_adjudication_bounds_start_30Dec2026](experiments/13_blind_adjudication_bounds_start_30Dec2026/results.md) [`f56856a`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/f56856a) | Does reuse of a grade conceal inconsistent raw votes? | Stopped before estimation. Three conflicting pairs among 27 repeated triples, one majority reversal. No sampling test. | §4, Apps. E and G |
| 7 | [09_isomorphic_perturbation_and_multifamily_nll_26Dec2026](experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/results.md) [`719c774`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/719c774) | Does the matched gap extend beyond Qwen? | Three other model families across 45 generators, pooled +1.73 [−5.43, +9.14]. | §3, App. C |
| 8 | [08_multipart_sympy_verifier_26Dec2026](experiments/08_multipart_sympy_verifier_26Dec2026/results.md) [`b01ffcd`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/b01ffcd) | Does weighting alter symbolic grading results? | Qwen3-8B, 34 covered generators, +12.51 [+4.27, +22.21] with equal weights. | §3, App. B |
| 9 | [04_scaling_and_original_contrast_start_07Dec2026](experiments/04_scaling_and_original_contrast_start_07Dec2026/results.md) [`570ddf3`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/570ddf3) | Can repetition improve original recall without transfer? | Small Transformer, 100 copies, three seeds. Exact match 91.8% [86.4, 96.3] on 81 originals vs 0.8% [0.2, 1.6] on 4,050 variants per seed. | §2, App. A |
| 10 | [07_symbolic_verifier_and_disputed_audit_20Dec2026](experiments/07_symbolic_verifier_and_disputed_audit_20Dec2026/results.md) [`daff6c4`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/daff6c4) | Does an additional judge resolve the grading concern? | Three-judge majority on 45 generators gives Qwen3-8B +11.94 [+2.39, +21.94]. | App. B |
| 11 | [06_grader_audit_and_number_swap_13Dec2026](experiments/06_grader_audit_and_number_swap_13Dec2026/results.md) [`0285ccd`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/0285ccd) | Do two model graders agree on the same outputs? | Qwen3-32B and Phi-4 agree on 88.1% of 1,874 paired decisions, kappa 0.76. Descriptive. | §3, App. B |
| 12 | [02_generator_census_and_dataset_start_07Dec2026](experiments/02_generator_census_and_dataset_start_07Dec2026/results.md) [`8b5a597`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/8b5a597) | How many legacy modules still execute? | 98/128 usable, 98,000 regenerations. Full census, no sampling test. | §2, App. A |
| 13 | [01_frontier_llm_eval_start_04Dec2026](experiments/01_frontier_llm_eval_start_04Dec2026/results.md) [`8b5a597`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/8b5a597) | Is there a gap before matching? | gpt-oss-120b, 74/98 vs 629/980, +11.3 [+3.9, +18.4]. | Introduction, App. A |
| 14 | [03_char_seq2seq_transformer_reproduction_start_07Dec2026](experiments/03_char_seq2seq_transformer_reproduction_start_07Dec2026/results.md) [`570ddf3`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/commit/570ddf3) | How well does the character baseline transfer? | Recurrent model with attention, three seeds, 4,050 seen-generator variants per seed, exact match 2.9% [0.9, 5.8]. | App. A |

### Submission judgment

**Best fit — Transactions on Machine Learning Research (TMLR) 7/10. International Conference on Machine Learning (ICML) 2027 main track 5/10. Award NO.** These are editorial judgments, not acceptance probabilities. The evidence supports a methods audit after author review. It does not establish a contamination detector. The narrow matched set and absence of human adjudication limit the conference case.

**#1 blocker experiment [p 8/10]** — Independently adjudicate the [unassigned pool](experiments/14_repeated_vote_sensitivity_start_30Dec2026/HUMAN_FOLLOWUP.md) of 29 disputed responses, 29 masking responses and 45 original references. Before collection, lock how to handle disputed validity and missing votes. Check whether human decisions leave both renaming gaps above zero and whether the matched sign survives the resulting eligibility decisions. No human ratings have been collected.
