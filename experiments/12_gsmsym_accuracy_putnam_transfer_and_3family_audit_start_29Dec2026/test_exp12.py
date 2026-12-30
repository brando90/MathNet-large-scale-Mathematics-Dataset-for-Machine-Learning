"""Deterministic unit test suite (`pytest`) for MathNet Experiment 12 & Paper Verification."""
from fractions import Fraction
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
E11 = os.path.join(ROOT, "experiments", "11_blinded_audit_calibration_and_external_transfer_start_28Dec2026")
sys.path.insert(0, HERE)

from analyze12 import cluster_ols_focal, fleiss_kappa, holm_bonferroni, signflip_perm_pval  # noqa: E402
from run_arm12a_gsmsymbolic_acc import extract_gold_number, extract_pred_numbers, is_equiv  # noqa: E402


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def test_frozen_prereg_sha256_locks():
    """Verify all frozen pre-registered input files match PREREG.md SHA-256 locks."""
    expected = {
        os.path.join(E11, "arm11c_gsmsymbolic_400.jsonl"): "474635072ad904561a7d977f5197f6fc9d0cee5d53ea81b2251f342786873b51",
        os.path.join(HERE, "arm12b_putnam_axiom_400.jsonl"): "e0d6ff68e99dc22d543139aa3ab4b63bcde6ee60135a552b182cc3dd55e4d6f4",
        os.path.join(E11, "arm11a_ref_packets.jsonl"): "9aa9dda9a063f42b4d3b436eae22d41c4d38acd49cedec0b2bd295e8311eddd2",
        os.path.join(E11, "arm11a_blind_packets.jsonl"): "acb77885215a8c296a0a83ca2cd38a396a04ca7cb6f4b220eb3ea3997b219d3c",
        os.path.join(E11, "arm11a_extra_packets.jsonl"): "fdf5bd122ff87ad54644f1ce089c674cc1ddcbac87b73a276331e04de8b42110",
        os.path.join(HERE, "arm12c_fresh_referr_packets.jsonl"): "e816666dbbbeb9a2a1bb094c35bb628a09fb9b493156f673c5007db8248519b7",
    }
    for path, digest in expected.items():
        assert os.path.exists(path), f"Missing frozen input: {path}"
        assert sha256_file(path) == digest, f"SHA-256 drift on {path}"


def test_putnam_400_strict_string_distinctness_and_eras():
    rows = [json.loads(l) for l in open(os.path.join(HERE, "arm12b_putnam_axiom_400.jsonl")) if l.strip()]
    assert len(rows) == 400
    origs = {r["gen"]: r for r in rows if r["kind"] == "original"}
    vars_ = [r for r in rows if r["kind"] == "variation"]
    assert len(origs) == 100 and len(vars_) == 300
    assert sum(1 for r in origs.values() if r["era"] == "pre_pile_le2019") == 85
    assert sum(1 for r in origs.values() if r["era"] == "boundary_2020") == 2
    assert sum(1 for r in origs.values() if r["era"] == "post_pile_ge2021") == 13
    for v in vars_:
        assert v["question"].strip() != origs[v["gen"]]["question"].strip(), f"Identical string in {v['id']}"


def test_gsm_numeric_parser_and_negative_controls():
    assert extract_gold_number("Work...\n#### 694") == Fraction(694, 1)
    assert is_equiv(extract_pred_numbers("Total = $1,250.50\n#### $1,250.50")[1], Fraction(2501, 2))
    assert is_equiv(extract_pred_numbers("We obtain \\boxed{\\dfrac{15}{3}}.")[1], Fraction(5, 1))
    assert is_equiv(extract_pred_numbers("<think>#### 999</think>\nStep 1: 2+2=4\n#### 4")[1], Fraction(4, 1))
    assert not is_equiv(extract_pred_numbers("#### 999")[1], Fraction(694, 1))
    assert not is_equiv(extract_pred_numbers("I cannot solve this.")[1], Fraction(4, 1))


def test_holm_bonferroni_and_exact_signflip():
    raw = [0.04, 0.005, 0.20, 0.015]
    adj = holm_bonferroni(raw)
    assert adj == [0.08, 0.02, 0.2, 0.045]
    assert abs(signflip_perm_pval([1.0] * 10) - (2.0 / 1024.0)) < 1e-6
    assert signflip_perm_pval([0.0] * 10) == 1.0


