# QA round 2 (study 06): cursor-agent --model grok-4.7-high --mode ask, 14 Dec 2026 ~00:50 PT

Study 06’s locked labels match the protocol, and **inconclusive** is the update the pre-registered rule actually returns. The follow-up table matches `results.md`. The paper still overstates the swap references and leaves the 0.135-point hinge off the page.

Checked only the text you pasted. I did not recompute the bootstrap from the json or read the code. Internal sums in that text check: 533+74=607, 497/607=81.9%, 290+157=447, and the 11/14, 84/118, 92/138 ratios reproduce +7.4 and +4.5.

## 1. Verdict

The application is mechanical and uses the two bounds you flagged.

**Grader rule.** A model is grader-robust only if the J1, J2, and MAJ lower bounds are all above 0. Qwen3-14B clears that: J1 6.5, J2 **+0.135** (printed as 0.1), MAJ 5.3. Qwen3-8B is grader-dependent because the J2 lower bound is **−0.012**. Its MAJ interval is [0.3, 21.6], so the failure is J2, which is exactly what the “J2 or MAJ” clause says. H-a is mixed. The LoRA control clears +50 under J2 (73.2 [61.2, 83.8]) and MAJ (81.0 [72.4, 88.8]).

**Swap rule.** Under MAJ on all 14 generators, both pretrained original−swapped intervals include 0, so both are mixed or underpowered. LoRA is +83.1 [70.0, 94.0] with swapped−matched +6.1 inside ±8 and an interval on zero, so the control is the recall pattern and the test counts as informative. `results.md` keeps the registered easiness caveat.

**Reference rule.** Qwen3-14B-Base includes 0 against XL, large, and medium. Qwen3-8B-Base point estimates are −5.58, −4.82, and −5.60. That is reference-robust.

**Update rule.** Upgrade needs a grader-robust size whose base-model M is below 0 against all three references and a recall pattern in (b). 14B is grader-robust; 14B-Base M includes 0 (point estimates positive); (b) is mixed. Downgrade needs both models grader-dependent. 14B is grader-robust. The call stays inconclusive. That is justified.

The downgrade is blocked by the single bound +0.135. Upgrade is blocked separately by (b) and by 14B-Base. Say that in the paper. The results lede is stronger than this rule: “not an artefact of the Qwen judge” and “gaps of the same size.” 14B’s J2 estimate is 10.8 against the J1 estimate 17.9, and the rule-based and automatic intervals include 0 for both models. The later “real but partial” paragraph matches the rule; the lede does not.

## 2. Numbers

Every cell of `tab:study06` matches the `results.md` table, including 10.1 [−0.0, 21.1], 10.8 [0.1, 22.1], 7.4 [−9.0, 26.3], and −0.1 [−6.9, 8.6]. Abstract 81.7, 11.5, and 17.9 match the J1 column.

These are coarser printings of the same values, not different measurements:

- “61%” vs 569/937 = 60.7%.
- Prose “lower bound −0.01” vs −0.012, while both tables print −0.0.
- 14B’s printed 0.1 vs the rule bound +0.135.
- “(−4.8 to −5.6)” vs point estimates −4.82, −5.58, −5.60. Those are not the intervals, which run from about [−8.4, −2.5] to [−8.2, −3.1].

One attribution error: the reading says “only Qwen3-8B” keeps a specific-number signal. `results.md` assigns the signal that excludes 0 on all three references to **Qwen3-8B-Base**. Instruct Qwen3-8B excludes 0 only against GPT-2 XL (−1.95 [−3.62, −0.04]); against large and medium the intervals include 0.

The reading paragraph is pasted twice. The paper drops “about” from “about 15%.”

## 3. Amendment A1 and other deviations

A1 is recorded in the direction that weakens the gaps. The 8-token cap counted unfinished “To determine …” answers as incorrect. The superseded J2 gaps are 8B +15.6 [4.4, 26.7] and 14B +19.6 [8.6, 31.2], with MAJ 8B +9.8 [−0.2, 20.0]. The 512-token rerun is what puts 8B at −0.012 and 14B at +0.135. The first run is kept and unused. The text says the rerun was decided from the truncated strings before the rerun’s registered outcome was known.

