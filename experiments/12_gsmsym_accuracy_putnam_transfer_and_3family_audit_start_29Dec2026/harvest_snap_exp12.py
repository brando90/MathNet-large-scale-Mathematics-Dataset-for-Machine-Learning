"""Stream-harvest completed 400-line JSONL outputs from skampere1, skampere2, and skampere3 for Experiment 12."""
import os
import tempfile
import json
import argparse
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_12A = os.path.join(HERE, "out", "arm12a")
OUT_12B = os.path.join(HERE, "out", "arm12b")
os.makedirs(OUT_12A, exist_ok=True)
os.makedirs(OUT_12B, exist_ok=True)

ARM12A_REQ = [
    ("qwen3-14b", []),          # already local from mercury1
    ("qwen3-32b-awq", []),      # already local from mercury1
    ("llama-3.1-8b-inst", ["skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/gsmsym_gen_llama-3.1-8b-inst.jsonl"]),
    ("qwen3-8b", ["skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/gsmsym_gen_qwen3-8b.jsonl"]),
    ("mistral-7b-inst-v0.2", ["skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12a/gsmsym_gen_mistral-7b-inst-v0.2.jsonl"]),
    ("deepseek-math-7b-inst", ["skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12a/gsmsym_gen_deepseek-math-7b-inst.jsonl"]),
]
Q8_NLL_REMOTES = ["skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/gsmsym_nll_qwen3-8b.jsonl"]

ARM12B_REQ = [
    ("gpt2-xl", ["skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_gpt2-xl.jsonl"]),
    ("pythia-6.9b", [
        "skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12b/putnam_nll_pythia-6.9b.jsonl",
        "skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_pythia-6.9b.jsonl",
    ]),
    ("qwen3-8b-base", [
        "skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12b/putnam_nll_qwen3-8b-base.jsonl",
        "skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_qwen3-8b-base.jsonl",
    ]),
    ("deepseek-math-7b-inst", [
        "skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12b/putnam_nll_deepseek-math-7b-inst.jsonl",
        "skampere1:/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/putnam_nll_deepseek-math-7b-inst.jsonl",
    ]),
    ("llama-3.1-8b-inst", ["skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/putnam_nll_llama-3.1-8b-inst.jsonl"]),
    ("mistral-7b-inst-v0.2", [
        "skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/putnam_nll_mistral-7b-inst-v0.2.jsonl",
        "skampere3:/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12b/putnam_nll_mistral-7b-inst-v0.2.jsonl",
    ]),
    ("qwen3-14b", ["skampere2:/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/putnam_nll_qwen3-14b.jsonl"]),
]


def count_lines_local(path):
    if not os.path.exists(path):
        return 0
    with open(path) as fh:
        return sum(1 for line in fh if line.strip())


def remote_line_counts(host, glob_pat):
    cmd = ["ssh", host, f"wc -l {glob_pat} 2>/dev/null || true"]
    try:
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=True)
    except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as exc:
        print(f"{host} unavailable ({type(exc).__name__})", flush=True)
        return {}
    out = {}
    for ln in res.stdout.splitlines():
        parts = ln.strip().split()
        if len(parts) == 2 and parts[0].isdigit() and parts[1] != "total":
            out[parts[1]] = int(parts[0])
    return out


def pull_if_ready(remote_specs, local_path, rcounts):
    if count_lines_local(local_path) == 400:
        return True
    for rspec in remote_specs:
        host, rpath = rspec.split(":", 1)
        if rcounts.get(host, {}).get(rpath, 0) == 400:
            with tempfile.TemporaryDirectory(dir=os.path.dirname(local_path)) as tmp:
                candidate = os.path.join(tmp, "candidate")
                subprocess.run(["scp", rspec, candidate], check=True, timeout=60)
                with open(candidate) as stream:
                    rows = [json.loads(line) for line in stream]
                if len(rows) != 400 or len({r["id"] for r in rows}) != 400:
                    raise ValueError(rspec)
                if "nll_" in local_path:
                    from analyze12 import check_panel
                    model = os.path.basename(local_path).split("_nll_")[1][:-6]
                    check_panel(rows, model, gsm="gsmsym" in os.path.basename(local_path), parity=True)
                os.replace(candidate, local_path)
            if count_lines_local(local_path) == 400:
                print(f"[HARVESTED] {os.path.basename(local_path)} from {host} (400/400 lines)", flush=True)
                return True
    return False


def recover(remote_dir):
    """One polling pass over the amended outputs. Never download a partial panel."""
    ready = 0
    for host, models in {
        "skampere2": ("qwen3-8b", "llama-3.1-8b-inst", "qwen3-14b"),
        "skampere3": ("deepseek-math-7b-inst", "pythia-6.9b", "qwen3-8b-base", "mistral-7b-inst-v0.2"),
    }.items():
        counts = {host: remote_line_counts(host, remote_dir + "/*.jsonl")}
        for model in models:
            gsm = model == "qwen3-8b"
            name = ("gsmsym" if gsm else "putnam") + "_nll_" + model + ".jsonl"
            local = os.path.join(OUT_12A if gsm else OUT_12B, name)
            ready += pull_if_ready([f"{host}:{remote_dir}/{name}"], local, counts)
    print(f"Recovery panels available: {ready}/7")
    return ready == 7


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recovery-dir", help="Absolute path on both source nodes")
    args = parser.parse_args()
    if args.recovery_dir:
        import re
        if not re.fullmatch(r"/[a-zA-Z0-9_./-]+", args.recovery_dir):
            parser.error("Invalid recovery path")
        raise SystemExit(0 if recover(args.recovery_dir) else 1)
    t0 = time.time()
    while True:
        rcounts = {
            "skampere1": remote_line_counts("skampere1", "/lfs/skampere1/0/brando9/mathnet_exp12_sk1/out_12b/*.jsonl"),
            "skampere2": {
                **remote_line_counts("skampere2", "/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12a/*.jsonl"),
                **remote_line_counts("skampere2", "/lfs/skampere2/0/brando9/mathnet_exp12_work/out_12b/*.jsonl"),
            },
            "skampere3": {
                **remote_line_counts("skampere3", "/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12a/*.jsonl"),
                **remote_line_counts("skampere3", "/lfs/skampere3/0/brando9/mathnet_exp12_sk3/out_12b/*.jsonl"),
            },
        }
        a_done = 0
        for short, rspecs in ARM12A_REQ:
            lp = os.path.join(OUT_12A, f"gsmsym_gen_{short}.jsonl")
            if pull_if_ready(rspecs, lp, rcounts):
                a_done += 1
        q8_nll_ok = pull_if_ready(Q8_NLL_REMOTES, os.path.join(OUT_12A, "gsmsym_nll_qwen3-8b.jsonl"), rcounts)

        b_done = 0
        for short, rspecs in ARM12B_REQ:
            lp = os.path.join(OUT_12B, f"putnam_nll_{short}.jsonl")
            if pull_if_ready(rspecs, lp, rcounts):
                b_done += 1

        print(f"[{int(time.time()-t0):4d}s] Arm12A={a_done}/6 (q8_nll={int(q8_nll_ok)}) | Arm12B={b_done}/7", flush=True)
        if a_done == 6 and q8_nll_ok and b_done == 7:
            print("ALL_SNAP_EXP12_FILES_HARVESTED_OK", flush=True)
            return
        time.sleep(35)


if __name__ == "__main__":
    main()
