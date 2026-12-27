"""Parallel, checkpointed re-run of corpus_overlap_check.py (same queries, same indexes, same summary).

The serial run (corpus_overlap_check.py) issues ~31,860 sequential Infini-gram count queries and writes
out/corpus_overlap.json only at the end. This wrapper imports the same functions and runs items in a small
thread pool (default 6 workers), checkpointing each finished item to out/corpus_overlap_parts/<gen>.json,
then assembles out/corpus_overlap.json with the identical summary code path.
"""
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_overlap_check as C  # noqa: E402

PARTS = os.path.join(HERE, "out", "corpus_overlap_parts")
WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 6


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
            resp = C.count(index, s)
            out.append({"kind": kind, "query": s, "number_bearing": bool(C.NUM.search(s)),
                        "count": resp.get("count"), "approx": resp.get("approx"), "error": resp.get("error"),
                        "tokens": resp.get("tokens")})
        item["per_index"][index] = out
    tmp = pp + ".tmp"
    with open(tmp, "w") as fh:
        json.dump(item, fh, ensure_ascii=False)
    os.replace(tmp, pp)
    print(r["gen"], "done", flush=True)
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
    res["run_note"] = (f"Computed by corpus_overlap_parallel.py with {WORKERS} threads; queries, indexes and summary "
                       "identical to corpus_overlap_check.py.")
    with open(C.OUT, "w") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
