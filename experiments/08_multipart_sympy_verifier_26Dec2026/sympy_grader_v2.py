r"""Exp 08: Multi-Part, Piecewise, Vector, and Directional Deterministic SymPy Verifier v2.

Zero LLM calls. Extends post-QA Exp 07 sympy_grader.py with structured handlers for:
- 3D normal vectors (normal_vector_plane) up to nonzero scalar multiple
- 3-region coaxial cable piecewise (b_field, energy_flow, power_flow, poynting_vector)
- 2-region piecewise (solenoid, toroid, wire, efield_nonuniform_spheres)
- 2-region directional (bfield_plane, magnetic_field_sheet)
- Single-region magnitude + direction (current_density, force_particle_infinite_plate,
  force_per_unit_length_wire, lorentz_force)
- Single-formula extractor cleanup (<answer>, <...>, trailing **, \mathcal{E}, Eq(expr, var))
- Explicit tagging of invalid/divergent generator references (NaN, oo, \infty, False)
"""
import argparse
import json
import math
import os
import re
import sys
import sympy as sp

# Import verified Exp 07 primitives directly so zero Exp 07 fixes can regress
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "07_symbolic_verifier_and_disputed_audit_20Dec2026")))
import sympy_grader as sg07

MU0_VAL = sg07.MU0_VAL
EPS0_VAL = sg07.EPS0_VAL
KE_VAL = sg07.KE_VAL
rel_close = sg07.rel_close

COAXIAL_GENS = {
    'physics/electricity_and_magnetism/b_field_coaxial_cable',
    'physics/electricity_and_magnetism/energy_flow_coaxial_cable',
    'physics/electricity_and_magnetism/power_flow_coaxial_cable',
    'physics/electricity_and_magnetism/poynting_vector_coaxial_cable',
}
TWO_REGION_ZERO_OUT_GENS = {
    'physics/electricity_and_magnetism/magnetic_field_solenoid',
    'physics/electricity_and_magnetism/magnetic_field_toroid',
}
WIRE_GENS = {
    'physics/electricity_and_magnetism/magnetic_field_wire',
}
SPHERE_GENS = {
    'physics/electricity_and_magnetism/efield_nonuniform_spheres',
}
TWO_REGION_DIR_GENS = {
    'physics/electricity_and_magnetism/bfield_plane',
    'physics/electricity_and_magnetism/magnetic_field_sheet',
}
MAG_DIR_GENS = {
    'physics/electricity_and_magnetism/current_density',
    'physics/electricity_and_magnetism/force_particle_infinite_plate',
    'physics/electricity_and_magnetism/force_per_unit_length_wire',
    'physics/electricity_and_magnetism/lorentz_force',
}

EFP_GENS = {
    'physics/electricity_and_magnetism/electric_force_pointcharge',
}

def grade_efp_v2(reference: str, final: str, strict: bool = False):
    m_r = re.search(r'is\s+([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)', reference)
    if not m_r:
        return None, 'efp_ref_fail', reference[:80]
    rval = float(m_r.group(1))
    r_dir = 'towards' if re.search(r'\btowards?\b', reference, re.I) else ('away' if re.search(r'\baway\b', reference, re.I) else None)
    # Candidate scalar
    cands = sg07.extract_candidate_scalars(strip_extractor_wrappers(final))
    if not cands:
        return False, 'efp_no_cand_num', final[:80]
    mag_ok = any(rel_close(cv, rval, rtol=0.02, atol=1e-9) for _, cv, _ in cands)
    if not mag_ok:
        return False, 'efp_mag_mismatch', f'ref={rval},cands={[round(c[1],4) for c in cands[:3]]}'
    c_dir = 'towards' if re.search(r'\btowards?\b|\binto\b|\binward\b', final, re.I) else ('away' if re.search(r'\baway\b|\boutward\b', final, re.I) else None)
    if r_dir is None:
        return True, 'efp_mag_ok', f'ref={rval}'
    if c_dir is None:
        return (False, 'efp_dir_missing_strict', f'ref_dir={r_dir}') if strict else (None, 'efp_dir_missing_abstain', f'ref_dir={r_dir}')
    if c_dir == r_dir:
        return True, 'efp_both_ok', f'ref={rval},dir={r_dir}'
    return False, 'efp_dir_mismatch', f'ref={r_dir},cand={c_dir}'

VECTOR_GENS = {
    'mathematics/multivariable_calculus/normal_vector_plane',
}
SINGLE_FORMULA_GENS = set(sg07.SINGLE_FORMULA_GENS) | {
    'physics/electricity_and_magnetism/differential_equation',
}

INVALID_REF_RE = re.compile(r'(?:\\text\{\s*(?:NaN|False)\s*\}|\bnan\b|\bNaN\b|\boo\b|\\infty|^\s*False\s*$)', re.I)


