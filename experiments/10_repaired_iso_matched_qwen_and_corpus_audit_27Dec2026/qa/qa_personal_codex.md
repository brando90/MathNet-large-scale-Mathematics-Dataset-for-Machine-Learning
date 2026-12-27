Exp 10’s headline accuracy and likelihood calculations reproduce, but **I would not sign off on the current scientific interpretation or the corpus-coverage claim.** One demonstrably incorrect Phi-4 grade is enough to make both Qwen3-8B headline confidence intervals include zero.

**Independent QA: 1 model, 1 stage.** Read-only review. No files modified. I independently recomputed the statistics from the supplied outputs and retrieved the missing historical grading inputs from [baseline commit `e19cd01`](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/tree/e19cd01231c69571117211e9f18fe856e78214f1/experiments).

## 1. Numerical reproduction

The following are my independently calculated accuracy gaps in percentage points, using 10,000 paired generator bootstrap draws, seed 42, and 95% confidence intervals.

| Model | Original − matched | Original − ISO_v2 | Published values |
|---|---:|---:|---|
| Qwen3-8B | +11.11 [2.22, 20.74] | +13.33 [4.44, 24.44] | Match |
| Qwen3-14B | 0.00 [−8.15, 8.89] | −2.22 [−11.11, 4.44] | Match |
| Llama-3.1-8B | −3.70 [−14.07, 6.67] | −11.11 [−22.22, 0.00] | Match |
| DeepSeek-Math-7B | +3.70 [−6.67, 14.81] | −4.44 [−15.56, 6.67] | Match |
| Mistral-7B | +5.19 [−3.70, 15.56] | +4.44 [0.00, 11.11] | Match |
| Pooled non-Qwen | +1.73 [−5.43, 9.14] | −3.70 [−8.89, 0.74] | Match |

ISO_v2 comprises the 35 renamed-variable questions and 10 rephrased questions.

I also reproduced the same-pass question-plus-reference negative log-likelihood (NLL) results, in nats per token.

| Model | Original − matched | Original − ISO_v2 | Pythia-subtracted residual |
|---|---:|---:|---:|
| Pythia-6.9B | −0.3661 | −0.1174 | — |
| GPT-2-XL | −0.2665 | −0.0564 | — |
| Qwen3-8B-Base | −0.3748 | −0.1070 | −0.0087 |
| Qwen3-14B | −0.3706 | −0.1174 | −0.0045 |
| Llama | −0.4624 | −0.1008 | −0.0963 |
| DeepSeek | −0.3888 | −0.1080 | −0.0227 |
| Mistral | −0.3395 | −0.0857 | +0.0266 |

All corresponding published NLL confidence intervals match. Tables 1–8 reproduce under the implemented scoring conventions, subject to the rounding issues below. Both Markdown reports regenerate exactly in memory from `numbers10.json`.

## 2. Protocol implementation

| Check | Assessment |
|---|---|
| `HYB2_phi4` | **Pass.** SymPy v2 when defined, otherwise Phi-4, across 1,125 primary observations. |
| Equal-weighted bootstrap | **Pass.** Paired by generator, B=10,000, seed 42. Ratio-of-sums calculations also reproduce. |
| Locked §4 rule | **Pass mechanically.** Naturalness conditions 5/5, memorization conditions 0/5. |
| Same-pass NLL | **Pass for saved results.** Correct files, 45 originals, 442 matched and 45 ISO_v2 per model. All seven internal duplicate checks give zero difference. |
| Invalid references | **Pass for reported clean analyses.** 21 flagged overall, 13 among 442 matched, three among the selected 135. Clean subsets retain 429 and 132 matched rows respectively. |
| Ordinary least squares | **Pass.** Independently reproduced coefficients and generator-clustered standard errors. Ranks are 51/51, 50/50 and 53/53. |
| ISO_v2 validation | **Pass under implemented tests.** All five unit tests pass. Verified 29 unchanged question/reference pairs, six repairs and ten rephrasings. |
| Historical cleanup | **Pass under implemented conventions.** Reproduced the Exp 05–09 Table 8 results, including both Qwen models and all reported graders. |

