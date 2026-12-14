#!/bin/bash
# Study 05 addendum A1 driver (number-swapped originals; reference models).
W=/lfs/skampere3/0/brando9/mathnet_exp05; S=/dev/shm/brando9_mathnet05; cd $W
unset PYTHONPATH PYTHONHOME; export PYTHONNOUSERSITE=1 HF_HOME=$S/hf CUDA_HOME=/usr/local/cuda-12.8 PATH=/usr/local/cuda-12.8/bin:$PATH VLLM_USE_FLASHINFER_SAMPLER=0
PY=$S/venv/bin/python
log(){ echo "[$(date '+%F %T')] $*" | tee -a logs/driver.log; }
pick(){ local need=$1; for i in $(seq 1 240); do
    r=$(nvidia-smi --query-gpu=index,memory.used,memory.total --format=csv,noheader,nounits | awk -F', ' -v n=$need '{f=($3-$2)/1024; if (f>=n+20) print f, $1, ($2/1024+n)/($3/1024)}' | sort -rn | head -1)
    if [ -n "$r" ]; then echo "$r" | awk '{printf "%s %.3f\n", $2, $3}'; return; fi; sleep 60; done; }
run(){ local name=$1 need=$2; shift 2; if [ -s out/$name.done ]; then log "skip $name"; return; fi
  read G U <<< "$(pick $need)"; [ -z "$G" ] && { log "NO_GPU $name"; return; }
  log "start $name gpu=$G util=$U"; CUDA_VISIBLE_DEVICES=$G "$@" --gpu_util $U > logs/$name.log 2>&1; rc=$?; log "end $name rc=$rc"; [ $rc -eq 0 ] && echo ok > out/$name.done; }
run swap_qwen3-8b-base 30 $PY recall05b.py --model Qwen/Qwen3-8B-Base --problems swapped.jsonl --out out/swap_qwen3-8b-base.jsonl
run swap_qwen3-14b-base 45 $PY recall05b.py --model Qwen/Qwen3-14B-Base --problems swapped.jsonl --out out/swap_qwen3-14b-base.jsonl
run swap_qwen3-8b 30 $PY recall05b.py --model Qwen/Qwen3-8B --problems swapped.jsonl --out out/swap_qwen3-8b.jsonl
run swap_qwen3-8b-lora 32 $PY recall05b.py --model Qwen/Qwen3-8B --lora out/lora_qwen3-8b --problems swapped.jsonl --out out/swap_qwen3-8b-lora.jsonl
run swap_gpt2-xl 12 $PY recall05b.py --model openai-community/gpt2-xl --max_len 1024 --problems swapped.jsonl --out out/swap_gpt2-xl.jsonl
run swap_qwen3-0.6b-base 10 $PY recall05b.py --model Qwen/Qwen3-0.6B-Base --problems swapped.jsonl --out out/swap_qwen3-0.6b-base.jsonl
log ALL_DONE_A1
