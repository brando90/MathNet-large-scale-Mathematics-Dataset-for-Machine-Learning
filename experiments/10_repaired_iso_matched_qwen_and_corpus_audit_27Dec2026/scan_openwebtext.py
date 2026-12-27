"""Scan OpenWebText (open reproduction of GPT-2's WebText) for the 45 MathNet original questions.

Reads the parquet shards of Skylion007/openwebtext downloaded from HuggingFace, normalizes whitespace,
and searches for (a) the full normalized question and (b) every contiguous 8-word span of each question.
Matching is case-sensitive on whitespace-normalized text, plus a lowercase variant.
Writes out/openwebtext_scan.json.
"""
import glob
import json
import os
import re
import sys
import pyarrow.parquet as pq
import ahocorasick

HERE = os.path.dirname(os.path.abspath(__file__))
E09 = os.path.join(HERE, "..", "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026")
SHARDS = sys.argv[1] if len(sys.argv) > 1 else "/workspace/owt_scan"
OUT = os.path.join(HERE, "out", "openwebtext_scan.json")
WS = re.compile(r"\s+")


def norm(s):
    return WS.sub(" ", s).strip()


def main():
    iso = [json.loads(l) for l in open(os.path.join(E09, "iso_dataset.jsonl"))]
    probes = []  # (gen, kind, text, number_bearing)
    for r in iso:
        q = norm(r["orig_question"])
        probes.append((r["gen"], "full", q))
        w = q.split(" ")
        for i in range(max(0, len(w) - 7)):
            probes.append((r["gen"], "w8", " ".join(w[i:i + 8])))
    hits = {r["gen"]: {"full": 0, "full_lower": 0, "w8": {}, "w8_lower": {}} for r in iso}
    def build(lower):
        A = ahocorasick.Automaton()
        tmp = {}
        for gen, kind, p in probes:
            key = p.lower() if lower else p
            tmp.setdefault(key, []).append((gen, kind))
        for k, v in tmp.items():
            A.add_word(k, (k, v))
        A.make_automaton()
        return A
    A = build(False)
    AL = build(True)
    files = sorted(glob.glob(os.path.join(SHARDS, "*.parquet")))
    n_docs = 0
    n_chars = 0
    for fi, f in enumerate(files):
        t = pq.read_table(f, columns=["text"])
        for doc in t.column("text").to_pylist():
            n_docs += 1
            d = norm(doc)
            n_chars += len(d)
            dl = d.lower()
            seen = set()
            for _, (p, owners) in A.iter(d):
                if p in seen:
                    continue
                seen.add(p)
                for gen, kind in owners:
                    if kind == "full":
                        hits[gen]["full"] += 1
                    else:
                        hits[gen]["w8"][p] = hits[gen]["w8"].get(p, 0) + 1
            seen = set()
            for _, (pl, owners) in AL.iter(dl):
                if pl in seen:
                    continue
                seen.add(pl)
                for gen, kind in owners:
                    if kind == "full":
                        hits[gen]["full_lower"] += 1
                    else:
                        hits[gen]["w8_lower"][pl] = hits[gen]["w8_lower"].get(pl, 0) + 1
        print(f"shard {fi+1}/{len(files)} docs {n_docs}", flush=True)
    res = {"corpus": "OpenWebText (Skylion007/openwebtext, HuggingFace parquet)", "n_shards": len(files),
           "n_docs": n_docs, "n_chars": n_chars, "hits": hits}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, ensure_ascii=False)
    print("done", n_docs)


if __name__ == "__main__":
    main()
