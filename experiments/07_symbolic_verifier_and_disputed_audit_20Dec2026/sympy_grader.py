"""Exp 07: Deterministic SymPy + LaTeX/numeric symbolic equivalence verifier.

Returns (verdict, mode, detail) where verdict is True, False, or None (abstain).
Zero LLM calls. Uses SymPy 1.14 + deterministic LaTeX/expression parsing +
SI physical constant substitution + seeded 8-point randomized equivalence testing.
"""
import argparse
import json
import math
import os
import re
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

TRANS = standard_transformations + (implicit_multiplication_application, convert_xor)

# SI constants for physics generators that mix numeric and symbolic constants
MU0_VAL = 4.0 * math.pi * 1e-7
EPS0_VAL = 8.854187817e-12
KE_VAL = 1.0 / (4.0 * math.pi * EPS0_VAL)

NUM_RE = re.compile(r'(?<![A-Za-z_])-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?')

SCALAR_GENS = {
    'mathematics/algebra/angle_2d_vectors',
    'mathematics/algebra/angle_3d_vectors',
    'mathematics/algebra/geometric_series',
    'mathematics/algebra/simple_2d_dot_product',
    'mathematics/algebra/simple_3d_dot_product',
    'mathematics/algebra/simple_multiply_set_variable',
    'mathematics/multivariable_calculus/airport_temperature',
    'mathematics/multivariable_calculus/area_triangle_cross_product',
    'mathematics/multivariable_calculus/line_integral_density',
    'mathematics/multivariable_calculus/polar_integral',
    'mathematics/multivariable_calculus/simple_double_integral',
    'mathematics/multivariable_calculus/simple_triple_integral',
    'mathematics/multivariable_calculus/triangle_surface_integral',
    'mathematics/probability/bayes_theorem',
    'mathematics/probability/conditional_probability',
    'mathematics/probability/dependent_probability',
    'mathematics/single_variable_calculus/integration_area',
    'physics/classical_mechanics/Kinematics/velocity_and_acceleration',
    'physics/classical_mechanics/Statics/velocity_and_acceleration',
    'physics/electricity_and_magnetism/EM_problem_1',
    'physics/electricity_and_magnetism/potential_difference_parallel_plates',
}

BOOL_GENS = {
    'mathematics/algebra/perp_dot_product',
}

VECTOR_GENS = {
    'mathematics/multivariable_calculus/normal_vector_plane',
}

MAG_DIR_GENS = {
    'physics/electricity_and_magnetism/electric_force_pointcharge',
}

SINGLE_FORMULA_GENS = {
    'mathematics/multivariable_calculus/second_order_taylor_approx',
    'physics/electricity_and_magnetism/current_flow',
    'physics/electricity_and_magnetism/diff_eq_terminal_velocity',
    'physics/electricity_and_magnetism/enclosed_current',
    'physics/electricity_and_magnetism/induced_current',
    'physics/electricity_and_magnetism/induced_emf',
}


def rel_close(a: float, b: float, rtol: float = 0.01, atol: float = 1e-9) -> bool:
    if not (math.isfinite(a) and math.isfinite(b)):
        return False
    return abs(a - b) <= rtol * abs(b) + atol


