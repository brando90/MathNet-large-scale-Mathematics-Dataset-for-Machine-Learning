"""Build ISO_v2: repaired isomorphic perturbations of the 45 MathNet originals (Exp 10, Arm A).

Starts from Exp 09's iso_dataset.jsonl.
- The 29 var_rename items that passed the Exp 09 QA item audit are copied unchanged.
- The 6 defective var_rename items are rebuilt with collision-free bijective maps applied to BOTH
  question and reference (explicit, audited replacements; see REPAIRS).
- All 10 wording_only controls are replaced by genuine meaning-preserving rephrasings (WORDING_V2).
Output: iso_dataset_v2.jsonl
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
E09 = os.path.join(HERE, "..", "09_isomorphic_perturbation_and_multifamily_nll_26Dec2026")
SRC = os.path.join(E09, "iso_dataset.jsonl")
OUT = os.path.join(HERE, "iso_dataset_v2.jsonl")

# Each repair: new var_map, new question, new reference, and the defect it fixes.
REPAIRS = {
    "mathematics/multivariable_calculus/airport_temperature": {
        "defect": "Exp 09 mapped x->p, colliding with the point label p(200, 200). Now x->s, y->q.",
        "var_map": {"x": "s", "y": "q"},
        "question": "Suppose that the temperature in Celsius at the point (s, q) near an airport is given by f(s, q) = 1/180 * (7400 - 4s - 9q - (0.03)sq) with distances s and q measured in kilometers. Suppose that your aircraft takes off from this airport at the location p(200, 200) and heads northeast in the direction specified by the vector v = (3, 4). What initial rate of change of temperature will you observe?",
        "reference": None,  # unchanged numeric reference
    },
    "physics/electricity_and_magnetism/current_density": {
        "defect": "Exp 09 renamed mass m->M in the question but left m in the reference (unit heuristic). Reference m now renamed to M.",
        "var_map": {"d": "h", "m": "M", "v": "u", "q": "c", "r": "R"},
        "question": None,  # Exp 09 question was already correct
        "reference": "The current density required so the the particle grazes the infinite plate is equal to J = \\frac{3183098.86183791 M u}{h c R} ⟨+i⟩",
    },
    "physics/electricity_and_magnetism/diff_eq_terminal_velocity": {
        "defect": "Exp 09 mapped v->u, colliding with the terminal speed u, and left dv(t)/dt unrenamed. Now v->s (s unused), including ds(t)/dt.",
        "var_map": {"b": "K", "v": "s", "w": "L", "r": "R", "e": "V", "m": "M"},
        "question": "There are two conducting rails separated by a distance L. At one end there is a battery which can maintain an emf V. A bar of mass M is connected to the rails. The bar conducts current between the two rails and has resistance R. It moves along the rails in the ⟨+i⟩ direction. There is a uniform magnetic field K everywhere between the rails and is directed in the ⟨+j⟩ direction. One can find a differential equation involving s(t) and ds(t)/dt if they set s(0)=0, and look for a solution of the form x+ye^(−zt), where x, y, and z are constants. From this differential equation, find the terminal speed u that the bar will approach.",
        "reference": None,
    },
    "physics/electricity_and_magnetism/differential_equation": {
        "defect": "Exp 09 renamed v(t)->u(t) but left dv(t)/dt unrenamed. Now dv(t)/dt -> du(t)/dt.",
        "var_map": {"b": "K", "v": "u", "w": "L", "r": "R", "e": "V", "m": "M"},
        "question": "There are two conducting rails separated by a distance L. At one end there is a battery which can maintain an emf V. A bar of mass M is connected to the rails. The bar conducts current between the two rails and has resistance R. It moves along the rails in the ⟨+i⟩ direction. There is a uniform magnetic field K everywhere between the rails and is directed in the ⟨+j⟩ direction. Find a differential equation involving u(t) and du(t)/dt. Set u(0)=0, and look for a solution of the form x+ye^(−zt), where you must find the constants x, y, and z.",
        "reference": None,
    },
    "physics/electricity_and_magnetism/efield_nonuniform_spheres": {
        "defect": "Exp 09 renamed free r->s but left subscripted r_1, r_2 unrenamed. Now r_1->s_1, r_2->s_2.",
        "var_map": {"r": "s"},
        "question": "A pair of concentric spheres consists of a solid sphere and a spherical shell. The solid sphere has a radius s_1 = a and carries a charge density ρ(s)= b(1−(s/a)). b is a positive constant. s is the radial distance from the center of the sphere. The spherical shell has a radius s_2 = 2a and carries a uniform area charge density σ such that the electric field is zero for s > s_2. Find the magnitudes of the electric fields in the regions where s < s_1 and where s_1 < s < s_2. Use values of a = 1 and b = 2.",
        "reference": "The electric field for s < s_1 is (-0.5*s**4 + 0.666666666666667*s**3)/s**2/ϵ_0 and the electric field for s_1 < s < s_2 is 0.166666666666667/s**2/ϵ_0.",
    },
    "physics/electricity_and_magnetism/power_flow_coaxial_cable": {
        "defect": "Exp 09 mapped current I->P, colliding with the requested power P. Now I->C (C unused).",
        "var_map": {"r": "D", "a": "N", "b": "q", "I": "C", "l": "V", "Q": "H"},
        "question": "A coaxial cable consists of two concentric long hollow cylinders of zero resistance. The inner cylinder has radius N, the outer cylinder has radius q, and the length of both cylinders is V, with V >> q. The cable transmits DC power from a battery to the circuit. The battery provides an emf e between the two conductors at one end of both cylinders. A resistor of resistance R is connected between the two conductors at the other end of both cylinders. A current C flows down the inner conductor and back up the outer conductor. The battery charges the inner conductor to a charge −H and the outer conductor to a charge +H. Calculate the power P that flows into the cable in terms of N, q, V, H, C, R, and D.",
        "reference": "When D < N, the power is 0. When q < D, the power is 0. When N < D < q, the power is Eq(P, 17975103204.483*C*H*log(q/N)/V).",
    },
}

WORDING_V2 = {
    "mathematics/algebra/geometric_series":
        "A geometric sequence begins with the terms 27, -9.0, and 3.0. What is the sum of all terms of the sequence, added to infinity?",
    "mathematics/algebra/perp_dot_product":
        "Consider the 2-d vectors v = (1, 2) and u = (-4, 2). Determine whether these two vectors are perpendicular to each other.",
    "mathematics/multivariable_calculus/area_triangle_cross_product":
        "A triangle in the x, y, z coordinate plane has vertices at (2, 0, 0), (0, 2, 0), and (0, 0, 10). What is the area of this triangle?",
    "mathematics/multivariable_calculus/polar_integral":
        "Consider the disk d of radius 10 centered around the origin, and the function 3 * (x^2 + y^2) defined on it. Using polar coordinates, evaluate the integral of this function over the area d.",
    "mathematics/multivariable_calculus/simple_double_integral":
        "In the x, y coordinate system, consider the rectangle R given by [1, 2] x [3, 5]. Integrate the function x y^{2} over the region R.",
    "mathematics/multivariable_calculus/simple_triple_integral":
        "In the x, y, z coordinate system, consider the volume V defined by [1, 5] x [2, 3] x [0, 4]. Integrate the function x^{2} + y^{2} + z^{2} over the volume V.",
    "mathematics/probability/conditional_probability":
        "Sally just graduated from high school and was accepted to three reputable colleges. The probability that Sally attends Yale is 0.2, the probability that Sally attends MIT is 0.3, and the probability that Sally attends Duke is 0.5. Sally is either happy or sad. Given that Sally attends Yale, the probability that Sally is happy is 0.4. Given that Sally attends MIT, the probability that Sally is happy is 0.5. Given that Sally attends Duke, the probability that Sally is happy is 0.6. Find the probability that Sally is happy in college.",
    "physics/electricity_and_magnetism/EM_problem_1":
        "A particle of mass m = 10 (kg) is to remain stationary in an electric field of magnitude e = 500 (N/C) directed downward. Determine the magnitude of the charge that the particle must have.",
    "physics/electricity_and_magnetism/electric_force_pointcharge":
        "A particle carries a charge of q = 5 nC. At a point that lies d = 2 m away from the particle, what are the magnitude and direction of the electric field due to the particle?",
    "physics/electricity_and_magnetism/potential_difference_parallel_plates":
        "A parallel-plate capacitor has a capacitance of 1000 pF, and each plate carries a charge of 10 µC. Find the potential difference across the capacitor.",
}


def main():
    rows = [json.loads(l) for l in open(SRC)]
    assert len(rows) == 45
    n_rep = n_word = n_kept = 0
    with open(OUT, "w") as fh:
        for r in rows:
            g = r["gen"]
            o = dict(r)
            o["id"] = r["orig_id"].replace("#", "#isov2_")
            o["exp09_iso_question"] = r["question"]
            o["exp09_iso_reference"] = r["reference"]
            if r["iso_type"] == "wording_only":
                assert g in WORDING_V2, g
                o["question"] = WORDING_V2[g]
                o["reference"] = r["orig_reference"]
                o["repair"] = "wording_only_rephrased"
                n_word += 1
            elif g in REPAIRS:
                rp = REPAIRS[g]
                o["var_map"] = rp["var_map"]
                o["question"] = rp["question"] if rp["question"] is not None else r["question"]
                o["reference"] = rp["reference"] if rp["reference"] is not None else r["reference"]
                o["repair"] = "var_rename_repaired"
                o["repair_note"] = rp["defect"]
                n_rep += 1
            else:
                o["repair"] = "var_rename_kept_from_exp09"
                n_kept += 1
            fh.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(f"ISO_v2: {n_kept} var_rename kept, {n_rep} var_rename repaired, {n_word} wording_only rephrased -> {OUT}")


if __name__ == "__main__":
    main()
