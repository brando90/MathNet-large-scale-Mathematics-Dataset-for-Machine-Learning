# Experiment 12 Results: Deterministic GSM-Symbolic Accuracy-vs-Naturalness Test, Putnam-AXIOM Temporal Replication, and Three-Company Blinded Audit Completion

**Status:** RUNNING (started 12-29-2026 15:10 CST)
**Last updated:** 12-29-2026 15:21 CST
**Protocol:** `PREREG.md` / `PROTOCOL.md` (locked in standalone pre-registration commit `5304ef9` on `origin/main` prior to any evaluation run; `$0.00` paid API spend; **no internet** during all solver, NLL, and blind grading runs)

## Phase Table

| Phase | Scope | Status | Numbers Obtained So Far |
|---|---|---|---|
| Pre-registration | Freeze `PREREG.md`, `PROTOCOL.md`, `arm12b_putnam_axiom_400.jsonl` (`sha256=e0d6ff68...`), and `arm12c_fresh_referr_packets.jsonl` (`sha256=e816666d...`) on `origin/main` | DONE (`5304ef9`) | `400` GSM-Symbolic items (`400/400` clean integer refs), `400` Putnam-AXIOM items (`85` `<=2019`, `2` `2020`, `13` `>=2021`; `300/300` string-distinct vars), `15` fresh blind `REF_ERROR`/decoy packets locked |
| Arm 12A | Deterministic GSM-Symbolic accuracy (`#### <number>`, zero LLM judge) across 5 primary post-2021 models + `Qwen3-32B-AWQ` + `Qwen3-8B` same-pass NLL & naturalness regression | IN PROGRESS | `2/6` models complete (`0/400` unparsed each): `qwen3-14b` `ORIG 96/100 (96.00%)` vs `SYM 281/300 (93.67%)` (`+2.33 pp`); `qwen3-32b-awq` `ORIG 97/100 (97.00%)` vs `SYM 275/300 (91.67%)` (`+5.33 pp`); `llama-3.1-8b-inst` & `qwen3-8b` running |
| Arm 12B | Third-benchmark `Putnam-AXIOM` same-pass NLL (`100` orig vs `300` string-distinct vars, `<=2019` vs `>=2021` temporal split) across all 7 models | IN PROGRESS | `gpt2-xl` (`0.000000` batch parity verified, `q` pass complete), `pythia-6.9b`, & `llama-3.1-8b-inst` running |
| Arm 12C | Three-company blind audit completion (`Google Gemini + OpenAI Codex + xAI Grok-4.7-High`) across `45` refs + `349` blind packets (`0/30` control reuse) | IN PROGRESS | `45/45` Grok generator references complete (`3/3` ref batches); `48/272` initial blind packets complete (`max_workers=5` running) |

**TLDR-end:** [MathNet: Exp 12 pre-registered & launching] Pre-registered `PREREG.md` and frozen input packets for Arms 12A (GSM-Symbolic deterministic accuracy vs naturalness), 12B (Putnam-AXIOM temporal NLL replication), and 12C (3-company blind audit completion with zero control reuse) at `$0.00` spend.