def is_invalid_ref(ref: str) -> bool:
    return bool(INVALID_REF_RE.search(str(ref)))


def strip_extractor_wrappers(s: str) -> str:
    s = str(s).strip()
    s = re.sub(r'</?answer>', '', s, flags=re.I).strip()
    s = re.sub(r'\*+$', '', s).strip()
    s = re.sub(r'^\*+', '', s).strip()
    if s.startswith('<') and '>' in s and ',' not in s:
        if s.endswith('>'):
            inner = s[1:-1].strip()
            if inner and '<' not in inner and '>' not in inner:
                s = inner
        else:
            s = re.sub(r'<([^<>,]+)>', r'(\1)', s)
    return s.strip()


def extract_boxed(s: str) -> str:
    idx = s.rfind('\\boxed{')
    if idx == -1:
        return s
    depth = 0
    start = idx + len('\\boxed{')
    for j in range(start, len(s)):
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            if depth == 0:
                return s[start:j].strip()
            depth -= 1
    return s[start:].strip()


def clean_expr_v2(s: str) -> str:
    s = strip_extractor_wrappers(s)
    s = s.replace('\\mathcal{E}', 'e').replace('\\mathscr{E}', 'e')
    s = s.replace('\\varepsilon_0', 'eps0').replace('\\epsilon_0', 'eps0')
    s = s.replace('`', '').replace('\\mu_0', 'mu0').replace('µ_0', 'mu0').replace('μ_0', 'mu0').replace('μ₀', 'mu0').replace('µ₀', 'mu0').replace('ε₀', 'eps0').replace('ϵ₀', 'eps0')
    s = s.replace('ϵ_0', 'eps0').replace('ε_0', 'eps0')
    s = s.replace('2π', '2*pi').replace('π', 'pi')
    s = re.sub(r'(?:\\,|\\;|\\quad|\s)*(?:\\text\{[^}]*\}|W/m\^2|N/C|m/s\^?2?|m/s)\s*$', '', s)
    s = re.sub(r'(?:\\,|\\;|\s)+(?:T|V|A|W|N|J)\s*$', '', s)
    return sg07.clean_latex_to_sympy_str(s)


def parse_formula_v2(s: str):
    if not s:
        return None
    s0 = clean_expr_v2(s)
    return sg07.safe_parse_expr(s0)


def extract_eq_formula(ref: str):
    m = re.search(r'Eq\(([^,]+),\s*(.+?)\)(?:\.|\s|$)', ref)
    if not m:
        return None
    lhs, rhs = m.group(1).strip(), m.group(2).strip()
    while rhs.count(')') > rhs.count('(') and rhs.endswith(')'):
        rhs = rhs[:-1].strip()
    if len(lhs) <= 3 and len(rhs) > len(lhs):
        return rhs
    if len(rhs) <= 3 and len(lhs) > len(rhs):
        return lhs
    return rhs if len(rhs) >= len(lhs) else lhs


def is_zero_str(s: str) -> bool:
    s0 = clean_expr_v2(s)
    if s0.lower().rstrip('.') in {'0', '0.0', '-0', '+0', 'zero', 'none', 'no field'} or re.match(r'^(?:0(?:\.0+)?|zero)\s+(?:outside|inside|elsewhere|otherwise)\b', s0.lower()):
        return True
    e = sg07.safe_parse_expr(s0)
    if e is not None:
        try:
            return sp.simplify(e) == 0
        except Exception:
            return False
    return False


# --- 1. 3D Normal Vector Handler ---
def parse_3d_vector(s: str):
    s0 = re.sub(r'(?:np|numpy)\.(?:u?int|float)\d+\(([^)]+)\)', r'\1', strip_extractor_wrappers(extract_boxed(str(s))))
    s0 = s0.replace('\\langle', '<').replace('\\rangle', '>').replace('⟨', '<').replace('⟩', '>')
    s0 = s0.replace('\\left', '').replace('\\right', '')
    m = re.search(r'[\(<\[]\s*([^,\(\)<>\[\]]+)\s*,\s*([^,\(\)<>\[\]]+)\s*,\s*([^,\(\)<>\[\]]+)\s*[\)>\]]', s0)
    if m:
        vals = []
        for g in m.groups():
            _, v = sg07.eval_scalar_expr(g.strip())
            if v is None:
                return None
            vals.append(v)
        return vals
    s_ijk = re.sub(r'\\hat\{([ijkxyz])\}|\\mathbf\{([ijkxyz])\}|\\vec\{([ijkxyz])\}', lambda mm: next(x for x in mm.groups() if x), s0)
    if any(tok in s_ijk for tok in ['i', 'j', 'k']):
        e = sg07.safe_parse_expr(sg07.clean_latex_to_sympy_str(s_ijk))
        if e is not None:
            si, sj, sk = sp.Symbol('i'), sp.Symbol('j'), sp.Symbol('k')
            if e.free_symbols.issubset({si, sj, sk}):
                try:
                    c = [float(e.coeff(si).evalf()), float(e.coeff(sj).evalf()), float(e.coeff(sk).evalf())]
                    if sp.simplify(e - (c[0]*si + c[1]*sj + c[2]*sk)) == 0:
                        return c
                except Exception:
                    pass
    return None


