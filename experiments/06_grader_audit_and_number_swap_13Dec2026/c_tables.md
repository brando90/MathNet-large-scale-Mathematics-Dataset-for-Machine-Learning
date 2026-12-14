Generators: 33

| Model | D (original minus swaps, nats/question) | M vs openai-community/gpt2-large | M vs openai-community/gpt2-medium | M vs openai-community/gpt2-xl | M vs mean of 3 GPT-2 sizes |
| --- | --- | --- | --- | --- | --- |
| openai-community/gpt2-large | -27.11 [-45.47, -13.06] | (reference) | (reference) | (reference) | (reference) |
| openai-community/gpt2-medium | -26.32 [-44.32, -12.70] | (reference) | (reference) | (reference) | (reference) |
| openai-community/gpt2-xl | -26.35 [-44.03, -12.75] | (reference) | (reference) | (reference) | (reference) |
| Qwen/Qwen3-0.6B-Base | -26.34 [-43.49, -13.67] | +0.76 [-1.09, +2.81] | -0.03 [-1.53, +1.65] | +0.00 [-1.43, +1.82] | +0.25 [-1.30, +2.02] |
| Qwen/Qwen3-14B-Base | -25.72 [-40.72, -13.73] | +1.39 [-1.11, +4.96] | +0.60 [-1.61, +3.79] | +0.63 [-1.61, +3.62] | +0.87 [-1.40, +4.08] |
| Qwen/Qwen3-8B-Base | -31.92 [-51.82, -16.17] | -4.82 [-7.43, -2.52] | -5.60 [-8.35, -3.09] | -5.58 [-8.24, -3.06] | -5.33 [-7.91, -2.88] |
| Qwen/Qwen3-8B+lora | -56.37 [-77.84, -39.14] | -29.27 [-34.61, -24.07] | -30.06 [-35.69, -24.64] | -30.03 [-35.38, -24.74] | -29.78 [-35.12, -24.41] |
| Qwen/Qwen3-8B | -28.30 [-44.80, -15.70] | -1.19 [-3.22, +1.17] | -1.98 [-3.80, +0.10] | -1.95 [-3.62, -0.04] | -1.71 [-3.53, +0.38] |
