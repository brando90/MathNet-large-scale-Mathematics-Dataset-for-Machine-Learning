"""Lightweight completion of the Infini-gram audit for generators without an exhaustive checkpoint.

For each of the 45 originals that has no exhaustive checkpoint in out/corpus_overlap_parts/ (full question +
every sliding 8-, 12- and 15-word span, 5 indexes), query:
  - the full question string on all 5 indexes, and
  - number-bearing 12-word spans with stride 4 on all 5 indexes.
Results go to out/corpus_overlap_fullq_parts/<gen>.json. The exhaustive sliding-window coverage is therefore
partial (the generators with checkpoints), while full-question coverage is 45/45. Scope is recorded in
out/corpus_overlap.json by assemble_corpus_overlap.py.
HTTP is done with curl (--connect-timeout 5, --max-time 20) because urllib intermittently hung in SYN-SENT.
"""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_overlap_check as C  # noqa: E402

FULL = os.path.join(HERE, "out", "corpus_overlap_parts")
PART = os.path.join(HERE, "out", "corpus_overlap_fullq_parts")
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 4


def count(index, query, retries=3):
    body = json.dumps({"index": index, "query_type": "count", "query": query})
    err = None
    for a in range(retries):
        try:
            p = subprocess.run(["curl", "-s", "-S", "--connect-timeout", "5", "--max-time", "20", "-X", "POST", C.API,
                                "-H", "Content-Type: application/json", "--data-binary", "@-"],
                               input=body.encode(), capture_output=True, timeout=30)
            if p.returncode == 0 and p.stdout.strip():
                return json.loads(p.stdout)
            err = f"curl rc={p.returncode} {p.stderr.decode()[:200]}"
        except Exception as e:  # noqa: BLE001
            err = str(e)
        time.sleep(1 + a)
    return {"error": err}


def do_item(r):
    safe = r["gen"].replace("/", "__")
    pp = os.path.join(PART, safe + ".json")
    if os.path.exists(pp):
        return
    q = r["orig_question"]
    spans12 = C.spans(q, 12)[::4]
    queries = [("full", q)] + [("w12_stride4", s) for s in spans12 if C.NUM.search(s)]
    item = {"gen": r["gen"], "orig_question": q, "coverage": "full_question_plus_number_bearing_w12_stride4", "per_index": {}}
    for index in C.INDEXES:
        out = []
        for kind, s in queries:
            resp = count(index, s)
            out.append({"kind": kind, "query": s, "number_bearing": bool(C.NUM.search(s)),
                        "count": resp.get("count"), "approx": resp.get("approx"), "error": resp.get("error"),
                        "tokens": resp.get("tokens")})
        item["per_index"][index] = out
    tmp = pp + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(item, fh, ensure_ascii=False)
    os.replace(tmp, pp)
    print(r["gen"], "done (lightweight)", flush=True)


def main():
    os.makedirs(PART, exist_ok=True)
    iso = [json.loads(l) for l in open(os.path.join(C.E09, "iso_dataset.jsonl"))]
    assert len(iso) == 45
    todo = [r for r in iso if not os.path.exists(os.path.join(FULL, r["gen"].replace("/", "__") + ".json"))]
    print("lightweight items:", len(todo), flush=True)
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(do_item, todo))


if __name__ == "__main__":
    main()
