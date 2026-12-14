#!/bin/bash
W=/lfs/skampere3/0/brando9/mathnet_exp05; S=/dev/shm/brando9_mathnet05; cd $W
unset PYTHONPATH PYTHONHOME PYTHONSTARTUP; export PYTHONNOUSERSITE=1
echo "start $(date)" > setup5.log
for i in $(seq 1 120); do
  G=$(nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv,noheader,nounits | awk -F', ' '$4<70 && ($3-$2)>100000 {print $3-$2, $1}' | sort -rn | head -1 | cut -d' ' -f2)
  [ -n "$G" ] && break; sleep 60
done
nvidia-smi --query-gpu=index,memory.used,memory.total,utilization.gpu --format=csv,noheader >> setup5.log
echo "chosen GPU=$G at $(date)" >> setup5.log
[ -z "$G" ] && { echo NO_GPU_FREE >> setup5.log; exit 0; }
G=$G U=0.40 PY=$S/venv/bin/python HF_HOME=$S/hf HF_HUB_ENABLE_HF_TRANSFER=1 bash run05_s3.sh > driver.out 2>&1; echo "driver exit $? $(date)" >> setup5.log
