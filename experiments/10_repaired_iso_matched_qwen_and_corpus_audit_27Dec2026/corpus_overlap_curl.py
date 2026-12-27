"""Resume corpus_overlap_parallel.py checkpoints using curl for the HTTP POST.

The urllib-based workers intermittently hang in TCP SYN-SENT to api.infini-gram.io on this box, while curl
to the same endpoint succeeds in < 1 s. Queries, indexes, per-item checkpoint format and the final summary
are identical to corpus_overlap_parallel.py / corpus_overlap_check.py; only the HTTP client differs.
Finished checkpoints in out/corpus_overlap_parts/ are reused unchanged.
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

PARTS = os.path.join(HERE, "out", "corpus_overlap_parts")
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 4


def count(index, query, retries=6):
    body = json.dumps({"index": index, "query_type": "count", "query": query})
    err = None
    for a in range(retries):
        try:
            p = subprocess.run(["curl", "-s", "-S", "--connect-timeout", "8", "--max-time", "40", "-X", "POST", C.API,
                                "-H", "Content-Type: application/json", "--data-binary", "@-"],
                               input=body.encode(), capture_output=True, timeout=60)
            if p.returncode == 0 and p.stdout.strip():
                return json.loads(p.stdout)
            err = f"curl rc={p.returncode} {p.stderr.decode()[:200]}"
        except Exception as e:  # noqa: BLE001
            err = str(e)
        time.sleep(2 * (a + 1))
    return {"error": err}


def do_item(r):
    safe = r["gen"].replace("/", "__")
    pp = os.path.join(PARTS, safe + ".json")
    if os.path.exists(pp):
        return json.load(open(pp))
    q = r["orig_question"]
    item = {"gen": r["gen"], "orig_question": q, "per_index": {}}
    queries = [("full", q)]
    for n in (8, 12, 15):
        for s in C.spans(q, n):
            queries.append((f"w{n}", s))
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
    print(r["gen"], "done (curl)", flush=True)
    return item


def main():
    os.makedirs(PARTS, exist_ok=True)
    iso = [json.loads(l) for l in open(os.path.join(C.E09, "iso_dataset.jsonl"))]
    assert len(iso) == 45
    with ThreadPoolExecutor(WORKERS) as ex:
        items = list(ex.map(do_item, iso))
    res = {"api": C.API, "indexes": C.INDEXES, "items": items}
    summ = {}
    for index in C.INDEXES:
        full_hits, nb_hits, generic_hits = [], [], []
        for it in res["items"]:
            rows = it["per_index"][index]
            if any(x["kind"] == "full" and (x["count"] or 0) > 0 for x in rows):
                full_hits.append(it["gen"])
            if any(x["kind"] != "full" and x["number_bearing"] and (x["count"] or 0) > 0 for x in rows):
                nb_hits.append(it["gen"])
            if any(x["kind"] != "full" and not x["number_bearing"] and (x["count"] or 0) > 0 for x in rows):
                generic_hits.append(it["gen"])
        n_err = sum(1 for it in res["items"] for x in it["per_index"][index] if x["error"])
        summ[index] = {"n_items": len(res["items"]), "full_question_hits": full_hits,
                       "items_with_number_bearing_span_hit": nb_hits,
                       "items_with_generic_non_numeric_span_hit": generic_hits, "n_query_errors": n_err}
    res["summary"] = summ
    res["run_note"] = ("Computed by corpus_overlap_parallel.py (urllib) with checkpoints, resumed by corpus_overlap_curl.py "
                       f"with {WORKERS} threads after the urllib workers stalled in TCP SYN-SENT; queries, indexes and summary "
                       "identical to corpus_overlap_check.py.")
    with open(C.OUT, "w") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
