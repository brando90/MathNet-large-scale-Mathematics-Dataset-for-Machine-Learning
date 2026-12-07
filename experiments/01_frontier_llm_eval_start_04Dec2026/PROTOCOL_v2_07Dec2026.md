# Protocol v2 for study 01 (7 Dec 2026): what is now specified, and what stays open

`PROTOCOL.md` (4 Dec 2026, committed before any score) is unchanged and still governs: original versus functionally varied regenerations, no internet for the model under test, every score with a denominator. That file left the model list, sample size and grader open. This file fixes them. At the time it is committed no model has answered a MathNet problem, in this or any earlier study; study 02 has built the problem set.

## What this v2 can and cannot say

The title of the folder says frontier. This v2 evaluates **open-weight** models that run locally on skampere1 with no network (vLLM). Closed frontier models (GPT, Claude, Gemini) are **not run here**; the results table lists them as `not run` and the manuscript does not claim a frontier result. A later `PROTOCOL_v3` would add them.

## Problems

From study 02, for each usable generator: its original instance and the regenerations with seed `s mod 10 == 0` (the first 10 by seed). About 100 generators, so about 1,100 problems per model (about 100 original, about 1,000 regenerations). The same problems for every model.

## Models, prompt, decoding

Qwen3-8B, Qwen3.5-9B, Qwen3.6-27B, Llama-3.1-8B-Instruct, gpt-oss-120b, all from the local Hugging Face cache, run with vLLM on skampere1 GPUs. One prompt for all: the question text, then "Solve the problem. End with a line `Final answer: <answer>`." Thinking models run in their default thinking mode with a 8,192-token limit; others up to 2,048 tokens. Temperature 0, one sample per problem. An answer with no `Final answer:` line counts as wrong.

## Grading

Primary: Qwen3-32B (local, temperature 0, no thinking) is shown the question, the reference answer (the generator's answer string) and the model's `Final answer:` line and replies `CORRECT` or `INCORRECT` on mathematical equality of the final result (numbers within 1% relative, equivalent symbolic forms equal; units and wording ignored). Secondary, automatic: every number in the reference answer appears, within 1%, among the numbers of the model's final line. A random sample of 100 graded rows per model is re-read by a second grader (a frontier model through Brando's plan lane, named in `results.md`); the agreement rate with the primary is reported. The primary grade is not changed after the fact.

## Statistics

Per model: accuracy on original (n about 100) and on regenerations (n about 1,000) with Wilson 95% intervals, and the gap original minus regeneration with a generator-level paired bootstrap interval (2,000 draws). The gap is called evidence of recall only if its interval excludes zero; a gap is not otherwise interpreted.

## Predictions, written before any run

- P1: every model scores higher on the regenerations of simple generators than of multi-step ones; overall accuracy on regenerations between 30% and 85% for the 8B to 27B models.
- P2: the original-minus-regeneration gap is within ±8 points for every model (MathNet's originals are small-number textbook problems, and the 2017 repository is a small GitHub project, so large recall is not expected); a gap above +8 points would be a flag for the contamination hypothesis.
- P3: gpt-oss-120b has the highest regeneration accuracy of the five.
