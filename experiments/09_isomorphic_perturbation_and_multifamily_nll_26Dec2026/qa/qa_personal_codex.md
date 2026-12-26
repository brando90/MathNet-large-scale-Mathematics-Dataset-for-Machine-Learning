# MathNet Experiment 09 — Independent Reviewer-2 Audit

**Overall assessment: Major revision required. The numerical pipeline largely reproduces, but the central causal conclusion is unsupported.**

I independently inspected the protocol, analysis, generation and grading code, all 45 ISO perturbations, and the 22 raw output files. I recomputed the available statistics using read-only Python checks. No files were modified.

## 1. Executive assessment

Experiment 09 establishes three useful empirical findings.

- **Original problems receive lower NLL across all seven models**, including both reference models.
- **Variable renaming increases NLL**, and this finding survives exclusion of the problematic perturbations I identified.
- **There is no statistically resolved original-versus-matched accuracy advantage in the three non-Qwen models individually.** The uncertainty remains substantial.

However, the experiment does **not** establish that surface naturalness explains the previously observed Qwen accuracy advantage, or that target-specific memorization has been ruled out.

The most consequential discoveries are:

1. **Zero of five models meet the actual 40% accuracy-share criterion.** All four positive naturalness verdicts come from the alternative confidence-interval condition.
2. The purportedly isomorphic dataset contains symbol collisions, incomplete renamings and inconsistent references.
3. The hybrid grader awards credit to unfinished reasoning, including the literal extracted answer `Then,`.
4. Both reported OLS designs are rank deficient. The reported `n_numbers` coefficients are unidentified.
5. Changing NLL normalization to approximate bits per byte produces significantly negative Pythia-subtracted residuals for **all five targets**.
6. The bundle lacks the earlier Qwen generation and grading records needed to independently reproduce several headline results.

**My scientific verdict is `mixed_or_family_specific_signal`, with strong evidence of surface sensitivity in NLL and unresolved causes of the accuracy gap.** The original locked label should remain visible as the output of the preregistered decision procedure.

---

## 2. Findings and recommended fixes

All paths below are relative to the supplied Experiment 09 directory, except `sympy_grader_v2.py`, which is in the supplied Experiment 08 directory. JSONL line numbers are one-based.