def clean_latex_to_sympy_str(s: str) -> str:
    """Convert common LaTeX math syntax into SymPy-parseable expression string."""
    s = s.strip()
    s = re.sub(r'</?answer>', ' ', s, flags=re.I)
    s = s.strip('*' + chr(96) + ' ')
    if s.startswith('<') and s.endswith('>'):
        s = s[1:-1].strip()
    s = re.sub(r'\\\[|\\\]|\\\(|\\\)', ' ', s)
    s = s.replace('$', ' ')
    idx = s.rfind('\\boxed{')
    if idx != -1:
        depth = 0
        start = idx + len('\\boxed{')
        for j in range(start, len(s)):
            if s[j] == '{':
                depth += 1
            elif s[j] == '}':
                if depth == 0:
                    s = s[start:j]
                    break
                depth -= 1
    s = s.replace('\u2212', '-').replace('\u2013', '-').replace('\u2014', '-')
    s = s.replace('\u00d7', '*').replace('\u00b7', '*').replace('\u22c5', '*')
    s = s.replace('µ_0', 'mu0').replace('μ_0', 'mu0').replace('\\mu_0', 'mu0').replace('\\mu_{0}', 'mu0')
    s = s.replace('ϵ_0', 'eps0').replace('ε_0', 'eps0').replace('\\epsilon_0', 'eps0').replace('\\varepsilon_0', 'eps0').replace('\\epsilon_{0}', 'eps0').replace('\\varepsilon_{0}', 'eps0')
    s = s.replace('π', 'pi').replace('\\pi', 'pi')
    s = s.replace('\\mathcal{E}', 'e').replace('\\mathscr{E}', 'e').replace('\\varepsilon', 'e')
    s = re.sub(r'\\hat\{[^{}]*\}', '', s)
    s = re.sub(r'\\vec\{([^{}]*)\}', r'\1', s)
    s = re.sub(r'\\(?:left|right|big|Big|bigg|Bigg|quad|qquad|,|;|!|:)\b', ' ', s)
    s = re.sub(r'\\(?:,|;|!|:)', ' ', s)
    s = re.sub(r'\\(?:text|textrm|mathrm|mathbf|boldsymbol|operatorname)\{([^{}]*)\}', r'\1', s)
    s = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)
    s = re.sub(r'(?:\\cdot|\\times|\*)\s*10\s*\^\s*\{?\s*(-?\d+)\s*\}?', r'*10**(\1)', s)
    s = re.sub(r'\\cdot|\\times', '*', s)
    s = re.sub(r'\\ln\b|\bln\b', 'log', s)
    s = re.sub(r'\\log\b', 'log', s)
    s = re.sub(r'\\sin\b', 'sin', s)
    s = re.sub(r'\\cos\b', 'cos', s)
    s = re.sub(r'\\tan\b', 'tan', s)
    s = re.sub(r'\\exp\b', 'exp', s)
    for _ in range(8):
        ns = re.sub(r'\\(?:d|t)?frac\{([^{}]*)\}\{([^{}]*)\}', r'((\1)/(\2))', s)
        ns = re.sub(r'\\sqrt\{([^{}]*)\}', r'sqrt(\1)', ns)
        if ns == s:
            break
        s = ns
    s = re.sub(r'([A-Za-z])_\{([A-Za-z0-9]+)\}', r'\1_\2', s)
    for _ in range(6):
        ns = re.sub(r'\^\{([^{}]*)\}', r'**(\1)', s)
        if ns == s:
            break
        s = ns
    s = s.replace('^', '**')
    # Strip stray unmatched leading '}' or trailing '}' from split \boxed{...} lines
    while s.lstrip().startswith('}'):
        s = s.lstrip()[1:].lstrip()
    while s.count('}') > s.count('{') and s.rstrip().endswith('}'):
        s = s.rstrip()[:-1].rstrip()
    s = s.replace('{', '(').replace('}', ')')
    s = s.strip().rstrip('.,;:')
    return s