def grade_normal_vector_v2(reference: str, final: str):
    rv = parse_3d_vector(reference)
    if rv is None:
        return None, 'vec_ref_fail', reference[:80]
    cv = parse_3d_vector(final)
    if cv is None:
        return None, 'vec_cand_fail', final[:80]
    norm_r = math.sqrt(sum(x*x for x in rv))
    norm_c = math.sqrt(sum(x*x for x in cv))
    if norm_c == 0.0:
        return False, 'vec_zero', f'ref={rv},cand={cv}'
    cx = rv[1]*cv[2] - rv[2]*cv[1]
    cy = rv[2]*cv[0] - rv[0]*cv[2]
    cz = rv[0]*cv[1] - rv[1]*cv[0]
    cross_norm = math.sqrt(cx*cx + cy*cy + cz*cz)
    if cross_norm <= 1e-6 * norm_r * norm_c:
        return True, 'vec_collinear', f'ref={rv},cand={cv}'
    return False, 'vec_not_collinear', f'ref={rv},cand={cv}'


# --- 2. Direction Parsing & Folding ---
DIR_MAP = {
    '+i': ('x', 1), 'i': ('x', 1), '-i': ('x', -1),
    '+x': ('x', 1), 'x': ('x', 1), '-x': ('x', -1),
    '+j': ('y', 1), 'j': ('y', 1), '-j': ('y', -1),
    '+y': ('y', 1), 'y': ('y', 1), '-y': ('y', -1),
    '+k': ('z', 1), 'k': ('z', 1), '-k': ('z', -1),
    '+z': ('z', 1), 'z': ('z', 1), '-z': ('z', -1),
}


def extract_unit_dir(s: str):
    m = re.search(r'(?:⟨|\\langle|<)\s*([+-]?\s*[ijkxyz])\s*(?:⟩|\\rangle|>)', s, re.I)
    if m:
        tok = re.sub(r'\s+', '', m.group(1)).lower()
        if tok in DIR_MAP:
            ax, sgn = DIR_MAP[tok]
            rest = (s[:m.start()] + ' ' + s[m.end():]).strip()
            return ax, sgn, rest
    m = re.search(r'(?:in\s+the\s+)?([+-]?\s*[ijkxyz])\s+direction', s, re.I)
    if m:
        tok = re.sub(r'\s+', '', m.group(1)).lower()
        if tok in DIR_MAP:
            ax, sgn = DIR_MAP[tok]
            rest = (s[:m.start()] + ' ' + s[m.end():]).strip()
            return ax, sgn, rest
    m = re.search(r'([+-]?)\s*(?:\\,)?\s*(?:\\hat\{\\?(?:mathbf\{)?([ijkxyz])\}?\}|\\mathbf\{([ijkxyz])\})', s)
    if m:
        sgn_ch = m.group(1)
        ax_ch = (m.group(2) or m.group(3)).lower()
        tok = (sgn_ch + ax_ch) if sgn_ch else ax_ch
        if tok in DIR_MAP:
            ax, sgn = DIR_MAP[tok]
            rest = (s[:m.start()] + ' ' + s[m.end():]).strip()
            return ax, sgn, rest
    return None, None, s


def split_sign_and_mag(expr: sp.Expr):
    const_subs = {
        sp.Symbol('mu0', positive=True): MU0_VAL,
        sp.Symbol('eps0', positive=True): EPS0_VAL,
        sp.Symbol('k_e', positive=True): KE_VAL,
    }
    e_sub = expr.subs(const_subs)
    syms = sorted(e_sub.free_symbols, key=lambda x: x.name)
    subs = {sym: 2.37 + 0.71 * i for i, sym in enumerate(syms)}
    try:
        v = complex(e_sub.evalf(subs=subs))
        if abs(v.imag) < 1e-6 and v.real < 0:
            return -1, -expr
    except Exception:
        pass
    return 1, expr


