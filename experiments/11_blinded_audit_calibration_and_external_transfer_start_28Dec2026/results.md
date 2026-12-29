# Experiment 11 Live Results: Condition-Blinded Reference & Grade Audit, Controlled-Exposure Calibration, and External GSM-Symbolic Transfer

**Status:** RUNNING (started 12-28-2026 18:08 CST; Arms 11A & 11C COMPLETE, Arm 11B 4/9 doses complete on `skampere1` GPU 5)
**Last updated:** 12-28-2026 18:40 CST
**Protocol:** `PROTOCOL.md` (pre-registered in commit `91946d3` before any evaluation output)
**Cost:** `$0.00` paid API spend

## Phase Table

| Phase | Scope | Status | Key Result |
|---|---|---|---|
| Pre-registration | Lock `PROTOCOL.md` + frozen blind packets on `origin/main` | DONE (`91946d3`) | `45` ref packets + `272` blind grade packets SHA-256 locked |
| Arm 11A (Step 1) | 45/45 generator reference validity audit (`Gemini Carbon High` + `OpenAI Codex`) | DONE | `77.78%` agree ($\kappa=0.6114$); `14/45` (`31.1%`) unanimously defective/ambiguous (`7` unanimous `REF_ERROR`, `6` unanimous `AMBIGUOUS_OR_DUP`, `1` split error/ambig); `22/45` unanimously `VALID` non-dup |
| Arm 11A (Step 2) | 272-packet condition-blinded dual-family grade audit (`qwen3-8b` 2048/4096 + `qwen3-14b` 2048 + `30` unanimous controls) | DONE | `91.18%` ($\kappa=0.7756$) `matches_ref`, `88.60%` ($\kappa=0.7487$) `math_correct`. **H11A: `qwen8b_gap_collapses_under_audit`**: Qwen3-8B `ORIG - ISO_v2` collapses `+13.33 -> +4.44 [-6.67,+17.78]` (`BOTH_REF`) / `+6.67 [-6.67,+20.00]` (`BOTH_MATH`) at 2,048 tok (`+0.00` on clean 22), and `-2.22 [-15.56,+11.11]` at 4,096 tok where `ORIG - MATCHED` crosses zero (`+5.93 [-1.48,+14.81]`) |
| Arm 11C | External `apple/GSM-Symbolic` (100 orig GSM8K vs 300 variants, 7/7 models same-pass NLL) | DONE | **H11C-1 CONFIRMED:** Pre-GSM8K refs `GPT-2-XL` (2019: `q -0.1748`, `qr -0.0931`) and `Pythia-6.9B` (2020: `q -0.2268`, `qr -0.0918`) match/exceed all 5 post-2021 LLMs; `0/5` post-2021 targets negative on `M^(Pythia)` or `M^(GPT-2-XL)` |
| Arm 11B | Controlled-exposure LoRA calibration (`Qwen3-8B`, `E in {0,1,2,4,8}` on `ORIG` vs zero-confound `ORIG_fresh`) | IN PROGRESS (`4/9` done) | **H11B-1 CONFIRMED:** `ORIG_fresh E=0` raw `-0.0040 [-0.0457,+0.0383]`, `M_pythia -0.0027`. On `ORIG`: `E=0` `-0.3996` (`M_p -0.0278`), `E=1` `-0.4416` (`M_p -0.0698`, crosses 0, `0%` verb), `E=2` `-0.5998` (`M_p -0.2280 [-0.3165,-0.1363]`, `15.6%` verb), `E=4` `-1.0100` (`M_p -0.6382`, `57.8%` verb) |

**TLDR-end:** [MathNet: Exp 11 live ledger] Arms 11A (blind dual-family audit: H11A `qwen8b_gap_collapses_under_audit`) and 11C (GSM-Symbolic 7/7 models: pre-2021 refs match/exceed all post-2021 targets) are complete; Arm 11B is 4/9 doses complete on `skampere1` GPU 5.
