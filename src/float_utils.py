from math import isclose

EPSILON = 1e-9


def greater_than(a: float, b: float) -> bool:
    return a > b and not isclose(
        a, b,
        rel_tol=0.0,
        abs_tol=EPSILON,
    )


def less_than(a: float, b: float) -> bool:
    return a < b and not isclose(
        a, b,
        rel_tol=0.0,
        abs_tol=EPSILON
    )
