"""Deterministically freeze Experiment 12 input datasets BEFORE any model evaluation (seed=42).

1. arm12b_putnam_axiom_400.jsonl:
   - 100 Putnam-AXIOM_Variations_v4 originals (1938-2023: 85 year<=2019, 2 year==2020, 13 year>=2021)
   - 300 strictly string-distinct functional variations (3 per (year, id) template, seed=42)
2. arm12c_fresh_referr_packets.jsonl + arm12c_fresh_referr_key.json:
   - Identifies all scored rows on the 7 unanimous REF_ERROR generators in Exp 11A whose content_hash
     previously came from the 30-row unanimous_ctrl diagnostic stratum (5 unique content hashes),
     pairs them with 10 deterministic non-REF_ERROR decoy rows (seed=42) in a shuffled 15-packet
     strictly blinded batch so condition/stratum cannot be inferred, and strips all metadata.
"""
import argparse
import collections
import hashlib
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
E10 = os.path.join(ROOT, "experiments", "10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026")
E11 = os.path.join(ROOT, "experiments", "11_blinded_audit_calibration_and_external_transfer_start_28Dec2026")


def content_hash(q, ref, resp):
    h = hashlib.sha256()
    h.update(q.encode("utf-8"))
    h.update(b"\x00")
    h.update(str(ref).encode("utf-8"))
    h.update(b"\x00")
    h.update((resp or "").encode("utf-8"))
    return h.hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_jsonl(p):
    with open(p) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def build_putnam_400(putnam_dir):
    orig_list = json.load(open(os.path.join(putnam_dir, "original.json")))
    var_list = json.load(open(os.path.join(putnam_dir, "test.json")))

    orig_by_key = {}
    for r in orig_list:
        key = (int(r["year"]), str(r["id"]).strip())
        orig_by_key[key] = r
    assert len(orig_by_key) == 100

    vars_by_key = collections.defaultdict(list)
    for r in var_list:
        key = (int(r["year"]), str(r["id"]).strip())
        # Strictly exclude any variation whose problem string is identical to the original
        if r["problem"].strip() != orig_by_key[key]["problem"].strip():
            vars_by_key[key].append(r)

    rng = random.Random(42)
    rows = []
    for key in sorted(orig_by_key.keys()):
        yr, pid = key
        o = orig_by_key[key]
        era = "pre_pile_le2019" if yr <= 2019 else ("post_pile_ge2021" if yr >= 2021 else "boundary_2020")
        gen_id = f"putnam_{yr}_{pid}"
        rows.append({
            "id": f"{gen_id}#orig",
            "gen": gen_id,
            "year": yr,
            "problem_id": pid,
            "era": era,
            "kind": "original",
            "var_type": "original",
            "answer_type": o.get("answer_type", ""),
            "question": o["problem"].strip(),
            "reference": o["solution"].strip(),
        })
        cands = sorted(vars_by_key[key], key=lambda x: (int(x.get("variation", 0)), x["problem"][:40]))
        assert len(cands) >= 3, f"Template {key} has only {len(cands)} string-distinct variations"
        chosen = rng.sample(cands, 3)
        for k, v in enumerate(chosen):
            vnum = v.get("variation", k + 1)
            rows.append({
                "id": f"{gen_id}#var_{vnum}_{k}",
                "gen": gen_id,
                "year": yr,
                "problem_id": pid,
                "era": era,
                "kind": "variation",
                "var_type": str(v.get("type", "unknown")),
                "answer_type": v.get("answer_type", ""),
                "question": v["problem"].strip(),
                "reference": v["solution"].strip(),
            })

    assert len(rows) == 400
    out_p = os.path.join(HERE, "arm12b_putnam_axiom_400.jsonl")
    with open(out_p, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"[Arm 12B] Wrote {len(rows)} rows -> {out_p} (sha256={sha256_file(out_p)})")
    era_counts = collections.Counter(r["era"] for r in rows if r["kind"] == "original")
    vtype_counts = collections.Counter(r["var_type"] for r in rows if r["kind"] == "variation")
    print(f"  Original eras: {dict(era_counts)} | Variation types: {dict(vtype_counts)}")


