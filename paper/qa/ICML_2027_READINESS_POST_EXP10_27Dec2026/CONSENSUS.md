# MathNet — ICML 2027 & award readiness after Experiment 10: 2-CLI non-Anthropic consensus (27 Dec 2026)

**Reviewers:** `personal-codex` (`codex exec`) and `cursor-ultra` (`agent`, grok-4.7-high). Zero Anthropic/Claude usage.
**Files:** `qa_personal_codex.md`, `qa_cursor_ultra.md`, `DOSSIER.md`, `PRIOR_CONSENSUS_26Dec2026.md`.
**Manuscript:** `paper/*.tex` was not edited.

## Consensus

| Scenario | personal-codex | cursor-ultra | Consensus |
|---|---|---|---|
| As-is today | 3/10, Reject | 3/10, Reject | **3/10, Reject** |
| Honest rewrite around Exp 05–10 | 6/10, Borderline, plausible Weak Accept | 5–6/10, Borderline | **5–6/10, Borderline**; Weak Accept only if claims stay at `mixed_or_family_specific_signal` and the Qwen3-8B accuracy gap survives a blinded audit |
| Award | Not realistic yet | Not realistic; Oral is the ceiling | **Not realistic for ICML 2027** |

The as-is score does not move, because the manuscript still stops at Study 06, is in ICML 2026 style, and is not anonymized. Exp 10 improves the evidence a rewrite can use. It repairs the ISO defects and the Qwen thinking-mode truncation, replaces the drifted ISO NLL with same-pass scoring, and finds no exact full-question copy of the 45 originals in the queried corpora. It also narrows the accuracy story: Qwen3-14B ORIG − MATCHED is +0.00 [−8.15, +8.89] under the Exp 10 prompt, and the remaining Qwen3-8B gap (+11.11 [+2.22, +20.74]) is sensitive to a few grades.

Note: cursor-ultra compared the Exp 10 ISO_v2 NLL share (21.8–31.7%) with the Exp 09 share (15.1–32.3%) and then noted that these are not the same quantity. Do not describe that comparison as a change in the share.

## Remaining next steps, in consensus order

1. **Blinded human audit** of reference validity and grading on a stratified sample, then recompute the generator-weighted gaps. Both reviewers put this first.
2. **Rewrite the manuscript** around Exp 05–10, then ICML 2027 style, page limit, and anonymization. This can proceed alongside the audit.
3. **Controlled-exposure calibration**, then **GSM-Symbolic / Putnam-AXIOM transfer**, for the award path and the external-validity objection.

Closed frontier API runs remain lower priority.
