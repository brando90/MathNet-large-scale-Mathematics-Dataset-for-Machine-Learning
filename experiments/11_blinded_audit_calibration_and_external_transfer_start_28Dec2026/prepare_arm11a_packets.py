"""Prepare strictly condition-blinded packets for Experiment 11 Arm 11A.

Outputs (inside this experiment folder):
- arm11a_ref_packets.jsonl: 45 original generator (question, reference) pairs for mathematical/physical validity audit.
- arm11a_blind_packets.jsonl: 272 shuffled, strictly blinded (question, generator_reference, model_response_full) packets
  with ALL condition/model/grader metadata stripped.
- arm11a_blind_key.json: private mapping from blind_id -> (run, id, gen, kind, S2, J2, finish) for post-adjudication unblinding.

Deterministic seed=42. Verifies zero metadata leakage into blind packets.
"""
import hashlib
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
E10 = os.path.join(HERE, "..", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")


def load_jsonl(path):
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    rng = random.Random(42)

    # 1. All 45 original generator references
    items10 = load_jsonl(os.path.join(E10, "exp10_items.jsonl"))
    origs = sorted([x for x in items10 if x["kind"] == "original"], key=lambda x: x["gen"])
    assert len(origs) == 45, len(origs)

    ref_packets = []
    for idx, x in enumerate(origs, 1):
        ref_packets.append({
            "ref_id": f"REF_{idx:02d}",
            "gen": x["gen"],
            "question": x["question"],
            "reference": str(x["reference"]),
        })
    ref_path = os.path.join(HERE, "arm11a_ref_packets.jsonl")
    with open(ref_path, "w") as fh:
        for r in ref_packets:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    # 2. Grade audit pool across Qwen3-8B (2048), Qwen3-14B (2048), Qwen3-8B (fallback4096)
    pool = []

    def add_primary(model_name, run_tag):
        gen_rows = load_jsonl(os.path.join(E10, "out", f"gen_{model_name}.jsonl"))
        s2_map = {r["id"]: r for r in load_jsonl(os.path.join(E10, "out", f"sympy_v2_{model_name}.jsonl"))}
        j2_map = {r["id"]: r for r in load_jsonl(os.path.join(E10, "out", f"j2phi4_{model_name}.jsonl"))}
        assert len(gen_rows) == 225
        unanimous_by_kind = {"original": [], "iso": [], "matched": []}
        added = 0
        for r in gen_rows:
            rid = r["id"]
            sv = s2_map[rid]["sympy_v2_ok"]
            jv = bool(j2_map[rid]["j2_ok"])
            rec = {
                "run": run_tag,
                "model": model_name,
                "id": rid,
                "gen": r["gen"],
                "kind": r["kind"],
                "finish": r.get("finish"),
                "S2": sv,
                "J2": jv,
                "HYB2_phi4": int(bool(sv)) if sv is not None else int(jv),
                "question": r["question"],
                "reference": str(r["reference"]),
                "response": r.get("response") or "",
            }
            if sv is None or bool(sv) != jv:
                rec["stratum"] = "s2_none" if sv is None else "s2_j2_disagree"
                pool.append(rec)
                added += 1
            else:
                unanimous_by_kind[r["kind"]].append(rec)
        return added, unanimous_by_kind

    n_8b, unan_8b = add_primary("qwen3-8b", "qwen3_8b_2048")
    n_14b, _ = add_primary("qwen3-14b", "qwen3_14b_2048")

    # Add 30 stratified unanimous control rows from qwen3-8b primary (10 ORIG, 10 ISO, 10 MATCHED)
    ctrl_added = 0
    for kind in ("original", "iso", "matched"):
        cands = sorted(unan_8b[kind], key=lambda x: x["id"])
        chosen = rng.sample(cands, 10)
        for rec in chosen:
            rec["stratum"] = f"unanimous_ctrl_{kind}"
            pool.append(rec)
            ctrl_added += 1

    # Add all S2=None rows of qwen3-8b fallback4096
    fb_gen = load_jsonl(os.path.join(E10, "out", "fallback4096", "gen_qwen3-8b.jsonl"))
    fb_s2 = {r["id"]: r for r in load_jsonl(os.path.join(E10, "out", "fallback4096", "sympy_v2_qwen3-8b.jsonl"))}
    assert len(fb_gen) == 225
    n_fb = 0
    for r in fb_gen:
        sv = fb_s2[r["id"]]["sympy_v2_ok"]
        if sv is None:
            pool.append({
                "run": "qwen3_8b_4096",
                "model": "qwen3-8b",
                "id": r["id"],
                "gen": r["gen"],
                "kind": r["kind"],
                "finish": r.get("finish"),
                "S2": None,
                "J2": None,
                "HYB2_phi4": None,
                "stratum": "fallback4096_s2_none",
                "question": r["question"],
                "reference": str(r["reference"]),
                "response": r.get("response") or "",
            })
            n_fb += 1

    assert n_8b == 84 and n_14b == 89 and ctrl_added == 30 and n_fb == 69, (n_8b, n_14b, ctrl_added, n_fb)
    assert len(pool) == 272, len(pool)

    # Shuffle with deterministic seed and assign blind IDs
    rng.shuffle(pool)
    blind_packets = []
    blind_key = {}
    FORBIDDEN_KEYS = {"id", "gen", "kind", "model", "run", "S2", "J2", "HYB2_phi4", "finish", "stratum"}
    for idx, rec in enumerate(pool, 1):
        bid = f"BLIND_{idx:04d}"
        pkt = {
            "blind_id": bid,
            "question": rec["question"],
            "generator_reference": rec["reference"],
            "model_response_full": rec["response"],
        }
        assert not (FORBIDDEN_KEYS & set(pkt.keys()))
        blind_packets.append(pkt)
        blind_key[bid] = {k: rec[k] for k in ("run", "model", "id", "gen", "kind", "finish", "S2", "J2", "HYB2_phi4", "stratum")}

    pkt_path = os.path.join(HERE, "arm11a_blind_packets.jsonl")
    key_path = os.path.join(HERE, "arm11a_blind_key.json")
    with open(pkt_path, "w") as fh:
        for p in blind_packets:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    with open(key_path, "w") as fh:
        json.dump({
            "seed": 42,
            "counts": {
                "qwen3_8b_2048_need_audit": n_8b,
                "qwen3_14b_2048_need_audit": n_14b,
                "qwen3_8b_2048_unanimous_ctrl": ctrl_added,
                "qwen3_8b_4096_s2_none": n_fb,
                "total": len(blind_packets),
            },
            "packets_sha256": sha256_file(pkt_path),
            "ref_packets_sha256": sha256_file(ref_path),
            "mapping": blind_key,
        }, fh, indent=2)

    print(f"Prepared {len(ref_packets)} ref packets and {len(blind_packets)} blind packets.")
    print(f"ref_packets sha256:   {sha256_file(ref_path)}")
    print(f"blind_packets sha256: {sha256_file(pkt_path)}")


if __name__ == "__main__":
    main()
