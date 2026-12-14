#!/bin/bash
# Study 06 driver. vLLM counts other processes' memory against gpu_memory_utilization, so each step picks the GPU with the most free memory
# (needs need+MARGIN GB free) and sets util = (used+need)/total. Nothing of other users is touched.
W=/lfs/skampere3/0/brando9/mathnet_exp06; S=/dev/shm/brando9_mathnet06; cd $W
unset PYTHONPATH PYTHONHOME; export PYTHONNOUSERSITE=1 HF_HOME=$S/hf CUDA_HOME=/usr/local/cuda-12.8 PATH=/usr/local/cuda-12.8/bin:$PATH VLLM_USE_FLASHINFER_SAMPLER=0
PY=$S/venv/bin/python; J2=${J2:-microsoft/phi-4}
log(){ echo "[$(date '+%F %T')] $*" | tee -a logs/driver.log; }
pick(){ local need=$1 margin=${2:-20}
  for i in $(seq 1 360); do
    r=$(nvidia-smi --query-gpu=index,memory.used,memory.total --format=csv,noheader,nounits | awk -F', ' -v n=$need -v mg=$margin '{f=($3-$2)/1024; if (f>=n+mg) print f, $1, ($2/1024+n)/($3/1024)}' | sort -rn | head -1)
    if [ -n "$r" ]; then echo "$r" | awk '{printf "%s %.3f\n", $2, $3}'; return; fi; sleep 60
  done; }
run(){ local name=$1 need=$2 margin=$3; shift 3; if [ -s out/$name.done ]; then log "skip $name"; return; fi
  read G U <<< "$(pick $need $margin)"; [ -z "$G" ] && { log "NO_GPU $name"; return; }
  log "start $name gpu=$G util=$U"; CUDA_VISIBLE_DEVICES=$G "$@" --gpu_util $U > logs/$name.log 2>&1; rc=$?; log "end $name rc=$rc"; [ $rc -eq 0 ] && echo ok > out/$name.done; }
run s06_solve_qwen3-8b 30 20 $PY solve05.py --model Qwen/Qwen3-8B --problems swap_set.jsonl --out out/s06_solve_qwen3-8b.jsonl
run s06_solve_qwen3-14b 50 20 $PY solve05.py --model Qwen/Qwen3-14B --problems swap_set.jsonl --out out/s06_solve_qwen3-14b.jsonl
run s06_solve_qwen3-8b-lora 32 20 $PY solve05.py --model Qwen/Qwen3-8B --lora out/lora_qwen3-8b --problems swap_set.jsonl --out out/s06_solve_qwen3-8b-lora.jsonl
run swap_gpt2-large 10 15 $PY recall05b.py --model openai-community/gpt2-large --max_len 1024 --problems swapped.jsonl --out out/swap_gpt2-large.jsonl
run swap_gpt2-medium 8 15 $PY recall05b.py --model openai-community/gpt2-medium --max_len 1024 --problems swapped.jsonl --out out/swap_gpt2-medium.jsonl
PAIRS=""; for b in qwen3-8b qwen3-14b qwen3-8b-lora; do PAIRS="$PAIRS --pair out/graded_$b.jsonl:out/j2_$b.jsonl"; done
run j2_exp05 38 12 $PY grade_multi.py --judge $J2 --tag j2 $PAIRS
PAIRS=""; for b in qwen3-8b qwen3-14b qwen3-8b-lora; do PAIRS="$PAIRS --pair out/s06_solve_$b.jsonl:out/s06_j2_$b.jsonl"; done
run j2_swaps 38 12 $PY grade_multi.py --judge $J2 --tag j2 --full $PAIRS
PAIRS=""; for b in qwen3-8b qwen3-14b qwen3-8b-lora; do PAIRS="$PAIRS --pair out/s06_j2_$b.jsonl:out/s06_$b.jsonl"; done
# J1 = Qwen3-32B (65 GB bf16): one GPU with 82 GB free if one appears within 15 min, else tensor-parallel over the two GPUs with the most free memory (>= 48 GB each; util = (max used + 42)/total).
tries=0; G1=""; while [ $tries -lt 2 ]; do r=$(nvidia-smi --query-gpu=index,memory.used,memory.total --format=csv,noheader,nounits | awk -F', ' '{f=($3-$2)/1024; if (f>=82) print f, $1, ($2/1024+72)/($3/1024)}' | sort -rn | head -1); [ -n "$r" ] && { G1=$(echo $r | cut -d' ' -f2); U1=$(echo $r | awk '{printf "%.3f", $3}'); break; }; tries=$((tries+1)); sleep 60; done
if [ -s out/j1_swaps.done ]; then log "skip j1_swaps"; elif [ -n "$G1" ]; then
  log "start j1_swaps single gpu=$G1 util=$U1"; CUDA_VISIBLE_DEVICES=$G1 $PY grade_multi.py --judge Qwen/Qwen3-32B --tag j1 --full $PAIRS --gpu_util $U1 > logs/j1_swaps.log 2>&1; rc=$?; log "end j1_swaps rc=$rc"; [ $rc -eq 0 ] && echo ok > out/j1_swaps.done
else
  for i in $(seq 1 240); do
    set -- $(nvidia-smi --query-gpu=index,memory.used,memory.total --format=csv,noheader,nounits | awk -F', ' '{f=($3-$2)/1024; if (f>=48) print f, $1, $2, $3}' | sort -rn | head -2 | awk '{print $2, $3, $4}')
    if [ $# -eq 6 ]; then GA=$1; UA=$2; TA=$3; GB=$4; UB=$5; U2=$(awk -v a=$UA -v b=$UB -v t=$TA 'BEGIN{m=(a>b?a:b); printf "%.3f", (m/1024+42)/(t/1024)}'); break; fi; sleep 60; done
  if [ -n "$GA" ]; then log "start j1_swaps tp2 gpus=$GA,$GB util=$U2"; CUDA_VISIBLE_DEVICES=$GA,$GB $PY grade_multi.py --judge Qwen/Qwen3-32B --tag j1 --full --tp 2 $PAIRS --gpu_util $U2 > logs/j1_swaps.log 2>&1; rc=$?; log "end j1_swaps rc=$rc"; [ $rc -eq 0 ] && echo ok > out/j1_swaps.done; else log NO_GPU_J1; fi
fi
log ALL_DONE06
