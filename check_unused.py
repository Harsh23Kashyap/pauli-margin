"""Disjoint pre-cohort checks using explicit high-precision complex products."""

from decimal import Decimal
from pathlib import Path
import json
from intervals import I, input_q
from words import candidates
import mpmath as mp

mp.mp.dps = 500
P = {
    "X": mp.matrix([[0, 1], [1, 0]]),
    "Y": mp.matrix([[0, -1j], [1j, 0]]),
    "Z": mp.matrix([[1, 0], [0, -1]]),
}


def matrix(q):
    a, x, y, z = q
    return mp.matrix([[a - 1j * z, -y - 1j * x], [y - 1j * x, a + 1j * z]])


def coeff(m):
    return [
        mp.re(m[0, 0] + m[1, 1]) / 2,
        -mp.im(m[0, 1] + m[1, 0]) / 2,
        mp.re(m[1, 0] - m[0, 1]) / 2,
        mp.im(m[1, 1] - m[0, 0]) / 2,
    ]


checked = 0
for direction, denominator in [([1, 2, -3], 16), ([-4, 3, 1], 64)]:
    r = mp.mpf(1) / denominator
    v = [r * x / mp.sqrt(sum(d * d for d in direction)) for x in direction]
    q = [mp.sqrt(1 - r * r)] + v
    U = matrix(q)
    iv = input_q(direction, denominator)
    for row in candidates(iv):
        value = mp.eye(2)
        for symbol in row["word"]:
            value = value * (U if symbol == "U" else P[symbol])
        c = coeff(value)
        for x, enclosure in zip(c, row["ideal_q"]):
            assert mp.mpf(str(enclosure.lo)) <= x <= mp.mpf(str(enclosure.hi)), (
                row["id"],
                x,
                enclosure.strings(),
            )
        error = mp.sqrt(sum((x - (1 if i == 0 else 0)) ** 2 for i, x in enumerate(c)))
        assert mp.mpf(str(row["ideal"].lo)) <= error <= mp.mpf(str(row["ideal"].hi))
        checked += 1
# Directed roundoff checks against exact rational arithmetic and sqrt boundaries.
a = I(1) / I(3)
assert a.lo * Decimal(3) <= 1 <= a.hi * Decimal(3)
b = I(2).sqrt()
assert b.lo * b.lo <= 2 <= b.hi * b.hi
report = {
    "passed": True,
    "unused_fixture_candidates": checked,
    "precision_decimal": 200,
    "independent_complex_precision": 500,
    "scope": "Literal2x2 products vs interval quaternion coefficients and residuals; disjointdirections/radii, not cohortoutcomes.",
}
Path("qa").mkdir(exist_ok=True)
Path("qa/unused-fixtures.json").write_text(json.dumps(report, indent=2) + "\n")
print(report)
