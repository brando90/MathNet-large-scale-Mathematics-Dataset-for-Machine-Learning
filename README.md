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

MathNet is being used as a Putnam-AXIOM-style benchmark. Putnam-AXIOM scores a model on the original contest wording and again on functionally varied restatements. A gap is evidence that the model recalled a contaminated statement rather than solved the mathematics.

Here the original problem is the generator's description (`debug=True`). A functional regeneration is a new seed of the same program: new symbols, names, numbers, and wording, with the answer computed again. The contamination gap is performance on the original minus performance on the regenerations. That gap is undefined until both sides have been measured.

The study in progress is a frontier-LLM evaluation of that split, an arXiv paper, and a deposit of the dataset and the paper in the Stanford Digital Repository. Protocol and the empty score table live in `experiments/01_frontier_llm_eval_start_04Dec2026/`. Further studies go in `experiments/NN_<setup_name>_start_<DDMonYYYY>/` on `main`.

### Frontier-LLM results

**Results in progress.** No frontier model has been scored. These cells are not scores.

| Model | Original problems | Functionally varied regenerations | Contamination gap | Internet during evaluation | Source |
| --- | --- | --- | --- | --- | --- |
| results in progress | results in progress | results in progress | results in progress | not recorded | not run |

## Repository layout

| Path | What it is |
| --- | --- |
| `main_proj_lib/qagen/` | Framework: `QAGen`, wording operators, user tests |
| `main_proj_lib/data_set_generator.py` | Build a subject dataset; skip failures and exact repeats |
| `math_taxonomy/` | The 128 generators, by subject |
| `examples_brando90/`, `examples_danharaj/`, `examples_theosech/` | Examples, including the gcd problem and an unsimplified SymPy product |
| `seq2seq_qianli/char_seq2seq/` | 2017 character-level GRU seq2seq and saved weights; no score log |
| `lstm_example/` | 2017 LSTM sketches and the upstream Penn Treebank tutorial |
| `experiments/01_frontier_llm_eval_start_04Dec2026/` | Dec 2026 protocol. Results in progress |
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
