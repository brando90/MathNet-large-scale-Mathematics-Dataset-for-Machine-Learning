"""Exp 10: SymPy v2 grading (CPU) of every gen_*.jsonl in out/, identical grader to Exp 09."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "08_multipart_sympy_verifier_26Dec2026"))
import sympy_grader_v2 as sg2

out_dir = os.path.join(HERE, "out")
for fn in sorted(os.listdir(out_dir)):
    if not (fn.startswith("gen_") and fn.endswith(".jsonl")):
        continue
    short = fn[4:-6]
    rows = [json.loads(l) for l in open(os.path.join(out_dir, fn))]
    n_def = 0
    with open(os.path.join(out_dir, f"sympy_v2_{short}.jsonl"), "w") as fh:
        for r in rows:
            v, mode, detail = sg2.sympy_grade_v2(r["gen"], r["question"], r["reference"], r.get("final"), strict=False)
            n_def += v is not None
            fh.write(json.dumps({"id": r["id"], "gen": r["gen"], "kind": r["kind"], "sympy_v2_ok": v,
                                 "sympy_v2_mode": mode, "sympy_v2_detail": str(detail)[:200]}, ensure_ascii=False) + "\n")
    print(short, len(rows), "rows, S2 defined", n_def)
