# MathNet — Independent ICML 2027 readiness assessment

**Brando, I would reject the paper today. I think there is a genuinely interesting ICML paper inside this project, but I would not consider it an award contender yet.**

The good news is that Experiments 07–09 have made the project substantially more interesting scientifically, even though they weakened the original memorization hypothesis. The bad news is that the strongest emerging contribution still needs a cleaner experiment to establish it convincingly.

## (a) Readiness and projected decision

These are my subjective area-chair assessments, not acceptance probabilities.

| Scenario | Readiness | Projected decision |
|---|---:|---|
| **As-is today** — current manuscript and results | **3/10** | **Reject** |
| **Honest manuscript rewrite** incorporating Exp 07–09, without new experiments | **5/10** | **Borderline** |
| **Award-contender version** with decisive causal evidence, external replication and a validated evaluation method | **9/10** | **Oral** |

### As-is today — 3/10

The manuscript reads like several research projects assembled chronologically.

- A historical reconstruction of a 2017 dataset.
- A comparison of character-level GRUs and Transformers.
- A deliberate memorization experiment.
- An investigation into pretrained-model contamination.

The historical reconstruction is worthwhile, but the architecture comparison has limited contemporary significance. The deliberate memorization experiment demonstrates something expected. The pretrained-model investigation is the most consequential contribution, yet the manuscript ends before its most interesting experiments.

The abstract is overloaded, the introduction promises the wrong contributions, and the conclusion barely captures the scientific development of the project.

Even if the formatting were perfect, **I would vote Reject on scientific contribution and coherence.**

### After a substantial rewrite — 5/10

I could imagine defending this paper in an area-chair discussion after a very good rewrite.

There is an interesting empirical finding about the reliability of regeneration-based contamination evaluations. The preregistrations, documented failed predictions, positive controls, multiple graders and willingness to downgrade the conclusions are genuine strengths.

However, I would expect reviewers to ask whether the paper establishes a new general principle or documents the peculiarities of a small, imperfect benchmark. Currently, the evidence cannot confidently answer that objection.

I would lean toward rejection in a close discussion. A favorable reviewer could reasonably argue for Weak Accept.

### Award-contender version — 9/10, conditional

An award-level version would need to change how researchers evaluate contamination and mathematical reasoning.

The paper would have to demonstrate that a widely used evaluation procedure produces misleading conclusions under controlled conditions, establish why, introduce a demonstrably better procedure, and independently replicate the finding beyond MathNet.

**Is that realistic?** Scientifically, yes. As a straightforward extension of the existing manuscript, no. It requires a materially more ambitious experimental contribution. Even if successful, I would project Oral before predicting Best Paper.

---

## (b) The strongest publishable thesis

### Suggested title

**When Regeneration Misleads: Auditing Memorization Claims in Mathematical Reasoning Benchmarks**

### Central thesis

> Original-versus-regenerated benchmark comparisons confound potential memorization with surface-form likelihood, instance difficulty, answer verification and evaluation conditions. MathNet demonstrates that even a controlled regeneration gap accompanied by higher original-text likelihood is insufficient to identify pretraining memorization.

This is the paper I would write.

It is considerably more interesting than revisiting a 2017 dataset with Transformers.

### What Experiments 01–09 collectively establish

| Experiment | Scientific contribution |
|---|---|
| 01 | Five open-weight models exhibit original advantages of 11.3–27.1 percentage points, with substantial evaluation confounds. |
| 02 | Establishes the experimental infrastructure. 98 of 128 generators execute successfully and produce sufficiently diverse strings. |
| 03–04 | Demonstrates that deliberate exposure can produce a large original-instance advantage while regeneration performance barely changes. |
| 05 | Establishes a strong LoRA positive control and finds residual Qwen accuracy gaps after digit-count matching. |
| 06 | Shows partial grader dependence and an underpowered number-swap test. |
| 07 | Establishes that the gap survives multiple LLM graders, while revealing substantial heterogeneity in deterministic verification coverage. |
| 08 | Shows that verifier coverage, aggregation choices, incorrect references and variable renaming materially complicate interpretation. |
| **09** | **Shows that original-text likelihood preferences generalize across model families and reference models, while corresponding accuracy advantages do not consistently emerge.** |

The intellectual progression is good. The later experiments challenge increasingly sophisticated interpretations of the earlier results.

