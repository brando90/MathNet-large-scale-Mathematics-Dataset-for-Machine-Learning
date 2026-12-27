"""Retry Infini-gram records whose saved response had count=null and error=null (silent API failures).

Retries each such query with curl (connect timeout 5 s, max 20 s, up to 4 attempts) and writes the result
back into the checkpoint file, recording the retry. Then assemble_corpus_overlap.py is rerun.
"""
import glob
import json
import subprocess
import time

API = "https://api.infini-gram.io/"


def count(index, query, retries=4):
    body = json.dumps({"index": index, "query_type": "count", "query": query})
    last = None
    for a in range(retries):
        p = subprocess.run(["curl", "-s", "-S", "--connect-timeout", "5", "--max-time", "20", "-X", "POST", API,
                            "-H", "Content-Type: application/json", "--data-binary", "@-"],
                           input=body.encode(), capture_output=True, timeout=30)
        try:
            resp = json.loads(p.stdout)
        except Exception:  # noqa: BLE001
            resp = {"error": f"curl rc={p.returncode} {p.stdout[:100]!r}"}
        if isinstance(resp.get("count"), int):
            return resp
        last = resp
        time.sleep(1 + a)
    return last or {}


fixed = still = 0
for p in sorted(glob.glob("out/corpus_overlap_parts/*.json") + glob.glob("out/corpus_overlap_fullq_parts/*.json")):
    it = json.load(open(p))
    changed = False
    for idx, rows in it["per_index"].items():
        for x in rows:
            if x.get("count") is None:
                resp = count(idx, x["query"])
                if isinstance(resp.get("count"), int):
                    x.update({"count": resp["count"], "approx": resp.get("approx"), "tokens": resp.get("tokens"), "error": None,
                              "retry_note": "saved response had count=null and error=null; requeried with curl"})
                    fixed += 1
                else:
                    x["error"] = resp.get("error") or "count missing after retry"
                    still += 1
                changed = True
    if changed:
        json.dump(it, open(p, "w"), ensure_ascii=False)
print("fixed", fixed, "still_missing", still)