The new parser is still post-hoc: first CORRECT/INCORRECT if the answer starts with it, otherwise the last standalone label. Last-word parses are 262 of 2,811 exp05 rows and 81 of 504 swap rows. No first-only versus last-word sensitivity is reported, and 0.135 is thin enough that this can move the label.

Also in `results.md`, absent from the paper: the J1 swap-row out-of-memory rerun at tensor parallel 2 (no count of flipped verdicts); the phi-4 free-memory margin cut from 20 GB to 12 GB; `analyze06.py` pointed at the rerun file, described as changing no statistic.

Using all 14 generators, including tier V, is what rule (b) specifies. The primary classification is mixed or underpowered, so no recall decision sits on the unverified references. The paper then calls all 118 references certain. That sentence is the bias in the writeup.

## 4. Overclaims and missing caveats

- The protocol’s certain references are the 68 tier-S swaps. The 50 tier-V swaps assume a variable rename does not change the answer. On the 9 tier-S generators, original−swapped is **−3.8 [−19.7, 6.4]** (8B) and **−1.2 [−16.7, 10.0]** (14B). `results.md` says the +7 to +9 comes from tier V. The paper omits those estimates.
- Fourteen generators, not the matched set of 45. The follow-up paragraph says this. The abstract’s “replicated with two further references” does not say those references share GPT-2 XL’s corpus.
- No human audit of the 607 J1-versus-automatic disagreements. That sentence is in `results.md` and missing from the paper. On those rows, R sides with J1 on 64.9%, which is the weak agreement number.
- The smaller-number easiness caveat is in the protocol and in `results.md`, and it is missing from the study-06 paragraph.
- The paper omits a registered miss: 8B MAJ was predicted to include 0 and is [0.3, 21.6].
- The abstract puts “meets our registered criterion for recall” and “inconclusive” in one sentence. The reading still says “a reference model” after three same-corpus models.

## 5. Publishability

**arXiv.** Blocked only by the writeup. Fix the “certain reference” sentence, add the tier-S estimates, print −0.012 and +0.135, name Qwen3-8B-Base, state the shared corpus, and delete the duplicated paragraph. The audit itself is a real pre-registered non-upgrade, and the rerun moved the result toward the weaker call.

**ICML 2027 workshop.** The same fixes, with the abstract leading on “the call stays inconclusive.” A reproducibility workshop can take that. A strong accept is blocked by 14 generators, one WebText corpus, and no human audit. Those are limitations to put in the abstract.

**ICML main track.** Blocked by the result. The registered conclusion is that the overall call does not change. The affirmative label, 14B grader-robust, is a +0.135 bound, and the judgement-free graders include 0. The swap test does not separate recall from easiness, and the certain subset points the other way. This can be a short section of the MathNet paper after the text fixes. It cannot carry a main-track acceptance.

The experiment that would move the grader call: a human audit of the 607 J1-versus-automatic rows, scored with the same generator bootstrap and pre-registered as able to confirm or remove the 14B “above 0” label. A lower bound at or below 0 makes the downgrade clause the live one. A lower bound above 0 by several points under that human-concordant grader and under J2 is what would make “grader-robust” a result rather than a threshold artifact.

VERDICT_CONSISTENT: yes
NUMBER_MISMATCHES: 1
TOP_3_FIXES: (1) Call only the 68 tier-S references certain, and put tier-S original−swapped −3.8 [−19.7, 6.4] and −1.2 [−16.7, 10.0] in the paper. (2) Print the J2 bounds −0.012 and +0.135 and state that +0.135 is what blocks the downgrade. (3) Attribute the residual likelihood signal to Qwen3-8B-Base, state the shared WebText corpus and the missing human audit in the abstract, and delete the duplicated reading paragraph.