def compare_mag_dir_pair(ref_expr: sp.Expr, ref_ax, ref_sgn, cand_expr: sp.Expr, cand_ax, cand_sgn, strict=False):
    rs, rm = split_sign_and_mag(ref_expr)
    cs, cm = split_sign_and_mag(cand_expr)
    mag_ok, mag_mode, mag_det = sg07.compare_sympy_formulas(rm, cm)
    if mag_ok is False:
        return False, f'mag_mismatch:{mag_mode}', mag_det
    if mag_ok is None:
        return None, f'mag_abstain:{mag_mode}', mag_det
    if ref_ax is None:
        return True, 'mag_only_ok', mag_det
    if cand_ax is None:
        if strict:
            return False, 'dir_missing_strict', f'ref_dir={ref_ax}{ref_sgn:+d}'
        return None, 'dir_missing_abstain', f'ref_dir={ref_ax}{ref_sgn:+d}'
    eff_ref_sgn = ref_sgn * rs
    eff_cand_sgn = cand_sgn * cs
    if ref_ax == cand_ax and eff_ref_sgn == eff_cand_sgn:
        return True, 'mag_dir_exact', f'dir={ref_ax}{eff_ref_sgn:+d}'
    return False, 'dir_mismatch', f'ref={ref_ax}{eff_ref_sgn:+d},cand={cand_ax}{eff_cand_sgn:+d}'


def grade_mag_dir_v2(gen: str, reference: str, final: str, strict=False):
    ref_ax, ref_sgn, ref_rest = extract_unit_dir(reference)
    ref_rest = re.sub(r'\band\s+(?:it\s+acts|is)\s+in\s+the\s*(?:direction)?\s*\.?\s*$', '', ref_rest, flags=re.I).strip()
    ref_rest = re.sub(r'\s*acts\s+in\s+the\s+direction\s+and\s+has\s+a\s+magnitude\s+of\s*', ' = ', ref_rest, flags=re.I).strip()
    if '=' in ref_rest:
        rf_str = ref_rest.split('=', 1)[1].strip()
    else:
        m = re.search(r'\bis\s+(.+?)\.?\s*$', ref_rest)
        rf_str = m.group(1).strip() if m else ref_rest
    ref_expr = parse_formula_v2(rf_str)
    if ref_expr is None:
        return None, 'magdir_ref_parse_fail', rf_str[:80]

    cand_box = extract_boxed(strip_extractor_wrappers(final))
    cand_ax, cand_sgn, cand_rest = extract_unit_dir(cand_box)
    if cand_ax is None:
        cand_ax, cand_sgn, _ = extract_unit_dir(final)
    cand_rest = re.sub(r'(?:and\s+)?(?:acts?\s+)?in\s+the\s*\.?\s*$', '', cand_rest, flags=re.I).strip()
    if '=' in cand_rest:
        cand_rest = cand_rest.rsplit('=', 1)[1].strip()
    cand_expr = parse_formula_v2(cand_rest)
    if cand_expr is None:
        return None, 'magdir_cand_parse_fail', cand_rest[:80]
    return compare_mag_dir_pair(ref_expr, ref_ax, ref_sgn, cand_expr, cand_ax, cand_sgn, strict=strict)


# --- 3. Piecewise Region Extraction Helpers ---
def extract_piecewise_lines(s: str):
    s0 = extract_boxed(strip_extractor_wrappers(s))
    mc = re.search(r'\\begin\{(?:cases|aligned|array)\}(?:\{[^}]*\})?(.+?)\\end\{(?:cases|aligned|array)\}', s0, re.S)
    pairs = []
    if mc:
        body = mc.group(1)
        for ln in re.split(r'\\\\', body):
            ln = ln.strip()
            if not ln:
                continue
            parts = ln.split('&')
            if len(parts) >= 2:
                e_part = parts[0].strip()
                c_part = ' '.join(parts[1:]).strip()
                if not e_part or (len(e_part) <= 3 and c_part.lstrip().startswith('=')):
                    m = re.split(r'\\quad|\\qquad|\\text\{|\bfor\b|\bif\b|\bwhen\b', c_part, maxsplit=1, flags=re.I)
                    e_part = m[0].lstrip('=').strip()
                    c_part = m[1].strip() if len(m) > 1 else ''
            else:
                m = re.split(r'\\quad|\\text\{|\bfor\b|\bif\b|\bwhen\b', ln, maxsplit=1, flags=re.I)
                e_part = m[0].strip()
                c_part = m[1].strip() if len(m) > 1 else ''
            if '=' in e_part:
                e_part = e_part.rsplit('=', 1)[1].strip()
            if e_part:
                pairs.append((e_part, c_part))
        return pairs
    # Multi-clause inline: "When r < a, ... When ...", "B = ... for d > 0.01, B = ... for d < 0.01", "0 for inside and X for outside"
    clauses = re.split(r'(?:\.(?=\s+[A-Z])|;|\n|\band\s+(?=(?:the\s+(?:magnetic|electric)\s+field|0\b|\\boxed|\$?\s*[A-Za-z]\s*=|.{1,80}?\b(?:for|when)\s+(?:inside|outside)))|,\s*(?=\\quad|\b(?:for|if|when|inside|outside|above|below)\b|[A-Za-z]\s*=))', s0, flags=re.I)
    if len(clauses) >= 2:
        for cl in clauses:
            cl = cl.strip()
            if not cl:
                continue
            # Handle "There is no magnetic field outside of the solenoid" -> expr=0, cond=outside
            if re.search(r'\bno\s+(?:magnetic|electric)\s+field\b', cl, re.I):
                pairs.append(('0', cl))
                continue
            # Handle Eq(a, b) inside a clause
            eq_f = extract_eq_formula(cl)
            m = re.search(r'(?:for|if|when)\s+([^,=\n]+)', cl, re.I)
            cond = m.group(1).strip() if m else cl
            if eq_f is not None:
                pairs.append((eq_f, cond))
                continue
            e_part = cl
            if m:
                e_part = (cl[:m.start()] + ' ' + cl[m.end():]).strip()
            if '=' in e_part:
                e_part = e_part.rsplit('=', 1)[1].strip()
            elif re.search(r'\bis\s+(.+)', e_part, re.I):
                e_part = re.search(r'\bis\s+(.+)', e_part, re.I).group(1).strip()
            if e_part:
                pairs.append((e_part, cond))
    return pairs


