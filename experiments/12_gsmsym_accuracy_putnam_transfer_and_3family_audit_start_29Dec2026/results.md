# Experiment 12 Results: Deterministic GSM-Symbolic Accuracy-vs-Naturalness Test, Putnam-AXIOM Temporal Replication, and Three-Company Blinded Audit Completion

**Status:** RUNNING (started 12-29-2026 15:10 CST)
**Last updated:** 12-29-2026 15:10 CST
**Protocol:** `PREREG.md` / `PROTOCOL.md` (locked in standalone pre-registration commit on `origin/main` prior to any evaluation run; `$0.00` paid API spend; **no internet** during all solver, NLL, and blind grading runs)

## Phase Table

| Phase | Scope | Status | Numbers Obtained So Far |
|---|---|---|---|
| Pre-registration | Freeze `PREREG.md`, `PROTOCOL.md`, `arm12b_putnam_axiom_400.jsonl` (`sha256=e0d6ff68...`), and `arm12c_fresh_referr_packets.jsonl` (`sha256=e816666d...`) on `origin/main` | DONE | `400` GSM-Symbolic items (`400/400` clean integer refs), `400` Putnam-AXIOM items (`85` `<=2019`, `2` `2020`, `13` `>=2021`; `300/300` string-distinct vars), `15` fresh blind `REF_ERROR`/decoy packets locked |
| Arm 12A | Deterministic GSM-Symbolic accuracy (`#### <number>`, zero LLM judge) across 5 primary post-2021 models + `Qwen3-32B-AWQ` + `Qwen3-8B` same-pass NLL & naturalness regression | IN PROGRESS | `0/6` models complete (`results in progress`) |
| Arm 12B | Third-benchmark `Putnam-AXIOM` same-pass NLL (`100` orig vs `300` string-distinct vars, `<=2019` vs `>=2021` temporal split) across all 7 models | IN PROGRESS | `0/7` models complete (`results in progress`) |
| Arm 12C | Three-company blind audit completion (`Google Gemini + OpenAI Codex + xAI Grok-4.7-High`) across `45` refs + `349` blind packets (`0/30` control reuse) | IN PROGRESS | `0/349` third-family packets complete (`results in progress`) |

**TLDR-end:** [MathNet: Exp 12 pre-registered & launching] Pre-registered `PREREG.md` and frozen input packets for Arms 12A (GSM-Symbolic deterministic accuracy vs naturalness), 12B (Putnam-AXIOM temporal NLL replication), and 12C (3-company blind audit completion with zero control reuse) at `$0.00` spend.