| Severity | Finding | Evidence | Recommended fix |
|---|---|---|---|
| **CRITICAL** | The verdict treats insufficient evidence of an accuracy gap as evidence for a surface explanation. | `PROTOCOL.md:38–41`, `analyze09.py:369–389`, `results.md:24–28`. Recomputed 0/5 meeting the ≥40% share criterion, yet 4/5 passing the accuracy condition. | Preserve the locked result, separately report direct surface evidence and equivalence evidence. Require a prespecified equivalence margin before declaring a negligible gap. |
| **CRITICAL** | Several ISO transformations fail mathematical symbol consistency. | `build_iso.py:59–95,109–115`, `iso_dataset.jsonl:8,26,28,29,44`. Examples include `u(t)` with `dv(t)/dt` and power `P` expressed using current `P`. | Repair the affected pairs, validate symbol roles and references, then regenerate and regrade the affected outputs. |
| **CRITICAL** | The hybrid grader accepts unfinished reasoning as correct. | `run_gen_and_judge_09.py:23–42,125–141`, `analyze09.py:220–230`. Qwen8B row 79 receives credit for `Then,`. Recomputed 17 credited Qwen responses with unclosed thinking blocks. | Reject unfinished reasoning as a final answer. Preserve and report completion status separately from correctness. |
| **CRITICAL** | Reference subtraction is sensitive to incompatible per-token scales. | `run_nll_09.py:22–30,55–66`, `analyze09.py:75–98`. My bits-per-byte sensitivity analysis produces negative residuals with CIs excluding zero for all five targets. | Report common-unit NLL, calibrated residuals and uncertainty alongside the locked statistic. |
| **CRITICAL** | `n_numbers` is perfectly collinear with generator fixed effects. | `analyze09.py:298–353`, `results.md:92–109`. Recomputed design ranks of 51/52 and 49/50. Within-generator variation in `n_numbers` is zero for all 45 generators. | Remove the redundant predictor, report design rank, use rank-aware covariance corrections and withdraw both `n_numbers` interpretations. |
| **CRITICAL** | Some underlying questions and reference answers are demonstrably wrong or inconsistent. | `exp09_items.jsonl:16,31,151–160,218–219,229,255–264,385–392`. The deterministic grader rejects correct outward electric-field answers and correct elementary multiplication answers. | Independently validate the gold answers and generator outputs. Rerun a prespecified valid-reference sensitivity analysis. |
| **MAJOR** | Qwen accuracy ratios combine incompatible generation regimes. | `analyze09.py:232–270,367–373`, `results.md:17–19,24–25`. Original accuracy differs by 22.22 and 24.44 pp between experiments. | Run Qwen ORIG, ISO and MATCHED together using the same prompt and sufficient token budget. |
| **MAJOR** | GPT-2-XL provides materially different evidence from Pythia. | `tables09.md:17–21,26–30`. Four of five full-text and five of five question-only GPT-2 residual intervals exclude zero negatively. | Report reference dependence prominently. Calibrate references and investigate disagreements rather than selecting the most favorable subtraction. |
| **MAJOR** | Aggregate shrinkage conceals cancellation between generator strata. | `analyze09.py:79–89`. For Qwen14B, recomputed Pythia residuals are −0.0674 for the 35 rename generators and +0.2065 for the other ten, yielding −0.0065 overall. | Report stratum-specific residuals, mean absolute generator residuals and paired uncertainty in shrinkage. |
| **MAJOR** | The wording controls are neither uniformly numeric nor uniform interventions. | `PROTOCOL.md:17–18`, `build_iso.py:119–124`, `iso_dataset.jsonl:3,4,9,12,14,15,18,23,31,43`. Seven prefixes and three verb changes. | Apply comparable wording interventions to the same symbolic problems and cross them with renaming. |
| **MAJOR** | ISO treatments do not consistently reproduce the generator's actual symbol changes. | `iso_dataset.jsonl:1,2,6,11,20,30`, `exp09_items.jsonl:91–110,141–150,191–200,275–284,375–384`. All ten matched variants in each of these six generators retain the particular symbols ISO changes. | Construct ISO using the actual matched symbol distributions and distinguish preserved-symbol generators. |
| **MAJOR** | The three matched examples are selected by file order. | `PROTOCOL.md:30`, `pack_items.py:19–23`. All 45 generators use their first three, with IDs increasing in all 45. | Use a documented random seed and sampling procedure or evaluate all 442 controls. |
| **MAJOR** | Llama's apparent ISO improvement is highly sensitive to grading errors and sparse discordances. | `tables09.md:57`, `out/gen_llama-3.1-8b-inst.jsonl:71,72,85` and corresponding judge rows. Four ISO-only wins, zero original-only wins. Exact two-sided McNemar \(p=0.125\). | Adjudicate discordant pairs blindly and use exact paired binary inference. |
| **MAJOR** | Effective independent sample size is below the nominal generator count. | `exp09_items.jsonl:21–22,66–67` are exact duplicate question/reference pairs. Related coaxial and rail templates recur across generators. | Cluster related generators by underlying template and report leave-template-out sensitivity. |
| **MAJOR** | The two Qwen8B arms use different checkpoints. | `run_nll_09.py:15`, `run_gen_and_judge_09.py:17`, `analyze09.py:40–46`. Base-model likelihood is combined with instruction/reasoning-model accuracy. | Evaluate likelihood and accuracy on the same checkpoint or explicitly define the comparison as family-level. |
| **MAJOR** | Several headline numbers cannot be independently reproduced from the bundle. | `analyze09.py:15–23,232–248`, `sympy_grader_v2.py:21–28`. Exp 05, 06 and 07 artifacts and Exp 08 Qwen output files are absent. | Include immutable upstream graded rows, verifier dependencies and provenance hashes. |
| **MINOR** | Confidence-interval crossing is implemented incorrectly. | `analyze09.py:371`. The condition checks only `lo <= 0`. | Use `lo <= 0 <= hi`. This change alone leaves the current counts unchanged. |
| **MINOR** | Cached results are trusted by line count alone. | `run_nll_09.py:39–42`, `run_gen_and_judge_09.py:57–59,99–103`. No present ID mismatch was found. | Validate item hashes, model revisions, sampling parameters and grader versions before reuse. |
| **MINOR** | Truncation descriptions and quantities are hard-coded. | `analyze09.py:510`, `results.md:17`. Qwen14B ISO truncation is 27/45 = 60.0%, and Llama truncation is 47/225 = 20.9%. | Generate this paragraph from measured counts and report arm-specific rates. |
| **MINOR** | The construction documentation is stale. | `build_iso.py:3–9` describes 31 renames and 14 controls. Actual data and protocol contain 35 and 10. | Update the docstring and explain the changed classification. |

---

## 3. Independent numerical reproduction

### 3.1 Reproducibility and integrity

I reconstructed the generator-level statistics directly from saved rows, independently of the aggregation functions in `analyze09.py`.

| Check | Recomputed result | Status |
|---|---:|---|
| Unique packed item IDs | 532 | Match |
| ORIG / ISO / MATCHED | 45 / 45 / 442 | Match |
| Rename / wording generators | 35 / 10 | Match |
| NLL records | 3,724 | Match |
| Generation records | 855 | Match |
| Phi-4 records | 855 | Match |
| SymPy-v2 records | 855 | Match |
| Raw NLL statistical summaries | 98/98 | Match |
| Reference-subtracted statistical summaries | 60/60 | Match |
| Reconstructable accuracy statistical summaries | 63/63 | Match |
| Truncation summaries | 5/5 | Match |
| SymPy coverage and judge-agreement summaries | 5/5 | Match |
| Saved final-answer extraction | 855/855 | Match implementation |
| `tables09.md` regenerated in memory from JSON | Byte-identical | Match |
| `results.md` regenerated in memory from JSON | Byte-identical | Match |

Every available output ID, generator and kind agreed with its expected packed item. Generation questions and references also matched exactly.

The markdown files are internally consistent with `numbers09.json`. This validates the reporting pipeline, while leaving the methodological and upstream-data problems below.

### 3.2 Bootstrap

**The paired bootstrap implementation is correct for its stated generator-level estimand.**

`analyze09.py:54–98` correctly:

- Averages observations within generator and arm.
- Forms paired generator differences.
- Resamples the same generator indices for target and reference differences.
- Uses 10,000 replicates, NumPy `default_rng(42)` and percentile endpoints.