def grade_coaxial_v2(gen: str, reference: str, final: str, strict=False):
    rf_str = extract_eq_formula(reference)
    if not rf_str:
        return None, 'coax_ref_fail', reference[:80]
    ref_expr = parse_formula_v2(rf_str)
    if ref_expr is None:
        return None, 'coax_ref_parse_fail', rf_str[:80]

    pairs = extract_piecewise_lines(final)
    if len(pairs) >= 2:
        zeros = [p for p in pairs if is_zero_str(p[0])]
        nonzeros = [p for p in pairs if not is_zero_str(p[0])]
        if len(nonzeros) != 1:
            return False, 'coax_wrong_nz_count', str(pairs)[:100]
        if len(zeros) == 0:
            return False, 'coax_no_zero_regions', str(pairs)[:100]
        nz_expr_s, nz_cond = nonzeros[0]
        # Verify the nonzero region is explicitly a middle/bounded region (2 inequalities or 'between')
        nz_norm = nz_cond.replace('\\leq', '<').replace('\\le', '<').replace('≤', '<').replace('\\geq', '>').replace('\\ge', '>').replace('≥', '>')
        is_middle = ((nz_norm.count('<') + nz_norm.count('>') >= 2) and not re.search(r'\b0\s*<', nz_norm)) or bool(re.search(r'\bbetween\b|\band\b', nz_norm, re.I))
        if not is_middle:
            return False, 'coax_nz_not_middle_region', f'cond={nz_cond[:60]}'
        _, _, nz_str = extract_unit_dir(nz_expr_s)
        cand_expr = parse_formula_v2(nz_str)
        if cand_expr is None:
            return None, 'coax_cand_parse_fail', nz_str[:80]
        ok, mode, det = sg07.compare_sympy_formulas(ref_expr, cand_expr)
        if ok is True:
            has_else = any(re.search(r'\b(?:else|elsewhere|other|otherwise|outside)\b', p[1], re.I) for p in zeros)
            if len(zeros) >= 2 or has_else:
                return True, f'coax_pw_ok:{mode}', det
            return (False if strict else None), 'coax_pw_partial_zero', det
        return ok, f'coax_pw:{mode}', det

    cand_box = extract_boxed(strip_extractor_wrappers(final))
    _, _, cand_clean = extract_unit_dir(cand_box)
    if '=' in cand_clean:
        cand_clean = cand_clean.rsplit('=', 1)[1].strip()
    cand_expr = parse_formula_v2(cand_clean)
    if cand_expr is None:
        return None, 'coax_single_parse_fail', cand_clean[:80]
    ok, mode, det = sg07.compare_sympy_formulas(ref_expr, cand_expr)
    if ok is None and mode == 'formula_sym_mismatch' and len(ref_expr.free_symbols - cand_expr.free_symbols) >= 2:
        ok = False
    if ok is False:
        return False, f'coax_single_wrong:{mode}', det
    if ok is True:
        return (False, 'coax_single_missing_zeros_strict', det) if strict else (None, 'coax_single_missing_zeros_abstain', det)
    return None, f'coax_single_abstain:{mode}', det


