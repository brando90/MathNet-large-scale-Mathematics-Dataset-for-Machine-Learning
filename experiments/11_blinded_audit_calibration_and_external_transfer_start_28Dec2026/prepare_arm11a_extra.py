"""Prepare strictly condition-blinded completion packets for Arm 11A QA fixes (C2 & C3).

Closes BOTH gaps identified by dual-family QA:
1. Audits 100% of remaining unaudited rows across the 7 unanimous REF_ERROR generators
   for qwen3-8b (2048), qwen3-14b (2048), and qwen3-8b (4096).
2. Audits 100% of changed S2=False rows in qwen3-8b (4096) that differ from qwen3-8b (2048).

Deduplicates strictly by exact SHA-256 of (question, generator_reference, model_response_full)
against already-audited packets in arm11a_blind_packets.jsonl so identical responses share
one deterministic blind grade across runs.
"""
import hashlib
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
E10 = os.path.join(HERE, "..", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")
OUT = os.path.join(HERE, "out")


def load_jsonl(p):
    with open(p) as fh:
        return [json.loads(l) for l in fh if l.strip()]


def content_hash(q, ref, resp):
    h = hashlib.sha256()
    h.update(q.encode("utf-8"))
    h.update(b"\x00")
    h.update(str(ref).encode("utf-8"))
    h.update(b"\x00")
    h.update((resp or "").encode("utf-8"))
    return h.hexdigest()


def main():
    # Identify 7 unanimous REF_ERROR generators
    ref_agy = {r["ref_id"]: r["status"] for r in load_jsonl(os.path.join(OUT, "arm11a_ref_agy.jsonl"))}
    ref_cdx = {r["ref_id"]: r["status"] for r in load_jsonl(os.path.join(OUT, "arm11a_ref_codex.jsonl"))}
    ref_pkts = load_jsonl(os.path.join(HERE, "arm11a_ref_packets.jsonl"))
    unam_ref_err = {r["gen"] for r in ref_pkts if ref_agy[r["ref_id"]] == "REF_ERROR" and ref_cdx[r["ref_id"]] == "REF_ERROR"}
    assert len(unam_ref_err) == 7, unam_ref_err

    # Existing content hashes already graded in the initial 272 packets
    existing_pkts = load_jsonl(os.path.join(HERE, "arm11a_blind_packets.jsonl"))
    existing_hashes = {content_hash(p["question"], p["generator_reference"], p["model_response_full"]): p["blind_id"] for p in existing_pkts}

    g2048 = {r["id"]: r for r in load_jsonl(os.path.join(E10, "out", "gen_qwen3-8b.jsonl"))}

    runs = [
        ("qwen3_8b_2048", os.path.join(E10, "out", "gen_qwen3-8b.jsonl"), os.path.join(E10, "out", "sympy_v2_qwen3-8b.jsonl")),
        ("qwen3_14b_2048", os.path.join(E10, "out", "gen_qwen3-14b.jsonl"), os.path.join(E10, "out", "sympy_v2_qwen3-14b.jsonl")),
        ("qwen3_8b_4096", os.path.join(E10, "out", "fallback4096", "gen_qwen3-8b.jsonl"), os.path.join(E10, "out", "fallback4096", "sympy_v2_qwen3-8b.jsonl")),
    ]

    needed_by_hash = {}
    needed_rows = []
    for rtag, gfn, sfn in runs:
        grows = load_jsonl(gfn)
        smap = {r["id"]: r["sympy_v2_ok"] for r in load_jsonl(sfn)}
        for r in grows:
            ch = content_hash(r["question"], r["reference"], r.get("response") or "")
            if ch in existing_hashes:
                continue
            reason = None
            if r["gen"] in unam_ref_err:
                reason = "unam_ref_error_completion"
            elif rtag == "qwen3_8b_4096" and smap[r["id"]] is False and (r.get("response") or "") != (g2048[r["id"]].get("response") or ""):
                reason = "fallback4096_changed_s2_false"
            if reason:
                needed_rows.append((rtag, r["id"], reason, ch))
                if ch not in needed_by_hash:
                    needed_by_hash[ch] = {
                        "content_hash": ch,
                        "question": r["question"],
                        "generator_reference": str(r["reference"]),
                        "model_response_full": r.get("response") or "",
                        "sources": [],
                    }
                needed_by_hash[ch]["sources"].append({"run": rtag, "id": r["id"], "gen": r["gen"], "kind": r["kind"], "reason": reason})

    unique_list = list(needed_by_hash.values())
    rng = random.Random(101)
    rng.shuffle(unique_list)

    pkts = []
    key = {}
    for idx, item in enumerate(unique_list, 1):
        bid = f"EXTRA_{idx:03d}"
        pkts.append({
            "blind_id": bid,
            "question": item["question"],
            "generator_reference": item["generator_reference"],
            "model_response_full": item["model_response_full"],
        })
        key[bid] = {"content_hash": item["content_hash"], "sources": item["sources"]}

    pkt_path = os.path.join(HERE, "arm11a_extra_packets.jsonl")
    key_path = os.path.join(HERE, "arm11a_extra_key.json")
    with open(pkt_path, "w") as fh:
        for p in pkts:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    with open(key_path, "w") as fh:
        json.dump({"seed": 101, "n_unique_packets": len(pkts), "n_row_instances": len(needed_rows), "mapping": key}, fh, indent=2)
    print(f"Prepared {len(pkts)} unique extra blind packets covering {len(needed_rows)} row instances.")


if __name__ == "__main__":
    main()
