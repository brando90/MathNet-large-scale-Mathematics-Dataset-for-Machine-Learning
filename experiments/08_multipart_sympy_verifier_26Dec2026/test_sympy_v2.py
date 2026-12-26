"""Unit & Reflexivity Regression Suite for Exp 08 sympy_grader_v2.py."""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))
import sympy_grader_v2 as sg

def run_unit_tests():
    cases = [
        ("mathematics/algebra/simple_multiply_set_variable", "", "The value is -1477/10.", "147.7", False, "neg_frac_sign"),
        ("mathematics/algebra/simple_multiply_set_variable", "", "The value is 1/2.", "2", False, "frac_vs_denom"),
        ("mathematics/algebra/simple_multiply_set_variable", "", "The value is -1477/10.", "-147.7", True, "neg_frac_exact"),
        ("mathematics/algebra/simple_2d_dot_product", "", "The dot product is 2.", "<answer>2</answer>", True, "answer_tag"),
        ("mathematics/multivariable_calculus/simple_triple_integral", "", "The value of the integral over the volume V is 352.", "<352>", True, "angle_scalar"),
        ("mathematics/multivariable_calculus/normal_vector_plane", "", "A normal vector to P in the x, y, z plane is (2, 1, 3).", "<2, 1, 3>", True, "vec_exact"),
        ("mathematics/multivariable_calculus/normal_vector_plane", "", "A normal vector to P in the x, y, z plane is (2, 1, 3).", "(-4, -2, -6)", True, "vec_scaled_neg"),
        ("mathematics/multivariable_calculus/normal_vector_plane", "", "A normal vector to P in the x, y, z plane is (2, 1, 3).", "(2, 1, 4)", False, "vec_wrong"),
        ("mathematics/multivariable_calculus/normal_vector_plane", "", "A normal vector to P in the x, y, z plane is (2, 1, 3).", "(0, 0, 0)", False, "vec_zero"),
        ("physics/electricity_and_magnetism/b_field_coaxial_cable", "",
         "When r < a, the magnetic field is 0. When b < r, the magnetic field is 0. When a < r < b, the magnetic field is Eq(B, 2.0e-7*I/r).",
         "\\boxed{B = \\begin{cases} 0 & r < a \\\\ \\frac{\\mu_0 I}{2\\pi r} & a < r < b \\\\ 0 & r > b \\end{cases}}",
         True, "coax_3reg_ok"),
        ("physics/electricity_and_magnetism/b_field_coaxial_cable", "",
         "When r < a, the magnetic field is 0. When b < r, the magnetic field is 0. When a < r < b, the magnetic field is Eq(B, 2.0e-7*I/r).",
         "\\boxed{B = \\begin{cases} 0 & r < a \\\\ \\frac{\\mu_0 I}{4\\pi r} & a < r < b \\\\ 0 & r > b \\end{cases}}",
         False, "coax_3reg_wrong_factor"),
        ("physics/electricity_and_magnetism/b_field_coaxial_cable", "",
         "When D > q, the magnetic field is 0. The magnetic field is 0 when N > D. The magnetic field is Eq(2.0e-7*P/D, b) when q > D > N.",
         "\\boxed{\\frac{\\mu_0 P}{2\\pi D}}",
         None, "coax_single_matching_abstain"),
        ("physics/electricity_and_magnetism/power_flow_coaxial_cable", "",
         "When r < a, the power is 0. When b < r, the power is 0. When a < r < b, the power is Eq(P, 17975103204.483*I*Q*log(b/a)/l).",
         "\\boxed{P = I^2 R}",
         False, "coax_single_wrong"),
        ("physics/electricity_and_magnetism/magnetic_field_solenoid", "",
         "The magnetic field inside of the solenoid is µ_0*n*5. There is no magnetic field outside of the solenoid.",
         "\\boxed{B = \\begin{cases} 5 \\mu_0 n & \\text{inside} \\\\ 0 & \\text{outside} \\end{cases}}",
         True, "solenoid_ok"),
        ("physics/electricity_and_magnetism/magnetic_field_toroid", "",
         "The magnetic field inside of the toroid is (µ_0*n*5)/(2π*d). There is no magnetic field outside of the toroid.",
         "0 for inside and (mu_0*n*5)/(2*pi*d) for outside",
         False, "toroid_swapped_regions"),
        ("physics/electricity_and_magnetism/magnetic_field_wire", "",
         "The magnetic field at a distance d > 0.01 m from the axis of the wire is (µ_0*10)/(2*π*d). The magnetic field at a distance d < 0.01 m from the axis of the wire is (µ_0*10*d)/(2*π*0.0001).",
         "\\boxed{B = \\begin{cases} \\frac{\\mu_0 \\cdot 10}{2\\pi d} & d > 0.01 \\\\ \\frac{\\mu_0 \\cdot 10 d}{2\\pi (0.01)^2} & d < 0.01 \\end{cases}}",
         True, "wire_ok"),
        ("physics/electricity_and_magnetism/force_particle_infinite_plate", "",
         "The force acting on the particle above the plate is equal to F = 6.28318530717959 \\cdot 10^{-7} d j q v ⟨-k⟩",
         "\\boxed{-\\frac{1}{2} \\mu_0 d j q v \\hat{z}}",
         True, "magdir_sign_fold_ok"),
        ("physics/electricity_and_magnetism/force_particle_infinite_plate", "",
         "The force acting on the particle above the plate is equal to F = 6.28318530717959 \\cdot 10^{-7} d j q v ⟨-k⟩",
         "\\boxed{\\frac{1}{2} \\mu_0 d j q v \\hat{z}}",
         False, "magdir_wrong_sign"),
        ("physics/electricity_and_magnetism/current_flow", "",
         "The current I flowing in the loop is I = - \\frac{b v w}{r} + \\frac{e}{r}",
         "\\boxed{\\frac{\\mathcal{E} - B w v}{r}}",
         True, "mathcal_E_case"),
        ("physics/electricity_and_magnetism/b_field_coaxial_cable", "",
         "When r < a, the magnetic field is 0. When b < r, the magnetic field is 0. When a < r < b, the magnetic field is Eq(B, 2.0e-7*I/r).",
         "\\boxed{B = \\begin{cases} \\frac{\\mu_0 I}{2\\pi r} & r < a \\\\ 0 & a < r < b \\\\ 0 & r > b \\end{cases}}",
         False, "coax_swapped_inside_middle"),
        ("mathematics/multivariable_calculus/normal_vector_plane", "",
         "A normal vector to P in the x, y, z plane is (1, 0, 0).",
         "(1000, 9, 0)",
         False, "vec_tight_collinearity"),
        ("mathematics/multivariable_calculus/normal_vector_plane", "",
         "A normal vector to P in the x, y, z plane is (1, 0, 0).",
         "(1e-13, 0, 0)",
         True, "vec_tiny_collinear"),
        ("mathematics/multivariable_calculus/simple_double_integral", "",
         "The value of the integral over the region R is nan.",
         "49",
         None, "nan_ref_abstain"),
    ]
    fails = 0
    for gen, q, ref, cand, exp, name in cases:
        v, mode, det = sg.sympy_grade_v2(gen, q, ref, cand, strict=False)
        if v != exp:
            print(f"FAIL [{name}]: got {v} ({mode}: {det}), expected {exp}")
            fails += 1
    assert fails == 0, f"{fails} unit tests failed!"
    print(f"ALL {len(cases)} UNIT TESTS PASSED!")

def run_reflexivity():
    e05 = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "05_matched_recall_positive_control_start_13Dec2026", "out"))
    rows = []
    for fn in ["graded_qwen3-8b.part00.jsonl", "graded_qwen3-8b.part01.jsonl"]:
        with open(os.path.join(e05, fn)) as fh:
            rows.extend(json.loads(l) for l in fh)
    n_true = n_false = n_none = 0
    false_ex = []
    for r in rows:
        v, mode, det = sg.sympy_grade_v2(r["gen"], r["question"], r["reference"], r["reference"], strict=False)
        if v is True: n_true += 1
        elif v is False:
            n_false += 1
            if len(false_ex) < 5:
                false_ex.append((r["id"], r["gen"], mode, det, r["reference"][:100]))
        else:
            n_none += 1
    print(f"REFLEXIVITY (n={len(rows)}): True={n_true}, False={n_false}, None={n_none}")
    for ex in false_ex:
        print("  FALSE EX:", ex)
    assert n_false == 0, f"Reflexivity failed on {n_false} rows!"

if __name__ == "__main__":
    run_unit_tests()
    run_reflexivity()
