"""Pack Exp 10 items: ORIG 45 + ISO_v2 45 + MATCHED 135 (the same 3 matched items per generator
that Exp 09 used for the non-Qwen models, exp09_items.jsonl in_gen_sub) = 225 items.
Also writes the 45 Exp 09 ISO items (kind iso_v1) for the NLL scoring-identity check."""
import collections
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
E09 = os.path.join(HERE, "..", "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026")

items09 = [json.loads(l) for l in open(os.path.join(E09, "exp09_items.jsonl"))]
v2 = {r["gen"]: r for r in (json.loads(l) for l in open(os.path.join(HERE, "iso_dataset_v2.jsonl")))}

out = []
for r in items09:
    if r["kind"] == "original":
        out.append({"id": r["id"], "gen": r["gen"], "kind": "original", "question": r["question"], "reference": r["reference"]})
for r in items09:
    if r["kind"] == "original":
        x = v2[r["gen"]]
        out.append({"id": x["id"], "gen": r["gen"], "kind": "iso", "iso_type": x["iso_type"], "repair": x["repair"],
                    "question": x["question"], "reference": x["reference"]})
for r in items09:
    if r["kind"] == "matched" and r["in_gen_sub"]:
        out.append({"id": r["id"], "gen": r["gen"], "kind": "matched", "question": r["question"], "reference": r["reference"]})

c = collections.Counter(r["kind"] for r in out)
assert c == {"original": 45, "iso": 45, "matched": 135}, c
with open(os.path.join(HERE, "exp10_items.jsonl"), "w") as fh:
    for r in out:
        fh.write(json.dumps(r, ensure_ascii=False) + "\n")

with open(os.path.join(HERE, "exp09_iso_items_for_nll_check.jsonl"), "w") as fh:
    n = 0
    for r in items09:
        if r["kind"] == "iso":
            fh.write(json.dumps({"id": r["id"], "gen": r["gen"], "kind": "iso_v1", "iso_type": r.get("iso_type"),
                                 "question": r["question"], "reference": r["reference"]}, ensure_ascii=False) + "\n")
            n += 1
assert n == 45
print("packed", dict(c), "and", n, "Exp 09 ISO items for NLL check")
