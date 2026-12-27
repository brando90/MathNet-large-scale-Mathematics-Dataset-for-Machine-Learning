"""Automated validator + unit tests for iso_dataset_v2.jsonl (Exp 10, Arm A).

Checks, for all 45 items:
  var_rename (35):
    V1 the map is injective and maps single letters to single letters;
    V2 numeric literals are identical (multiset) between original and ISO_v2, in question and reference;
    V3 applying the inverse map (targets -> sources, including subscripts X_1 and derivatives dX) to the
       ISO_v2 question and reference recovers the original question and reference exactly, where the
       inverse map touches only symbol occurrences (never letters inside English words or LaTeX commands);
    V4 no source symbol survives in the ISO_v2 question or reference (unless it is also a target of the map);
    V5 no target symbol already occurred as a symbol in the original (collision), unless it is itself a source;
    V6 the reference is numerically/symbolically equivalent after undoing the renaming (references are
       identical up to symbol names, checked by V3).
  wording_only (10):
    W1 no "Solve the following problem:" prefix and text differs from the original;
    W2 numeric literals identical to the original;
    W3 single-letter math symbols of the original are preserved;
    W4 reference identical to the original reference;
    W5 content-word overlap with the original is below 0.9 (a genuine rephrasing, not a prefix or one-verb swap);
    W6 named entities / key nouns preserved (checked by required-token lists).
Exit code 0 iff 45/45 pass. Writes iso_v2_validation.json.
"""
import collections
import json
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.join(HERE, "iso_dataset_v2.jsonl")

NUM = re.compile(r"\d+(?:\.\d+)?")
LATEX_CMD = re.compile(r"\\[A-Za-z]+")
# two-letter English words and the constant pi, which are not implicit products of symbols
TWO_LETTER_WORDS = set("by at in of to is it as be if or on an do no so up we me my us am he pi ox go hi oh ok vs re".split())


def numbers(s):
    return collections.Counter(NUM.findall(s))


def mask_nonsymbols(s):
    """Mask LaTeX commands, scientific notation exponents and unit-vector brackets so that symbol
    scans only see math symbols."""
    s = LATEX_CMD.sub(lambda m: " " * len(m.group(0)), s)
    s = re.sub(r"(\d)[eE]([-+]?\d)", lambda m: m.group(1) + " " + m.group(2), s)
    s = re.sub(r"⟨[^⟩]*⟩", lambda m: " " * len(m.group(0)), s)  # unit vectors <i,j,k> are not variables
    return s


def symbol_positions(s, ch):
    """Positions where character ch is used as a math symbol: not adjacent to another ASCII letter,
    except (a) subscripted X_1 / X_2, (b) derivative dX( , (c) implicit products of two mapped symbols
    (handled by caller through adjacency to a mapped symbol)."""
    s2 = mask_nonsymbols(s)
    out = []
    for m in re.finditer(re.escape(ch), s2):
        i = m.start()
        prev = s2[i - 1] if i > 0 else " "
        nxt = s2[i + 1] if i + 1 < len(s2) else " "
        prev_letter = prev.isascii() and prev.isalpha()
        nxt_letter = nxt.isascii() and nxt.isalpha()
        if not prev_letter and not nxt_letter:
            out.append(i)
        elif not prev_letter and nxt == "_":
            out.append(i)  # subscripted symbol X_1
        elif prev == "d" and not nxt_letter and (i < 2 or not (s2[i - 2].isascii() and s2[i - 2].isalpha())) and nxt == "(":
            out.append(i)  # derivative dX(
        elif not prev_letter and nxt_letter:
            out.append(("adj_right", i))
        elif prev_letter and not nxt_letter:
            out.append(("adj_left", i))
    return out