## 3. Findings

### CRITICAL — Incorrect grading changes the Qwen3-8B inference

**Evidence.** `out/gen_qwen3-8b.jsonl:28`, `out/sympy_v2_qwen3-8b.jsonl:28`, and `out/j2phi4_qwen3-8b.jsonl:28`.

For `diff_eq_terminal_velocity#0`, the reference is \(u=e/(bw)\). Qwen3-8B answers \(u=\mathcal E/B\), omitting the rail separation \(w\). SymPy abstains. Phi-4 marks it correct.

I changed only that grade in memory and repeated the registered bootstrap.

| Qwen3-8B comparison | Published | Single-grade sensitivity |
|---|---:|---:|
| Original − matched | +11.11 [2.22, 20.74] | **+8.89 [−0.74, 19.26]** |
| Original − ISO_v2 | +13.33 [4.44, 24.44] | **+11.11 [0.00, 22.22]** |

Both strictly positive lower bounds disappear. The mechanical aggregate verdict remains unchanged.

**Suggested fix.** Preserve the registered results and report an independently adjudicated sensitivity analysis. Audit every discordant original/ISO_v2 pair before claiming a reliable positive accuracy advantage.

### MAJOR — The grader and extractor have additional systematic errors

- **Multipart extraction.** Qwen3-8B row 69 correctly gives all three magnetic-field regions in separate boxes. `run_gen_judge_10.py:44–56` extracts only the final `B = 0`, producing a false negative.
- **Incorrect Phi-4 acceptance.** Row 41 credits a toroid field proportional to \(2\times10^{-24}N/d\), inconsistent with the reference’s \(10^{-6}n/d\).
- **Degree parsing.** All 20 angle responses across the two Qwen models contain numerical answers within the 1% tolerance but receive `scalar_no_cand_num` because of the LaTeX degree notation.
- **Unparsed judgments.** Ten of the 421 primary observations requiring Phi-4 fallback receive an incomplete response beginning with “To determine…” and are automatically marked wrong.
- **Reference correctness.** `iso_dataset_v2.jsonl:31` gives an inward electric field for a positive point charge. The field points outward. Both Qwen models correctly give the outward direction and are penalized.

An illustrative post hoc sensitivity correcting rows 28, 41 and 69 gives Qwen3-8B original−matched **+6.67 [−2.22, 16.30]** and original−ISO_v2 **+6.67 [−2.22, 15.56]**.

**Suggested fix.** Preserve multipart answers, normalize degree notation, distinguish judge failures from incorrect answers, and audit physical references. The current invalid-reference filter detects numerical pathologies only.

### MAJOR — Corpus coverage is overstated

I reconstructed every expected query from the original questions and compared all 45 checkpoint files with `out/corpus_overlap.json`.

| Index | Valid full-question counts | Missing full counts | Missing span counts |
|---|---:|---:|---:|
| Pile-train | 42/45 | 3 | 11 |
| Pile-validation | 43/45 | 2 | 6 |
| RedPajama | 43/45 | 2 | 4 |
| Dolma | 43/45 | 2 | 1 |
| C4-train | 44/45 | 1 | 2 |
| **Total** | **215/225** | **10** | **24** |

There are **34 null-count records among 9,825 queries**. For example, `out/corpus_overlap.json:223318` has null count, tokens, approximation flag and error.

`assemble_corpus_overlap.py:35–41` converts missing counts to zero for hit detection and counts only explicit errors. Consequently, the reported zero errors and complete full-question coverage are misleading.

- The 25 exhaustive checkpoints are complete.
- The 20 lightweight checkpoints exist, but nine contain missing results.
- Only **38/45 generators** have valid full-question counts on every index.
- The reported positive span-hit counts reproduce.
- OpenWebText’s saved scan reports 80 shards, 8,013,769 documents and zero full-question hits. Its one distinct matching eight-word phrase occurs in **two documents**. I verified the saved scan output, without rescanning the underlying corpus.

