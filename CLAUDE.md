# MathNet: agent instructions

**Doc link:** <https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/blob/main/AGENTS.md>

**TLDR:** Prioritize experiments on `main`. The current goal is a modern frontier-LLM evaluation of MathNet, an arXiv paper, and a Stanford Digital Repository deposit. `AGENTS.md` and `CLAUDE.md` are byte-identical.

## Start here

At the start of a task, refresh and read `~/agents-config/INDEX_RULES.md`:

```bash
if [ -d "$HOME/agents-config/.git" ]; then
  git -C "$HOME/agents-config" pull --ff-only
else
  git clone https://github.com/brando90/agents-config.git "$HOME/agents-config"
fi
```

If that checkout is missing, read <https://raw.githubusercontent.com/brando90/agents-config/main/INDEX_RULES.md> and the rules it points to. Preserve concurrent edits. Project commands in this file override a generic habit when they conflict.

Shared state lives in `brando90/agent-sync`. Read `PRIORITIES.md` and your side's `STATE.md` when you start, and append one line to your side's `log.md` when you finish.

## Current goal

Run the frontier-LLM evaluation of MathNet before unrelated refactors, new generators, or documentation-only work.

MathNet (2017) is a large-scale mathematics dataset generator for machine learning. Authors: Brando Miranda, Elahe Ahmadi, Erick Rod, Hairuo Guo, Theodoros Sechopoulos, Yasmin Siahpoosh, DaMarcus Patterson, Skylar Brooks, Qianli Liao. Each question file is a program that regenerates one problem: new symbols, names, numbers, and wording, with the answer computed by the same program. The description instance (`debug=True`) is the original problem. The seeded regenerations are the functional variations. That split is the Putnam-AXIOM-style contamination measure.

The study to run is `experiments/01_frontier_llm_eval_start_04Dec2026/`. Its protocol is already committed. Scores are **results in progress** until a command in that folder prints them. Do not invent counts. The paper and the Stanford Digital Repository deposit use the measured table.

## Experiments on main

Prefer numbered experiment folders on `main`:

`experiments/NN_<setup_name>_start_<DDMonYYYY>/`

Every new study folder ends in `_start_<DDMonYYYY>`, the date the study started. New studies take the next free number. Do not open a branch or a pull request as a substitute for an experiment folder. Commit and push straight to `main` after the deterministic checks. Never force-push `main`. Do not delete a remote branch unless Brando asks. The 2017 topic branches were merged and kept.

Put each study's protocol, code, logs, and `results.md` inside its folder. Lock `PROTOCOL.md` in its own commit before any result exists. A protocol committed together with its results is not a lock; say so.

Stage with explicit pathspecs. Do not commit credentials, `.env`, virtualenvs, or generated dataset dumps.

## What is in this repository

- `main_proj_lib/qagen/` is the framework (`QAGen`, `QAOps`). `seqg`, `perg`, and `choiceg` build strings. `interpolate` is the template alternative. `get_single_qa`, `generate_single_qa_MC`, `generate_many_to_one`, and `generate_many_to_many` are the dataset shapes.
- `math_taxonomy/` is the question library, grouped by subject.
- `examples_brando90/`, `examples_danharaj/`, and `examples_theosech/` are examples. `examples_brando90/keep_expr_unevaluated.py` shows how to keep SymPy from collapsing a step.
- `main_proj_lib/data_set_generator.py` builds a subject dataset and skips a pair that throws or repeats.
- `lstm_example/` and `seq2seq_qianli/` are 2017 demos. They are not the 2026 evaluation.

`origin` is `brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning`. The trunk is `main`. Do not push other repositories from this checkout.

## Research rules

- Read every number from a file this run wrote before repeating it. If it was not measured, write `not run` or `results in progress`. Do not invent counts, intervals, or citations.
- Every accuracy names the model, the date, the attempted set, the numerator, the denominator, and the source file.
- State whether the condition was the original wording or a functional regeneration.
- Evaluations run with no internet (policy below).
- The 2017 citation in `README.md` stays as published. Do not edit that BibTeX block.

## Human-rating identity (user decision, 11-11-2026)

If this project prepares or consumes human ratings, apply the following identity rule. Its benchmark design stays separate.

Every active human-rating Sheet and comma-separated values (CSV) file starts with `rater_name`, then `rater_id`. Prefill the verified person's actual name on every assigned row and retain the stable ID for joins and duplicate prevention. Match the Sheet and CSV headers and field values; import/export by column name. Warm-up and main forms use the same approved schema, differing in their assigned rows.

The collection owner is [trustworthy-theorem-judges, experiment 09](https://github.com/brando90/trustworthy-theorem-judges/blob/main/experiments/09_prepare_packets_and_collect_human_ratings_start_28Sep2026/README.md). Read its identity and import workflow there; cross-link that collection rather than create another dispatch workflow.

Preserve original imports, delivered packet archives, ratings, notes, provenance and sealed splits. Add identity metadata without changing ratings or prefilling assistance disclosures. Credentials, private correspondence, consent records, and sealed data stay out of git.

## Internet policy for evaluations (Brando, 11-03-2026)

- **Default: no internet for every evaluation run**, solver agents and judge agents alike. Block all outside network access at run time. The allowlist is empty unless a result says otherwise.
- **Why:** with internet, a model can search for the original problem or fetch a gold answer. No internet tests the model's own reasoning.
- **Generating questions** with local SymPy is fine. That is not an evaluation run.
- **Allowed before the run only:** package installs. Nothing is fetched while a solver or judge runs.
- **Say which evaluation type was run:** every result, report, table, and paper states "no internet" or "internet (allowed hosts: ...)". If a run did not record it, write "not recorded".
- **Exceptions** are an explicit choice by Brando, with the exact allowed hosts and the reason written next to the result.

## Private material

Do not copy private prompts, API keys, scores, or reports from other repositories into this repo. The question generators already in this repo are the benchmark text.

## Verification before pushing

- `cmp -s AGENTS.md CLAUDE.md`
- `git diff --check`
- From `main_proj_lib`: `PYTHONPATH=.:tests python3 tests/qaops_tests.py` when `qagen` changed
- A changed generator: import it and call `get_single_qa` with `debug=True` and with one seed

## Adding a utility

Put shared lists and helpers in `main_proj_lib/qagen/utils.py`. Question files import them with `from qagen import utils`. Commit that change on `main`. A new question file belongs under `math_taxonomy/<subject>/` and sets `author`, `description`, and `keywords`.
