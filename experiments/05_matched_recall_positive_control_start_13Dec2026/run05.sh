#!/bin/bash
# Study 05 driver for one SNAP node with idle RTX A4000 GPUs (16 GB each) and little disk.
# Models are downloaded into $W/hf one phase at a time and deleted after use.
# Usage: GPUS="0 1 2 3" PY=/path/to/venv/bin/python bash run05.sh   (run inside its folder)
set -u
W=$(pwd); export HF_HOME=$W/hf; mkdir -p out logs hf
read -r G0 G1 G2 G3 <<< "$GPUS"
PY=${PY:-python}
log(){ echo "[$(date '+%F %T')] $*" | tee -a logs/driver.log; }
dl(){ log "download $1"; $PY -c "from huggingface_hub import snapshot_download as s; print(s('$1', allow_patterns=['*.json','*.safetensors','*.txt','*.model','*.jinja','*.py']))" >> logs/dl.log 2>&1 || log "DOWNLOAD FAILED $1"; df -h . | tail -1 | tee -a logs/driver.log; }
rmm(){ log "delete $1"; rm -rf "$HF_HOME/hub/models--$(echo $1 | sed 's#/#--#g')"; }
test -s matched.jsonl && test -s orig98.jsonl || exit 1
# Phase 1: Qwen3-8B-AWQ answers (A); Qwen3-4B baseline answers and recall tests; LoRA positive control on Qwen3-4B (C)
dl Qwen/Qwen3-8B-AWQ; dl Qwen/Qwen3-4B
( CUDA_VISIBLE_DEVICES=$G0 $PY solve05.py --model Qwen/Qwen3-8B-AWQ --problems matched.jsonl --out out/solve_qwen3-8b-awq.jsonl > logs/solve_8b.log 2>&1; log "8B solve rc=$?" ) &
( CUDA_VISIBLE_DEVICES=$G1 $PY solve05.py --model Qwen/Qwen3-4B --problems matched.jsonl --out out/solve_qwen3-4b.jsonl > logs/solve_4b.log 2>&1; log "4B solve rc=$?"
  CUDA_VISIBLE_DEVICES=$G1 $PY recall05.py --model Qwen/Qwen3-4B --problems matched.jsonl --out out/recall_qwen3-4b.jsonl > logs/recall_4b.log 2>&1; log "4B recall rc=$?" ) &
( CUDA_VISIBLE_DEVICES=$G2 $PY lora05.py --model Qwen/Qwen3-4B --data orig98.jsonl --out out/lora_qwen3-4b > logs/lora.log 2>&1; log "lora rc=$?"
  CUDA_VISIBLE_DEVICES=$G2 $PY solve05.py --model Qwen/Qwen3-4B --lora out/lora_qwen3-4b --problems matched.jsonl --out out/solve_qwen3-4b-lora.jsonl > logs/solve_4b_lora.log 2>&1; log "4B+lora solve rc=$?"
  CUDA_VISIBLE_DEVICES=$G2 $PY recall05.py --model Qwen/Qwen3-4B --lora out/lora_qwen3-4b --problems matched.jsonl --out out/recall_qwen3-4b-lora.jsonl > logs/recall_4b_lora.log 2>&1; log "4B+lora recall rc=$?" ) &
wait; rmm Qwen/Qwen3-8B-AWQ; rmm Qwen/Qwen3-4B
# Phase 2: Qwen3-14B-AWQ answers (A), then grades every solve file as judge
dl Qwen/Qwen3-14B-AWQ
CUDA_VISIBLE_DEVICES=$G0,$G1 $PY solve05.py --model Qwen/Qwen3-14B-AWQ --tp 2 --problems matched.jsonl --out out/solve_qwen3-14b-awq.jsonl > logs/solve_14b.log 2>&1; log "14B solve rc=$?"
for f in out/solve_*.jsonl; do b=$(basename $f .jsonl); CUDA_VISIBLE_DEVICES=$G0,$G1 $PY grade.py --judge Qwen/Qwen3-14B-AWQ --tp 2 --inp $f --out out/graded_${b#solve_}.jsonl > logs/grade_$b.log 2>&1; log "grade $b rc=$?"; done
rmm Qwen/Qwen3-14B-AWQ
# Phase 3: base-model recall tests (B)
FREE=$(df -BG --output=avail . | tail -1 | tr -dc 0-9)
if [ "$FREE" -ge 19 ]; then BM=Qwen/Qwen3-8B-Base; else BM=Qwen/Qwen3-4B-Base; fi; log "free ${FREE}G -> base model $BM"
dl $BM
CUDA_VISIBLE_DEVICES=$G0 $PY recall05.py --model $BM --problems matched.jsonl --out out/recall_$(basename $BM | tr A-Z a-z).jsonl > logs/recall_base.log 2>&1; log "base recall rc=$?"
rmm $BM
log ALL_DONE
