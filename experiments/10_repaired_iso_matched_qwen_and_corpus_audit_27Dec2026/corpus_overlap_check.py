"""Exp 10 Arm C: corpus-overlap audit of the 45 MathNet original questions.

The Pile (Pythia training corpus): queried through the free public Infini-gram API
(https://api.infini-gram.io/), index v4_piletrain_llama (Pile-train, 383B Llama-2 tokens).
WebText (GPT-2's corpus) is not public; its open reproduction OpenWebText (Skylion007/openwebtext,
~8M documents) is scanned locally from the HuggingFace parquet files (see scan_openwebtext.py).
Other public Infini-gram indexes (Pile-val, RedPajama, Dolma-v1.7, C4-train) are queried as context.

For each original question we query:
  - the full question string,
  - every contiguous span of 8 words (word 8-grams), and the 12- and 15-word spans when available.
Each span is labeled number-bearing if it contains a numeric literal from the problem (a generic
phrase without the problem's numbers is weaker evidence than a span containing its numbers).
Raw responses are saved to out/corpus_overlap.json.
"""
import json
import os
import re
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
E09 = os.path.join(HERE, "..", "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026")
OUT = os.path.join(HERE, "out", "corpus_overlap.json")
API = "https://api.infini-gram.io/"
INDEXES = {
    "v4_piletrain_llama": "Pile-train (380B tokens; Pythia training corpus)",
    "v4_pileval_llama": "Pile-val (390M tokens)",
    "v4_rpj_llama_s4": "RedPajama (1.4T tokens)",
    "v4_dolma-v1_7_llama": "Dolma-v1.7 (2.6T tokens)",
    "v4_c4train_llama": "C4-train (200B tokens)",
}
NUM = re.compile(r"\d")


def count(index, query, retries=4):
    body = json.dumps({"index": index, "query_type": "count", "query": query}).encode()
    for a in range(retries):
        try:
            req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
            return json.loads(urllib.request.urlopen(req, timeout=60).read())
        except Exception as e:  # network hiccup
            err = str(e)
            time.sleep(2 * (a + 1))
    return {"error": err}


def spans(q, n):
    w = q.split()
    if len(w) < n:
        return []
    return [" ".join(w[i:i + n]) for i in range(len(w) - n + 1)]


def main():
    iso = [json.loads(l) for l in open(os.path.join(E09, "iso_dataset.jsonl"))]
    assert len(iso) == 45
    res = {"api": API, "indexes": INDEXES, "items": []}
    for r in iso:
        q = r["orig_question"]
        item = {"gen": r["gen"], "orig_question": q, "per_index": {}}
        queries = [("full", q)]
        for n in (8, 12, 15):
            for s in spans(q, n):
                queries.append((f"w{n}", s))
        for index in INDEXES:
            out = []
            for kind, s in queries:
                resp = count(index, s)
                out.append({"kind": kind, "query": s, "number_bearing": bool(NUM.search(s)),
                            "count": resp.get("count"), "approx": resp.get("approx"), "error": resp.get("error"),
                            "tokens": resp.get("tokens")})
            item["per_index"][index] = out
        res["items"].append(item)
        print(r["gen"], "done", flush=True)
    # summary
    summ = {}
    for index in INDEXES:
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
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=1, ensure_ascii=False)
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
