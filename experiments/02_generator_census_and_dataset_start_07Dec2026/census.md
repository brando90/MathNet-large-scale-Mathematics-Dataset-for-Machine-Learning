# Generator census (study 02)

98 of 128 generator modules are usable (original instance generated and at least 100 distinct regenerations).

| Subject | Modules | Usable |
| --- | ---: | ---: |
| mathematics/algebra | 8 | 8 |
| mathematics/linear_algebra | 5 | 5 |
| mathematics/multivariable_calculus | 28 | 25 |
| mathematics/probability | 4 | 3 |
| mathematics/single_variable_calculus | 7 | 3 |
| physics/classical_mechanics | 39 | 17 |
| physics/electricity_and_magnetism | 37 | 37 |

| **Total** | 128 | 98 |

## Modules that are not usable

| Generator | Why |
| --- | --- |
| mathematics/multivariable_calculus/Vectors/find_dot_product | NameError("name 'QAGen' is not defined") |
| mathematics/multivariable_calculus/Vectors/find_theta | SyntaxError("unmatched ')'", ('math_taxonomy/mathematics/multivariable_calculus/Vectors/find_theta.py', 19, 100, "        s |
| mathematics/multivariable_calculus/surface_integral_param | only 38 regenerations (None) |
| mathematics/probability/distinct_teams | only 0 regenerations (TypeError("QAOps.get_name() got an unexpected keyword argument 'names_list'")) |
| mathematics/single_variable_calculus/integrate_log_x_2 | original failed: TypeError("'Symbol' object is not iterable") |
| mathematics/single_variable_calculus/normal_curve | worker died, hung in one call (the 10 s alarm did not interrupt it), or exceeded the 2,400 s deadline |
| mathematics/single_variable_calculus/surface_area_minimization | original failed: TypeError("'Symbol' object is not iterable") |
| mathematics/single_variable_calculus/wire_optimization | IndentationError("expected an indented block after 'if' statement on line 72", ('math_taxonomy/mathematics/single_variable_ |
| physics/classical_mechanics/Dynamics/Atwood_machine_m1 | original failed: ValueError("Single '}' encountered in format string") |
| physics/classical_mechanics/Dynamics/Atwood_machine_m2 | original failed: ValueError("Single '}' encountered in format string") |
| physics/classical_mechanics/Dynamics/Atwood_machine_tension | original failed: ValueError("Single '}' encountered in format string") |
| physics/classical_mechanics/Dynamics/Moving Plane | SyntaxError('invalid syntax', ('math_taxonomy/physics/classical_mechanics/Dynamics/Moving Plane.py', 78, 19, '    return m_ |
| physics/classical_mechanics/Dynamics/Moving_Plane_object_acc | IndentationError('unexpected indent', ('math_taxonomy/physics/classical_mechanics/Dynamics/Moving_Plane_object_acc.py', 182 |
| physics/classical_mechanics/Dynamics/Moving_Plane_object_acc_X | IndentationError('unexpected indent', ('math_taxonomy/physics/classical_mechanics/Dynamics/Moving_Plane_object_acc_X.py', 1 |
| physics/classical_mechanics/Dynamics/Moving_Plane_object_acc_Y | IndentationError('unindent does not match any outer indentation level', ('math_taxonomy/physics/classical_mechanics/Dynamic |
| physics/classical_mechanics/Dynamics/Moving_Plane_object_acc_vect | IndentationError('unexpected indent', ('math_taxonomy/physics/classical_mechanics/Dynamics/Moving_Plane_object_acc_vect.py' |
| physics/classical_mechanics/Dynamics/calc_acceleration | original failed: SympifyError(array([ 366625, -510627,  113474,  559566,  -42429,  497952,  915707,
        373429,  101978,  341555,  925187,  152241, -334038, |
| physics/classical_mechanics/Dynamics/calc_force | original failed: SympifyError(array([ 366625, -510627,  113474,  559566,  -42429,  497952,  915707,
        373429,  101978,  341555,  925187,  152241, -334038, |
| physics/classical_mechanics/Dynamics/calc_mass | original failed: SympifyError(array([ 213890,  366625, -510627,  113474,  559566,  -42429,  497952,
        915707,  373429,  101978,  341555,  925187,  152241, |
| physics/classical_mechanics/Dynamics/min_time_slide_friction | SyntaxError("'(' was never closed", ('math_taxonomy/physics/classical_mechanics/Dynamics/min_time_slide_friction.py', 84, 3 |
| physics/classical_mechanics/Dynamics/sliding_sideways_plane | only 0 regenerations (TypeError("unhashable type: 'numpy.ndarray'")) |
| physics/classical_mechanics/Kinematics/acceleration_multi_dim | original failed: SympifyError(array([ 474, -391,  153,  949,  410,   38,  155, -136, -173,  269, -846,
       -885, -933,  265,  710, -638,  923,  728,  748,  2 |
| physics/classical_mechanics/Kinematics/calc_TA | original failed: TypeError("unsupported operand type(s) for ^: 'Add' and 'int'") |
| physics/classical_mechanics/Kinematics/calc_TB | original failed: IndexError('Replacement index 8 out of range for positional args tuple') |
| physics/classical_mechanics/Kinematics/calc_g | worker died, hung in one call (the 10 s alarm did not interrupt it), or exceeded the 2,400 s deadline |
| physics/classical_mechanics/Kinematics/calc_h | worker died, hung in one call (the 10 s alarm did not interrupt it), or exceeded the 2,400 s deadline |
| physics/classical_mechanics/Statics/Hanging_rope | original failed: ValueError("expected '}' before end of string") |
| physics/classical_mechanics/Statics/Hanging_rope_V2 | original failed: ValueError("expected '}' before end of string") |
| physics/classical_mechanics/Statics/Hanging_rope_given_height | original failed: ValueError("expected '}' before end of string") |
| physics/classical_mechanics/Statics/Hanging_rope_given_height_V2 | original failed: ValueError("expected '}' before end of string") |