def grade_solenoid_toroid_v2(gen: str, reference: str, final: str, strict=False):
    m = re.search(r'(?:solenoid|toroid)\s+(?:the\s+magnetic\s+field\s+)?is\s+((?:[^\.\n]|\.(?=\d))+?)\.', reference, re.I)
    if not m:
        return None, 'sol_ref_fail', reference[:80]
    ref_expr = parse_formula_v2(m.group(1).strip())
    if ref_expr is None:
        return None, 'sol_ref_parse_fail', m.group(1)[:80]

    pairs = extract_piecewise_lines(final)
    if len(pairs) >= 2:
        inside_e = outside_e = None
        for e_s, c_s in pairs:
            cl = c_s.lower()
            if 'outside' in cl or '>' in cl or 'else' in cl or 'other' in cl:
                outside_e = e_s
            elif 'inside' in cl or '<' in cl:
                inside_e = e_s
        if inside_e is None or outside_e is None:
            zeros = [p for p in pairs if is_zero_str(p[0])]
            nonzeros = [p for p in pairs if not is_zero_str(p[0])]
            if not zeros or not nonzeros:
                return False, 'sol_pw_missing_zero_or_nz', str(pairs)[:100]
            inside_e, outside_e = nonzeros[0][0], zeros[0][0]
        if not is_zero_str(outside_e):
            return False, 'sol_outside_nonzero', f'in={inside_e},out={outside_e}'
        cand_expr = parse_formula_v2(inside_e)
        if cand_expr is None:
            return None, 'sol_cand_parse_fail', inside_e[:80]
        ok, mode, det = sg07.compare_sympy_formulas(ref_expr, cand_expr)
        return ok, f'sol_pw:{mode}', det

    cand_box = extract_boxed(strip_extractor_wrappers(final))
    if '=' in cand_box:
        cand_box = cand_box.rsplit('=', 1)[1].strip()
    cand_expr = parse_formula_v2(cand_box)
    if cand_expr is None:
        return None, 'sol_single_parse_fail', cand_box[:80]
    ok, mode, det = sg07.compare_sympy_formulas(ref_expr, cand_expr)
    if ok is False:
        return False, f'sol_single_wrong:{mode}', det
    if ok is True:
        return (False, 'sol_single_missing_out_strict', det) if strict else (None, 'sol_single_missing_out_abstain', det)
    return None, f'sol_single_abstain:{mode}', det


def grade_two_formula_regions_v2(gen: str, reference: str, final: str):
    if gen in WIRE_GENS:
        r_out = r_in = None
        for sent in re.split(r'\.(?=\s+[A-Z]|$)', reference):
            mm = re.search(r'\bis\s+(.+?)\s*$', sent.strip())
            if not mm:
                continue
            if '>' in sent:
                r_out = parse_formula_v2(mm.group(1).strip())
            elif '<' in sent:
                r_in = parse_formula_v2(mm.group(1).strip())
    else:
        m = re.search(r'for\s+[^\s]+\s*<\s*[^\s]+\s+is\s+(.+?)\s+and\s+the\s+electric\s+field\s+for\s+.+?\s+is\s+(.+?)\.?\s*$', reference, re.I)
        if not m:
            return None, 'sphere_ref_fail', reference[:80]
        r_in = parse_formula_v2(m.group(1).strip())
        r_out = parse_formula_v2(m.group(2).strip())
    if r_in is None or r_out is None:
        return None, 'tworeg_ref_parse_fail', reference[:80]

    pairs = extract_piecewise_lines(final)
    if len(pairs) < 2:
        cand_box = extract_boxed(strip_extractor_wrappers(final))
        if '=' in cand_box:
            cand_box = cand_box.rsplit('=', 1)[1].strip()
        ce = parse_formula_v2(cand_box)
        if ce is not None:
            ok1, _, _ = sg07.compare_sympy_formulas(r_in, ce)
            ok2, _, _ = sg07.compare_sympy_formulas(r_out, ce)
            if ok1 is False and ok2 is False:
                return False, 'tworeg_single_wrong', cand_box[:80]
        return None, 'tworeg_cand_not_pw', final[:80]

    c_in = c_out = None
    for e_s, c_s in pairs:
        cl = c_s.lower()
        if gen in WIRE_GENS:
            if '>' in cl or 'outside' in cl:
                c_out = parse_formula_v2(e_s)
            elif '<' in cl or 'inside' in cl:
                c_in = parse_formula_v2(e_s)
        else:
            if cl.count('<') >= 2 or '>' in cl:
                c_out = parse_formula_v2(e_s)
            elif '<' in cl:
                c_in = parse_formula_v2(e_s)
    if (c_in is None or c_out is None) and len(pairs) == 2:
        c_in = parse_formula_v2(pairs[0][0])
        c_out = parse_formula_v2(pairs[1][0])
    if c_in is None or c_out is None:
        return None, 'tworeg_cand_parse_fail', str(pairs)[:100]

    ok_in, m_in_s, d_in = sg07.compare_sympy_formulas(r_in, c_in)
    ok_out, m_out_s, d_out = sg07.compare_sympy_formulas(r_out, c_out)
    if ok_in is True and ok_out is True:
        return True, 'tworeg_both_ok', f'{d_in};{d_out}'
    if ok_in is False or ok_out is False:
        return False, f'tworeg_mismatch:{ok_in},{ok_out}', f'{m_in_s};{m_out_s}'
    return None, f'tworeg_abstain:{m_in_s},{m_out_s}', ''


