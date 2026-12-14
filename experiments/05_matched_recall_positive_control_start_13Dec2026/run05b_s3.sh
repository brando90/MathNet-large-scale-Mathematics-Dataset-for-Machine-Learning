#!/bin/bash
# Study 05 remainder (22:30 PT): Qwen3-14B answers and Qwen3-32B grading. vLLM counts other processes' memory against
# gpu_memory_utilization, so each step picks the GPU with the most free memory and sets the fraction to (used + need)/total.
W=/lfs/skampere3/0/brando9/mathnet_exp05; S=/dev/shm/brando9_mathnet05; cd $W
unset PYTHONPATH PYTHONHOME; export PYTHONNOUSERSITE=1 HF_HOME=$S/hf CUDA_HOME=/usr/local/cuda-12.8 PATH=/usr/local/cuda-12.8/bin:$PATH VLLM_USE_FLASHINFER_SAMPLER=0
PY=$S/venv/bin/python
log(){ echo "[$(date '+%F %T')] $*" | tee -a logs/driver.log; }
pick(){ # $1 = GB needed; waits until a GPU has need+20 GB free; echoes "gpu util"
  local need=$1
  for i in $(seq 1 240); do
    r=$(nvidia-smi --query-gpu=index,memory.used,memory.total --format=csv,noheader,nounits | awk -F', ' -v n=$need '{f=($3-$2)/1024; if (f>=n+20) print f, $1, ($2/1024+n)/($3/1024)}' | sort -rn | head -1)
    if [ -n "$r" ]; then echo "$r" | awk '{printf "%s %.3f\n", $2, $3}'; return; fi; sleep 60
  done
}
run(){ local name=$1 need=$2; shift 2; if [ -s out/$name.done ]; then log "skip $name"; return; fi
  read G U <<< "$(pick $need)"; [ -z "$G" ] && { log "NO_GPU $name"; return; }
  log "start $name gpu=$G util=$U"; CUDA_VISIBLE_DEVICES=$G "$@" --gpu_util $U > logs/$name.log 2>&1; rc=$?; log "end $name rc=$rc"; [ $rc -eq 0 ] && echo ok > out/$name.done; }
run solve_qwen3-14b 50 $PY solve05.py --model Qwen/Qwen3-14B --problems matched.jsonl --out out/solve_qwen3-14b.jsonl
for b in qwen3-8b qwen3-14b qwen3-8b-lora; do [ -s out/solve_$b.jsonl ] && run grade_$b 82 $PY grade.py --judge Qwen/Qwen3-32B --inp out/solve_$b.jsonl --out out/graded_$b.jsonl; done
log ALL_DONE_B
