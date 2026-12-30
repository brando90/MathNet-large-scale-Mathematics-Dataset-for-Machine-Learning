# Experiment 12 Results: Deterministic GSM-Symbolic Accuracy-vs-Naturalness Test, Putnam-AXIOM Temporal Replication, and Three-Company Blinded Audit Completion

**Status:** RUNNING (started 12-29-2026). As of 12-30-2026, six generation panels and seven Putnam panels are local. Only GPT-2-XL passed the locked Putnam tolerance. One GSM likelihood panel failed before writing. Recovery follows the dated amendment in PREREG.md.
**Last updated:** 12-30-2026

### Historical snapshot from 12-29-2026 (superseded)

**Protocol:** `PREREG.md` / `PROTOCOL.md` (locked in standalone pre-registration commit `5304ef9` on `origin/main` prior to any evaluation run; `$0.00` paid API spend; **no internet** during all solver, NLL, and blind grading runs)

## Phase Table

| Phase | Scope | Status | Verified Numbers Obtained So Far |
|---|---|---|---|
| Pre-registration | Freeze `PREREG.md`, `PROTOCOL.md`, `arm12b_putnam_axiom_400.jsonl` (`sha256=e0d6ff68...`), and `arm12c_fresh_referr_packets.jsonl` (`sha256=e816666d...`) on `origin/main` | DONE (`5304ef9`) | `400` GSM-Symbolic items (`400/400` clean integer refs), `400` Putnam-AXIOM items (`85` `<=2019`, `2` `2020`, `13` `>=2021`; `300/300` string-distinct vars), `15` fresh blind `REF_ERROR`/decoy packets locked |
| Arm 12C | Three-company blind audit completion (`Google Gemini-4-Carbon-High + OpenAI GPT-5.4 + xAI Grok-4.7-High`) across `45` refs + `309` strictly non-control blind packets (`0/30` control reuse, zero `S2_OK` fallback) | **COMPLETE** | Ref Fleiss' `kappa = 0.6715` (`73.33%` unanimous, `n=45`; unanimous 3-company clean set = exact `22/45` generators, `2-of-3` clean set = `29/45`); Response grading Fleiss' `kappa = 0.7235` (`82.20%` unanimous, `n=309`, `0/30` control reuse). Primary `MAJ3_BLIND_MATH` (`n=45`): `Qwen3-8B@2048` `ORIG 60.00%` vs `ISO_v2 57.78%` vs `MATCHED 51.85%` (`O-M = +8.15 pp [-2.96, +20.00]`, `O-I = +2.22 pp [-11.11, +15.61]`); `Qwen3-8B@4096` `60.00% vs 57.78% vs 52.59%` (`O-M = +7.41 pp [-2.96, +18.52]`); `Qwen3-14B@2048` `57.78% vs 62.22% vs 63.70%` (`O-M = -5.93 pp [-15.56, +3.70]`). Unanimous 3-company clean-22 (`n=22`): `O-M = +0.00 pp [-12.12, +9.09]`, `+1.52 pp [-3.03, +6.06]`, `-3.03 pp [-16.67, +7.58]` |
| Arm 12A | Deterministic GSM-Symbolic accuracy (`#### <number>`, zero LLM judge) across 5 primary post-2021 models + `Qwen3-32B-AWQ` + `Qwen3-8B` same-pass NLL & naturalness regression | IN PROGRESS | `2/6` models complete (`0/400` unparsed each): `qwen3-14b` `ORIG 96/100 (96.00%)` vs `SYM 281/300 (93.67%)` (`+2.33 pp`); `qwen3-32b-awq` `ORIG 97/100 (97.00%)` vs `SYM 275/300 (91.67%)` (`+5.33 pp`); `llama-3.1-8b-inst` (`64/400`) & `qwen3-8b` running on `skampere2`; `mistral-7b-inst-v0.2` & `deepseek-math-7b-inst` running concurrently on `skampere3` Zen 5 `avx512_bf16` |
| Arm 12B | Third-benchmark `Putnam-AXIOM` same-pass NLL (`100` orig vs `300` string-distinct vars, `<=2019` vs `>=2021` temporal split) across all 7 models | IN PROGRESS | `gpt2-xl`, `pythia-6.9b`, `qwen3-8b-base`, `deepseek-math-7b-inst` running on `skampere1` (`0.000000` batch parity); `llama-3.1-8b-inst`, `mistral-7b-inst-v0.2`, `qwen3-14b` running on `skampere2` (`0.003456` bf16 parity) |

**TLDR-end:** [MathNet: Exp 12 Arm 12C complete; Arms 12A/12B running] Completed three-company blind audit (`Google + OpenAI + xAI`, `0/30` control reuse, zero `S2_OK` fallback): Fleiss' `kappa = 0.7235` across `309` non-control blind packets; `MAJ3_BLIND_MATH` `ORIG - MATCHED` 95% CIs span zero across all 45 generators (`+8.15`, `+7.41`, `-5.93 pp`) and equal `+0.00`, `+1.52`, `-3.03 pp` on the unanimous 3-company clean-22 subset.
