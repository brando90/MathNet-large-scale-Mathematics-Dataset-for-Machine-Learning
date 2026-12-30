"""Run only failed Study 12 likelihood panels on Linux, from a local model cache."""
import ctypes
import errno
import hashlib
import json
import os
from pathlib import Path
import runpy
import socket
import sys


def offline():
    # Set the filter before importing torch or creating worker threads.
    lib = ctypes.CDLL('libseccomp.so.2')
    lib.seccomp_init.restype = ctypes.c_void_p
    ctx = ctypes.c_void_p(lib.seccomp_init(0x7fff0000))  # SCMP_ACT_ALLOW
    if not ctx:
        raise RuntimeError('seccomp unavailable')
    for name in (b'socket', b'connect', b'sendto', b'sendmsg'):
        nr = lib.seccomp_syscall_resolve_name(name)
        if nr < 0 or lib.seccomp_rule_add(ctx, 0x50000 | errno.EPERM, nr, 0):
            raise RuntimeError(name)
    if lib.seccomp_load(ctx):
        raise RuntimeError('filter failed')
    for family in (socket.AF_INET, socket.AF_INET6):
        try:
            socket.socket(family)
        except PermissionError:
            continue
        raise RuntimeError('network enabled')
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
                      CUDA_VISIBLE_DEVICES='', TOKENIZERS_PARALLELISM='false')
    print('Network disabled, CPU float32', flush=True)


if __name__ == '__main__':
    name, destination = sys.argv[1:]
    gsm = name == 'qwen3-8b'
    data, digest = (('arm11c_gsmsymbolic_400.jsonl', '474635072ad904561a7d977f5197f6fc9d0cee5d53ea81b2251f342786873b51')
                    if gsm else ('arm12b_putnam_axiom_400.jsonl', 'e0d6ff68e99dc22d543139aa3ab4b63bcde6ee60135a552b182cc3dd55e4d6f4'))
    assert hashlib.sha256(Path(data).read_bytes()).hexdigest() == digest
    model = Path('models') / name
    if name == 'llama-3.1-8b-inst':
        model = Path(json.loads(Path('models_llama.json').read_text())[0][1])
    assert (model / 'config.json').is_file()
    role = 'pre_putnam21_ref' if name == 'pythia-6.9b' else 'post_2021_target'
    cfg = Path(destination) / (name + '.json')
    cfg.write_text(json.dumps([[name, str(model.resolve()), role]]))
    runner = 'run_arm12b_putnam_nll.py'
    sys.argv = [runner, '--data', data, '--out-dir', destination, '--device', 'cpu',
                '--dtype', 'float32', '--batch-size', '16', '--models-json', str(cfg),
                '--out-prefix', 'gsmsym_nll_' if gsm else 'putnam_nll_']
    offline()
    runpy.run_path(runner, run_name='__main__')
