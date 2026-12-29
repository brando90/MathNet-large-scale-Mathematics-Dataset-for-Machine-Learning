"""Prepare frozen splits for Experiment 11 Arm 11B (Controlled-Exposure Dose-Response Calibration).

From Exp 10's 45 originals and 135 matched items (3 matched items per generator):
- ORIG (45 items): the 45 MathNet original instances (carries real E=0 naturalness confound).
- ORIG_fresh (45 items): 1 matched regeneration per generator sampled deterministically (seed=42)
  to serve as a ZERO-CONFOUND synthetic original.
- MATCHED_eval (90 items): the remaining 2 matched regenerations per generator (disjoint from ORIG_fresh,
  used identically as the evaluation control for BOTH ORIG and ORIG_fresh).

Outputs: arm11b_splits.json (and JSONL files).
"""
import collections
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
E10 = os.path.join(HERE, "..", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")


def load_jsonl(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def main():
    rng = random.Random(42)
    items = load_jsonl(os.path.join(E10, "exp10_items.jsonl"))
    origs = sorted([x for x in items if x["kind"] == "original"], key=lambda x: x["gen"])
    matched_by_gen = collections.defaultdict(list)
    for x in items:
        if x["kind"] == "matched":
            matched_by_gen[x["gen"]].append(x)

    assert len(origs) == 45
    orig_fresh = []
    matched_eval = []
    for o in origs:
        g = o["gen"]
        m_list = sorted(matched_by_gen[g], key=lambda x: x["id"])
        assert len(m_list) == 3, (g, len(m_list))
        idx = rng.randrange(3)
        chosen = dict(m_list[idx])
        chosen["arm11b_role"] = "orig_fresh"
        orig_fresh.append(chosen)
        for j, m in enumerate(m_list):
            if j != idx:
                mc = dict(m)
                mc["arm11b_role"] = "matched_eval"
                matched_eval.append(mc)

    assert len(orig_fresh) == 45 and len(matched_eval) == 90
    assert not ({x["id"] for x in orig_fresh} & {x["id"] for x in matched_eval})

    out = {
        "seed": 42,
        "n_orig": len(origs),
        "n_orig_fresh": len(orig_fresh),
        "n_matched_eval": len(matched_eval),
        "orig": origs,
        "orig_fresh": orig_fresh,
        "matched_eval": matched_eval,
    }
    with open(os.path.join(HERE, "arm11b_splits.json"), "w") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    print(f"Prepared Arm 11B splits: ORIG={len(origs)}, ORIG_fresh={len(orig_fresh)}, MATCHED_eval={len(matched_eval)}")


if __name__ == "__main__":
    main()
