"""Build and forensically verify a zero-leak anonymized ICML 2027 supplementary ZIP archive.

Packages:
  - Frozen protocols / PREREG.md files, analysis scripts, and summary JSONs across Studies 01-12
  - Blinded audit packets & per-row graded JSONL files (Studies 11 and 12)
  - Paper figure generation and zero-loophole verification script

Scrubs any accidental host/user paths and runs a cold-extract zero-leak verification pass
checking every filename, zip header, and file content for author/GitHub/cluster identifiers.
"""
import argparse
import os
import re
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

FORBIDDEN_PATTERNS = [
    re.compile(r"brando90", re.I),
    re.compile(r"brandomiranda", re.I),
    re.compile(r"brando9@stanford", re.I),
    re.compile(r"brando\.science", re.I),
    re.compile(r"brandojazz", re.I),
    re.compile(r"Brando\s+Miranda", re.I),
    re.compile(r"Qianli\s+Liao", re.I),
    re.compile(r"Elahe\s+Ahmadi", re.I),
    re.compile(r"/lfs/skampere", re.I),
    re.compile(r"/dfs/scratch0", re.I),
    re.compile(r"docs\.google\.com/document/d/", re.I),
]

INCLUDE_REL_PATHS = [
    "experiments/01_frontier_llm_eval_start_04Dec2026/numbers.json",
    "experiments/02_generator_census_and_dataset_start_07Dec2026/census.json",
    "experiments/03_char_seq2seq_transformer_reproduction_start_07Dec2026/numbers.json",
    "experiments/05_matched_recall_positive_control_start_13Dec2026/numbers05.json",
    "experiments/06_grader_audit_and_number_swap_13Dec2026/numbers06.json",
    "experiments/07_symbolic_verifier_and_disputed_audit_20Dec2026/numbers07.json",
    "experiments/08_multipart_sympy_verifier_26Dec2026/numbers08.json",
    "experiments/09_isomorphic_perturbation_and_multifamily_nll_26Dec2026/numbers09.json",
    "experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/numbers10.json",
    "experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/cpu_cleanup_numbers.json",
    "experiments/10_repaired_iso_matched_qwen_and_corpus_audit_27Dec2026/iso_v2_validation.json",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11a_ref_packets.jsonl",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11a_blind_packets.jsonl",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11a_extra_packets.jsonl",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/arm11c_gsmsymbolic_400.jsonl",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/analyze11a.py",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/analyze11bc.py",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11a_summary.json",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11b_summary.json",
    "experiments/11_blinded_audit_calibration_and_external_transfer_start_28Dec2026/out/arm11c_summary.json",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/PREREG.md",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/arm12b_putnam_axiom_400.jsonl",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/arm12c_fresh_referr_packets.jsonl",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/analyze12.py",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/test_exp12.py",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/out/arm12a_summary.json",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/out/arm12b_summary.json",
    "experiments/12_gsmsym_accuracy_putnam_transfer_and_3family_audit_start_29Dec2026/out/arm12c_summary.json",
    "paper/make_icml2027_figures.py",
    "paper/verify_paper_numbers.py",
]


def sanitize_text(text: str) -> str:
    s = re.sub(r"/Users/[^/\"'\s]+", "/anon_home", text)
    s = re.sub(r"/lfs/[^/\"'\s]+/\d+/[^/\"'\s]+", "/anon_cluster_scratch", s)
    s = re.sub(r"/dfs/scratch\d+/[^/\"'\s]+", "/anon_shared_scratch", s)
    s = re.sub(r"https?://github\.com/brando90/[^\s)\"']+", "https://anonymous.4open.science/r/mathnet-audit", s)
    s = re.sub(r"https?://docs\.google\.com/document/d/[^\s)\"']+", "[companion-doc-omitted-for-blind-review]", s)
    for tok in ("brando9@stanford", "brando.science", "brandojazz", "brandomiranda", "brando90", "Brando Miranda", "Qianli Liao", "Elahe Ahmadi", "/lfs/skampere", "/dfs/scratch0"):
        s = re.sub(re.escape(tok), "REDACTED_ANON_CHECK", s, flags=re.I)
    return s


def build_and_verify(out_zip: str):
    included = 0
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel in INCLUDE_REL_PATHS:
            abs_p = os.path.join(ROOT, rel)
            if not os.path.exists(abs_p):
                continue
            raw = open(abs_p, "r", encoding="utf-8").read()
            clean = sanitize_text(raw)
            zi = zipfile.ZipInfo(filename=f"mathnet_icml2027_supplement/{rel}", date_time=(2026, 12, 29, 0, 0, 0))
            zi.external_attr = 0o644 << 16
            zf.writestr(zi, clean.encode("utf-8"))
            included += 1

    # Cold-extract forensic leak scan
    leaks = []
    with tempfile.TemporaryDirectory(prefix="mathnet_supp_verify_") as td:
        with zipfile.ZipFile(out_zip, "r") as zf:
            zf.extractall(td)
            for info in zf.infolist():
                for pat in FORBIDDEN_PATTERNS:
                    if pat.search(info.filename):
                        leaks.append((info.filename, "FILENAME", pat.pattern))
        for dirpath, _, filenames in os.walk(td):
            for fn in filenames:
                fp = os.path.join(dirpath, fn)
                content = open(fp, "r", encoding="utf-8", errors="ignore").read()
                for pat in FORBIDDEN_PATTERNS:
                    if pat.search(content):
                        leaks.append((os.path.relpath(fp, td), "CONTENT", pat.pattern))

    if leaks:
        raise RuntimeError(f"Anonymity leak(s) detected in supplement archive: {leaks[:5]}")
    size_kb = os.path.getsize(out_zip) / 1024.0
    print(f"ANONYMOUS_SUPPLEMENT_OK: {included} files packaged ({size_kb:.1f} KiB), 0 leaks in cold-extract audit -> {out_zip}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/mathnet_icml2027_anonymous_supplement.zip")
    args = ap.parse_args()
    build_and_verify(args.out)
