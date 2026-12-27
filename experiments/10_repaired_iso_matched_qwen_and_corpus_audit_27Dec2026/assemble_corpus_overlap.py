"""Assemble out/corpus_overlap.json from exhaustive and lightweight Infini-gram checkpoints, with scope."""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corpus_overlap_check as C  # noqa: E402

iso = [json.loads(l) for l in open(os.path.join(C.E09, "iso_dataset.jsonl"))]
assert len(iso) == 45
items = []
for r in iso:
    safe = r["gen"].replace("/", "__")
    pe = os.path.join(HERE, "out", "corpus_overlap_parts", safe + ".json")
    pl = os.path.join(HERE, "out", "corpus_overlap_fullq_parts", safe + ".json")
    if os.path.exists(pe):
        it = json.load(open(pe))
        it["coverage"] = "exhaustive_full_plus_sliding_w8_w12_w15"
    elif os.path.exists(pl):
        it = json.load(open(pl))
    else:
        raise SystemExit("missing " + r["gen"])
    items.append(it)

summ = {}
for index in C.INDEXES:
    full_hits, nb_hits, generic_hits = [], [], []
    n_exh = 0
    for it in items:
        rows = it["per_index"][index]
        exh = it["coverage"].startswith("exhaustive")
        n_exh += exh
        if any(x["kind"] == "full" and (x["count"] or 0) > 0 for x in rows):
            full_hits.append(it["gen"])
        if any(x["kind"] != "full" and x["number_bearing"] and (x["count"] or 0) > 0 for x in rows):
            nb_hits.append(it["gen"])
        if any(x["kind"] != "full" and not x["number_bearing"] and (x["count"] or 0) > 0 for x in rows):
            generic_hits.append(it["gen"])
    n_err = sum(1 for it in items for x in it["per_index"][index] if x.get("error"))
    n_missing = sum(1 for it in items for x in it["per_index"][index] if not isinstance(x.get("count"), int))
    n_full = sum(1 for it in items for x in it["per_index"][index] if x["kind"] == "full")
    n_full_valid = sum(1 for it in items for x in it["per_index"][index]
                       if x["kind"] == "full" and isinstance(x.get("count"), int))
    summ[index] = {"n_items": len(items),
                   "n_items_exhaustive_sliding_windows": n_exh,
                   "n_items_lightweight_full_plus_nb_w12_stride4": len(items) - n_exh,
                   "full_question_hits": full_hits,
                   "items_with_number_bearing_span_hit": nb_hits,
                   "items_with_generic_non_numeric_span_hit": generic_hits,
                   "n_query_errors": n_err,
                   "n_queries_missing_integer_count": n_missing,
                   "n_full_question_queries": n_full,
                   "n_full_question_valid_counts": n_full_valid}
res = {"api": C.API, "indexes": C.INDEXES, "items": items, "summary": summ,
       "scope": {
           "n_items": 45,
           "full_question_coverage": "45/45 originals, all 5 indexes",
           "exhaustive_sliding_window_coverage": f"{sum(i['coverage'].startswith('exhaustive') for i in items)}/45 originals (full question + every sliding 8-, 12- and 15-word span)",
           "lightweight_coverage": f"{sum(not i['coverage'].startswith('exhaustive') for i in items)}/45 originals: full question + number-bearing 12-word spans with stride 4",
           "note": ("The exhaustive urllib run stalled in TCP SYN-SENT with ~22k queries left (~90 min). Per steering, the remaining "
                    "generators were completed with full-question queries plus number-bearing 12-grams at stride 4 via curl. "
                    "Span-hit counts for lightweight items are therefore lower-coverage than for exhaustive items and are not "
                    "directly comparable; full-question results cover all 45."),
       }}
missing_total = sum(v["n_queries_missing_integer_count"] for v in summ.values())
if missing_total:
    raise SystemExit(f"{missing_total} queries lack an integer count; retry them (retry_corpus_nulls.py) before assembling")
res["scope"]["valid_count_check"] = (
    "Every saved query has an integer count. 34 records that had count=null and error=null "
    "(silent API failures, mostly in the lightweight checkpoints) were requeried with curl by retry_corpus_nulls.py; "
    "full-question counts are valid for 225/225 index-question pairs (45/45 originals on all 5 indexes).")
with open(C.OUT, "w") as fh:
    json.dump(res, fh, indent=1, ensure_ascii=False)
print(json.dumps(res["scope"], indent=1))
print(json.dumps(summ, indent=1))