The 442 matched observations consist of 42 generators with ten examples, two with seven and one with eight. Equal generator weighting is reasonable.

The uncertainty estimates remain conditional on the chosen generators, perturbations, matched subsets, model outputs and grader decisions. They do not incorporate alternative renamings, generation instability or reference-label errors.

### 3.3 NLL headline results

All values below matched the saved statistics. Units are nats per model-specific token.

| Model | ORIG−MATCHED | ORIG−ISO | Pythia residual | GPT-2-XL residual |
|---|---:|---:|---:|---:|
| Pythia-6.9B | −0.3631 | −0.0906 | — | — |
| GPT-2-XL | −0.2665 | −0.0403 | — | — |
| Qwen3-8B-Base | −0.3759 | −0.0996 | −0.0128 | −0.1094 |
| Qwen3-14B | −0.3697 | −0.1193 | −0.0065 | −0.1031 |
| Llama-3.1-8B | −0.4618 | −0.0924 | −0.0987 | −0.1952 |
| DeepSeek-Math | −0.3884 | −0.1008 | −0.0253 | −0.1219 |
| Mistral-7B | −0.3380 | −0.0649 | +0.0251 | −0.0715 |

Sources: `out/nll_*.jsonl:1–532`, `tables09.md:6–30`, `numbers09.json:75–1488`.

### 3.4 Accuracy headline results

The following counts come directly from the saved Exp 09 SymPy-first hybrid grades.

| Model | ORIG correct | ISO correct | MATCHED correct | O−I, pp | O−M, pp |
|---|---:|---:|---:|---:|---:|
| Qwen3-8B | 18/45 | 17/45 | Unavailable | +2.22 | +9.56† |
| Qwen3-14B | 19/45 | 20/45 | Unavailable | −2.22 | +12.22† |
| Llama-3.1-8B | 12/45 | 16/45 | 41/135 | −8.89 | −3.70 |
| DeepSeek-Math | 13/45 | 15/45 | 34/135 | −4.44 | +3.70 |
| Mistral-7B | 7/45 | 7/45 | 14/135 | 0.00 | +5.19 |

† Reported Exp 05-derived values. The bundle does not include the underlying observations.

My additional equal-model-weighted, generator-paired bootstrap for the three non-Qwen models gives:

| Contrast | Estimate | 95% CI |
|---|---:|---:|
| ORIG−MATCHED | +1.73 pp | [−5.43, +9.14] |
| ORIG−ISO | −4.44 pp | [−11.85, +1.48] |
| ORIG−ISO, rename generators | −6.67 pp | [−15.24, 0.00] |

The non-Qwen evidence is compatible with a modest original advantage, no advantage, or a reversed advantage. It does not establish equivalence.

---

## 4. Arm A — Item-by-item ISO audit

I checked all 45 question/reference pairs against their originals and the declared variable maps.

All 35 dictionaries have distinct destination values and disjoint source/destination sets. All saved transformations reproduce the construction code. All preserve the digit sequences.

**That is insufficient to establish mathematical isomorphism.** The assertion at `build_iso.py:110–111` only checks uniqueness of dictionary values. It does not check collisions with existing mathematical symbols, semantic roles, complete occurrences or successful inversion.

### 4.1 Complete inspection ledger

Line numbers refer to `iso_dataset.jsonl`.

| Lines | Assessment |
|---|---|
| 1, 2, 5, 6 | Consistent vector renaming. Some matched generators preserve the original vector names. |
| 3, 4 | Prefix controls. Item 4 contains symbolic vectors. |
| 7 | Forward substitutions appear consistent. The original is ambiguously formatted, and the inverse function fails to recover one `m`. |
| 8 | **Collision.** `x → p` conflicts with the pre-existing location label `p(200, 200)`. |
| 9 | Verb substitution. Coordinate names remain present. |
| 10, 11 | Consistent substitutions. Item 11 renames coordinate axes that matched variants preserve. |
| 12 | Prefix control containing `d`, `x`, `y`. |
| 13 | Consistent Taylor-expression renaming in question and answer. |
| 14, 15 | Prefix controls containing symbolic variables and domains. |
| 16 | Renaming is mechanically consistent. The original integration domain and finite reference are mathematically incompatible. |
| 17, 19, 20 | No clear substitution error. Item 20 changes axes while matched variants change point labels. |
| 18 | Prefix control. |
| 21, 22 | Consistent substitutions, but duplicate problems under two generator names. |
| 23 | Prefix control containing mass and electric-field symbols. |
| 24, 25 | Consistent substitutions, including preserved direction vectors. |
| 26 | **Reference mismatch.** Mass becomes `M` in the question and remains `m` in the reference. |
| 27 | Consistent substitutions. |
| 28 | **Collision and missed derivative.** `v → u` conflicts with existing terminal-speed `u`, while `dv(t)/dt` remains. |
| 29 | **Missed derivative.** `u(t)` and `dv(t)/dt` coexist. |
| 30 | Radial variable changed consistently. Subscripted boundary radii remain distinct labels. |
| 31 | Verb control. The underlying electric-field direction is wrong. |
| 32–34 | No clear substitution error. |
| 35 | **Reference-only symbol change.** `I → P` is applied without defining `P` in the question. |
| 36–42 | No clear substitution error. Physical assumptions and inherited unit conventions still require validation. |
| 43 | Verb substitution. |
| 44 | **Definite collision.** Current `I → P` conflicts with the requested power `P`. |
| 45 | No clear substitution error. |