def safe_parse_expr(s: str):
    if not s or len(s) > 350:
        return None
    words = [w for w in re.findall(r'\b[A-Za-z]{4,}\b', s) if w.lower() not in {'sqrt', 'atan', 'asin', 'acos', 'sinh', 'cosh', 'tanh', 'mu0', 'eps0', 'rational'}]
    if len(words) > 1:
        return None
    try:
        local_dict = {
            'pi': sp.pi,
            'sqrt': sp.sqrt,
            'log': sp.log,
            'ln': sp.log,
            'exp': sp.exp,
            'sin': sp.sin,
            'cos': sp.cos,
            'tan': sp.tan,
            'mu0': sp.Symbol('mu0', positive=True),
            'eps0': sp.Symbol('eps0', positive=True),
            'k_e': sp.Symbol('k_e', positive=True),
            'ke': sp.Symbol('k_e', positive=True),
            'I': sp.Symbol('I', positive=True),
            'E': sp.Symbol('E', positive=True),
            'N': sp.Symbol('N', positive=True),
            'S': sp.Symbol('S', positive=True),
            'Q': sp.Symbol('Q', positive=True),
            'O': sp.Symbol('O', positive=True),
            'C': sp.Symbol('C', positive=True),
            'e': sp.Symbol('e', positive=True),
        }
        expr = parse_expr(s, local_dict=local_dict, transformations=TRANS, evaluate=True)
        if isinstance(expr, sp.Basic) and not isinstance(expr, (sp.Tuple, sp.Rel)):
            return expr
    except Exception:
        return None
    return None


def eval_scalar_expr(s: str):
    s0 = clean_latex_to_sympy_str(s)
    is_pct = False
    if s0.endswith('%'):
        is_pct = True
        s0 = s0[:-1].strip()
    s0 = re.sub(r'\s*(?:degrees?|deg|°|m/s\^?2?|m/s|meters?|m|seconds?|s|V|volts?|N/C|N|C|A|T|W|J|items?|°C|degrees?\s+Celsius(?:\s+per\s+kilometer)?)\s*$', '', s0, flags=re.I).strip()
    expr = safe_parse_expr(s0)
    if expr is None:
        return None, None
    if expr.free_symbols - {sp.Symbol('mu0', positive=True), sp.Symbol('eps0', positive=True), sp.Symbol('k_e', positive=True)}:
        return None, None
    try:
        val = complex(expr.evalf(subs={
            sp.Symbol('mu0', positive=True): MU0_VAL,
            sp.Symbol('eps0', positive=True): EPS0_VAL,
            sp.Symbol('k_e', positive=True): KE_VAL,
        }))
        if abs(val.imag) > 1e-9:
            return None, None
        fv = float(val.real)
        if not math.isfinite(fv):
            return None, None
        if is_pct:
            fv /= 100.0
            expr = expr / 100
        return expr, fv
    except Exception:
        return None, None


def extract_ref_scalar(gen: str, question: str, reference: str):
    ref = str(reference).strip()
    ref = re.sub(r'(?:np|numpy)\.(?:u?int|float)\d+\(([^)]+)\)', r'\1', ref)
    if re.search(r'\bnan\b|\\infty|\bFalse\b|\bTrue\b', ref):
        return None, None
    expr, val = eval_scalar_expr(ref)
    if val is not None:
        return expr, val
    m = re.match(r'^(.+?)\s+is\s+(?:the|a)\b', ref, re.I)
    if m:
        expr, val = eval_scalar_expr(m.group(1))
        if val is not None:
            return expr, val
    m = re.search(r'=\s*([-+]?[\d\.eE\+\-\*/\^\(\)sqrtpi\s]+)', ref)
    if m and gen in {'mathematics/algebra/simple_multiply_set_variable', 'mathematics/probability/dependent_probability'}:
        tok = m.group(1).strip().split()[0]
        expr, val = eval_scalar_expr(tok)
        if val is not None:
            return expr, val
    m = re.search(r'\bis\s+((?:[^\.\n]|\.(?=\d))+?)(?:\s+(?:degrees?|m|V|N/C|items?|meters?))?\.?\s*$', ref, re.I)
    if m:
        expr, val = eval_scalar_expr(m.group(1))
        if val is not None:
            return expr, val
    m = re.search(r'(?:change of|travels)\s+([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)', ref, re.I)
    if m:
        expr, val = eval_scalar_expr(m.group(1))
        if val is not None:
            return expr, val
    q_nums = [float(x) for x in NUM_RE.findall(question)]
    r_nums = [float(x) for x in NUM_RE.findall(ref)]
    uniq = [x for x in r_nums if not any(abs(x - y) <= 1e-9 * max(1.0, abs(y)) for y in q_nums)]
    if len(uniq) == 1:
        return sp.Float(uniq[0]), uniq[0]
    return None, None


