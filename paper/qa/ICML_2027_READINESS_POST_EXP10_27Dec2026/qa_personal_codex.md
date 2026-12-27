## 1. As written — **3/10, Reject**

Unchanged from December 26. The manuscript stops at Study 06, emphasizes character-model reconstruction, and omits its strongest scientific contribution. It also remains an unanonymized ICML 2026 preprint.

## 2. Honest rewrite around Experiments 05–10 — **6/10, Borderline**

I would move toward the upper end of the previous 5–6/10 assessment, with a plausible Weak Accept.

The strongest thesis is that **original-versus-regenerated performance gaps alone cannot establish pretraining memorization.** The combined likelihood, accuracy, perturbation and deliberate-exposure evidence makes this a credible methodological contribution. The limited benchmark diversity and unresolved grading errors still constrain acceptance.

## 3. Award outlook — **Not realistic yet**

The paper lacks a validated method for distinguishing memorization from alternative explanations and evidence that its findings generalize beyond MathNet. Both would substantially strengthen its novelty and impact.

## 4. What Experiment 10 changed

| Finding | Implication |
|---|---|
| Repaired perturbations pass 45/45 validation checks. | Removes an important experimental objection. |
| All 7 models assign higher likelihood to originals. Surface perturbations reproduce only 21.8–31.7% of the target-model gap. | Strengthens the methodological finding without establishing dominant surface confounding. |
| Qwen3-14B's matched accuracy gap falls to +0.00 [−8.15, +8.89] percentage points. | Weakens the earlier claim of a consistent Qwen advantage. |
| Qwen3-8B scores +11.11 [+2.22, +20.74] points, but correcting one false positive gives +8.89 [−0.74, +19.26]. | Grading validity becomes the decisive unresolved issue. |
| No exact full-question matches in the searched corpora. | Narrows the exposure hypothesis without ruling out contamination. |

The defensible interpretation remains **mixed, model-specific evidence**. Neither memorization nor dominant surface confounding is established.

## 5. Highest-value remaining steps

1. **Blinded human audit of references and grading.** Independently adjudicate a stratified sample, including disputed answers, and recompute the generator-weighted gaps. This could change my acceptance recommendation.
2. **Controlled-exposure calibration.** Introduce known exposure levels using fresh private instances and measure whether the proposed diagnostics reliably distinguish them.
3. **External replication.** Apply the same protocol to GSM-Symbolic or Putnam-AXIOM to establish generality.

The manuscript rewrite should proceed alongside these experiments.

**TLDR-end:** [MathNet: ICML readiness review] Experiment 10 makes the project a more credible borderline ICML submission after a substantial rewrite. The current manuscript remains a reject. Human validation is the highest-value next investment.