def grade_two_region_dir_v2(gen: str, reference: str, final: str, strict=False):
    sents = [s.strip() for s in re.split(r'(?<=\.)\s+|(?=The\s+magnetic\s+field\s+(?:above|below))', reference) if s.strip()]
    ab_s = next((s for s in sents if 'above' in s.lower()), None)
    bl_s = next((s for s in sents if 'below' in s.lower()), None)
    if not ab_s or not bl_s:
        return None, 'twodir_ref_fail', reference[:80]
    def _parse_dir_sent(sent):
        ax, sgn, rest = extract_unit_dir(sent)
        rest = re.sub(r'\band\s+(?:it\s+acts|acts|is)\s+in\s+the\s*(?:direction)?\s*\.?\s*$', '', rest, flags=re.I).strip().rstrip('.')
        rest = re.sub(r'acts\s+in\s+the\s+direction\s+and\s+has\s+a\s+magnitude\s+of', '=', rest, flags=re.I)
        if '=' in rest:
            f = rest.rsplit('=', 1)[1].strip()
        else:
            mm = re.search(r'\bis\s+(.+?)\.?$', rest, re.I)
            f = mm.group(1).strip() if mm else rest
        return ax, sgn, parse_formula_v2(f), f
    ab_ax, ab_sgn, r_ab, ab_rest = _parse_dir_sent(ab_s)
    bl_ax, bl_sgn, r_bl, bl_rest = _parse_dir_sent(bl_s)
    if r_ab is None or r_bl is None:
        return None, 'twodir_ref_parse_fail', f'{ab_rest[:40]}|{bl_rest[:40]}'

    # Check explicit "above ... below ..." split in candidate (including reflexivity on reference!)
    c_ab_m = re.search(r'above[^\.]*?is\s+(.+?)(?=The\s+magnetic\s+field\s+below|$)', final, re.I)
    c_bl_m = re.search(r'below[^\.]*?is\s+(.+?)$', final, re.I)
    c_ab = c_ab_m.group(1).strip() if c_ab_m else None
    c_bl = c_bl_m.group(1).strip() if c_bl_m else None

    if not (c_ab and c_bl):
        pairs = extract_piecewise_lines(final)
        if len(pairs) >= 2:
            for e_s, c_s in pairs:
                cl = (e_s + ' ' + c_s).lower()
                if 'above' in cl or 'z >' in cl or '> 0' in cl:
                    c_ab = e_s
                elif 'below' in cl or 'z <' in cl or '< 0' in cl:
                    c_bl = e_s

    if c_ab and c_bl:
        c_ab_ax, c_ab_sgn, c_ab_r = extract_unit_dir(c_ab)
        c_bl_ax, c_bl_sgn, c_bl_r = extract_unit_dir(c_bl)
        c_ab_r = re.sub(r'\band\s+acts\s+in\s+the\s*\.?\s*$', '', c_ab_r, flags=re.I).strip().rstrip('.')
        c_bl_r = re.sub(r'\band\s+acts\s+in\s+the\s*\.?\s*$', '', c_bl_r, flags=re.I).strip().rstrip('.')
        if '=' in c_ab_r: c_ab_r = c_ab_r.rsplit('=', 1)[1].strip()
        if '=' in c_bl_r: c_bl_r = c_bl_r.rsplit('=', 1)[1].strip()
        e_ab = parse_formula_v2(c_ab_r)
        e_bl = parse_formula_v2(c_bl_r)
        if e_ab is not None and e_bl is not None:
            ok1, m1, d1 = compare_mag_dir_pair(r_ab, ab_ax, ab_sgn, e_ab, c_ab_ax, c_ab_sgn, strict=strict)
            ok2, m2, d2 = compare_mag_dir_pair(r_bl, bl_ax, bl_sgn, e_bl, c_bl_ax, c_bl_sgn, strict=strict)
            if ok1 is True and ok2 is True:
                return True, 'twodir_both_ok', f'{d1};{d2}'
            if ok1 is False or ok2 is False:
                return False, f'twodir_mismatch:{m1},{m2}', f'{d1};{d2}'
            return None, f'twodir_abstain:{m1},{m2}', ''

    cand_s = extract_boxed(strip_extractor_wrappers(final))
    _, _, c_clean = extract_unit_dir(cand_s)
    if '=' in c_clean:
        c_clean = c_clean.rsplit('=', 1)[1].strip()
    ce = parse_formula_v2(c_clean)
    if ce is not None:
        _, rm = split_sign_and_mag(r_ab)
        _, cm = split_sign_and_mag(ce)
        ok_m, m_m, d_m = sg07.compare_sympy_formulas(rm, cm)
        if ok_m is False:
            return False, f'twodir_single_wrong:{m_m}', d_m
        if ok_m is True:
            return (False, 'twodir_single_missing_region_strict', d_m) if strict else (None, 'twodir_single_missing_region_abstain', d_m)
    return None, 'twodir_cand_parse_fail', cand_s[:80]