### Why Experiment 09 changes the paper

There are four findings I would put front and center.

#### 1. The raw likelihood advantage is remarkably consistent

All seven evaluated models assign lower per-token negative log-likelihood (NLL) to originals than to matched regenerations.

That includes the reference models.

| Model | Original − matched NLL, nats/token |
|---|---:|
| Pythia-6.9B | −0.3631 |
| GPT-2-XL | −0.2665 |
| Qwen3-8B-Base | −0.3759 |
| Qwen3-14B | −0.3697 |
| Llama-3.1-8B | −0.4618 |
| DeepSeek-Math-7B | −0.3884 |
| Mistral-7B | −0.3380 |

Source — [Experiment 09, Table 1](experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/results.md).

This substantially weakens the interpretation of raw likelihood as evidence of model-specific exposure. Reference-model exposure remains possible because no source-overlap audit was performed.

#### 2. Variable names affect likelihood

The original-versus-renamed NLL difference represents **31.2–44.8%** of the original-versus-matched difference within the 35 variable-renaming generators.

Across all 45 generators, it represents **15.1–32.3%**.

This is interesting evidence of surface sensitivity. The ratios are descriptive, however, and cannot establish a causal percentage of the gap explained by naturalness, particularly given the defective perturbations.

#### 3. Likelihood and accuracy tell different stories

This is my favorite result in the entire project.

| Model | Original − matched accuracy | Original − ISO accuracy |
|---|---:|---:|
| Qwen3-8B | +9.56 | +2.22 |
| Qwen3-14B | +12.22 | −2.22 |
| Llama-3.1-8B | −3.70 | −8.89 |
| DeepSeek-Math-7B | +3.70 | −4.44 |
| Mistral-7B | +5.19 | 0.00 |

Percentage points under the SymPy v2 and Phi-4 hybrid grader. The Qwen columns come from different experimental regimes and cannot be directly decomposed.

The pooled non-Qwen original advantage is **+1.73 [−5.43, +9.14]** percentage points.

Llama is particularly informative. It has the strongest remaining Pythia-adjusted likelihood preference for originals, **−0.0987 [−0.1291, −0.0710]** nats/token, while its accuracy point estimate favors regenerations.

That is a compelling illustration of why likelihood preference and successful mathematical problem solving must be evaluated separately.

Source — [Experiment 09, Tables 2 and 4](experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/results.md).

#### 4. Reference subtraction itself is unstable

This could become an important methodological contribution.

- Pythia subtraction reduces the per-token likelihood gap by **78.6–98.2%**.
- GPT-2-XL subtraction leaves significantly negative residuals for **4/5** targets.
- Per-character normalization leaves significantly negative Pythia-adjusted residuals for **5/5** targets.

The choice of reference and normalization changes the scientific interpretation. The current manuscript recommends reference-adjusted recall testing. Experiment 09 demonstrates why that recommendation needs qualification.

### The preregistered verdict must be handled exceptionally carefully

I agree with the [Experiment 09 QA consensus](experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/qa/CONSENSUS.md).

| Verdict | Assessment |
|---|---|
| `naturalness_and_surface_confound_dominant` | Correct mechanical output of the preregistered rule. Scientifically overstates the evidence. |
| `mixed_or_family_specific_signal` | Appropriate post-QA interpretation. Family specificity remains a hypothesis. |

The decisive issue is that **0/5 targets satisfy the direct criterion that the ISO accuracy difference accounts for at least 40% of the original-versus-matched gap.**

The accuracy branch passes for 4/5 targets because their confidence intervals include zero. Failure to reject a zero difference does not establish that surface effects explain the difference.

Moreover, 6/35 renaming items have defects, and 7/10 wording controls merely add a prefix.

**What I would allow the paper to claim**

- Original-text likelihood advantages occur across all seven tested models.
- Variable renaming systematically increases NLL in the tested perturbations.
- There is no convincing evidence of a corresponding accuracy penalty from renaming.
- The non-Qwen accuracy estimates are compatible with zero.
- The Qwen accuracy advantage remains unexplained.
- The existing evidence is insufficient to diagnose pretraining memorization reliably.

**What I would object to as a reviewer**

- Naturalness explains most of the accuracy gap.
- Renaming has been proven to have no effect on accuracy.
- Qwen memorized MathNet.
- The reference models are guaranteed uncontaminated.
- The experiments establish that memorization is absent.
- Regeneration-based benchmarks are generally invalid.

