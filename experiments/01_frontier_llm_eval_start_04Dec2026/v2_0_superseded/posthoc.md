**Answered rows only** (final-answer line present)

| Model | Answered original | Answered regenerations | Gap among answered, points [95%] |
| --- | --- | --- | --- |
| openai/gpt-oss-120b | 75.5 [66.1, 83.0] (74/98) | 63.1 [60.0, 66.1] (611/968) | 12.4 [3.9, 21.0] |
| meta-llama/Llama-3.1-8B-Instruct | 39.8 [29.9, 50.5] (33/83) | 24.3 [21.5, 27.3] (204/841) | 12.7 [3.4, 21.9] |
| Qwen/Qwen3.6-27B | 45.6 [34.3, 57.3] (31/68) | 34.8 [30.7, 39.1] (171/492) | 10.4 [0.5, 21.6] |
| Qwen/Qwen3-14B | 76.1 [62.1, 86.1] (35/46) | 69.0 [64.2, 73.5] (261/378) | 2.9 [-11.9, 18.7] |
| Qwen/Qwen3-8B | 71.1 [56.6, 82.3] (32/45) | 60.5 [55.2, 65.7] (201/332) | 5.6 [-10.6, 21.0] |

**Number-size control** (rows whose question numbers are all at most T in absolute value; originals vs regenerations)

| Model | T | Original k/n | Regenerations k/n | Gap, points [95%] | Generators |
| --- | ---: | --- | --- | --- | ---: |
| openai/gpt-oss-120b | 10 | 30 | 251 | 12.4 [-0.2, 25.8] | 30 |
| openai/gpt-oss-120b | 20 | 32 | 256 | 8.6 [-6.0, 22.2] | 32 |
| meta-llama/Llama-3.1-8B-Instruct | 10 | 30 | 251 | -5.8 [-18.3, 7.1] | 30 |
| meta-llama/Llama-3.1-8B-Instruct | 20 | 32 | 256 | -6.6 [-18.8, 6.2] | 32 |
| Qwen/Qwen3.6-27B | 10 | 30 | 251 | 8.7 [-3.5, 22.9] | 30 |
| Qwen/Qwen3.6-27B | 20 | 32 | 256 | 7.4 [-4.6, 20.4] | 32 |
| Qwen/Qwen3-14B | 10 | 30 | 251 | 13.2 [-0.0, 27.1] | 30 |
| Qwen/Qwen3-14B | 20 | 32 | 256 | 10.9 [-2.6, 24.3] | 32 |
| Qwen/Qwen3-8B | 10 | 30 | 251 | 10.3 [-6.0, 25.8] | 30 |
| Qwen/Qwen3-8B | 20 | 32 | 256 | 9.0 [-5.5, 24.5] | 32 |

Share of questions whose numbers are all at most 10 in absolute value: originals 81%, regenerations 26%; at most 20: originals 82%, regenerations 26%.