def sympy_grade_v2(gen: str, question: str, reference: str, final, strict: bool = False):
    if final is None or not str(final).strip():
        if gen not in sg07.BOOL_GENS and is_invalid_ref(reference):
            return None, 'ref_invalid_nan_or_inf', str(reference)[:80]
        return False, 'no_final', ''
    final_s = str(final).strip()

    if gen in sg07.BOOL_GENS:
        return sg07.grade_bool(reference, final_s)
    if is_invalid_ref(reference):
        return None, 'ref_invalid_nan_or_inf', str(reference)[:80]
    if gen in sg07.SCALAR_GENS:
        cleaned_final = strip_extractor_wrappers(final_s)
        return sg07.sympy_grade(gen, question, reference, cleaned_final)

    if gen in EFP_GENS:
        return grade_efp_v2(reference, final_s, strict=strict)
    if gen in VECTOR_GENS:
        return grade_normal_vector_v2(reference, final_s)
    if gen in COAXIAL_GENS:
        return grade_coaxial_v2(gen, reference, final_s, strict=strict)
    if gen in TWO_REGION_ZERO_OUT_GENS:
        return grade_solenoid_toroid_v2(gen, reference, final_s, strict=strict)
    if gen in WIRE_GENS or gen in SPHERE_GENS:
        return grade_two_formula_regions_v2(gen, reference, final_s)
    if gen in TWO_REGION_DIR_GENS:
        return grade_two_region_dir_v2(gen, reference, final_s, strict=strict)
    if gen in MAG_DIR_GENS:
        return grade_mag_dir_v2(gen, reference, final_s, strict=strict)

    if gen in SINGLE_FORMULA_GENS:
        rf_str = sg07.extract_ref_formula(gen, reference)
        if not rf_str:
            rf_str = extract_eq_formula(reference)
        cleaned_final = strip_extractor_wrappers(final_s)
        cf_str = sg07.extract_cand_formula(gen, cleaned_final)
        if not rf_str or not cf_str:
            return None, 'formula_extract_fail', f'rf={bool(rf_str)},cf={bool(cf_str)}'
        rexpr = parse_formula_v2(rf_str)
        cexpr = parse_formula_v2(cf_str)
        if rexpr is None or cexpr is None:
            return None, 'formula_parse_fail', f'r_ok={rexpr is not None},c_ok={cexpr is not None}'
        return sg07.compare_sympy_formulas(rexpr, cexpr)

    return None, 'abstain_unhandled', gen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--e05', required=True)
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = {
        'qwen3-8b': [f'{a.e05}/graded_qwen3-8b.part00.jsonl', f'{a.e05}/graded_qwen3-8b.part01.jsonl'],
        'qwen3-14b': [f'{a.e05}/graded_qwen3-14b.part00.jsonl', f'{a.e05}/graded_qwen3-14b.part01.jsonl'],
        'qwen3-8b-lora': [f'{a.e05}/graded_qwen3-8b-lora.jsonl'],
    }
    for name, paths in files.items():
        rows = []
        for p in paths:
            with open(p) as fh:
                rows.extend(json.loads(l) for l in fh)
        out_path = os.path.join(a.out, f'sympy_v2_{name}.jsonl')
        n_def = n_true = n_def_strict = n_true_strict = 0
        with open(out_path, 'w') as fh:
            for r in rows:
                v, mode, detail = sympy_grade_v2(r['gen'], r['question'], r['reference'], r.get('final'), strict=False)
                vs, modes, _ = sympy_grade_v2(r['gen'], r['question'], r['reference'], r.get('final'), strict=True)
                if v is not None:
                    n_def += 1
                    n_true += int(v)
                if vs is not None:
                    n_def_strict += 1
                    n_true_strict += int(vs)
                fh.write(json.dumps({
                    'id': r['id'],
                    'gen': r['gen'],
                    'kind': r['kind'],
                    'sympy_v2_ok': v,
                    'sympy_v2_mode': mode,
                    'sympy_v2_detail': detail[:200],
                    'sympy_v2_strict_ok': vs,
                    'sympy_v2_strict_mode': modes,
                }, ensure_ascii=False) + '\n')
        print(f'[SymPy v2] {name}: total={len(rows)}, defined={n_def} ({100*n_def/len(rows):.1f}%), true={n_true} | strict_def={n_def_strict} ({100*n_def_strict/len(rows):.1f}%)', flush=True)


if __name__ == '__main__':
    main()