The strongest conclusion is about **the limits of the inference**. That is a legitimate scientific contribution.

---

## (c) Prioritized next steps

### Manuscript work, ranked by impact per effort

All of these require zero paid API spend.

| Priority | Action | Impact |
|---|---|---|
| **1** | Rewrite the title, abstract, introduction and conclusion around contamination measurement and the likelihood–accuracy discrepancy. | Very high |
| **2** | Make Experiments 05–09 the main paper. Move most character-model architecture, scaling and reconstruction details into the appendix. Preserve the deliberate-exposure control. | Very high |
| **3** | Create a central figure comparing raw NLL, reference-adjusted NLL and accuracy gaps across models, with confidence intervals and visibly separated Qwen regimes. | Very high |
| **4** | Present every preregistered verdict alongside its assumptions, subsequent checks and final scientific interpretation. | High |
| **5** | Expand related work on contamination detection, reference-model methods, perturbation robustness and functional mathematics benchmarks. Explicitly identify the additional contribution beyond GSM-Symbolic and Putnam-AXIOM. | High |
| **6** | Standardize the estimands, grader definitions, weighting schemes, uncertainty reporting, artifact map and anonymized submission format. | High |

I would remove essentially all emphasis on whether the character-level Transformer beats the GRU from the main narrative.

### New experiments, ranked by impact per effort

| Priority | Experiment | Effort | Paid API spend |
|---|---|---|---|
| **1** | Reanalyze existing outputs with consistent generator weighting, valid references, clean perturbations and template-family sensitivity analyses. | Low | $0 |
| **2** | Repair and validate ISO construction and rerun Qwen under identical evaluation conditions. | Moderate | $0 |
| **3** | Conduct a blinded human audit of reference validity and grading errors. | Moderate | $0 API, human labor |
| **4** | Run a controlled factorial experiment separating numbers, variables and wording. | Moderate–high | $0 with open weights |
| **5** | Establish known-exposure ground truth and evaluate contamination-detection reliability. | High | $0 with open weights |
| **6** | Replicate the methodology on an independent mathematical benchmark. | High | $0 with open weights |

These estimates assume access to existing compute. Zero paid API spend does not mean zero computational cost.

#### Priority 1 — Exploit the existing data properly

There is an especially valuable sensitivity analysis hiding in Experiment 05. For **12 of 45 generators**, every matched regeneration has the same numbers as the original.

Analyze those generators separately. They provide an existing comparison where numerical values are held fixed while other features change.

Also standardize the primary analysis around paired, equally weighted generators and report ratio-of-sums sensitivity.

Experiment 08 shows why this matters. Qwen3-8B's deterministic-verifier gap changes from **+12.5** to **−0.1** percentage points depending on aggregation. Qwen3-14B changes from **+2.6** to **−8.6**.

That is a serious measurement issue worth investigating in its own right.

#### Priority 2 — Repair Experiment 09

This is the most important GPU rerun before submission.

- Correct the six defective renamings, including derivatives, subscripts, symbol collisions and answer references.
- Replace the weak wording controls with genuine meaning-preserving paraphrases.
- Validate mathematical equivalence before inference.
- Run ORIG, ISO and MATCHED together for both Qwen models using identical prompts, thinking settings, decoding budgets, extraction and grading.
- Report truncation and unfinished reasoning separately for each arm.

The existing Qwen comparison is badly compromised. Original accuracy changed by **−22.22** and **−24.44** percentage points between experiments, with **60–69%** length stops in Experiment 09.

Those protocol effects are larger than the accuracy gaps the paper is trying to explain.

#### Priority 3 — Human validation

Have mathematically qualified annotators independently assess a blinded, stratified selection of original, renamed and regenerated problems.

Include the difficult multipart generators, grader disagreements, apparent grader agreements and invalid-reference candidates. Evaluate both reference correctness and model-answer correctness.

Report differential grading error by condition and recompute the gaps after adjudication.

The existing grader work is substantial. Its remaining weakness is the absence of independent mathematical ground truth.

#### Priority 4 — Separate the confounds experimentally

Construct paired variants that independently manipulate:

- Numerical values and arithmetic difficulty.
- Canonical versus unconventional variable names.
- Original versus paraphrased wording.
- Answer representation and complexity.

