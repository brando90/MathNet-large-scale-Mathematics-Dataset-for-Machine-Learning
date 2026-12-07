#!/bin/bash
# Study 01 v2 on skampere1: five open-weight models answer the problems, then Qwen3-32B grades. See PROTOCOL_v2_07Dec2026.md.
# Usage: bash run_v2.sh  (GPUs 2,3,4; waits until the three T-base training runs have written results.json)
set -u
B=/lfs/skampere1/0/brando9/at3883
unset LD_LIBRARY_PATH
export VLLM_USE_FLASHINFER_SAMPLER=0 PY=/lfs/skampere1/0/brando9/at962/venv/bin/python PYTHONPATH=$B/pylibs HF_HUB_OFFLINE=1 VLLM_NO_USAGE_STATS=1
D=$B/repo/experiments/01_frontier_llm_eval_start_04Dec2026
O=$B/exp01; mkdir -p $O/solved $O/graded $O/logs
while [ ! -f $B/runs/tbase_s0/results.json ] || [ ! -f $B/runs/tbase_s1/results.json ] || [ ! -f $B/runs/tbase_s2/results.json ]; do sleep 30; done
solve() { # gpu model tag max_tokens
  CUDA_VISIBLE_DEVICES=$1 $PY $D/solve.py --model $2 --problems $O/problems.jsonl --out $O/solved/$3.jsonl --max_tokens $4 --gpu_util 0.90 > $O/logs/solve_$3.log 2>&1
}
(solve 2 Qwen/Qwen3-8B qwen3_8b 8192; solve 2 meta-llama/Llama-3.1-8B-Instruct llama31_8b 2048) &
# Qwen3.5-9B is listed in the protocol but its weight files are missing from the local cache (offline), so Qwen3-14B runs instead (deviation, stated in results.md)
(solve 3 Qwen/Qwen3-14B qwen3_14b 8192; solve 3 Qwen/Qwen3.6-27B qwen36_27b 8192) &
(solve 4 openai/gpt-oss-120b gptoss_120b 8192) &
wait
for t in qwen3_8b llama31_8b qwen3_14b qwen36_27b gptoss_120b; do
  [ -f $O/solved/$t.jsonl ] && CUDA_VISIBLE_DEVICES=2 $PY $D/grade.py --inp $O/solved/$t.jsonl --out $O/graded/$t.jsonl --gpu_util 0.92 > $O/logs/grade_$t.log 2>&1
done
echo finished
