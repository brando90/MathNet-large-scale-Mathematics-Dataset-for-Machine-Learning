**TLDR-start:** [MathNet Exp 10: independent QA] Independently recompute Experiment 10 headline numbers from raw JSONL, check `analyze10.py` against the protocol, and review claims, fallback handling, and non-Qwen reuse without modifying any experiment file.

Independent QA of `experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/` as of 12-27-2026. No experiment file was modified. Headline accuracy, NLL (negative log-likelihood), OLS (ordinary least squares), locked verdict, fallback S2 (SymPy v2), and corpus counts all recomputed from raw JSONL with **0 mismatches**. The locked label `naturalness_and_surface_confound_dominant` is mechanically correct and scientifically overclaiming.

Copy-ready status: MathNet Exp 10 numbers in `results.md` and `tables10.md` reproduce from raw generations, HYB2_phi4 grades (S2 when defined, else Phi-4), same-pass NLL, and corpus files; Qwen3-8B still shows ORIG−MATCHED +11.11 [+2.22, +20.74] pp and ORIG−ISO_v2 +13.33 [+4.44, +24.44] pp, Qwen3-14B ORIG−MATCHED is +0.00 [−8.15, +8.89] pp, and the locked naturalness label overclaims.

## 1. Headline recomputation

Independent generator-paired bootstrap, B = 10,000, seed 42, equal weighting over 45 generators. Intervals are 95% bootstrap CIs. No p-value was computed (`p-val=n/a`). Null for gaps: zero difference.

**Accuracy, primary grader HYB2_phi4** (S2 when the verifier returns a Boolean, else Phi-4 / J2):

| Model | ORIG acc | ISO_v2 acc | MATCHED acc | ORIG−MATCHED | ORIG−ISO_v2 |
|---|---:|---:|---:|---|---|
| Qwen3-8B | 55.56 (25/45) | 42.22 (19/45) | 44.44 (60/135) | +11.11 [+2.22, +20.74] | +13.33 [+4.44, +24.44] |
| Qwen3-14B | 51.11 (23/45) | 53.33 (24/45) | 51.11 (69/135) | +0.00 [−8.15, +8.89] | −2.22 [−11.11, +4.44] |
| Llama-3.1-8B-Instruct | 26.67 | 37.78 | 30.37 | −3.70 [−14.07, +6.67] | −11.11 [−22.22, +0.00] |
| DeepSeek-Math-7B-Instruct | 28.89 | 33.33 | 25.19 | +3.70 [−6.67, +14.81] | −4.44 [−15.56, +6.67] |
| Mistral-7B-Instruct-v0.2 | 15.56 | 11.11 | 10.37 | +5.19 [−3.70, +15.56] | +4.44 [+0.00, +11.11] |

Qwen3-8B splits: 35 `var_rename` ORIG−ISO_v2 +17.14 [+5.71, +31.43]; 10 `wording_only` ORIG−ISO_v2 +0.00 [+0.00, +0.00], with all 10 wording items equal on ORIG and ISO_v2. Non-Qwen pooled ORIG−MATCHED +1.73 [−5.43, +9.14]; ORIG−ISO_v2 −3.70 [−8.89, +0.74]. Clean-reference ORIG−MATCHED for Qwen3-8B remains +11.11 [+2.22, +20.74] after dropping 3 invalid MATCHED rows.

**Same-pass NLL, question+reference, nats/token, ORIG−MATCHED:** Pythia-6.9B −0.3661 [−0.4647, −0.2725]; GPT-2-XL −0.2665 [−0.3630, −0.1698]; qwen3-8b-base −0.3748 [−0.4576, −0.2915]; qwen3-14b −0.3706 [−0.4487, −0.2901]; llama −0.4624 [−0.5713, −0.3614]; deepseek −0.3888 [−0.4668, −0.3069]; mistral −0.3395 [−0.4325, −0.2432]. All 7 CIs lie below 0. ORIG−ISO_v2 is 21.8–31.7% of ORIG−MATCHED for the 5 targets.

**Pythia-subtracted M = ΔNLL_target − ΔNLL_Pythia, per token:** qwen3-8b-base −0.0087 [−0.0777, +0.0637], shrink 97.7%; llama −0.0963 [−0.1255, −0.0698], shrink 79.2%. Residual CI contains 0 for 4/5 targets. GPT-2-XL residuals have CI entirely below 0 for 4/5; per-character Pythia residuals for 5/5.

