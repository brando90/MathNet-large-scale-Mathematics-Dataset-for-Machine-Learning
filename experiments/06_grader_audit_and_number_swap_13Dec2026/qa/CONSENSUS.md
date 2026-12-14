# QA consensus for Study 06 (14 Dec 2026)

Reviewers: cursor-agent (grok-4.7-high; the default and GPT-5.6 models are refused as not in the weekly usage) and codex exec (Brando's installed CLI). **Gemini (agy, high effort) was unavailable: "RESOURCE_EXHAUSTED (code 429) Individual quota reached ... Resets in 2h26m14s"**; I did not retry it by other routes, so this round has two reviewers, neither of them Gemini. Both: VERDICT_CONSISTENT yes; the verdict follows the pre-registered rules and "overall call unchanged: inconclusive" is justified. Number mismatches: cursor 1 (an attribution), codex 0.

Agreed fixes, applied:
1. Only the 68 tier-S swaps have a certain reference; the 50 tier-V swaps assume a variable rename keeps the answer (paper said "certain" for all 118). Tier-S estimates (-3.8 [-19.7, 6.4], -1.2 [-16.7, 10.0]) now in the paper.
2. Print the exact J2 lower bounds (-0.012, +0.135) and say +0.135 is the margin that blocks a downgrade.
3. "only Qwen3-8B keeps a signal" -> Qwen3-8B-Base (instruct 8B excludes zero only against GPT-2 XL).
4. State that the three references share one corpus (abstract: "same-corpus"), no human audit (paper), easiness caveat (original numbers smaller).
5. Likelihood direction in the abstract ("lower likelihood for originals" -> lower NLL, higher likelihood) (codex).
6. Parser sensitivity (first-word-only parse): same two labels (results.md, paper).
7. The 97 rows without a final answer were not sent to J2 and count as incorrect (paper).
8. results.md lede softened ("not only a property of the Qwen judge"; 14B J2 gap is smaller than J1's).
Not applied: the duplicated Reading paragraph (an artefact of how the prompt was assembled; the paper has one). A blinded human audit and broader validated swaps are named as the next experiments, not done.

Publishability (both): arXiv after the text fixes (applied); ICML 2027 workshop weak accept; main track weak reject / blocked by the unaudited instruments, 14-generator swap test and single-corpus references.