I found no obvious renamed English words or damaged LaTeX command names in the saved pairs. The more serious problems concern semantic collisions and missed mathematical occurrences.

### 4.2 Concrete failures

**Item 26 — inconsistent mass variable**

`build_iso.py:42,81–85` protects `m` when preceded by a number, assuming it denotes meters.

The ISO question specifies mass \(M\), but the ISO reference contains

\[
J=\frac{3183098.86183791\,m u}{h c R}.
\]

Here `m` denotes mass. The coefficient triggered the unit heuristic incorrectly.

**Items 28 and 29 — incomplete derivative renaming**

`build_iso.py:87–91` handles standalone symbols and a special `xy` product, but misses the variable attached to the differential operator.

Both ISO questions ask for an equation involving \(u(t)\) and \(dv(t)/dt\). Item 28 additionally merges instantaneous velocity and the separately named terminal velocity.

**Item 44 — noninjective mathematical substitution**

The original power expression contains current \(I\) and power \(P\). The ISO reference becomes

\[
P=17975103204.483\,P H\log(q/N)/V.
\]

The collision changes the meaning of the equation. `exp09_items.jsonl:513` demonstrates that the corresponding matched example uses distinct lowercase `p` and uppercase `P`.

### 4.3 Does the NLL result survive removal of problematic pairs?

Yes. I performed a conservative, explicitly post hoc sensitivity analysis excluding rename rows **7, 8, 16, 26, 28, 29, 35 and 44**.

| Model | Remaining 27 rename pairs, O−I NLL | 95% CI |
|---|---:|---:|
| Pythia | −0.1229 | [−0.1586, −0.0885] |
| GPT-2-XL | −0.0641 | [−0.0950, −0.0345] |
| Qwen8B-Base | −0.1016 | [−0.1449, −0.0644] |
| Qwen14B | −0.1205 | [−0.1701, −0.0743] |
| Llama | −0.1018 | [−0.1408, −0.0659] |
| DeepSeek | −0.1054 | [−0.1524, −0.0620] |
| Mistral | −0.1234 | [−0.1678, −0.0824] |

The corresponding hybrid accuracy O−I differences are −7.41 pp for each of Qwen8B, Qwen14B, Llama and DeepSeek, and 0.00 pp for Mistral.

This strengthens the defensible finding that the likelihood signal and accuracy signal behave differently.

### 4.4 Wording controls

The actual interventions are:

- Seven prefixes on rows 3, 4, 12, 14, 15, 18 and 23.
- Two `Find → Compute` substitutions on rows 9 and 31.
- One `What is → Determine` substitution on row 43.

Pythia's pooled wording result conceals a meaningful intervention difference.

| Intervention | Generators | Pythia O−I NLL |
|---|---:|---:|
| Added prefix | 7 | +0.0931 |
| Verb substitution | 3 | −0.0252 |
| Combined | 10 | +0.0576 |

The prefix changes the length and instruction distribution of the scored text. Per-token averaging can change simply because a predictable introductory phrase was added.

The controls also have different mathematical content and difficulty. Qwen14B's original accuracy is 80% in the wording group and 31.43% in the rename group (`numbers09.json:1686–1700`).

These controls are useful descriptive perturbations. They do not isolate the counterfactual effect of wording on the 35 symbolic problems.

---

## 5. Generation and grading fairness

### 5.1 Truncation

I reproduced the following finish counts from the generation files.

| Model | ORIG length | ISO length | MATCHED length | Overall rate |
|---|---:|---:|---:|---:|
| Qwen8B | 28/45 | 31/45 | — | 65.6% |
| Qwen14B | 29/45 | 27/45 | — | 62.2% |
| Llama | 11/45 | 7/45 | 29/135 | 20.9% |
| DeepSeek | 1/45 | 0/45 | 1/135 | 0.9% |
| Mistral | 1/45 | 1/45 | 3/135 | 2.2% |

Sources: `run_gen_and_judge_09.py:13–19,44–51,73`, `numbers09.json:6–42`.

Qwen's within-Exp-09 O−I comparison uses the same nominal prompt and budget. That is a legitimate estimate of performance under the specified budget.

Its interpretation is compromised by the extractor, and it cannot support a clean decomposition of the Exp 05 O−M gap.

Llama's 24.4% versus 15.6% ORIG/ISO truncation rates differ by 8.89 pp. Describing these as minimal and balanced is too strong.

### 5.2 Final-answer extraction is defective

`run_gen_and_judge_09.py:23–42` removes only **closed** thinking blocks. An unfinished block survives, allowing the extractor to recover an intermediate box or the last reasoning fragment.

I found **103 Qwen generations with unclosed thinking blocks**, of which the hybrid grader accepted 17.

| Model | Unclosed thinking | Credited despite unclosed thinking |
|---|---:|---:|
| Qwen8B | 53 | 8 |
| Qwen14B | 50 | 9 |

Concrete examples follow. Each line number applies to the corresponding `out/gen_*`, `out/j2phi4_*` and `out/sympy_v2_*` files.

