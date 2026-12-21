**TLDR-start:** [mathnet-exp07: Reviewer 2 QA audit]
Concise ruthless audit of Exp 07 with 4 sections: number verification, code/stats findings, verdict assessment, concrete fixes. Citing exact files/lines/numbers.

---

## 1. Number Verification

Headline gaps, CIs, Fleiss/Cohen κ, coverage, and pooled dispute totals in `results.md` match `numbers07.json` / `tables07.md` at displayed precision.

**Mismatch (only substantive number error):** `results.md` L157–159 `MAJ3 sides w/ J1` vs `numbers07.json`:

| Row | `results.md` | `numbers07.json` |
|---|---:|---:|
| 8B L157 | **272**/292 (93.2%) | **268**/292 (L1223) |
| 14B L158 | **298**/315 (94.6%) | **302**/315 (L1259) |
| LoRA L159 | **126**/154 (81.8%) | **131**/154 (L1295) |

Pooled 570/607 is correct (errors cancel). `tables07.md` omits this column, so it is clean.

**Secondary reporting errors (not JSON drift):**
- `results.md` L179: cites solenoid (21) / toroid (16) as multipart examples; those gens are **not** in `MULTIPART_GENS` (`analyze07.py` L88–103) — they land in symbolic/judge buckets.
- `results.md` L181: “SymPy sides with J2 61.7%” is **49/128 overall** S-defined J1↔J2 disputes, not within the 62 `judge_reasoning_error` rows.
- 14B S unmatched uses 28 gens in JSON (`numbers07.json` L747–760) while the matched row shows 27 gens — table elides that.

---

## 2. Code & Stats Findings

### CRITICAL
1. **Scalar false positives via fragment extraction** (`sympy_grader.py` L296–307, L582–595).  
   - `-\frac{1477}{10}` → frac regex drops the outer minus → cand **+147.7** → `True` (`scalar_tol_frac`). Reproduced. Matches `out/sympy_qwen3-{8b,14b}.jsonl` L277.  
   - `'1/2'` vs ref `2.0` → `True` via denominator `num` extraction.
2. **Multipart formulas graded on a single extracted piece** (`sympy_grader.py` L439–491, L599–608), contrary to `PROTOCOL.md` L30 (abstain if piecewise/direction unreliable). `out/sympy_qwen3-8b.jsonl` L485/L488/L917 marked `formula_8pt` True on coaxial pieces; L917 alone is enough that flipping it to abstain can push 8B HYB CI through zero (Codex sensitivity: **+8.1 [−0.8, +17.5]** vs published **+10.3 [+0.7, +20.9]**).
3. **§2.6 closure implemented incorrectly** — see §3.

### MAJOR
1. **FP/FN vs `HYB` is partly circular** (`analyze07.py` L190–194, L136–152): on S-abstain rows HYB = MAJ3, so judge “bias vs HYB” is bias vs a panel that includes that judge. Net formulas are fine; calling J1’s **+6.5 pp** “established upward bias” (`results.md` L206) oversells a point estimate without uncertainty.
2. **Taxonomy is heuristic, not causal** (`analyze07.py` L106–133): `HYB==J1 ⇒ AU bug` mechanically yields 319+214≈533/607; cannot prove AU “caused” 87.8%.
3. **`results.md` L25** calls AU’s **−35.9 / −34.0 pp** “false-negative bias”; those are **net** `(FP−FN)/n` (`analyze07.py` L149–151), not FN rates.
4. **Tolerance uses `|cand|` not `|ref|`** (`sympy_grader.py` L81–84, L556): `rel_close(1.0, 1.01005)=True` but `rel_close(1.0, 0.99)=False`.

### MINOR
- Hardcoded `sys.path` to `/workspace/...` (`analyze07.py` L16) — unreproducible outside that host.
- Protocol’s boxed-fallback-from-response (`PROTOCOL.md` L24) not implemented (`sympy_grader.py` L633 uses `final` only).
- 15 pairwise κ set incomplete in tables vs `PROTOCOL.md` L43.

Bootstrap (2000, seed 0, ratio-of-sums) and Fleiss/Cohen implementations are correct.

---

## 3. Verdict Assessment

**§2.6 is not faithfully implemented or honestly closed.**

| Gate | 8B | 14B |
|---|---|---|
| MAJ3 lo | +1.6 > 0 | +5.7 > 0 |
| HYB lo | +0.7 > 0 | +0.9 > 0 |
| S lo | **−5.3** | **−1.8** |
| S cov ≥60% & ≥25 gens | yes (62.3%, 41) | no (57.8%) |
| `strict_all3_positive` | **false** | **false** |
| `grader_robust` in JSON | **false** | **true** (S waived) |

- Per-model rule (`PROTOCOL.md` L58): require MAJ3∧HYB∧S when S eligible. Code matches that (`analyze07.py` L310–311) → 8B **NOT ROBUST**, 14B **ROBUST** only by waiving S.
- Overall close rule (`PROTOCOL.md` L61–62): positive under **`S`, `MAJ3`, and `HYB`**. Code **ignores S** (`analyze07.py` L325–326) and emits `grader_objection_closed_...` while JSON still has `strict_all3_positive: false` for both.
- Downgrade rule is correctly not triggered (both have MAJ3∧HYB lo > 0).
- Honest call: **objection not closed under the locked three-grader wording**; contamination-vs-difficulty remains inconclusive. Intermediate outcome is underspecified by the protocol.

**Informative missingness:** partially sound.
- **8B:** same-row MAJ3 **+2.2** ≈ S **+1.8**; abstained matched **14/41 = 34.1%** — selection explains S shrinkage.
- **14B:** same-row MAJ3 **+10.7** vs S **+3.6** — **~7 pp is grader disagreement**, not missingness. Between-gen selection (other gens **+25.1**) is real; within-gen “abstain on failures” is overstated (in the 7 gens with both def+abstain, J3 proxy accuracy is **higher** on abstentions: 23/31 vs 20/39). Claiming HYB is the “unbiased” estimator (`results.md` L147) is not justified by these tables alone.

---

## 4. Concrete Fixes Recommended

1. Fix `results.md` L157–159 to **268 / 302 / 131**; regenerate dispute prose from JSON.
2. Patch `sympy_grader.py`: keep leading signs on `\frac`; never credit bare denominator/numerator `num` against the ref; abstain on multi-region gens unless all clauses checked; make `rel_close` scale by `|ref|`.
3. Align verdict code with §2.6: overall close only if some model has lo(S), lo(MAJ3), lo(HYB) all > 0 under the stated coverage gate; otherwise emit an explicit **unresolved** branch (not `closed`).
4. Soften J1 +6.5 / AU “FN bias” / taxonomy causal language; report same-row S vs MAJ3 gaps in the missingness section.
5. Re-run S→HYB→bootstrap after grader fixes; freeze pre-fix numbers separately.

**TLDR-end:** [mathnet-exp07: Reviewer 2 QA audit]
Headline stats check out except three MAJ3 dispute counts in `results.md`. Two CRITICAL SymPy bugs plus a §2.6 closure that ignores S mean the “grader objection CLOSED” claim is not protocol-faithful as written.
