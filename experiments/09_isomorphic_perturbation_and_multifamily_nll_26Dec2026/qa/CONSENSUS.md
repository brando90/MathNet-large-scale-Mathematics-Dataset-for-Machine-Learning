# Experiment 09 — 2-CLI Non-Anthropic Round-Robin QA Consensus

**Date:** 2026-12-26 (CT)
**Reviewers (round-robin fallbacks; zero Anthropic/Claude usage):**
1. **personal-codex** (`/opt/homebrew/bin/codex exec`, model gpt-6.3-astra, xhigh) — raw report `qa/qa_personal_codex.md`.
2. **cursor-ultra** (`/Users/brandomiranda/.local/bin/agent --trust -p --output-format text --model grok-4.7-high`) — raw report `qa/qa_cursor_ultra.md`.

`grok-ultra` (the `grok` CLI) could not be used: it exited immediately with "Prompt blocked by global/settings: Claude model check failed", so `cursor-ultra` pinned to the non-Anthropic model `grok-4.7-high` was used as the second reviewer.

Both reviewers worked independently on identical bundles (protocol, code, ISO items, raw outputs, numbers, tables, results). Neither had the Exp 05/06/08 upstream files, so Qwen ORIG−MATCHED values were re-verified locally on the box instead.

## What both reviewers confirmed
- Every headline NLL, non-Qwen accuracy, coverage, agreement and truncation number in `numbers09.json`, `tables09.md` and `results.md` reproduces from the saved `out/*.jsonl` files. The generator-paired bootstrap (B = 10,000, seed 42) is implemented correctly.
- The locked §3 rule mechanically returns `naturalness_and_surface_confound_dominant` (4/5 targets).

## Findings and resolutions

| ID | Source | Severity | Finding | Verified? | Resolution |
|---|---|---|---|---|---|
| Q1 | Codex + Cursor | CRITICAL | The locked label overclaims. 0/5 targets meet the direct "ORIG − ISO ≥ 40% of ORIG − MATCHED accuracy" criterion; 4/5 pass the accuracy branch only because ORIG − MATCHED CI is compatible with zero. The NLL branch passes on ≥50% shrinkage even when the residual is significantly negative. | Yes: ISO shares 23.2%, −18.2%, n/a, −120.0%, 0.0%. | Locked label kept as the mechanical pre-registered output; `results.md` now adds a post-QA scientific reading of `mixed_or_family_specific_signal` and explains the permissive branches. |
| Q2 | Codex + Cursor | CRITICAL | ISO items are not all clean isomorphisms: airport_temperature (x→p collides with p(200, 200)), current_density (mass m kept in reference), diff_eq_terminal_velocity and differential_equation (dv(t)/dt not renamed; v→u collides with terminal u), efield_nonuniform_spheres (r_1/r_2 not renamed), power_flow_coaxial_cable (I→P collides with power P). | Yes, confirmed by item inspection on the box. | Disclosed in `results.md` §4. Added clean-subset sensitivity (29/35): ORIG − ISO accuracy ≤ 0 for all 5 models (Table 9). Rebuilding ISO and regenerating needs GPU reruns; left as a next step. |
| Q3 | Codex + Cursor | CRITICAL/MAJOR | The 10 wording_only controls are weak: 7/10 only prepend "Solve the following problem:"; several contain variables. | Yes (7 prefix, 2 Find→Compute, 1 What is→Determine). | Disclosed in `results.md` §4. |
| Q4 | Codex + Cursor | CRITICAL | Reference subtraction is sensitive to normalization and reference choice. GPT-2-XL residuals are significantly negative for 4/5 targets; per-character normalization makes Pythia residuals significantly negative for 5/5. | Yes, recomputed: per-char Pythia M from −0.0135 to −0.0333, all CIs < 0. | Added Table 8 and rewrote Key Finding 2 to say subtraction is reference- and scale-dependent and cannot rule out memorization. |
| Q5 | Codex + Cursor | MAJOR | OLS `n_numbers` is perfectly collinear with generator fixed effects (rank 51/52 and 49/50), so its coefficient was unidentified. | Yes. | Dropped `n_numbers`; design now full rank (51/51, 49/49). Identified coefficients unchanged (non-Qwen `is_original` +1.03, Qwen `is_original` +9.91). |
| Q6 | Codex + Cursor | MINOR | "CI crosses zero" coded as `lo <= 0`. | Yes. | Changed to `lo <= 0 <= hi`; verdict counts unchanged. |
| Q7 | Codex + Cursor | MAJOR | Qwen thinking truncation (60–69% length stops) and unclosed `<think>` blocks graded from unfinished text. | Yes: 53/90 (8B) and 50/90 (14B) unclosed; 8 and 9 credited. | Added strict sensitivity (unclosed = wrong): ORIG − ISO +2.22 [0.00, +6.67] (8B), +4.44 [0.00, +11.11] (14B). Disclosed in §2. |
| Q8 | Codex + Cursor | MAJOR | ORIG − ISO accounts for only part of the NLL gap. | Yes: 15.1–32.3% over all 45; 31.2–44.8% within the 35 var_rename generators. | Added Table 7. |
| Q9 | Codex | MAJOR | Pythia residual cancels across strata: negative on the 35 var_rename generators for 4/5 targets. | Yes (Table 8). | Reported in Table 8. |
| Q10 | Codex | MAJOR | Some matched references are wrong or inconsistent (e.g. divergent domain, reversed field directions, bad multiply-set-variable references). | Plausible; overlaps Exp 08 invalid-reference audit. | Listed as a limitation / next step (valid-reference sensitivity). |
| Q11 | Codex | MAJOR | Llama rename-stratum ISO advantage rests on few discordant pairs, some dubious Phi-4 fallback credits. | Not re-adjudicated. | Noted; the negative ORIG − ISO means ISO scored higher, which does not support a renaming penalty anyway. |
| Q12 | Codex | MINOR | Truncation prose said "62–69%" and "balanced". | Yes (14B ISO 60.0%). | Regenerated from counts; per-arm Llama counts shown. |
| Q13 | Codex | MINOR | `build_iso.py` docstring says 31/14; actual 35/10. | Yes. | Left as historical docstring; protocol and data say 35/10. |

## Consensus verdict
- **Locked (pre-registered) output:** `naturalness_and_surface_confound_dominant`.
- **Scientific reading after QA:** `mixed_or_family_specific_signal`. Surface form (variable names) clearly affects NLL and the raw NLL advantage of originals is shared by reference models trained on other corpora, but renaming does not reduce accuracy, the non-Qwen accuracy gaps are compatible with zero, and the Qwen accuracy gap remains unexplained. Exp 09 weakens a simple Qwen memorization story; it does not prove that naturalness dominates.