def test_fleiss_kappa_bounds_and_cluster_ols():
    fk_perf = fleiss_kappa([[1, 1, 1]] * 10 + [[0, 0, 0]] * 10)
    assert fk_perf["fleiss_kappa"] == 1.0 and fk_perf["unanimous_pct"] == 100.0
    rng = np.random.default_rng(0)
    x = rng.normal(size=200)
    y = 0.25 * x + rng.normal(scale=0.05, size=200)
    X = np.column_stack([x, np.ones(200)])
    clusters = [f"c_{i // 4}" for i in range(200)]
    res = cluster_ols_focal(y, X, clusters, focal_idx=0, B=500, seed=42)
    assert 20.0 < res["coef_pp"] < 30.0 and res["lo_pp"] > 15.0 and res["p_boot"] < 0.01


def test_arm12c_fresh_packets_strict_blinding():
    pkts = [json.loads(l) for l in open(os.path.join(HERE, "arm12c_fresh_referr_packets.jsonl")) if l.strip()]
    assert len(pkts) == 15
    for p in pkts:
        assert set(p.keys()) == {"blind_id", "question", "generator_reference", "model_response_full"}


def test_arm12c_zero_control_reuse_and_summary_invariants():
    c_path = os.path.join(HERE, "out", "arm12c_summary.json")
    assert os.path.exists(c_path)
    c12 = json.load(open(c_path))
    assert c12["grade_audit_3company"]["control_packets_reused_in_estimators"] == 0
    assert c12["grade_audit_3company"]["byte_identical_contradictions"] == 0
    assert c12["grade_audit_3company"]["strict_nocontrol_309"]["n_packets"] == 309
    assert c12["ref_audit_3company"]["n_unan3_valid_nondup"] == 22
    assert c12["ref_audit_3company"]["n_exp11a_2fam_valid_nondup"] == 22
    assert c12["ref_audit_3company"]["n_maj3_valid_nondup"] == 29
    for rtag in ("qwen3_8b_2048", "qwen3_8b_4096", "qwen3_14b_2048"):
        assert c12["runs"][rtag]["zero_ctrl_packets_used"] is True
        assert c12["runs"][rtag]["n_rows"] == 225


def test_completed_arms_12a_12b_if_present():
    a_path = os.path.join(HERE, "out", "arm12a_summary.json")
    if os.path.exists(a_path):
        a12 = json.load(open(a_path))
        assert a12["n_originals"] == 100 and a12["n_symbolic"] == 300
        for m in a12["primary_models"]:
            st = a12["per_model_accuracy"][m]["strict_marker"]
            assert st["lo"] <= st["diff"] <= st["hi"]
            assert st["p_holm5"] >= st["p_perm"] - 1e-9
    b_path = os.path.join(HERE, "out", "arm12b_summary.json")
    if os.path.exists(b_path):
        b12 = json.load(open(b_path))
        assert b12["era_counts"] == {"pre_pile_le2019": 85, "boundary_2020": 2, "post_pile_ge2021": 13}
        for m, md in b12["models"].items():
            assert md["parity_max_diff"] < 1e-4, f"Parity drift on {m}: {md['parity_max_diff']}"


def test_anonymous_supplement_zero_leak_packager(tmp_path):
    sys.path.insert(0, os.path.join(ROOT, "paper"))
    from build_anonymous_supplement import build_and_verify
    out_zip = str(tmp_path / "anon_supp_test.zip")
    build_and_verify(out_zip)
    assert os.path.exists(out_zip) and os.path.getsize(out_zip) > 100000


def test_recovery_parity_gate_and_duplicate_detection():
    import pytest
    from analyze12 import check_panel, load_jsonl
    rows = load_jsonl(os.path.join(HERE, "out", "arm12b", "putnam_nll_gpt2-xl.jsonl"))
    check_panel(rows, "gpt2-xl", gsm=False, parity=True)
    for bad in (rows[1], {**rows[0], "parity_max_diff": 1e-4},
                {**rows[0], "qr_nll": float("nan")}):
        with pytest.raises(AssertionError):
            check_panel([bad, *rows[1:]], "gpt2-xl", gsm=False, parity=True)


def test_remote_timeout_is_isolated(monkeypatch):
    import harvest_snap_exp12 as harvest
    def timeout(*args, **kwargs):
        raise harvest.subprocess.TimeoutExpired('ssh', 30)
    monkeypatch.setattr(harvest.subprocess, "run", timeout)
    assert harvest.remote_line_counts("host", "*.jsonl") == {}