def build_arm12c_fresh_packets():
    ref_pkts = {r["ref_id"]: r for r in load_jsonl(os.path.join(E11, "arm11a_ref_packets.jsonl"))}
    ra = {r["ref_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_ref_agy.jsonl"))}
    rc = {r["ref_id"]: r for r in load_jsonl(os.path.join(E11, "out", "arm11a_ref_codex.jsonl"))}
    unam_ref_err = {
        ref_pkts[rid]["gen"]
        for rid in ref_pkts
        if ra[rid]["status"] == "REF_ERROR" and rc[rid]["status"] == "REF_ERROR"
    }
    assert len(unam_ref_err) == 7

    pkts_init = load_jsonl(os.path.join(E11, "arm11a_blind_packets.jsonl"))
    key_init = json.load(open(os.path.join(E11, "arm11a_blind_key.json")))["mapping"]
    pkts_extra = load_jsonl(os.path.join(E11, "arm11a_extra_packets.jsonl"))

    non_ctrl_hashes = set()
    ctrl_by_hash = {}
    for p in pkts_init:
        ch = content_hash(p["question"], p["generator_reference"], p["model_response_full"])
        meta = key_init[p["blind_id"]]
        if meta["stratum"].startswith("unanimous_ctrl_"):
            ctrl_by_hash[ch] = (p, meta)
        else:
            non_ctrl_hashes.add(ch)
    for p in pkts_extra:
        ch = content_hash(p["question"], p["generator_reference"], p["model_response_full"])
        non_ctrl_hashes.add(ch)

    overlap_by_hash = {}
    decoy_pool = []
    for run_tag, gf in [
        ("qwen3_8b_2048", os.path.join(E10, "out", "gen_qwen3-8b.jsonl")),
        ("qwen3_14b_2048", os.path.join(E10, "out", "gen_qwen3-14b.jsonl")),
        ("qwen3_8b_4096", os.path.join(E10, "out", "fallback4096", "gen_qwen3-8b.jsonl")),
    ]:
        for r in load_jsonl(gf):
            ch = content_hash(r["question"], r["reference"], r.get("response") or "")
            if r["gen"] in unam_ref_err and ch not in non_ctrl_hashes:
                overlap_by_hash.setdefault(ch, {
                    "question": r["question"],
                    "generator_reference": str(r["reference"]),
                    "model_response_full": r.get("response") or "",
                    "occurrences": [],
                })["occurrences"].append({"run": run_tag, "id": r["id"], "gen": r["gen"], "kind": r["kind"]})
            elif r["gen"] not in unam_ref_err and ch not in non_ctrl_hashes and ch not in ctrl_by_hash:
                decoy_pool.append((ch, r, run_tag))

    print(f"[Arm 12C] Found {len(overlap_by_hash)} unique REF_ERROR hashes previously covered only by unanimous_ctrl")
    rng = random.Random(42)
    seen_decoy = {}
    for ch, r, rt in decoy_pool:
        seen_decoy.setdefault(ch, (r, rt))
    decoy_hashes = rng.sample(sorted(seen_decoy.keys()), 10)

    raw_items = []
    for ch, info in sorted(overlap_by_hash.items()):
        raw_items.append({
            "content_hash": ch,
            "role": "fresh_referr_nocontrol",
            "question": info["question"],
            "generator_reference": info["generator_reference"],
            "model_response_full": info["model_response_full"],
            "occurrences": info["occurrences"],
        })
    for ch in decoy_hashes:
        r, rt = seen_decoy[ch]
        raw_items.append({
            "content_hash": ch,
            "role": "blind_decoy_calibration",
            "question": r["question"],
            "generator_reference": str(r["reference"]),
            "model_response_full": r.get("response") or "",
            "occurrences": [{"run": rt, "id": r["id"], "gen": r["gen"], "kind": r["kind"]}],
        })

    rng.shuffle(raw_items)
    blind_packets = []
    key_map = {}
    for idx, item in enumerate(raw_items, start=1):
        bid = f"FRESH12C_{idx:04d}"
        blind_packets.append({
            "blind_id": bid,
            "question": item["question"],
            "generator_reference": item["generator_reference"],
            "model_response_full": item["model_response_full"],
        })
        key_map[bid] = {
            "content_hash": item["content_hash"],
            "role": item["role"],
            "occurrences": item["occurrences"],
        }

    pkt_p = os.path.join(HERE, "arm12c_fresh_referr_packets.jsonl")
    key_p = os.path.join(HERE, "arm12c_fresh_referr_key.json")
    with open(pkt_p, "w") as fh:
        for p in blind_packets:
            fh.write(json.dumps(p, ensure_ascii=False) + "\n")
    with open(key_p, "w") as fh:
        json.dump({"seed": 42, "n_packets": len(blind_packets), "mapping": key_map}, fh, indent=1, ensure_ascii=False)
    print(f"[Arm 12C] Wrote {len(blind_packets)} blind packets -> {pkt_p} (sha256={sha256_file(pkt_p)})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--putnam-dir",
        default=os.environ.get("PUTNAM_AXIOM_V4_DIR", os.path.expanduser("~/putnam-axiom/data/Putnam-AXIOM_Variations_v4")),
    )
    args = ap.parse_args()
    build_putnam_400(args.putnam_dir)
    build_arm12c_fresh_packets()