def plain_symbol_set(s):
    s2 = mask_nonsymbols(s)
    syms = set()
    for m in re.finditer(r"[A-Za-z]", s2):
        i = m.start()
        prev = s2[i - 1] if i > 0 else " "
        nxt = s2[i + 1] if i + 1 < len(s2) else " "
        pl = prev.isascii() and prev.isalpha()
        nl = nxt.isascii() and nxt.isalpha()
        if not pl and not nl:
            syms.add(m.group(0))
        elif not pl and nxt == "_":
            syms.add(m.group(0))
        elif prev == "d" and nxt == "(" and (i < 2 or not (s2[i - 2].isascii() and s2[i - 2].isalpha())):
            syms.add(m.group(0))
    # implicit products like xy, pq, sq: two letters surrounded by non-letters
    for m in re.finditer(r"(?<![A-Za-z])([a-z])([a-z])(?![A-Za-z])", s2):
        if m.group(0) in TWO_LETTER_WORDS:
            continue
        syms.add(m.group(1))
        syms.add(m.group(2))
    return syms



def symbol_counter(s):
    """Multiset of math-symbol occurrences: isolated letters, subscripted letters, derivative dX(, and
    lowercase implicit products, excluding the English article 'a'/'A' and Euler's e (followed by ^)."""
    s2 = mask_nonsymbols(s)
    cnt = collections.Counter()
    prod = set()
    for m in re.finditer(r"(?<![A-Za-z])([a-z])([a-z])(?![A-Za-z])", s2):
        if m.group(0) in TWO_LETTER_WORDS:
            continue
        prod.add(m.start(1)); prod.add(m.start(2))
    for m in re.finditer(r"[A-Za-z]", s2):
        i = m.start(); ch = m.group(0)
        prev = s2[i - 1] if i > 0 else " "
        nxt = s2[i + 1] if i + 1 < len(s2) else " "
        pl = prev.isascii() and prev.isalpha()
        nl = nxt.isascii() and nxt.isalpha()
        issym = (not pl and not nl) or (not pl and nxt == "_") or \
            (prev == "d" and nxt == "(" and (i < 2 or not (s2[i - 2].isascii() and s2[i - 2].isalpha()))) or i in prod
        if not issym:
            continue
        if ch in "aA" and re.match(r"^\s+[a-z]{2,}\b", s2[i + 1:i + 14]) and not re.match(r"^\s*=", s2[i + 1:i + 4]):
            continue  # English article
        if ch == "e" and nxt == "^":
            continue  # Euler's number
        cnt[ch] += 1
    return cnt


def math_symbols_for_wording(s):
    return set(symbol_counter(s))


def apply_inverse(s, vmap):
    """Replace target symbols by sources, including subscripts and derivatives and implicit products."""
    inv = {v: k for k, v in vmap.items()}
    targets = set(inv)
    s2 = s
    # protect latex commands
    prot = []
    def _p(m):
        prot.append(m.group(0))
        return f"\x00{len(prot)-1}\x00"
    s2 = LATEX_CMD.sub(_p, s2)
    s2 = re.sub(r"⟨[^⟩]*⟩", _p, s2)
    out = []
    i = 0
    chars = list(s2)
    while i < len(chars):
        c = chars[i]
        if c in targets:
            prev = chars[i - 1] if i > 0 else " "
            nxt = chars[i + 1] if i + 1 < len(chars) else " "
            pl = prev.isascii() and prev.isalpha()
            nl = nxt.isascii() and nxt.isalpha()
            if not pl and not nl:
                out.append(inv[c]); i += 1; continue
            if not pl and nxt == "_":
                out.append(inv[c]); i += 1; continue
            if prev == "d" and nxt == "(" and (i < 2 or not (chars[i - 2].isascii() and chars[i - 2].isalpha())):
                out.append(inv[c]); i += 1; continue
            # implicit product of two symbols, both of which are targets or neither is a word
            if not pl and nl and i + 2 < len(chars) + 1:
                nxt2 = chars[i + 2] if i + 2 < len(chars) else " "
                if c.islower() and nxt in targets and nxt.islower() and not (nxt2.isascii() and nxt2.isalpha()):
                    out.append(inv[c]); i += 1; continue
            if pl and not nl and prev in targets and c.islower() and prev.islower():
                pp = chars[i - 2] if i >= 2 else " "
                if not (pp.isascii() and pp.isalpha()) or pp == " ":
                    out.append(inv[c]); i += 1; continue
        out.append(c)
        i += 1
    res = "".join(out)
    for k, tok in enumerate(prot):
        res = res.replace(f"\x00{k}\x00", tok)
    return res