| Model and line | Extracted answer | Outcome |
|---|---|---|
| Qwen8B:79 | `Then,` | SymPy abstains. Phi-4 accepts. |
| Qwen8B:46 | An unfinished interpolation calculation mentioning 79 and 80 | SymPy accepts 79 as sufficiently close to 79.695. |
| Qwen14B:72 | `But earlier, using Faraday's Law, I found that the` | Phi-4 accepts an implied answer. |
| Llama:170 | `To find the` | Phi-4 accepts. |
| Llama:186 | `I_enclosed =` | Phi-4 accepts. |

The extractor also retains only the last box. `out/gen_mistral-7b-inst-v0.2.jsonl:87` contains two separately boxed regional answers, and the grader receives only the second.

**Post hoc sensitivity:** assigning zero credit to Qwen responses with unclosed thinking blocks gives:

| Model | Revised ORIG | Revised ISO | Revised O−I |
|---|---:|---:|---:|
| Qwen8B | 14/45 | 13/45 | +2.22 pp |
| Qwen14B | 16/45 | 14/45 | +4.44 pp |

Qwen14B changes sign from −2.22 to +4.44 pp. Neither result is sufficiently precise to establish a substantial renaming penalty.

### 5.3 Phi-4 fairness and reliability

The judge receives the appropriate renamed question and reference. Its general equivalence instructions are reasonable in principle. There is no explicit original-versus-ISO label in the prompt.

I found no judge-input clipping caused by the documented character limits. The maximum saved question, reference and extracted-answer lengths were 739, 251 and 300 characters.

The principal problem is actual judging behavior.

- SymPy supplies a definite decision on **506/855** examples.
- Phi-4 determines the remaining **349/855**, or 40.8%.
- Phi-4 accepts 45 fallback cases, including 23 without an extracted box.
- Nineteen judge responses lack a leading `CORRECT` or `INCORRECT` label. Nine occur on fallback cases and are silently coded incorrect.

`run_gen_and_judge_09.py:121–141` allows only 16 output tokens and treats malformed answers as false.

The reported agreement measures apply exclusively where SymPy already made a decision. They cannot establish Phi-4's reliability on the materially different fallback population.

#### Llama's apparent rename benefit is particularly fragile

The 35 rename pairs produce four ISO-only wins and zero original-only wins.

Three of those four depend on the following accepted fallback answers:

| Llama ISO line | Evidence |
|---|---|
| 71 | The extracted text merely describes a current density. The response derives \(q/(\mu_0 R)\), inconsistent with the reference. |
| 72 | The extracted text describes the current without supplying a formula. The response derives \((V+uLB^2)/R\), inconsistent with the reference. |
| 85 | The extracted answer says a numerical value cannot be given. The response contains an incorrect power of ten. |

Changing just these three credits to incorrect changes Llama's rename O−I estimate from **−11.43 pp [−22.86, −2.86]** to **−2.86 pp [−8.57, 0.00]**.

Even before this correction, an exact two-sided paired binary test gives \(p=0.125\). The percentile bootstrap excludes zero here because there are only four discordant pairs and all point in one direction.

### 5.4 Reference-answer quality

I identified substantive problems beyond the ISO transformation.

| Source | Problem |
|---|---|
| `exp09_items.jsonl:16` | The stated surface domain \(x,y\geq0,\ x+y>2\) is unbounded. The integrand \(x(10-5x-5y)\) yields a divergent integral over that domain. The finite positive reference corresponds to the opposite triangular domain. |
| `exp09_items.jsonl:31,385–392` | Point-charge field directions are reversed. Negative charges also receive negative field magnitudes. |
| `exp09_items.jsonl:151–160` | The elementary variable-assignment examples use values 2 and 3, yet references include −46665, −90816, 617824 and `False`. |
| `exp09_items.jsonl:211–213` | Taylor functions use randomized variable names while the expansion point continues to use `(x,y)`. |
| `exp09_items.jsonl:255–264` | All ten regenerated college-probability problems mix the new person's name with Sally. |
| `exp09_items.jsonl:315,403` | The question repeats the outside region twice while the reference includes the missing middle region. |

These errors affect measured correctness directly.

For example, DeepSeek's `\boxed{11.24 N/C, radially outward}` is physically correct for the positive point charge. It is marked false in `out/sympy_v2_deepseek-math-7b-inst.jsonl:31,76`.

DeepSeek's answer of 6 on matched row 109 is likewise rejected against −46665.

The verifier's invalid-reference regex (`sympy_grader_v2.py:90–94`) flags **13/442 matched references** in the packed dataset. Three are in the generation subset. Their nine non-Qwen model outputs receive Phi-4 fallback decisions instead of being excluded.

This introduces a direct original-versus-regeneration quality confound.

---

## 6. Arm B — Statistical validity of reference subtraction

### 6.1 The raw statistic is computable but lacks a calibrated causal interpretation

For each model \(f\), let

\[
d_f=\frac1G\sum_g
\left(L_f(O_g)-\overline{L_f(M_g)}\right).
\]

The code computes \(M_{f,r}=d_f-d_r\).

This is a valid descriptive contrast of two reported metrics. Interpreting it as a target-specific memorization residual requires assumptions that the experiment does not establish:

- Comparable likelihood units across tokenizers.
- Comparable sensitivity to natural text, spelling, mathematical notation and numeric precision.
- A unit slope linking reference and target sensitivity.
- An exposure-free reference corpus.
- No interaction between naturalness and memorization.