Use the same underlying mathematical problem and verify the answer in every condition.

This would directly test which changes influence likelihood and which influence solving accuracy. It would provide considerably stronger evidence than the existing observational difficulty regression.

#### Priority 5 — The experiment that could elevate this paper substantially

**Calibrate contamination detection against known exposure.**

Create fresh, private mathematical instances after the evaluated base-model checkpoints were released. Randomly assign instances to controlled exposure conditions. Train open-weight models with varying levels of exposure while keeping overall training budgets comparable.

Then evaluate whether the following methods recover the known exposure assignments.

- Original-versus-regenerated accuracy gaps.
- Raw likelihood differences.
- Reference-adjusted likelihood differences.
- Exact continuation.
- Surface-controlled comparisons.

Measure false positives, sensitivity and robustness to surface changes.

The current LoRA control's **+81.7 [72.7, 89.3]** gap demonstrates that heavy deliberate exposure is detectable. It does not establish how well the diagnostic distinguishes light exposure from ordinary instance difficulty.

A well-designed calibration experiment would answer that question for the controlled training setting.

**This is where I would invest if the objective is an exceptional ICML paper.**

#### Priority 6 — Demonstrate external validity

Repeat the strongest finding on an independently constructed benchmark, potentially using a functional benchmark already discussed in the manuscript.

If the same inference problem appears outside MathNet and a proposed correction improves reliability against known exposure, the contribution becomes much more broadly consequential.

I would prioritize this over purchasing frontier-model evaluations.

---

## Main reviewer risks

| Severity | Likely objection |
|---|---|
| **Critical** | The experiments cannot distinguish memorization, naturalness and mathematical difficulty causally. |
| **Critical** | The principal controlled perturbation experiment contains invalid transformations and inconsistent Qwen evaluation settings. |
| **Critical** | The contribution may be incremental relative to existing work on mathematical perturbations and benchmark contamination. |
| **High** | Only 45 matched generators support the central analysis, with repeated electricity and magnetism templates reducing effective diversity. |
| **High** | Automated grader agreement cannot establish mathematical correctness. Experiment 08 identifies physics errors missed by multiple judges. |
| **High** | Conclusions change with verifier coverage, weighting, reference model and likelihood normalization. |
| **High** | Multiple sequential experiments and evolving decision rules create a risk of post-hoc narrative selection despite commendable preregistration transparency. |
| **High** | The manuscript reports that full graded outputs and dataset shards have yet to be deposited, limiting reproducibility. |
| **Moderate** | The absence of frontier closed models limits the scope of generalization. |
| **Moderate** | The current manuscript devotes too much space to historically interesting but scientifically secondary experiments. |

### What I would actually do before submitting

My minimum credible submission package would include the manuscript rewrite, consistent reanalysis, repaired ISO experiment, matched Qwen evaluation and blinded human audit.

I would be comfortable targeting an ordinary ICML acceptance with that package, provided the results support the revised thesis.

For an award-oriented submission, I would additionally require the known-exposure calibration experiment, external replication and evidence that a proposed evaluation method improves conclusions in practice.

**I would not spend money on closed-model APIs yet.** Another model family cannot repair a causal identification problem.

---

## Final judgment

The project has a real scientific opportunity. Its most valuable asset is the sequence of experiments showing how apparently convincing evidence for memorization becomes ambiguous under increasingly careful controls.

The fact that Experiment 09 undermined the preferred interpretation is scientifically valuable. Resist the temptation to replace an overconfident memorization claim with an equally overconfident naturalness claim.

The paper becomes much stronger when it asks **what evidence would actually justify concluding that a model memorized a mathematical benchmark problem?**

That is a question worth answering at ICML.

*Review scope — I read the dossier, current manuscript, all locally supplied Experiment 05–09 results and the Experiment 09 QA consensus. Experiments 01–04 were assessed through the manuscript and dossier because their standalone results were absent from this directory. I checked the reported Experiment 09 table relationships, but the raw inference outputs were unavailable for independent reproduction. No files were modified.*

**TLDR-end:** [MathNet: ICML 2027 readiness review] **3/10 today, Reject. 5/10 after an honest rewrite, Borderline.** A credible acceptance is achievable with targeted experimental repairs. An award requires a substantially stronger, independently validated contribution to contamination measurement.