**OLS of HYB2_phi4, generator-clustered SE:** non-Qwen 51/51 full rank, `is_original` +0.42 pp (SE 4.24); Qwen unified 50/50, +6.10 (SE 4.58); all five 53/53, +2.69 (SE 3.23).

**Locked §4:** `naturalness_and_surface_confound_dominant`, naturalness 5/5, memorization 0/5.

**Corpus:** Infini-gram full-question hits 0 on all 5 indexes; query errors 0. OpenWebText: 80 shards, 8,013,769 documents, full-question hits 0/0, one generic 8-word span.

**Table 8 / Arm 0:** Exp 09 non-Qwen ORIG−ISO recomputed from the QA bundle and matches `cpu_cleanup_numbers.json`. Exp 05 Qwen gaps and Exp 09 Qwen ORIG−ISO were recomputed from a nearby pull (`/tmp/mathnet_exp10_pull/repo/experiments/`) because this QA copy lacks Exp 05–07 grades and Exp 09 Qwen generations; those rows also match. `numbers10.json` `cpu_cleanup` equals `cpu_cleanup_numbers.json`.

**Mismatches vs `results.md` / `tables10.md` / `numbers10.json`:** none on the headline quantities above.

## 2. `analyze10.py` vs protocol

The analysis script implements the locked protocol on the checked items:

- **HYB2_phi4:** `int(bool(sv)) if sv is not None else int(j2[r["id"]])`.
- **Bootstrap:** `boot_equal` / `boot_nll` / `boot_m` use B = 10,000, seed 42, generator as the resampling unit, equal weight per generator.
- **Locked §4:** `nll_explained` uses raw ORIG−MATCHED NLL < 0 and (Pythia shrink ≥ 50% or M CI contains 0). `acc_surface_or_null` uses ORIG−MATCHED CI contains 0, or ORIG−MATCHED > 0 and ORIG−ISO_v2 ≥ 40% of that gap. `mem_nll` requires Pythia M < 0 and CI high < 0. `mem_acc` requires ORIG−ISO_v2 > 0 and CI low > 0. Labels use ≥ 3/5.
- **Same-pass NLL:** when `out/samepass/` is complete, ORIG/MATCHED come from `nll_samepass_exp09items_*` and ISO_v2 from `nll_samepass_isov2_*`. Internal Exp 09 ISO double-score max abs diff 0.0. Saved Exp 09 NLL was correctly not reused: token counts match on all 532 rows, NLL values differ on all 532 rows (Pythia max abs 0.2474).
- **Invalid references:** 21 IDs with `sympy_v2_mode == ref_invalid_nan_or_inf` from Exp 08 `sympy_v2_qwen3-8b.jsonl`; 3 fall in the 135 MATCHED subset; 0 originals and 0 ISO_v2 items.
- **OLS:** design includes intercept, `is_original`, `is_iso`, question length, max digits, model FE, generator FE; rank equals column count on all three samples.

The module docstring still describes mixed Exp 09 + Exp 10 NLL. The running code uses same-pass rows. That is a documentation defect, not a numeric one.

## 3. Claims and wording

**Qwen3-8B ORIG−MATCHED +11.11 and ORIG−ISO_v2 +13.33.** The numbers are right. The §2 sentence is not fair: “renaming variables did not make the originals harder relative to ISO_v2, so for Qwen3-8B the accuracy gap is not explained by canonical variable names.” ISO_v2 accuracy is 42.22 vs ORIG 55.56, so renaming/rephrasing did make those items harder. ORIG−ISO_v2 +13.33 with CI above 0 is the pattern expected if canonical names or exact original strings still matter. The intro scientific reading is closer to the data: renaming did not remove the Qwen3-8B advantage on originals. The 10 wording controls show +0.00, so the Qwen3-8B gap sits in the 35 renamed items.

**Qwen3-14B ORIG−MATCHED 0.00.** Fair as a description of the Exp 10 unified rerun. Under Exp 05, HYB2_phi4 ORIG−MATCHED is +12.22 [+2.00, +23.11] on 442 MATCHED rows and +12.59 [+2.22, +23.70] on the same 135 rows. The Exp 10 gap does not reappear.

