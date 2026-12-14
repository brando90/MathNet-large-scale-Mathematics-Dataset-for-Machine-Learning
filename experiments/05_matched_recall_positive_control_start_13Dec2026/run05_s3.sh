#!/bin/bash
# Study 05 driver, skampere3 (one B200 shared with another user's light job; memory capped per vLLM instance; steps run one at a time).
# Usage: G=7 PY=/path/venv/bin/python bash run05_s3.sh   (inside its folder; HF_HOME set by caller)
set -u
mkdir -p out logs
export CUDA_HOME=/usr/local/cuda-12.8 PATH=/usr/local/cuda-12.8/bin:$PATH  # FlashInfer JIT needs nvcc >= 12.8 (default 12.4 lacks --compress-mode)
export VLLM_USE_FLASHINFER_SAMPLER=0  # FlashInfer JIT (ninja) build fails here, as in study 01; greedy decoding either way
PY=${PY:-python}; U=${U:-0.40}
log(){ echo "[$(date '+%F %T')] $*" | tee -a logs/driver.log; }
run(){ local name=$1; shift; if [ -s "out/$name.done" ]; then log "skip $name"; return; fi; log "start $name"; CUDA_VISIBLE_DEVICES=$G "$@" > logs/$name.log 2>&1; rc=$?; log "end $name rc=$rc"; [ $rc -eq 0 ] && echo ok > out/$name.done; }
test -s matched.jsonl && test -s orig98.jsonl || exit 1
# A: answers, non-thinking, 2,048 tokens
run solve_qwen3-8b   $PY solve05.py --model Qwen/Qwen3-8B  --problems matched.jsonl --out out/solve_qwen3-8b.jsonl  --gpu_util $U
run solve_qwen3-14b  $PY solve05.py --model Qwen/Qwen3-14B --problems matched.jsonl --out out/solve_qwen3-14b.jsonl --gpu_util $U
# C: positive control, LoRA on Qwen3-8B with the 98 originals; then A and B1/B2 on the fine-tuned model and on the same model without the adapter
run lora_qwen3-8b    $PY lora05.py --model Qwen/Qwen3-8B --data orig98.jsonl --out out/lora_qwen3-8b
run solve_qwen3-8b-lora $PY solve05.py --model Qwen/Qwen3-8B --lora out/lora_qwen3-8b --problems matched.jsonl --out out/solve_qwen3-8b-lora.jsonl --gpu_util $U
run recall_qwen3-8b-lora $PY recall05.py --model Qwen/Qwen3-8B --lora out/lora_qwen3-8b --problems matched.jsonl --out out/recall_qwen3-8b-lora.jsonl --gpu_util $U
run recall_qwen3-8b  $PY recall05.py --model Qwen/Qwen3-8B --problems matched.jsonl --out out/recall_qwen3-8b.jsonl --gpu_util $U
# B: base models
run recall_qwen3-8b-base  $PY recall05.py --model Qwen/Qwen3-8B-Base  --problems matched.jsonl --out out/recall_qwen3-8b-base.jsonl  --gpu_util $U
run recall_qwen3-14b-base $PY recall05.py --model Qwen/Qwen3-14B-Base --problems matched.jsonl --out out/recall_qwen3-14b-base.jsonl --gpu_util $U
# Judge: Qwen3-32B (the study-01 judge), every answer file
for f in out/solve_*.jsonl; do b=$(basename $f .jsonl); run grade_${b#solve_} $PY grade.py --judge Qwen/Qwen3-32B --inp $f --out out/graded_${b#solve_}.jsonl --gpu_util 0.48; done
log ALL_DONE