def extract_candidate_scalars(final: str):
    cands = []
    idx = final.rfind('\\boxed{')
    if idx != -1:
        e, v = eval_scalar_expr(final[idx:])
        if v is not None:
            cands.append((e, v, 'boxed'))
    e, v = eval_scalar_expr(final)
    if v is not None:
        cands.append((e, v, 'whole'))
    m_pre = re.match(r'^(.+?)\s+is\s+(?:the|a)\b', final.strip(), re.I)
    if m_pre:
        e, v = eval_scalar_expr(m_pre.group(1))
        if v is not None:
            cands.append((e, v, 'prose_prefix'))
    m_suf = re.search(r'\bis\s+((?:[^\.\n]|\.(?=\d))+?)(?:\s+(?:degrees?|m|V|N/C|items?|meters?))?\.?\s*$', final.strip(), re.I)
    if m_suf:
        e, v = eval_scalar_expr(m_suf.group(1))
        if v is not None:
            cands.append((e, v, 'prose_suffix'))
    m_phr = re.search(r'(?:change of|travels)\s+([-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)', final.strip(), re.I)
    if m_phr:
        e, v = eval_scalar_expr(m_phr.group(1))
        if v is not None:
            cands.append((e, v, 'prose_phrase'))
    parts = re.split(r'(?:=|\\approx|≈)', final)
    if len(parts) > 1:
        for p in reversed(parts[1:]):
            p_clean = p.strip().split(',')[0].split(';')[0].strip()
            e, v = eval_scalar_expr(p_clean)
            if v is not None:
                cands.append((e, v, 'rhs'))
                break
    for m in re.findall(r'\$([^$]+)\$|\\\(([^)]+)\\\)', final):
        seg = m[0] or m[1]
        if '=' in seg:
            seg = seg.rsplit('=', 1)[1]
        e, v = eval_scalar_expr(seg)
        if v is not None:
            cands.append((e, v, 'math_seg'))
    for pm in re.findall(r'(-?\d+(?:\.\d+)?)\s*(?:\\?%)', final):
        try:
            cands.append((sp.Float(float(pm) / 100.0), float(pm) / 100.0, 'pct'))
        except Exception:
            pass
    if not cands:
        final_m = final.replace('\u2212', '-')
        for sign, a, b in re.findall(r'(-?)\s*\\(?:d|t)?frac\{\s*(-?\d+(?:\.\d+)?)\s*\}\{\s*(-?\d+(?:\.\d+)?)\s*\}', final_m):
            if float(b) != 0:
                sgn = -1 if sign == '-' else 1
                val = sgn * float(a) / float(b)
                expr = sgn * (sp.Rational(a) / sp.Rational(b) if '.' not in a + b else sp.Float(float(a) / float(b)))
                cands.append((expr, val, 'frac'))
        for a, b in re.findall(r'(?<![A-Za-z0-9_])(-?\d+(?:\.\d+)?)\s*/\s*(-?\d+(?:\.\d+)?)(?![A-Za-z0-9_])', final_m):
            if float(b) != 0:
                cands.append((sp.Float(float(a) / float(b)), float(a) / float(b), 'slash_frac'))
        # Only fall back to bare NUM_RE when no fraction/symbolic/radical structure is present
        if not cands and not re.search(r'\\frac|\d\s*/\s*\d|\\sqrt|\bsqrt\b|\\pi|\bpi\b|\^|\bsin\b|\bcos\b|\blog\b|\bexp\b', final_m, re.I):
            s_num = re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', final_m)
            s_num = re.sub(r'\s*(?:\\times|\\cdot|\u00d7|x|\*)\s*10\s*\^\s*\{?\s*(-?\d+)\s*\}?', r'e\1', s_num)
            nums = [float(x) for x in NUM_RE.findall(s_num)]
            for x in nums:
                cands.append((sp.Float(x), x, 'num'))
    return cands