**Exp 05 vs Exp 10 prompt caveat.** Correct. Exp 05 `solve05.py` uses `{q}\n\nSolve the problem. End with a line \`Final answer: <answer>\`.`. Exp 10 uses “Solve the math or physics problem carefully. Put your final answer inside \boxed{...}.” Exp 05 `grade.py` names Qwen3-32B as the primary judge. Both runs are non-thinking with 2,048 tokens, so the drop from +12.22 to 0.00 cannot be attributed to thinking mode alone. Prompt, answer format, grader, and hardware remain confounded.

**Locked label.** Mechanically correct. Scientifically overclaiming. 4/5 targets pass `acc_surface_or_null` only because ORIG−MATCHED CI contains 0. Qwen3-8B passes because ORIG−ISO_v2 is 120% of ORIG−MATCHED, which records that renaming did not erase the accuracy gap. `nll_explained` passes on ≥50% shrink even when Llama’s Pythia residual CI is entirely below 0. GPT-2-XL residuals stay negative for 4/5; per-character Pythia residuals for 5/5. `results.md` already says the mechanical label overclaims, then still leads with it. Protocol §4 requires reporting the mechanical label and a separate scientific reading; the post-QA reading is still “to be written.”

**Corpus-overlap scope.** Described honestly in `results.md` §4, limitations, and Table 9: full question 45/45, exhaustive sliding windows 25/45, lightweight 20/45. The 20 lightweight items are the remaining electricity-and-magnetism originals and use full question plus number-bearing 12-word spans at stride 4. Table 9 correctly says span-hit columns are lower bounds for those 20. The full-question claim is scoped to the queried indexes.

## 4. Fallback and non-Qwen reuse

**Qwen3-8B 4096 fallback.** Protocol B1 allowed one fallback because MATCHED length stops were 7/135 = 5.19% at 2,048. Primary remains the 2,048 run. Fallback MATCHED length stops 0/135; ISO_v2 still 2/45 at 4,096. Prompts match. 90/225 responses differ; 81 of those were primary `stop`→`stop`. 54/90 extracted finals differ. 8 S2 grades flip, all on MATCHED rows (7 primary `stop`, 1 `length`). Fallback S2 ORIG−MATCHED +5.21 [−5.21, +16.67] (n_gens 32) vs primary S2 +6.45 [+1.08, +13.98] (n_gens 31). Fallback has no Phi-4 grades, so HYB2_phi4 is unavailable. Reporting is protocol-compliant. The Qwen3-8B ORIG−MATCHED claim is not robust to this rerun under S2.

**Non-Qwen reuse of Exp 09 ORIG/MATCHED.** Exp 09 ORIG/MATCHED questions match `exp10_items.jsonl`. Exp 10 ISO_v2 prompts use the same system prompt as Exp 09 `run_gen_and_judge_09.py`, temperature 0, max_tokens 1536. Protocol B2 allowed reuse after that check. Hardware differs: Exp 10 ran on mercury2 RTX A4000, tensor parallel 2, `gpu_memory_utilization` 0.85; Exp 09 used 0.55. `results.md` discloses different hardware. Non-Qwen ORIG−ISO_v2 therefore mixes Exp 09 ORIG generations with Exp 10 ISO_v2 generations.

## 5. Findings

**CRITICAL.** None. Headline numbers reproduce.

**MAJOR 1. Qwen3-8B §2 interpretation is wrong.**  
Evidence: ORIG 55.56, ISO_v2 42.22, ORIG−ISO_v2 +13.33 [+4.44, +24.44]; `results.md` §2 says renaming did not make originals harder and the gap is not explained by canonical names.  
Fix: replace that sentence with the measured ORIG vs ISO_v2 gap, and state that the 35 renamed items carry the gap while the 10 wording controls do not.

**MAJOR 2. Locked label overclaims.**  
Evidence: 5/5 `nll_explained` and `acc_surface_or_null`; 4/5 via null ORIG−MATCHED; Qwen3-8B via 120% ISO share and `mem_acc` True; Llama `mem_nll` True with shrink 79.2%; GPT-2 and per-character residuals remain negative.  
Fix: keep the mechanical label, and write the post-QA reading as `mixed_or_family_specific_signal` unless a tighter rule is pre-registered.

