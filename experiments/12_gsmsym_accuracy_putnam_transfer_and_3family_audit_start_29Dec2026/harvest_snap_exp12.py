"""Stream-harvest completed 400-line JSONL outputs from skampere1, skampere2, and skampere3 for Experiment 12."""
import os
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_12A = os.path.join(HERE, "out", "arm12a")
OUT_12B = os.path.join(HERE, "out", "arm12b")
os.makedirs(OUT_12A, exist_ok=True)
os.makedirs(OUT_12B, exist_ok=True)

ARM12A_REQ = [
    ("qwen3-14b", None),          # already local from mercury1
    ("qwen3-32b-awq", None),      # already local from mercury1
    ("llama-3.1-8b-inst", "skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/gsmsym_gen_llama-3.1-8b-inst.jsonl"),
    ("qwen3-8b", "skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/gsmsym_gen_qwen3-8b.jsonl"),
    ("mistral-7b-inst-v0.2", "skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12a/gsmsym_gen_mistral-7b-inst-v0.2.jsonl"),
    ("deepseek-math-7b-inst", "skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12a/gsmsym_gen_deepseek-math-7b-inst.jsonl"),
]
Q8_NLL_REMOTE = "skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/gsmsym_nll_qwen3-8b.jsonl"

ARM12B_REQ = [
    ("gpt2-xl", "skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_gpt2-xl.jsonl"),
    ("pythia-6.9b", "skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_pythia-6.9b.jsonl"),
    ("qwen3-8b-base", "skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_qwen3-8b-base.jsonl"),
    ("deepseek-math-7b-inst", "skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_deepseek-math-7b-inst.jsonl"),
    ("llama-3.1-8b-inst", "skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/putnam_nll_llama-3.1-8b-inst.jsonl"),
    ("mistral-7b-inst-v0.2", "skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/putnam_nll_mistral-7b-inst-v0.2.jsonl"),
    ("qwen3-14b", "skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/putnam_nll_qwen3-14b.jsonl"),
]


def count_lines_local(path):
    if not os.path.exists(path):
        return 0
    with open(path) as fh:
        return sum(1 for line in fh if line.strip())


def remote_line_counts(host, glob_pat):
    cmd = ["ssh", host, f"wc -l {glob_pat} 2>/dev/null || true"]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    out = {}
    for ln in res.stdout.splitlines():
        parts = ln.strip().split()
        if len(parts) == 2 and parts[0].isdigit() and parts[1] != "total":
            out[parts[1]] = int(parts[0])
    return out


def pull_if_ready(remote_spec, local_path, rcounts):
    if count_lines_local(local_path) == 400:
        return True
    if remote_spec is None:
        return False
    host, rpath = remote_spec.split(":", 1)
    if rcounts.get(host, {}).get(rpath, 0) == 400:
        subprocess.run(["scp", remote_spec, local_path], check=True, timeout=60)
        if count_lines_local(local_path) == 400:
            print(f"[HARVESTED] {os.path.basename(local_path)} (400/400 lines)", flush=True)
            return True
    return False


def main():
    t0 = time.time()
    while True:
        rcounts = {
            "skampere1": remote_line_counts("skampere1", "/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/*.jsonl"),
            "skampere2": {
                **remote_line_counts("skampere2", "/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/*.jsonl"),
                **remote_line_counts("skampere2", "/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/*.jsonl"),
            },
            "skampere3": remote_line_counts("skampere3", "/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12a/*.jsonl"),
        }
        a_done = 0
        for short, rspec in ARM12A_REQ:
            lp = os.path.join(OUT_12A, f"gsmsym_gen_{short}.jsonl")
            if pull_if_ready(rspec, lp, rcounts):
                a_done += 1
        q8_nll_ok = pull_if_ready(Q8_NLL_REMOTE, os.path.join(OUT_12A, "gsmsym_nll_qwen3-8b.jsonl"), rcounts)

        b_done = 0
        for short, rspec in ARM12B_REQ:
            lp = os.path.join(OUT_12B, f"putnam_nll_{short}.jsonl")
            if pull_if_ready(rspec, lp, rcounts):
                b_done += 1

        print(f"[{int(time.time()-t0):4d}s] Arm12A={a_done}/6 (q8_nll={int(q8_nll_ok)}) | Arm12B={b_done}/7", flush=True)
        if a_done == 6 and q8_nll_ok and b_done == 7:
            print("ALL_SNAP_EXP12_FILES_HARVESTED_OK", flush=True)
            return
        time.sleep(35)


if __name__ == "__main__":
    main()