def grade_bool(reference: str, final: str):
    rl = reference.lower()
    fl = final.lower()
    ref_yes = bool(re.search(r'\byes\b', rl)) and not bool(re.search(r'\bnot\s+perpendicular\b', rl))
    ref_no = bool(re.search(r'\bno\b|\bnot\s+perpendicular\b', rl))
    if not (ref_yes ^ ref_no):
        return None, 'bool_ambiguous_ref', ''
    cand_yes = bool(re.search(r'\byes\b', fl)) or (bool(re.search(r'\bperpendicular\b|\borthogonal\b', fl)) and not bool(re.search(r'\bnot\s+(?:perpendicular|orthogonal)\b', fl)))
    cand_no = bool(re.search(r'\bno\b|\bnot\s+(?:perpendicular|orthogonal)\b|\bneither\b', fl))
    if cand_yes and not cand_no:
        return (ref_yes is True), 'bool_exact', f'ref={ref_yes},cand=True'
    if cand_no and not cand_yes:
        return (ref_no is True), 'bool_exact', f'ref={ref_yes},cand=False'
    return None, 'bool_ambiguous_cand', final[:80]


def extract_3vec(s: str):
    s = s.replace('\u2212', '-').replace('\\langle', '(').replace('\\rangle', ')').replace('⟨', '(').replace('⟩', ')')
    s = re.sub(r'\\(?:left|right)', '', s)
    m = re.findall(r'[\(\[]\s*([^,\(\)\[\]]+?)\s*,\s*([^,\(\)\[\]]+?)\s*,\s*([^,\(\)\[\]]+?)\s*[\)\]]', s)
    for tup in reversed(m):
        vals = []
        ok = True
        for comp in tup:
            _, v = eval_scalar_expr(comp)
            if v is None:
                ok = False
                break
            vals.append(v)
        if ok:
            return vals
    return None


def grade_normal_vector(reference: str, final: str):
    rv = extract_3vec(reference)
    cv = extract_3vec(final)
    if rv is None or cv is None:
        return None, 'vec_parse_fail', f'rv={rv},cv={cv}'
    cnorm = math.sqrt(sum(x * x for x in cv))
    rnorm = math.sqrt(sum(x * x for x in rv))
    if cnorm < 1e-12:
        return False, 'vec_zero', f'rv={rv},cv={cv}'
    cx = rv[1] * cv[2] - rv[2] * cv[1]
    cy = rv[2] * cv[0] - rv[0] * cv[2]
    cz = rv[0] * cv[1] - rv[1] * cv[0]
    cross_norm = math.sqrt(cx * cx + cy * cy + cz * cz)
    collinear = (rnorm > 1e-12) and (cross_norm <= 0.01 * rnorm * cnorm)
    return collinear, 'vec_collinear', f'rv={rv},cv={cv}'


def grade_mag_dir(question: str, reference: str, final: str):
    _, rval = extract_ref_scalar('physics/electricity_and_magnetism/electric_force_pointcharge', question, reference)
    if rval is None:
        return None, 'magdir_ref_fail', ''
    rl = reference.lower()
    fl = final.lower()
    ref_toward = 'toward' in rl
    ref_away = 'away' in rl
    if not (ref_toward ^ ref_away):
        return None, 'magdir_dir_ambig', ''
    cands = extract_candidate_scalars(final)
    mag_ok = any(rel_close(v, rval) for _, v, _ in cands)
    cand_toward = bool(re.search(r'toward|inward|into the|negative\s+radial|-\s*\\?hat\{?r\}?', fl))
    cand_away = bool(re.search(r'away|outward|from the|positive\s+radial|\+\s*\\?hat\{?r\}?', fl))
    if not (cand_toward ^ cand_away):
        if not mag_ok:
            return False, 'magdir_mag_wrong', f'ref={rval}'
        return None, 'magdir_cand_dir_ambig', final[:80]
    dir_ok = (ref_toward and cand_toward) or (ref_away and cand_away)
    return (mag_ok and dir_ok), 'magdir_exact', f'mag_ok={mag_ok},dir_ok={dir_ok}'


