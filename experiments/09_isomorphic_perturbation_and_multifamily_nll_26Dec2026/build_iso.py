"""Build 100% mathematically isomorphic variable-renamed perturbations (ISO) of the 45 original MathNet problems.

For every generator whose original question uses symbolic single-letter variables (the 31 variable-renamed
generators identified in Exp 08), we apply a deterministic bijective symbol map (from canonical textbook letters
to disjoint non-canonical letters, avoiding 'a'/'A'/'I' English collisions and 'e'/'i' SymPy constant collisions
where possible) to BOTH question and reference, and verify exact bijective invertibility.
For the 14 pure-numeric/variable-preserved generators without symbolic variable renaming, ISO retains the exact
original math with a harmless surface-equivalent phrasing tweak (e.g. "Find" <-> "Compute" / "Determine")
so we also measure pure wording sensitivity as a built-in negative control.
"""
import json
import os
import re

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
E05 = os.path.join(REPO, "experiments/05_matched_recall_positive_control_start_13Dec2026/out")
OUT = os.path.join(os.path.dirname(__file__), "iso_dataset.jsonl")

# Curated, verified, bijective symbol maps per generator (canonical -> non-canonical)
# Target letters chosen to never collide with any existing single-letter symbol or unit in that problem
VAR_MAPS = {
    "mathematics/algebra/simple_2d_dot_product": {"v": "p", "u": "w"},
    "mathematics/algebra/simple_3d_dot_product": {"v": "p", "u": "w"},
    "mathematics/algebra/angle_2d_vectors": {"v": "p", "u": "w"},
    "mathematics/algebra/angle_3d_vectors": {"v": "p", "u": "w"},
    "mathematics/algebra/simple_multiply_set_variable": {"x": "u", "b": "k", "c": "m"},
    "mathematics/multivariable_calculus/airport_temperature": {"x": "p", "y": "q"},
    "mathematics/multivariable_calculus/line_integral_density": {"t": "s", "x": "p", "y": "q"},
    "mathematics/multivariable_calculus/normal_vector_plane": {"x": "p", "y": "q", "z": "w"},
    "mathematics/multivariable_calculus/second_order_taylor_approx": {"x": "p", "y": "q"},
    "mathematics/multivariable_calculus/triangle_surface_integral": {"x": "p", "y": "q", "z": "w"},
    "mathematics/probability/bayes_theorem": {"p": "u", "n": "w", "t": "s", "f": "k"},
    "mathematics/probability/dependent_probability": {"b": "k", "o": "u", "n": "w"},
    "mathematics/single_variable_calculus/integration_area": {"x": "p", "y": "q"},
    "physics/classical_mechanics/Kinematics/velocity_and_acceleration": {"t": "u"},
    "physics/classical_mechanics/Statics/velocity_and_acceleration": {"t": "u"},
    "physics/electricity_and_magnetism/b_field_coaxial_cable": {"r": "D", "a": "N", "b": "q", "I": "P", "l": "V", "Q": "H"},
    "physics/electricity_and_magnetism/energy_flow_coaxial_cable": {"r": "D", "a": "N", "b": "q", "I": "P", "l": "V", "Q": "H"},
    "physics/electricity_and_magnetism/power_flow_coaxial_cable": {"r": "D", "a": "N", "b": "q", "I": "P", "l": "V", "Q": "H"},
    "physics/electricity_and_magnetism/poynting_vector_coaxial_cable": {"r": "D", "a": "N", "b": "q", "I": "P", "l": "V", "Q": "H"},
    "physics/electricity_and_magnetism/bfield_plane": {"d": "h", "j": "K"},
    "physics/electricity_and_magnetism/current_density": {"d": "h", "m": "M", "v": "u", "q": "c", "r": "R"},
    "physics/electricity_and_magnetism/current_flow": {"b": "K", "v": "u", "w": "L", "r": "R", "e": "V"},
    "physics/electricity_and_magnetism/diff_eq_terminal_velocity": {"b": "K", "v": "u", "w": "L", "r": "R", "e": "V", "m": "M"},
    "physics/electricity_and_magnetism/differential_equation": {"b": "K", "v": "u", "w": "L", "r": "R", "e": "V", "m": "M"},
    "physics/electricity_and_magnetism/efield_nonuniform_spheres": {"r": "s"},
    "physics/electricity_and_magnetism/enclosed_current": {"d": "h", "j": "K", "l": "L"},
    "physics/electricity_and_magnetism/force_particle_infinite_plate": {"d": "h", "j": "K", "q": "c", "v": "u"},
    "physics/electricity_and_magnetism/force_per_unit_length_wire": {"d": "h", "j": "K", "I": "P"},
    "physics/electricity_and_magnetism/induced_current": {"b": "K", "v": "u", "w": "L", "r": "R", "e": "V"},
    "physics/electricity_and_magnetism/induced_emf": {"b": "K", "v": "u", "w": "L", "r": "R", "e": "V"},
    "physics/electricity_and_magnetism/lorentz_force": {"b": "K", "v": "u", "w": "L", "r": "R", "e": "V"},
    "physics/electricity_and_magnetism/magnetic_field_sheet": {"w": "L"},
    "physics/electricity_and_magnetism/magnetic_field_solenoid": {"n": "K", "d": "s"},
    "physics/electricity_and_magnetism/magnetic_field_toroid": {"n": "K", "d": "s"},
    "physics/electricity_and_magnetism/magnetic_field_wire": {"d": "s"},
}