**Suggested fix.** Retry the 34 missing queries, require valid integer counts, and report attempted and completed coverage separately. Until then, report zero detected full-question matches among 215 valid index-question queries.

### MAJOR — The Qwen3-8B interpretation reverses the implication of the comparison

`results.md:22` claims that canonical variable names do not explain the accuracy gap.

The observed accuracy is 25/45 original, 19/45 ISO_v2 and 60/135 matched. All six original-over-ISO_v2 wins occur in the variable-renaming group. The ISO_v2−matched gap is −2.22 [−11.11, 5.93].

This pattern is **consistent with sensitivity to variable naming**. It cannot distinguish canonical-name familiarity, memorization, reasoning difficulty or grading artifacts.

Furthermore, rows 21–22 and 66–67 are exact duplicate question/reference pairs from the Kinematics and Statics generators. They account for two of the six wins. Deduplicating that pair gives +11.36 [2.27, 20.45] on 44 original/ISO_v2 pairs before correcting any grades.

**Suggested fix.** Report the observed direction and its concentration in renamed items. Remove the causal exclusion of canonical variable names and include duplicate-aware sensitivity.

### MAJOR — The locked label overclaims, and the branch explanation is wrong

`results.md:10` states that four targets pass the accuracy condition **only** because their original−matched interval contains zero.

The independent calculation gives:

| Model | Zero-compatible branch | ≥40% share branch |
|---|---|---|
| Qwen3-8B | No | Yes |
| Qwen3-14B | Yes | No |
| Llama | Yes | No |
| DeepSeek | Yes | No |
| Mistral | Yes | Yes |

Therefore, **three**, rather than four, pass exclusively through the zero-compatible branch. Mistral passes both.

The NLL condition is also permissive. Llama passes despite a Pythia-subtracted residual of −0.0963 [−0.1255, −0.0698]. Four targets retain negative residual intervals against GPT-2-XL, and all five do under character normalization against Pythia.

The 8B verdict additionally combines the Qwen3-8B-Base likelihood checkpoint with Qwen3-8B instruction-model accuracy. Accuracy and NLL use different matched sample sizes, 135 and 442.

**Suggested fix.** Retain `naturalness_and_surface_confound_dominant` explicitly as the mechanical label. Report the scientific assessment separately as **mixed, model-dependent evidence with unresolved causes**. Compute and display both branches independently.

### MAJOR — The 4,096-token fallback is incompletely graded

The fallback trigger is justified under the per-arm interpretation of §B1. Seven of 135 matched responses stopped at 2,048 tokens, or 5.19%.

I verified:

- All 225 prompts are identical between runs.
- Length stops decrease from nine to two overall.
- 90/225 responses differ, including 81 that stopped normally in both runs.
- The reported SymPy-only gaps reproduce, with 31 versus 32 paired generators.
- Phi-4 grades are absent. SymPy abstains on 69 fallback rows.

This conflicts with §B4 and the statement in `results.md:18` that every new generation received both grades.

On the same 30 generators with common SymPy coverage, the original−matched gaps are +6.67 [1.11, 14.44] at 2,048 and +5.56 [0.00, 13.33] at 4,096.

**Suggested fix.** Keep 2,048 as primary. Complete the fallback grading or explicitly identify the incomplete grading as a protocol deviation. Avoid claiming robustness to token budget from the available fallback.

### MAJOR — Non-Qwen reuse is computationally correct but experimentally imperfect