def extract_eq_rhs(text: str):
    idx = text.find('Eq(')
    if idx == -1:
        return None
    depth = 0
    start = idx + 3
    comma_pos = None
    end_pos = None
    for j in range(start, len(text)):
        ch = text[j]
        if ch == '(':
            depth += 1
        elif ch == ')':
            if depth == 0:
                end_pos = j
                break
            depth -= 1
        elif ch == ',' and depth == 0 and comma_pos is None:
            comma_pos = j
    if comma_pos is not None and end_pos is not None:
        lhs = text[start:comma_pos].strip()
        rhs = text[comma_pos + 1:end_pos].strip()
        return rhs if len(rhs) >= len(lhs) else lhs
    return None


def extract_ref_formula(gen: str, reference: str):
    ref = str(reference).strip()
    if gen == 'mathematics/multivariable_calculus/second_order_taylor_approx':
        m = re.match(r'^(.+?)\s+is the second order Taylor', ref)
        return m.group(1) if m else None
    if gen in {
        'physics/electricity_and_magnetism/b_field_coaxial_cable',
        'physics/electricity_and_magnetism/energy_flow_coaxial_cable',
        'physics/electricity_and_magnetism/power_flow_coaxial_cable',
        'physics/electricity_and_magnetism/poynting_vector_coaxial_cable',
    }:
        return extract_eq_rhs(ref)
    if gen in {
        'physics/electricity_and_magnetism/magnetic_field_solenoid',
        'physics/electricity_and_magnetism/magnetic_field_toroid',
    }:
        m = re.search(r'magnetic field is\s+([^\.\n]+?)\.', ref, re.I)
        if not m:
            m = re.search(r'solenoid is\s+([^\.\n]+?)\.', ref, re.I)
        return m.group(1) if m else None
    m = re.search(r'\bis\s+([^\.\n]+)$', ref)
    seg = m.group(1).strip() if m else ref
    if '=' in seg:
        lhs, rhs = seg.split('=', 1)
        lhs, rhs = lhs.strip(), rhs.strip()
        return rhs if len(rhs) >= len(lhs) else lhs
    return None


def extract_cand_formula(gen: str, final: str):
    s = final.strip()
    s = re.sub(r'(?:and\s+)?(?:acts?\s+)?in\s+the\s+.*$', '', s, flags=re.I)
    s = re.sub(r'⟨[^⟩]*⟩', '', s)
    mc = re.search(r'\\begin\{(?:cases|aligned)\}(.+?)\\end\{(?:cases|aligned)\}', s, re.S)
    if mc:
        body = mc.group(1)
        lines = [ln.strip() for ln in re.split(r'\\\\', body) if ln.strip()]
        nonzero = []
        for ln in lines:
            expr_part = ln.split('&')[0].strip()
            if '=' in expr_part:
                expr_part = expr_part.rsplit('=', 1)[1].strip()
            if not expr_part and '&' in ln:
                expr_part = ln.split('&', 1)[1].strip().lstrip('=').strip()
                expr_part = re.split(r'\\quad|\\text|\bfor\b|\bif\b', expr_part)[0].strip()
            if expr_part and not re.match(r'^0(?:\.0+)?(?:\s*\\?,?\s*\\?text\{[^}]*\})?$', expr_part):
                nonzero.append(expr_part)
        if nonzero:
            s = nonzero[0]
    elif gen in {
        'physics/electricity_and_magnetism/b_field_coaxial_cable',
        'physics/electricity_and_magnetism/energy_flow_coaxial_cable',
        'physics/electricity_and_magnetism/power_flow_coaxial_cable',
        'physics/electricity_and_magnetism/poynting_vector_coaxial_cable',
    }:
        segs = [seg.strip() for seg in re.split(r'[;\n]', s) if '=' in seg and not re.search(r'=\s*0\b', seg)]
        if segs:
            s = segs[-1]
    elif gen in {
        'physics/electricity_and_magnetism/magnetic_field_solenoid',
        'physics/electricity_and_magnetism/magnetic_field_toroid',
    }:
        m = re.search(r'inside[^:=]*[:=]\s*([^;,\n\.]+)', s, re.I)
        if m:
            s = m.group(1)
    idx = s.rfind('\\boxed{')
    if idx != -1:
        depth = 0
        start = idx + len('\\boxed{')
        for j in range(start, len(s)):
            if s[j] == '{':
                depth += 1
            elif s[j] == '}':
                if depth == 0:
                    s = s[start:j]
                    break
                depth -= 1
    if '=' in s:
        lhs, rhs = s.rsplit('=', 1)
        s = rhs if len(rhs.strip()) >= len(lhs.strip()) or len(lhs.strip()) <= 12 else lhs
    s = re.sub(r'(?:\\,)?\s*(?:\\text\{[^}]*\}|T|V|A|W|N/C|N|m/s|W/m\^2)\s*\.?\s*$', '', s)
    return s.strip()


