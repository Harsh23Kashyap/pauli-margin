"""Exact-rational checks of outward interval operations and sqrt endpoints."""

from fractions import Fraction as F
from intervals import I


def inside(x, interval):
    return F(interval.lo) <= x <= F(interval.hi)


checked = 0
for bounds in [("0.1", "0.3"), ("-0.7", "0.2"), ("-1.1", "-0.4"), ("0", "0")]:
    a = I(*bounds)
    values = [F(a.lo), (F(a.lo) + F(a.hi)) / 2, F(a.hi)]
    for other in [("0.2", "0.8"), ("-1.2", "-0.3")]:
        b = I(*other)
        for x in values:
            for y in [F(b.lo), (F(b.lo) + F(b.hi)) / 2, F(b.hi)]:
                assert inside(x + y, a + b)
                assert inside(x - y, a - b)
                assert inside(x * y, a * b)
                assert inside(x / y, a / b)
                assert inside(x * x, a.square())
                checked += 5
for lo, hi in [("0", "0"), ("2", "2"), ("0.1", "100"), ("1e-180", "1e-179")]:
    root = I(lo, hi).sqrt()
    assert F(root.lo) ** 2 <= F(lo)
    assert F(root.hi) ** 2 >= F(hi)
    checked += 2
print("Exact rational interval checks:", checked)
