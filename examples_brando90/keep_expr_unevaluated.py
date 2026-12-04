'''
Keep a product from collapsing, for questions that must show an unsimplified step.

SymPy evaluates `x*(y/y)` to `x` unless evaluation is turned off. `evaluate=False`
and `UnevaluatedExpr` leave the written form in place. Call `.doit()` when the
solution step should simplify.

See https://stackoverflow.com/questions/36314035/python-sympy-force-sympy-to-keep-order
'''
import sympy as sp


def unsimplified_product():
    x, y = sp.symbols('x y')
    ratio = sp.Mul(y, sp.Pow(y, -1), evaluate=False)
    product = sp.Mul(x, ratio, evaluate=False)
    return product


if __name__ == '__main__':
    expr = unsimplified_product()
    print(expr)
    print(expr.doit())