def compare_sympy_formulas(ref_expr: sp.Expr, cand_expr: sp.Expr):
    const_subs = {
        sp.Symbol('mu0', positive=True): MU0_VAL,
        sp.Symbol('eps0', positive=True): EPS0_VAL,
        sp.Symbol('k_e', positive=True): KE_VAL,
    }
    r_sub = ref_expr.subs(const_subs)
    c_sub = cand_expr.subs(const_subs)

    r_syms = sorted(r_sub.free_symbols, key=lambda x: x.name)
    c_syms = sorted(c_sub.free_symbols, key=lambda x: x.name)

    r_by_low = {}
    for sym in r_syms:
        low = sym.name.lower()
        if low in r_by_low:
            r_by_low = None
            break
        r_by_low[low] = sym
    if r_by_low is not None:
        rename = {}
        ok_map = True
        for sym in c_syms:
            low = sym.name.lower()
            if low in r_by_low:
                rename[sym] = r_by_low[low]
            else:
                ok_map = False
                break
        if ok_map and len(rename) == len(r_syms):
            c_sub = c_sub.subs(rename)
            c_syms = sorted(c_sub.free_symbols, key=lambda x: x.name)

    if {s.name for s in r_syms} != {s.name for s in c_syms}:
        if len(c_syms) > len(r_syms) + 1:
            return None, 'formula_sym_mismatch', f'r={[s.name for s in r_syms]},c={[s.name for s in c_syms]}'
        if set(s.name for s in c_syms).issubset(set(s.name for s in r_syms)) and len(r_syms) > 0:
            return False, 'formula_missing_var', f'r={[s.name for s in r_syms]},c={[s.name for s in c_syms]}'
        return None, 'formula_sym_mismatch', f'r={[s.name for s in r_syms]},c={[s.name for s in c_syms]}'

    try:
        diff = sp.simplify(r_sub - c_sub)
        if diff == 0:
            return True, 'formula_exact', 'diff==0'
    except Exception:
        pass

    test_vals = [
        1.37, 2.19, 3.41, 4.73, 5.89, 7.13, 8.61, 9.47,
        1.83, 2.71, 3.97, 5.11, 6.43, 7.89, 9.13, 10.31,
    ]
    n_ok = 0
    for trial in range(8):
        subs = {sym: test_vals[(trial * 3 + idx * 5) % len(test_vals)] + 0.13 * trial for idx, sym in enumerate(r_syms)}
        by_name = {s.name: s for s in r_syms}
        if 'a' in by_name and 'b' in by_name and subs[by_name['b']] <= subs[by_name['a']]:
            subs[by_name['b']] = subs[by_name['a']] + 2.31
        try:
            rv = complex(r_sub.evalf(subs=subs))
            cv = complex(c_sub.evalf(subs=subs))
            if abs(rv.imag) > 1e-6 or abs(cv.imag) > 1e-6:
                return None, 'formula_complex_eval', ''
            if rel_close(cv.real, rv.real, rtol=0.01, atol=1e-9):
                n_ok += 1
        except Exception:
            return None, 'formula_eval_err', ''
    return (n_ok == 8), 'formula_8pt', f'matched={n_ok}/8'


