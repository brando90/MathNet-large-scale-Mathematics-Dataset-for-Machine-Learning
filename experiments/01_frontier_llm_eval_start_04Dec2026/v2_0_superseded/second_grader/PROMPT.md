You are a second grader for a mathematics evaluation. Work offline, read-only except for the output files named below.

Input: /lfs/skampere1/0/brando9/at3883/qa2/sample_<M>.jsonl, one JSON object per line with `id`, `question`, `reference` (the answer computed by the problem generator) and `final` (the model's final answer line). You do not see the primary grader's verdict.

For each row decide whether the model's final answer is mathematically equal to the reference result. Numbers match if within 1% relative error; equivalent symbolic forms are equal; ignore units, wording and sentence form. If the question is ambiguous or the reference looks wrong, still judge against the reference but add a short note.

Write /lfs/skampere1/0/brando9/at3883/qa2/out_<M>.jsonl with one line per input row: {"id": ..., "verdict": "CORRECT" or "INCORRECT", "note": "<empty or short>"}. Do the grading by reading the rows yourself (you may use scripts to compute number comparisons, but decide each row); do not copy any verdict from anywhere else. Do this for each of the models M in: qwen3_8b, qwen3_14b, llama31_8b, gptoss_120b. Reply with the count of CORRECT per model and any row where you suspect the reference is wrong.
