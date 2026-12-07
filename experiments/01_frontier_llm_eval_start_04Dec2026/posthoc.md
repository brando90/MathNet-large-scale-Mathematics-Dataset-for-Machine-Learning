**Answered rows only** (final-answer line present)

| Model | Answered original | Answered regenerations | Gap among answered, points [95%] |
| --- | --- | --- | --- |
| openai/gpt-oss-120b | 75.5 [66.1, 83.0] (74/98) | 64.6 [61.6, 67.6] (629/973) | 10.9 [3.4, 18.0] |
| meta-llama/Llama-3.1-8B-Instruct | 40.2 [30.3, 51.1] (33/82) | 23.9 [21.1, 26.9] (201/842) | 13.2 [3.4, 23.0] |
| Qwen/Qwen3.6-27B | 94.9 [83.1, 98.6] (37/39) | 90.9 [86.2, 94.1] (189/208) | -0.0 [-9.3, 6.6] |
| Qwen/Qwen3-14B | 80.8 [70.3, 88.2] (59/73) | 71.5 [67.2, 75.4] (333/466) | 3.7 [-8.1, 15.3] |
| Qwen/Qwen3-8B | 81.0 [69.6, 88.8] (51/63) | 69.9 [64.9, 74.5] (244/349) | 8.5 [-4.0, 21.5] |

**Number-size control** (rows whose question numbers are all at most T in absolute value; originals vs regenerations)

| Model | T | Original k/n | Regenerations k/n | Gap, points [95%] | Generators |
| --- | ---: | --- | --- | --- | ---: |
| openai/gpt-oss-120b | 10 | 30 | 251 | 9.2 [-2.1, 20.7] | 30 |
| openai/gpt-oss-120b | 20 | 32 | 256 | 8.2 [-3.7, 20.8] | 32 |
| meta-llama/Llama-3.1-8B-Instruct | 10 | 30 | 251 | -5.8 [-19.0, 7.1] | 30 |
| meta-llama/Llama-3.1-8B-Instruct | 20 | 32 | 256 | -6.6 [-19.1, 6.2] | 32 |
| Qwen/Qwen3.6-27B | 10 | 30 | 251 | 9.6 [-1.0, 20.9] | 30 |
| Qwen/Qwen3.6-27B | 20 | 32 | 256 | 7.8 [-2.0, 19.1] | 32 |
| Qwen/Qwen3-14B | 10 | 30 | 251 | 18.7 [3.3, 34.8] | 30 |
| Qwen/Qwen3-14B | 20 | 32 | 256 | 15.6 [0.5, 31.2] | 32 |
| Qwen/Qwen3-8B | 10 | 30 | 251 | 18.1 [3.9, 33.1] | 30 |
| Qwen/Qwen3-8B | 20 | 32 | 256 | 16.0 [1.6, 30.4] | 32 |

Share of questions whose numbers are all at most 10 in absolute value: originals 81%, regenerations 26%; at most 20: originals 82%, regenerations 26%.