The tokenization difference is measurable in the saved outputs.

| Model | Mean scored tokens per full item |
|---|---:|
| Pythia | 110.69 |
| GPT-2-XL | 111.95 |
| Qwen models | 117.93 |
| Llama | 109.82 |
| DeepSeek | 122.90 |
| Mistral | 125.81 |

The models are averaging over different units.

### 6.2 Independent common-unit sensitivity analysis

Using the available saved losses and token counts, I calculated approximate bits per UTF-8 byte for each item:

\[
L_{\mathrm{BPB}}=
\frac{\mathrm{qr\_nll}\times\mathrm{qr\_tok}}
{\ln(2)\times\operatorname{bytes}(q+\text{newline}+r)}.
\]

I then repeated the same generator-paired bootstrap with \(B=10{,}000\), seed 42.

This is an exploratory approximation. Exact common-unit scoring would additionally require harmonizing first-token and special-token treatment.

| Target | Raw O−M, BPB | Pythia-subtracted BPB | 95% CI | Shrinkage |
|---|---:|---:|---:|---:|
| Qwen8B-Base | −0.1902 | −0.0276 | [−0.0466, −0.0084] | 85.5% |
| Qwen14B | −0.1890 | −0.0263 | [−0.0443, −0.0065] | 86.1% |
| Llama | −0.1820 | −0.0193 | [−0.0312, −0.0077] | 89.4% |
| DeepSeek | −0.2104 | −0.0478 | [−0.0637, −0.0315] | 77.3% |
| Mistral | −0.2036 | −0.0409 | [−0.0751, −0.0081] | 79.9% |

**All five residual intervals exclude zero negatively.** The raw token-normalized version produces only one such interval.

The substantial shrinkage survives. The conclusion that the residuals are generally indistinguishable from zero does not.

This sensitivity also illustrates a fundamental weakness of the verdict rule. All five targets still pass its shrinkage branch even when all five retain detectable residuals.

### 6.3 Shrinkage and cancellation

The implemented definition is

\[
100\left(1-\frac{|\overline{d_f-d_r}|}{|\overline{d_f}|}\right).
\]

`analyze09.py:86–89` implements this correctly.

However, it measures attenuation of the **mean signed contrast**. It cannot be interpreted as the percentage of generator-level differences explained.

| Target | Reported Pythia shrinkage | Alternative using mean absolute generator differences |
|---|---:|---:|
| Qwen8B-Base | 96.6% | 57.5% |
| Qwen14B | 98.2% | 52.2% |
| Llama | 78.6% | 78.0% |
| DeepSeek | 93.5% | 60.7% |
| Mistral | 92.6% | 46.1% |

The alternative is \(100(1-\overline{|d_f-d_r|}/\overline{|d_f|})\).

The strongest concern is cancellation across the two generator strata.

| Target | Pythia M, 35 rename generators | Pythia M, 10 wording generators |
|---|---:|---:|
| Qwen8B-Base | −0.0655 [−0.1255, −0.0066] | +0.1718 |
| Qwen14B | −0.0674 [−0.1224, −0.0084] | +0.2065 |
| Llama | −0.0722 [−0.0967, −0.0494] | −0.1913 |
| DeepSeek | −0.0874 [−0.1254, −0.0485] | +0.1919 |
| Mistral | −0.0369 [−0.0996, +0.0242] | +0.2424 |

These are independently recomputed O−M residuals using the full-text NLL files.

Four targets have nominally negative residual intervals on the very subset intended to test variable renaming. This deserves prominent discussion.

### 6.4 GPT-2-XL materially weakens the general conclusion

The protocol's interpretive statement in `PROTOCOL.md:27` concerns both reference models. The locked decision in `PROTOCOL.md:39–40` uses Pythia alone.

My independent reproduction confirms:

| Endpoint | Negative residual CI excluding zero |
|---|---:|
| Pythia, full text | 1/5 |
| GPT-2-XL, full text | 4/5 |
| Pythia, question only | 3/5 |
| GPT-2-XL, question only | 5/5 |

As an additional multiplicity sensitivity, I computed 99.5% percentile intervals for the ten full-text target/reference comparisons. The same four GPT-2 residuals and Llama's Pythia residual remained negative.

The reference models themselves differ by −0.0966 nats/token in their O−M point estimates. Subtracting the larger reference advantage mechanically produces smaller target residuals.

Neither residual identifies memorization without stronger exposure and calibration assumptions.

### 6.5 NLL code checks

I found **no evidence of actual NLL truncation**.

`run_nll_09.py:22–30` caps inputs at 1,024 tokens. Across the saved outputs, the maximum scored full-text length was 287 tokens and the maximum question-only length was 225.

The same-sequence teacher-forcing call and `ids.shape[1] - 1` count are consistent with standard shifted causal-LM loss.

Remaining limitations include model-dependent first-token treatment, six-decimal saved losses, and absence of token-level losses needed to isolate the contribution of renamed symbols.

---

## 7. Arm C — OLS and inferential validity

### 7.1 Rank deficiency

The most important regression finding is exact collinearity.

`analyze09.py:298–301` extracts numeric features. The design includes generator fixed effects at lines 304–335.

I reconstructed the design matrices and obtained:

