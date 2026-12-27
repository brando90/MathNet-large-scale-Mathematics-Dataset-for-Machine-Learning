You are an independent, skeptical reviewer doing QA of Experiment 10 of the MathNet project (folder experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/). Do NOT modify any file. You may run python scripts read-only or write only to /tmp.

Read: PROTOCOL.md, results.md, tables10.md, numbers10.json, analyze10.py, write_results10.py, write_results_md10.py, cpu_cleanup.py, cpu_cleanup_numbers.json, iso_v2_validation.json, iso_dataset_v2.jsonl, assemble_corpus_overlap.py, corpus_overlap_*.py, out/ (including out/samepass/, out/fallback4096/, out/corpus_overlap.json, out/openwebtext_scan.json), and the Exp 09 files under experiments/09_.../.

Tasks:
1. Recompute the headline numbers in results.md and tables10.md directly from the raw JSONL outputs (generations, SymPy v2, Phi-4 grades, same-pass NLL, corpus overlap). Report any mismatch.
2. Check that analyze10.py implements the protocol correctly: HYB2_phi4 grading, equal-weighted generator bootstrap (B=10,000, seed 42), the locked §4 verdict rule, use of same-pass NLL (ORIG/MATCHED from nll_samepass_exp09items, ISO_v2 from nll_samepass_isov2), invalid-reference exclusion, OLS full rank.
3. Check claims and wording: is the interpretation of Qwen3-8B (ORIG−MATCHED +11.11, ORIG−ISO_v2 +13.33) and Qwen3-14B (ORIG−MATCHED 0.00) fair? Is the caveat about the Exp 05 vs Exp 10 prompt correct? Is the locked label overclaiming? Is the corpus-overlap scope (45/45 full question, 25/45 exhaustive windows, 20/45 lightweight) described honestly?
4. Check the Qwen3-8B 4096 fallback handling and the non-Qwen reuse of Exp 09 ORIG/MATCHED rows.
5. List findings with severity (CRITICAL/MAJOR/MINOR), evidence, and a suggested fix.

End with a short verdict: are the Exp 10 numbers reproducible, and what is the scientifically defensible reading?