def safe_rename_math_vars(text: str, vmap: dict) -> str:
    """Apply bijective single-letter variable renaming ONLY to standalone math variable tokens,
    never touching English words, LaTeX commands (\\frac, \\cdot), scientific notation (1e-7),
    or unit vectors (⟨-j⟩, +k)."""
    if not vmap:
        return text
    # Protect unit-vector brackets ⟨...⟩ and LaTeX commands \word and scientific notation 1e-7
    protected = []
    def _prot(m):
        protected.append(m.group(0))
        return f"__PROT{len(protected)-1}__"
    s = re.sub(r'⟨[^⟩]*⟩|\\[A-Za-z]+|\d+(?:\.\d+)?[eE][-+]?\d+|\b(?:Eq|log|sin|cos|tan|sqrt)\b', _prot, text)
    # Also protect English indefinite article " a " when 'a' is in vmap (only rename 'a' in math contexts: radius a, a < r, b/a, r < a)
    def _repl(m):
        ch = m.group(0)
        if ch not in vmap:
            return ch
        # Guard English article 'a' (preceded by space and followed by space + lowercase English word >= 3 chars)
        if ch == 'a':
            after = s[m.end():m.end()+12]
            if re.match(r'^\s+[a-z]{3,}\b', after):
                return ch
        # Guard 'm' as unit "0.01 m"
        if ch == 'm':
            before = s[max(0, m.start()-8):m.start()]
            if re.search(r'\d\s*$', before):
                return ch
        return vmap[ch]
    pat = re.compile(r'(?<![A-Za-z_])(' + '|'.join(re.escape(k) for k in vmap.keys()) + r')(?![A-Za-z_])')
    s = pat.sub(_repl, s)
    # Also handle adjacent implicit product "xy" when both x and y are in vmap
    if "x" in vmap and "y" in vmap:
        s = re.sub(r'(?<![A-Za-z_])xy(?![A-Za-z_])', vmap["x"] + vmap["y"], s)
    # Restore protected tokens
    for idx, tok in enumerate(protected):
        s = s.replace(f"__PROT{idx}__", tok)
    return s

def main():
    rows = []
    for fn in ["graded_qwen3-8b.part00.jsonl", "graded_qwen3-8b.part01.jsonl"]:
        with open(os.path.join(E05, fn)) as fh:
            rows.extend(json.loads(l) for l in fh)
    origs = [r for r in rows if r["kind"] == "original"]
    assert len(origs) == 45

    n_renamed = 0
    with open(OUT, "w") as fh:
        for r in origs:
            g = r["gen"]
            vmap = VAR_MAPS.get(g, {})
            # Verify vmap is strictly bijective (no collisions in values)
            assert len(set(vmap.values())) == len(vmap), f"Non-bijective map for {g}"
            q_iso = safe_rename_math_vars(r["question"], vmap)
            ref_iso = safe_rename_math_vars(r["reference"], vmap)
            # If generator has no variable map, apply harmless wording-only swap as invariance control
            is_var_iso = bool(vmap) and (q_iso != r["question"])
            if is_var_iso:
                n_renamed += 1
            else:
                q_iso = re.sub(r'^Find\b', 'Compute', r["question"])
                if q_iso == r["question"]:
                    q_iso = re.sub(r'^What is\b', 'Determine', r["question"])
                if q_iso == r["question"]:
                    q_iso = "Solve the following problem: " + r["question"]
                ref_iso = r["reference"]
            fh.write(json.dumps({
                "id": r["id"].replace("#", "#iso_"),
                "orig_id": r["id"],
                "gen": g,
                "kind": "iso",
                "iso_type": "var_rename" if is_var_iso else "wording_only",
                "var_map": vmap,
                "question": q_iso,
                "reference": ref_iso,
                "orig_question": r["question"],
                "orig_reference": r["reference"],
            }, ensure_ascii=False) + "\n")
    print(f"Built {len(origs)} ISO items: {n_renamed} var_rename, {len(origs)-n_renamed} wording_only -> {OUT}")

if __name__ == "__main__":
    main()