| Design | Rows | Columns | Rank | Generators with varying `n_numbers` |
|---|---:|---:|---:|---:|
| Non-Qwen Exp 09 | 675 | 52 | 51 | 0/45 |
| Qwen Exp 05 reconstructed design† | 974 | 50 | 49 | 0/45 |

† Constructed from packed ORIG and MATCHED questions repeated for both Qwen models. The historic outcome rows are unavailable.

The rank deficiency is consequential. Reparameterizing the non-Qwen design by dropping the intercept produces a `n_numbers` coefficient of **+6.08 pp**, compared with the reported **−21.82 pp**.

Both fits have identical \(R^2=0.5429327\).

The sign is therefore arbitrary under the supplied fixed-effects specification. Its reported standard error and t-statistic have no meaningful interpretation.

### 7.2 Recomputed non-Qwen regression

I independently reproduced the reported regression and repeated it after removing `n_numbers`.

| Term | Reported coefficient, pp | Recomputed coefficient, pp | Rank-corrected clustered SE |
|---|---:|---:|---:|
| `is_original` | +1.03 | +1.03 | 4.27 |
| `is_iso` | +7.03 | +7.03 | 4.83 |
| `q_len_per100` | −33.16 | −33.16 | 10.22 |
| `n_numbers` | −21.82 | Unidentified | — |
| `max_digits` | +0.41 | +0.41 | 0.61 |

The identified coefficients survive the correction. This limits the damage to the headline original indicator.

The adjusted ORIG−ISO contrast, missing from the report, is **−6.00 pp**, clustered SE **3.64 pp**, with an approximate \(t_{44}\) 95% interval of **[−13.34, +1.34]**.

Other limitations:

- The small-sample adjustment at `analyze09.py:345` uses nominal columns instead of rank.
- Generator-clustered inference should use approximately 44 reference degrees of freedom, with additional small-cluster sensitivity.
- Only ten generators contribute within-generator variation in `max_digits`.
- The regex misses embedded coefficients such as `4x` and `9y`, while counting structural digits such as `2-d`.
- The character-length coefficient is associational. Length changes partly because of the treatment itself.
- The two models' and three models' repeated observations do not create 974 or 675 independent problems.

### 7.3 Multiple comparisons and small samples

The pipeline reports at least 158 NLL contrasts and numerous grading, subgroup and regression contrasts.

The paired bootstrap is mechanically correct, but individual 95% intervals cannot collectively support unrestricted confirmatory claims.

A concrete illustration is DeepSeek's question-only Pythia residual, reported as −0.0749 [−0.1419, −0.0001]. Repeating the same bootstrap with seeds 0–9 gives upper endpoints ranging from approximately −0.00185 to +0.00202.

The locked seed is legitimate. The distinction between including and excluding zero in this particular comparison is numerically fragile.

For the ten wording controls, a bootstrap interval of `[0,0]` for Mistral (`tables09.md:59`) means no observed discordances. It provides no basis for asserting an exactly zero population effect.

---

## 8. Does the code implement the locked verdict?

**Approximately, with a material ambiguity and two implementation defects.**

The following is the independently reconstructed decision table using the saved aggregate statistics for the unavailable historic Qwen comparisons.

| Target | NLL condition | ISO share | ≥40% share? | O−M CI includes zero? | Counted naturalness? |
|---|---|---:|---|---|---|
| Qwen8B | Yes | 23.2% | No | Yes | Yes |
| Qwen14B | Yes | −18.2% | No | No | No |
| Llama | Yes | Undefined | No | Yes | Yes |
| DeepSeek | Yes | −120.0% | No | Yes | Yes |
| Mistral | Yes | 0.0% | No | Yes | Yes |

### Implementation discrepancies

1. **Incorrect interval containment.** `analyze09.py:371` tests only the lower endpoint. An interval entirely below zero would incorrectly qualify as crossing zero. This causes no count change in the present data.

2. **Ambiguous non-Qwen exception.** `PROTOCOL.md:39` specifies an exception concerning non-Qwen families. The implementation applies the exception individually to all five targets, including Qwen8B. Restricting it to non-Qwen targets reduces the count from 4/5 to 3/5. The label survives.

3. **Rounded inputs.** The verdict uses previously rounded differences, CIs and shrinkage. `analyze09.py:65–71,89–97,362–375`. This creates avoidable threshold sensitivity.

The negative share calculations are arithmetically correct. They do not satisfy the positive 40% threshold. Their main problem is interpretation, especially when the denominator is small or arises under another prompt regime.

### Why this rule is too permissive

All raw target NLL differences are between −0.3380 and −0.4618. With Pythia at −0.3631, substantial shrinkage is almost guaranteed by these similar magnitudes.

The accuracy exception then rewards low power.

Furthermore, the two verdict conditions can overlap. A precisely estimated negative residual can shrink by more than 50%, while a positive O−I effect can meet both the share criterion and the memorization criterion. `analyze09.py:388–393` gives naturalness priority in such a case.

The current data produce:

- **5/5** passing NLL attenuation.
- **0/5** passing the direct accuracy-share criterion.
- **4/5** passing the accuracy CI exception.
- **0/5** passing both memorization criteria.

Consequently, the automatic output is reproducible. The label's ordinary scientific meaning exceeds what its conditions establish.

---

## 9. Numbers that cannot be independently verified

