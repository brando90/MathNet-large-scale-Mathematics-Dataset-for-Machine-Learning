import json, os, collections
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E05 = os.path.join(REPO, "experiments/05_matched_recall_positive_control_start_13Dec2026/out")
E09 = os.path.dirname(__file__)

rows = []
for fn in ["graded_qwen3-8b.part00.jsonl", "graded_qwen3-8b.part01.jsonl"]:
    with open(os.path.join(E05, fn)) as fh:
        rows.extend(json.loads(l) for l in fh)

iso_rows = [json.loads(l) for l in open(os.path.join(E09, "iso_dataset.jsonl"))]

items = []
for r in rows:
    if r["kind"] == "original":
        items.append({"id": r["id"], "gen": r["gen"], "kind": "original", "question": r["question"], "reference": r["reference"], "in_gen_sub": True})
for r in iso_rows:
    items.append({"id": r["id"], "gen": r["gen"], "kind": "iso", "iso_type": r["iso_type"], "question": r["question"], "reference": r["reference"], "in_gen_sub": True})
m_cnt = collections.Counter()
for r in rows:
    if r["kind"] == "matched":
        m_cnt[r["gen"]] += 1
        items.append({"id": r["id"], "gen": r["gen"], "kind": "matched", "question": r["question"], "reference": r["reference"], "in_gen_sub": m_cnt[r["gen"]] <= 3})

out_p = os.path.join(E09, "exp09_items.jsonl")
with open(out_p, "w") as fh:
    for it in items:
        fh.write(json.dumps(it, ensure_ascii=False) + "\n")
print(f"Packed {len(items)} items (orig={sum(x['kind']=='original' for x in items)}, iso={sum(x['kind']=='iso' for x in items)}, matched={sum(x['kind']=='matched' for x in items)}, gen_sub={sum(x['in_gen_sub'] for x in items)})")