I verified the 540 reused Exp 09 original/matched rows and the 135 new ISO_v2 rows. The nominal model snapshots, prompts, temperature and 1,536-token limits agree with the [Exp 09 generation code](https://github.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/blob/e19cd01231c69571117211e9f18fe856e78214f1/experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/run_gen_and_judge_09.py).

However, Exp 09 does not save rendered prompts and contains an exception-based plain-text fallback. Exact runtime prompt identity cannot be established from its output files.

The 29 unchanged ISO questions provide a useful reproducibility control.

| Model | Responses changed | Hybrid grades changed |
|---|---:|---:|
| Llama | 22/29 | 3/29 |
| DeepSeek | 21/29 | 4/29 |
| Mistral | 24/29 | 2/29 |
| **Total** | **67/87** | **9/87** |

These differences establish meaningful cross-run variability even for identical mathematical inputs.

**Suggested fix.** Disclose this control explicitly. Qualify the original−ISO_v2 comparison as cross-run and avoid attributing changes uniquely to the repairs.

### MINOR — Additional reporting and implementation issues

| Evidence | Suggested fix |
|---|---|
| `analyze10.py:281–284,358–361` uses rounded values for shares and verdict comparisons. Qwen3-8B-Base’s NLL share is 28.6%, reported 28.5%. Mistral’s accuracy share is 85.7%, reported 85.5%. | Calculate using full precision and round only for display. No current label change. |
| `analyze10.py:137–141` computes clean-reference accuracy only for the aggregate comparisons. | Add the registered clean `var35` and `word10` breakdowns. |
| Table 2 says all 45 generators, although SymPy-only comparisons have 24–31 paired generators. | Print the effective denominator for every SymPy estimate. |
| `cpu_cleanup.py:106` converts unavailable automatic numeric checks to wrong answers, including six originals and 69 matched rows per Qwen model. | Disclose the convention and provide an available-case sensitivity. |
| `out/samepass/tp2.log:7–11` and `gpu3_llama_deepseek.log:2–3` show CPU offloading. | Replace “one device” with “one scoring process and model placement per model.” |
| `analyze10.py:169–260` permits mixed-pass NLL if same-pass files are incomplete. | Fail explicitly when the identity check fails and same-pass outputs are incomplete. |
| `validate_iso_v2.py:242` rejects high word overlap only when word order also matches. Six controls exceed the documented 0.9 overlap threshold. | Align the documentation and implemented validation criterion. |

## 4. Qwen3-14B and the Exp 05 caveat

The prompt caveat is **substantively correct**. Exp 05 requests a `Final answer:` line after the question. Exp 10 requests a boxed answer before presenting the question. Both use non-thinking generation and 2,048 tokens.

I reproduced the Exp 05 hybrid gaps:

- All 442 matched rows give **+12.22 [2.00, 23.11]**.
- The same 135 matched rows give **+12.59 [2.22, 23.70]**.
- Exp 10 gives **0.00 [−8.15, 8.89]**.

An additional paired bootstrap of the Exp 05 minus Exp 10 gap on the shared 135 matched rows gives **+12.59 [2.22, 24.44]**.

The decline is supported by the saved scores. Its cause remains unresolved. Both historical cleanup and Exp 10 use the nominal SymPy/Phi-4 hybrid, although answer extraction, Phi-4 instructions, hardware and serving configuration differ. The original Exp 05 Qwen3-32B judge is therefore insufficient to explain this particular comparison.

## Short verdict

**Reproducibility — PASS for the principal arithmetic, FAIL for complete corpus coverage and scientific sign-off.** I could verify the supplied protocol but could not independently resolve its claimed preregistration commit `7b21d0b` in the connected GitHub repository.

**Scientific reading.** Originals receive lower NLL across all seven models. Renaming and rephrasing contribute to that difference. The magnitude of the remaining likelihood signal depends on the reference model and normalization. Qwen3-8B shows a positive recorded accuracy gap that is sensitive to grading errors. Qwen3-14B’s earlier gap disappears under the new evaluation configuration. Neither pretraining memorization nor dominant surface-form confounding is established.

**TLDR-end:** [MathNet: Experiment 10 QA] The headline calculations reproduce. Correct the grading and corpus-coverage defects before publication, and present the locked label separately from the scientifically defensible mixed result.