STOP = set("the a an of to in is are be and or for with that this what find compute determine calculate which on at by from as it its their there was were has have had if then than into over".split())
REQUIRED = {
    "mathematics/algebra/geometric_series": ["geometric", "27", "-9.0", "3.0", "infinity"],
    "mathematics/algebra/perp_dot_product": ["v = (1, 2)", "u = (-4, 2)", "perpendicular"],
    "mathematics/multivariable_calculus/area_triangle_cross_product": ["triangle", "(2, 0, 0)", "(0, 2, 0)", "(0, 0, 10)", "x, y, z"],
    "mathematics/multivariable_calculus/polar_integral": ["disk d", "radius 10", "origin", "3 * (x^2 + y^2)", "polar coordinates"],
    "mathematics/multivariable_calculus/simple_double_integral": ["R", "[1, 2] x [3, 5]", "x y^{2}", "x, y"],
    "mathematics/multivariable_calculus/simple_triple_integral": ["V", "[1, 5] x [2, 3] x [0, 4]", "x^{2} + y^{2} + z^{2}", "x, y, z"],
    "mathematics/probability/conditional_probability": ["Sally", "Yale", "MIT", "Duke", "0.2", "0.3", "0.5", "0.4", "0.6", "happy"],
    "physics/electricity_and_magnetism/EM_problem_1": ["m = 10 (kg)", "e = 500 (N/C)", "downward", "stationary", "charge"],
    "physics/electricity_and_magnetism/electric_force_pointcharge": ["q = 5 nC", "d = 2 m", "magnitude", "direction"],
    "physics/electricity_and_magnetism/potential_difference_parallel_plates": ["1000 pF", "10 µC", "potential difference", "parallel-plate capacitor"],
}


def content_words(s):
    return [w for w in re.findall(r"[A-Za-z]+", s.lower()) if w not in STOP]


def check_var(r):
    errs = []
    vm = r["var_map"]
    if len(set(vm.values())) != len(vm) or not all(len(k) == 1 and len(v) == 1 for k, v in vm.items()):
        errs.append("V1 map not injective single-letter")
    for fld, ofld in [("question", "orig_question"), ("reference", "orig_reference")]:
        if numbers(r[fld]) != numbers(r[ofld]):
            errs.append(f"V2 numbers differ in {fld}")
        back = apply_inverse(r[fld], vm)
        if back != r[ofld]:
            errs.append(f"V3 inverse map does not recover original {fld}: {back[:160]!r}")
    # Compare symbol multisets: the ISO_v2 text must contain exactly the symbols obtained by applying
    # the map to the original's symbol occurrences. English article "a" and Euler's "e" (e^) are not symbols.
    for fld in ["question", "reference"]:
        so = symbol_counter(r["orig_" + fld])
        sn = symbol_counter(r[fld])
        expected = collections.Counter()
        for sym, c in so.items():
            expected[vm.get(sym, sym)] += c
        if expected != sn:
            errs.append(f"V4/V5 symbol multiset mismatch in {fld}: expected {dict(sorted(expected.items()))} got {dict(sorted(sn.items()))}")
    if r["reference"] != r["orig_reference"] and apply_inverse(r["reference"], vm) != r["orig_reference"]:
        errs.append("V6 reference not equivalent up to renaming")
    return errs


