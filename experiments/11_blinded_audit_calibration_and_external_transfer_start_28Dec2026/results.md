# Experiment 11 Live Results: Condition-Blinded Reference & Grade Audit, Controlled-Exposure Calibration, and External GSM-Symbolic Transfer

**Status:** RUNNING (started 12-28-2026 18:08 CST)
**Last updated:** 12-28-2026 18:08 CST
**Protocol:** `PROTOCOL.md` (pre-registered before any Arm 11A/11B/11C evaluation output)
**Cost:** `$0.00` paid API spend

## Phase Table

| Phase | Scope | Status | Key Result |
|---|---|---|---|
| Pre-registration | Lock `PROTOCOL.md` + `prepare_arm11a_packets.py` on `origin/main` | IN PROGRESS | Locking before any scoring |
| Arm 11A (Step 1) | 45/45 generator reference validity audit (`agy` + `codex` + SymPy) | PENDING | — |
| Arm 11A (Step 2) | 272-packet condition-blinded dual-family grade audit (Qwen3-8B/14B + 4,096 fallback + 30 unanimous controls) | PENDING | — |
| Arm 11B | Controlled-exposure LoRA calibration (`E in {0,1,2,4,8}` on `ORIG` vs zero-confound `ORIG_fresh`) | PENDING | Waiting for Rule 38 SNAP cooldown / GPU allocation |
| Arm 11C | External `apple/GSM-Symbolic` (100 orig vs 300 variants) same-pass NLL with pre-GSM8K references | PENDING | Waiting for Rule 38 SNAP cooldown / GPU allocation |

**TLDR-end:** [MathNet: Exp 11 live ledger] Experiment 11 initialized and pre-registration in progress; Arms 11A, 11B, and 11C pending execution.
