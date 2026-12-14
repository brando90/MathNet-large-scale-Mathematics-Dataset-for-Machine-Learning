#!/bin/bash
# Study 06 amendment A1 driver (J2 rerun: the 8-token cap truncated 15% of phi-4 verdicts). vLLM counts other processes' memory against gpu_memory_utilization, so each step picks the GPU with the most free memory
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
PAIRS=""; for b in qwen3-8b qwen3-14b qwen3-8b-lora; do PAIRS="$PAIRS --pair out/graded_$b.jsonl:out/j2b_$b.jsonl"; done
run j2b_exp05 38 12 $PY grade_multi.py --judge $J2 --tag j2 --max_tokens 512 $PAIRS
PAIRS=""; for b in qwen3-8b qwen3-14b qwen3-8b-lora; do PAIRS="$PAIRS --pair out/s06_solve_$b.jsonl:out/s06_j2b_$b.jsonl"; done
run j2b_swaps 38 12 $PY grade_multi.py --judge $J2 --tag j2 --max_tokens 512 $PAIRS
log ALL_DONE06B
