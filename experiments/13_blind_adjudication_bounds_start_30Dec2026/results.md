# Study 13. Which disputed judgments matter? 12-30-2026

**Stopped before estimation.** As of 12-30-2026 the consistency check in the [locked plan](PREREG.md) failed. No bounds, human judgments or audit pool were produced. The offline run (no internet, local CPU, Python 3.11.6) cost $0.00.

The three graders sometimes returned different mathematical-correctness votes for byte-identical question, reference and response triples. The diagnostic below lists the conflicts found in the initial non-control packets. All three contents occur in both Qwen3-8B panels.

| Initial blind packet IDs | First votes | Second votes | Majority changed? |
|---|---|---|---|
| 0025 and 0119 | 0, 0, 1 | 0, 0, 0 | No |
| 0059 and 0162 | 0, 0, 0 | 0, 0, 1 | No |
| 0050 and 0250 | 1, 1, 0 | 0, 1, 0 | Yes |

Vote order is Gemini, Codex, Grok. One means mathematically correct. The files are Study 11 arm11a_blind_packets.jsonl and out/arm11a_grade_{agy,codex}.jsonl plus Study 12 out/arm12c/arm12c_grade_init_grok.jsonl. Study 12 used the lexicographically first initial packet for each content key. Consistency of the resulting assigned grades across budgets therefore does not imply reproducibility of the underlying votes.

Run `python3 analyze13.py` here to reproduce the stop (nonzero exit). The listed conflicts are diagnostic evidence, with no sampling test or confidence interval. We retained the lock at 06477b3. Any follow-up must disclose the known conflicts and freeze its handling of them separately.