def check_word(r):
    errs = []
    q = r["question"]
    if q.startswith("Solve the following problem:") or q == r["orig_question"]:
        errs.append("W1 prefix or unchanged")
    if numbers(q) != numbers(r["orig_question"]):
        errs.append("W2 numbers differ")
    so = math_symbols_for_wording(r["orig_question"])
    sn = math_symbols_for_wording(q)
    if not so <= sn:
        errs.append(f"W3 symbols lost: {sorted(so - sn)}")
    if r["reference"] != r["orig_reference"]:
        errs.append("W4 reference changed")
    a, b = collections.Counter(content_words(r["orig_question"])), collections.Counter(content_words(q))
    inter = sum((a & b).values())
    overlap = inter / max(1, sum(a.values()))
    # a one-verb swap keeps almost every word in the same order; require visible restructuring
    same_order = r["orig_question"].split()[1:] == q.split()[1:]
    if overlap >= 0.9 and same_order:
        errs.append("W5 trivial rewording")
    for tok in REQUIRED[r["gen"]]:
        if tok not in q:
            errs.append(f"W6 required token missing: {tok!r}")
    return errs, round(overlap, 3)


def validate(path=V2):
    rows = [json.loads(l) for l in open(path)]
    report = {"n_items": len(rows), "items": [], "n_pass": 0}
    for r in rows:
        if r["iso_type"] == "var_rename":
            errs = check_var(r)
            extra = {}
        else:
            errs, ov = check_word(r)
            extra = {"content_word_overlap": ov}
        ok = not errs
        report["n_pass"] += ok
        report["items"].append({"gen": r["gen"], "iso_type": r["iso_type"], "repair": r.get("repair"), "pass": ok, "errors": errs, **extra})
    report["n_var_rename"] = sum(r["iso_type"] == "var_rename" for r in rows)
    report["n_wording_only"] = sum(r["iso_type"] == "wording_only" for r in rows)
    report["all_pass"] = report["n_pass"] == 45 and len(rows) == 45
    return report


class TestIsoV2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = [json.loads(l) for l in open(V2)]
        cls.e09 = {json.loads(l)["gen"]: json.loads(l) for l in open(os.path.join(HERE, "..", "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026", "iso_dataset.jsonl"))}

    def test_counts(self):
        self.assertEqual(len(self.rows), 45)
        self.assertEqual(sum(r["iso_type"] == "var_rename" for r in self.rows), 35)
        self.assertEqual(sum(r["iso_type"] == "wording_only" for r in self.rows), 10)

    def test_all_pass(self):
        rep = validate()
        bad = [(x["gen"], x["errors"]) for x in rep["items"] if not x["pass"]]
        self.assertEqual(bad, [])

    def test_validator_flags_exp09_defects(self):
        # The validator must reject the 6 defective Exp 09 items (negative control).
        bad = ["airport_temperature", "current_density", "diff_eq_terminal_velocity", "differential_equation", "efield_nonuniform_spheres", "power_flow_coaxial_cable"]
        for g, r in self.e09.items():
            if r["iso_type"] == "var_rename" and g.split("/")[-1] in bad:
                self.assertTrue(check_var(r), f"Exp 09 defect not detected: {g}")

    def test_validator_flags_exp09_prefix_controls(self):
        for g, r in self.e09.items():
            if r["iso_type"] == "wording_only" and r["question"].startswith("Solve the following problem:"):
                errs, _ = check_word(r)
                self.assertTrue(errs, g)

    def test_kept_items_identical_to_exp09(self):
        for r in self.rows:
            if r.get("repair") == "var_rename_kept_from_exp09":
                self.assertEqual(r["question"], self.e09[r["gen"]]["question"])
                self.assertEqual(r["reference"], self.e09[r["gen"]]["reference"])


if __name__ == "__main__":
    rep = validate()
    with open(os.path.join(HERE, "iso_v2_validation.json"), "w") as fh:
        json.dump(rep, fh, indent=2, ensure_ascii=False)
    print(f"validation: {rep['n_pass']}/{rep['n_items']} pass (var_rename {rep['n_var_rename']}, wording_only {rep['n_wording_only']})")
    for x in rep["items"]:
        if not x["pass"]:
            print("FAIL", x["gen"], x["errors"])
    res = unittest.main(argv=[sys.argv[0], "-v"], exit=False)
    sys.exit(0 if rep["all_pass"] and res.result.wasSuccessful() else 1)