The bundle contains the aggregate values but lacks the raw upstream evidence for the following claims.

| Claim | Reported location | Missing evidence |
|---|---|---|
| Qwen8B O−M +9.56 pp and CI | `numbers09.json:1497–1504` | Exp 05 generations, Exp 06 Phi and Exp 08 SymPy grades |
| Qwen14B O−M +12.22 pp and CI | `numbers09.json:1654–1661` | Same |
| Qwen prompt offsets −22.22 and −24.44 pp | `numbers09.json:1521–1528,1678–1685` | Historic original-level grades |
| Qwen regression +9.91 pp, SE 4.90 and remaining coefficients | `numbers09.json:2242–2274` | Historic 974 outcomes |
| Exact reproduction of SymPy-v2 decisions | `sympy_grader_v2.py:21–28,612–656` | Imported Exp 07 `sympy_grader.py` |
| Historical 31/45 classification and earlier experiment summaries | `PROTOCOL.md:8–11` | Earlier experiment artifacts |
| Actual launch configuration, hardware and spend | `PROTOCOL.md:4–5`, `results.md:8` | Execution logs and environment records |

I inspected both supplied experiment directories and the complete `out/` contents. The missing dependencies are explicitly referenced by the code.

The headline historical numbers are internally consistent with the saved aggregates. Their raw-data provenance remains unverified. I also cannot independently establish that the protocol was timestamped before execution from this bundle alone.

---

## 10. Causal interpretation and most important missing analyses

### What is established

The repeated negative O−I likelihood shifts give convincing evidence that **symbol choice influences model likelihood**.

Among the 35 rename generators, originals have lower full-text NLL in 34/35 Qwen8B-Base pairs, 30/35 Qwen14B pairs, 32/35 Llama pairs, 29/35 DeepSeek pairs and 31/35 Mistral pairs.

This is a useful result.

### What remains unresolved

**Surface sensitivity does not demonstrate surface dominance.** Among the 35 rename generators, the mean O−I NLL difference represents approximately 31–34% of the O−M NLL difference for the five targets. The remaining difference is substantial.

The algebraic decomposition

\[
O-M=(O-I)+(I-M)
\]

is an identity when observations are comparable. It does not identify the second component as pure instance difficulty. ISO and MATCHED still differ in wording, naming distributions, formatting, answer validity, number complexity and potentially exposure.

Pythia and GPT-2-XL having different named training corpora also fails to establish that neither saw the source materials. Shared textbook, web or mathematical-source exposure remains possible. Reference subtraction cannot resolve that without evidence about source overlap.

Finally, the non-Qwen models have relatively low absolute accuracy. Their lack of a significant original advantage may reflect model capability, floor effects, input corruption, grading noise or insufficient power. A formal family-by-condition interaction has not been established.

### Priority analyses before publication

1. **Repair the benchmark and grading pipeline.** Validate references, correct symbol collisions, reject incomplete reasoning and blindly adjudicate discordant or fallback-accepted responses.
2. **Run a fully crossed, prompt-matched Qwen experiment.** Evaluate all three arms under identical settings with a sufficient reasoning budget.
3. **Randomize multiple renamings per generator.** Independently manipulate wording, variable names, numeric values and reference formatting. Apply these interventions to originals and regenerations.
4. **Calibrate likelihood comparisons.** Use common-unit scoring, answer-conditional likelihood, token-localized losses and calibration on held-out controls of known exposure status.
5. **Estimate competing effects directly.** Use generator/template-level resampling, exact paired accuracy tests, interaction estimates, equivalence margins and a limited prespecified family of confirmatory contrasts.
6. **Test source exposure.** Investigate near-duplicate source overlap and compare with genuinely unseen, independently authored controls.
7. **Package complete provenance.** Include the upstream graded observations, verifier dependencies, execution configuration and immutable protocol revision.

---

## 11. Recommended replacement wording for `results.md`

> Experiment 09 finds a consistent original-versus-regeneration likelihood advantage across five target models and two reference models. Variable renaming also increases likelihood loss across models, providing evidence that mathematical notation and surface form contribute to the observed likelihood differences.
>
> Subtracting Pythia-6.9B substantially attenuates the mean per-token likelihood gaps. Residual estimates depend on the reference model, token normalization and generator subgroup. These comparisons do not uniquely identify the contribution of pretraining exposure.
>
> The three non-Qwen accuracy comparisons individually include zero. Variable renaming produces no consistent accuracy penalty across the evaluated models. The previously observed Qwen accuracy advantage remains unresolved because the new perturbation experiment uses a different generation regime with frequent truncation.
>
> The implemented preregistered rule returns `naturalness_and_surface_confound_dominant`. All four qualifying accuracy decisions arise from confidence intervals containing zero, and none of the five models meets the direct 40% surface-share criterion. We therefore interpret the evidence as demonstrating surface sensitivity in likelihood, with the relative contributions of memorization, generator difficulty and grading artifacts to accuracy remaining uncertain.

---

**TLDR-end:** [MathNet: Experiment 09 audit] **Major revision.** The available numerical results reproduce, including the automated verdict. The strongest defensible finding is robust NLL sensitivity to symbol renaming. The dominant-confound interpretation is unsupported, and the accuracy evidence requires corrected grading, repaired controls and prompt-matched Qwen evaluation.