# MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning

Welcome!

## Citation

```
@misc{MathNet,
  author = {Brando Miranda and Elahe Ahmadi and Erick Rod and Hairuo Guo and Theodoros Sechopoulos and Yasmin Siahpoosh and DaMarcus Patterson and Qianli Liao},
  title = {MathNet: Large-scale Mathematics Dataset for Machine Learning},
  year = 2017,
  publisher = {GitHub},
  url = {https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning}
}
```

Machine-readable metadata is in [`CITATION.cff`](CITATION.cff).

To install the framework go to:

https://github.com/brando90/eit_proj1/wiki/Installing-framework

for a simple example on how to generate a question,answer go to:

https://github.com/brando90/eit_proj1/wiki/Simple-example-for-QA-generation

for Brando's examples see:

https://github.com/brando90/eit_proj1/tree/master/examples_brando90

As a general suggestion, go to the wiki page to see examples and tutorials related to the framework.

As a simple guideline use git's Issue tracker to request features, ask question, request bug fixes, 
etc anything that is an issue that the developers of the library can help with.

## Run a generator

From a current Python 3 environment (verified with Python 3.12, SymPy 1.14, NumPy, Matplotlib, and Faker):

```bash
python3 -m pip install sympy numpy matplotlib faker
cd main_proj_lib
PYTHONPATH=. python3 -c "import importlib.util; s=importlib.util.spec_from_file_location('plane','../math_taxonomy/mathematics/multivariable_calculus/equation_of_plane.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); g=m.QA_constraint(); g.debug=True; print(g.get_single_qa(1))"
```

`use_latex` defaults to on, so SymPy prints as LaTeX text. Leave `latex_visualize` off unless you are rendering a figure. Whole-number floats print as integers. `get_names(1)` and `get_symbols(1)` return the single item, not a one-element tuple.

Question files live in `math_taxonomy/` (mathematics and physics) and in `examples_brando90/`, `examples_danharaj/`, and `examples_theosech/`. Shared name lists and helpers live in `main_proj_lib/qagen/utils.py`. Add a helper there and push it to `main`.

## News / 2026 frontier-LLM evaluation

MathNet is a Putnam-AXIOM-style benchmark. Putnam-AXIOM scores a model on the original contest wording and again on functionally varied restatements, so a gap between the two is evidence the model recalled a contaminated statement rather than solving the mathematics. MathNet already has that split. Each generator's description (and its `debug=True` instance) is the original problem. The same solution program then regenerates the problem: new symbols, names, numbers, and wording, with the answer computed again. A model that is strong on the original wording and weak on the regenerations is showing contamination. A model that holds up on the regenerations is showing it can solve the underlying problem.

The current study is a modern frontier-LLM evaluation of that split, an arXiv paper, and a Stanford Libraries deposit of the dataset and the paper. New work goes in numbered experiment folders on `main`:

`experiments/NN_<setup_name>_start_<DDMonYYYY>/`

The first folder is `experiments/01_frontier_llm_eval_start_04Dec2026/`. Put the protocol, code, logs, and measured scores there. Do not open a pull request as a substitute for an experiment folder.

### Results

**Results in progress.** No model has been scored for this study yet. Empty cells are not scores. Do not fill them with estimates.

| Model | Original problems | Functionally varied regenerations | Contamination gap | Internet during evaluation | Source |
| --- | --- | --- | --- | --- | --- |
| results in progress | results in progress | results in progress | results in progress | not recorded | not run |

```
@misc{MathNet,
  author       = {Brando Miranda and Elahe Ahmadi and Erick Rod and Hairuo Guo and Theodoros Sechopoulos and Yasmin Siahpoosh and DaMarcus Patterson and Qianli Liao},
  title        = {MathNet: Large-scale Mathematics Dataset for Machine Learning},
  year         = 2017,
  publisher    = {GitHub},
  url          = {https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/edit/master/README.md}
}
```