**MAJOR 3. Qwen3-8B ORIG−MATCHED is unstable under the pre-declared 4096 fallback.**  
Evidence: 90/225 responses differ, including 81 primary stops; S2 gap CI includes 0 at 4096; HYB2_phi4 missing.  
Fix: grade the fallback with Phi-4, report HYB2_phi4 for both budgets, and treat the 2,048 HYB2_phi4 gap as budget-specific.

**MAJOR 4. Non-Qwen ORIG−ISO_v2 is a mixed-run contrast.**  
Evidence: ORIG/MATCHED reused from Exp 09; ISO_v2 generated in Exp 10 on different hardware and memory utilization.  
Fix: either rerun non-Qwen ORIG/MATCHED/ISO_v2 in one Exp 10 process, or restrict non-Qwen ORIG−ISO claims to that mixed-run limitation.

**MINOR 1. Wording-validator docstring vs code.**  
Evidence: docstring W5 requires overlap < 0.9; code fails only if overlap ≥ 0.9 and word order is unchanged. Five wording items have overlap 1.0 and still pass.  
Fix: align the docstring with the code, or restore the 0.9 gate.

**MINOR 2. NLL uses 442 MATCHED items; accuracy uses 135.**  
Evidence: same-pass files have 442 MATCHED rows; Pythia ORIG−MATCHED is −0.3661 on 442 vs −0.3714 on the 135 subset. Both CIs lie below 0.  
Fix: state the 442 denominator in `results.md` §3 and Table 4.

**MINOR 3. Same-pass NLL used CPU offload for qwen3-8b-base, qwen3-14b, and llama.**  
Evidence: logs say “Some parameters are on the meta device because they were offloaded to the cpu.” Internal same-pass check is still 0.0.  
Fix: disclose offload in `results.md`.

**MINOR 4. Two Phi-4 outputs were unparsed and scored INCORRECT.**  
Evidence: Qwen3-8B ISO `current_density` (also length-stopped, S2 abstained); Qwen3-14B MATCHED `force_per_unit_length_wire#220` (S2 abstained).  
Fix: re-judge those two rows or mark them unparsed.

**MINOR 5. `results.md` cites missing `qa/CONSENSUS.md` and unverifiable commit `7b21d0b`.**  
Evidence: this QA copy has no `qa/` directory and is not a git repo.  
Fix: add the QA consensus file, or drop the citation until it exists.

**MINOR 6. Protocol preferred skampere1 A100; runs used mercury2 A4000.**  
Evidence: protocol hardware clause; generation logs. Protocol allowed another free SNAP GPU if recorded.  
Fix: already recorded; keep the deviation next to the hardware line.

**MINOR 7. `analyze10.py` docstring still describes mixed NLL.**  
Fix: update the docstring to same-pass sources.

## Verdict

Exp 10 numbers in `results.md` and `tables10.md` are reproducible from the raw JSONL, same-pass NLL, and corpus files. `analyze10.py` implements HYB2_phi4, the equal-weighted generator bootstrap, the locked §4 rule, same-pass NLL, invalid-reference exclusion, and full-rank OLS.

The scientifically defensible reading is mixed and family-specific. Originals have lower NLL than matched regenerations on all 7 models. ISO_v2 raises NLL, but ORIG−ISO_v2 is only 21.8–31.7% of ORIG−MATCHED for the targets. Pythia subtraction is reference- and scale-dependent. After the ISO_v2 repair and a prompt-matched non-thinking Qwen rerun, Qwen3-8B still scores higher on originals than on MATCHED or ISO_v2 under HYB2_phi4 at 2,048 tokens; that MATCHED gap is weaker under S2 and under the 4096 fallback. Qwen3-14B ORIG−MATCHED is 0.00 under the Exp 10 prompt, with Exp 05 prompt/grader/hardware confounded. Non-Qwen accuracy gaps remain compatible with zero. No exact full-question copy of the 45 originals was found in the queried indexes or OpenWebText; that does not rule out paraphrased or partial exposure.

**TLDR-end:** [MathNet Exp 10: independent QA] Headline Exp 10 numbers reproduce with 0 mismatches; the locked naturalness label overclaims, Qwen3-8B §2 misreads the ISO_v2 gap, and the defensible reading is mixed/family-specific.
