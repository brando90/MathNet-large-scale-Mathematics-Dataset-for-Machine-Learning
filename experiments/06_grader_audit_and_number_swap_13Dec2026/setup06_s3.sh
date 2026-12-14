#!/bin/bash
# Study 06 setup + driver (one nohup job). Python, venv and HF cache in /dev/shm (the /lfs disk starves); code and outputs on /lfs.
W5=/lfs/skampere3/0/brando9/mathnet_exp05; W=/lfs/skampere3/0/brando9/mathnet_exp06; S=/dev/shm/brando9_mathnet06; mkdir -p $W/out $W/logs $S/hf; cd $W
SHA=$1; R=https://raw.githubusercontent.com/brando90/MathNet-large-scale-Mathematics-Dataset-for-Machine-Learning/$SHA/experiments/06_grader_audit_and_number_swap_13Dec2026
for f in PROTOCOL.md make_swap_set.py swap_set.jsonl swapped.jsonl solve05.py recall05b.py grade.py common.py grade_multi.py rulegrade.py analyze06.py analyze_c.py run06_s3.sh; do curl -sfL $R/$f -o $f || echo "FETCH FAIL $f"; done
sha256sum swap_set.jsonl > setup.log; echo "start $(date)" >> setup.log
unset PYTHONPATH PYTHONHOME PYTHONSTARTUP; export PYTHONNOUSERSITE=1
if [ ! -x $S/venv/bin/python ]; then
  cp -a /lfs/skampere3/0/brando9/.local/share/uv/python/cpython-3.12-linux-x86_64-gnu $S/py && cp -a $W5/venv $S/venv \
   && sed -i "s#^home = .*#home = $S/py/bin#" $S/venv/pyvenv.cfg && ln -sf $S/py/bin/python3.12 $S/venv/bin/python
fi
timeout 900 $S/venv/bin/python -c 'import vllm,torch,transformers,peft;print("versions",vllm.__version__,torch.__version__,transformers.__version__,peft.__version__, torch.cuda.is_available())' >> setup.log 2>&1 || echo "VENV_FAIL" >> setup.log
cp $W5/out/graded_qwen3-8b.jsonl $W5/out/graded_qwen3-14b.jsonl $W5/out/graded_qwen3-8b-lora.jsonl out/ 2>>setup.log
cp -r $W5/out/lora_qwen3-8b out/ 2>>setup.log
cp -r /lfs/skampere3/0/brando9/hf_cache/token $S/hf/ 2>/dev/null
export HF_HOME=$S/hf HF_HUB_ENABLE_HF_TRANSFER=1
$S/venv/bin/python - >> setup.log 2>&1 <<'PY'
from huggingface_hub import snapshot_download
for m in ['Qwen/Qwen3-8B', 'Qwen/Qwen3-14B', 'microsoft/phi-4', 'openai-community/gpt2-large', 'openai-community/gpt2-medium', 'Qwen/Qwen3-32B']:
    try: print('downloaded', m, snapshot_download(m, allow_patterns=['*.json', '*.safetensors', '*.txt', '*.model', '*.jinja', 'tokenizer*', 'merges*', 'vocab*']), flush=True)
    except Exception as e: print('DOWNLOAD_FAIL', m, repr(e)[:300], flush=True)
PY
echo "setup done $(date)" >> setup.log
bash run06_s3.sh > driver.out 2>&1; echo "driver exit $? $(date)" >> setup.log
