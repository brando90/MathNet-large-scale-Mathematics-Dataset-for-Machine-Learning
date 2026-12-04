# Protocol: frontier-LLM evaluation of MathNet

Locked before any measured result. Later changes belong in a new versioned file that says what was already known.

## Question

Does a frontier language model solve MathNet problems, or does it recall a contaminated wording of them?

## Comparison

Same generator, two conditions:

1. **Original.** The generator's description instance (`debug=True`), the fixed wording and the fixed numbers in that description.
2. **Functionally varied regenerations.** The same solution program with a new seed: new symbols, names, numbers, and wording. The answer is computed again by the generator, not copied from the original.

This is the Putnam-AXIOM split: original problem versus functional variation. The contamination gap is performance on the original minus performance on the regenerations. The gap is undefined until both sides are measured.

## Rules for a run

- No internet for the model under test. Package installs happen before the run, not during it.
- Record the model name, the date, the seed list, the attempted count, the correct count, and the file that printed them.
- A score without a denominator is not a result.
- Unmeasured cells stay `not run` or `results in progress`.
- Do not invent counts.

## What is not in this protocol

The model list, the sample size, and the judge prompt are not locked here. They go in this folder when the run is specified, still before the scores. The arXiv paper and the Stanford Digital Repository deposit use the measured table, not a placeholder.