def sympy_grade(gen: str, question: str, reference: str, final):
    if final is None or not str(final).strip():
        return False, 'no_final', ''
    final_s = str(final).strip()

    if gen in BOOL_GENS:
        return grade_bool(reference, final_s)
    if gen in VECTOR_GENS:
        return grade_normal_vector(reference, final_s)
    if gen in MAG_DIR_GENS:
        return grade_mag_dir(question, reference, final_s)

    if gen in SCALAR_GENS:
        rexpr, rval = extract_ref_scalar(gen, question, reference)
        if rval is None:
            return None, 'scalar_ref_fail', str(reference)[:80]
        cands = extract_candidate_scalars(final_s)
        if not cands:
            return False, 'scalar_no_cand_num', final_s[:80]
        structured = [c for c in cands if c[2] in {'boxed', 'whole', 'prose_prefix', 'prose_suffix', 'prose_phrase', 'rhs', 'math_seg'}]
        pool = structured if structured else cands
        for cexpr, cval, src in pool:
            if rexpr is not None and cexpr is not None:
                try:
                    if sp.simplify(rexpr - cexpr) == 0:
                        return True, f'scalar_exact_{src}', f'ref={rval},cand={cval}'
                except Exception:
                    pass
            if rel_close(cval, rval, rtol=0.01, atol=1e-9):
                return True, f'scalar_tol_{src}', f'ref={rval},cand={cval}'
        best = min(cands, key=lambda c: abs(c[1] - rval))
        rel_err = abs(best[1] - rval) / max(abs(rval), 1e-12)
        return False, 'scalar_mismatch', f'ref={rval:.6g},best={best[1]:.6g},rel_err={rel_err:.4f}'

    if gen in SINGLE_FORMULA_GENS:
        rf_str = extract_ref_formula(gen, reference)
        cf_str = extract_cand_formula(gen, final_s)
        if not rf_str or not cf_str:
            return None, 'formula_extract_fail', f'rf={bool(rf_str)},cf={bool(cf_str)}'
        rexpr = safe_parse_expr(clean_latex_to_sympy_str(rf_str))
        cexpr = safe_parse_expr(clean_latex_to_sympy_str(cf_str))
        if rexpr is None or cexpr is None:
            return None, 'formula_parse_fail', f'r_ok={rexpr is not None},c_ok={cexpr is not None}'
        return compare_sympy_formulas(rexpr, cexpr)

    return None, 'abstain_multipart_physics', gen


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
        out_path = os.path.join(a.out, f'sympy_{name}.jsonl')
        n_def = n_true = 0
        with open(out_path, 'w') as fh:
            for r in rows:
                v, mode, detail = sympy_grade(r['gen'], r['question'], r['reference'], r.get('final'))
                if v is not None:
                    n_def += 1
                    n_true += int(v)
                fh.write(json.dumps({
                    'id': r['id'],
                    'gen': r['gen'],
                    'kind': r['kind'],
                    'sympy_ok': v,
                    'sympy_mode': mode,
                    'sympy_detail': detail[:200],
                }, ensure_ascii=False) + '\n')
        print(f'[SymPy] {name}: total={len(rows)}, defined={n_def} ({100*n_def/len(rows):.1f}%), true={n_true}', flush=True)


if __name__ == '__main__':
    main()
