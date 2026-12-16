"""Decimal intervals with outward arithmetic for small quaternion products."""

from decimal import Decimal as D, Context, ROUND_FLOOR, ROUND_CEILING

DOWN = Context(prec=200, rounding=ROUND_FLOOR)
UP = Context(prec=200, rounding=ROUND_CEILING)


class I:
    def __init__(self, lo, hi=None):
        self.lo = D(lo)
        self.hi = D(lo if hi is None else hi)
        assert self.lo <= self.hi

    @staticmethod
    def coerce(v):
        return v if isinstance(v, I) else I(v)

    def __add__(self, v):
        v = I.coerce(v)
        return I(DOWN.add(self.lo, v.lo), UP.add(self.hi, v.hi))

    __radd__ = __add__

    def __neg__(self):
        return I(self.hi.copy_negate(), self.lo.copy_negate())

    def __sub__(self, v):
        return self + -I.coerce(v)

    def __rsub__(self, v):
        return I.coerce(v) + -self

    def __mul__(self, v):
        v = I.coerce(v)
        pairs = [(a, b) for a in [self.lo, self.hi] for b in [v.lo, v.hi]]
        return I(
            min(DOWN.multiply(a, b) for a, b in pairs),
            max(UP.multiply(a, b) for a, b in pairs),
        )

    __rmul__ = __mul__

    def __truediv__(self, v):
        v = I.coerce(v)
        assert not (v.lo <= 0 <= v.hi)
        return self * I(DOWN.divide(D(1), v.hi), UP.divide(D(1), v.lo))

    def square(self):
        if self.lo <= 0 <= self.hi:
            low = D(0)
        else:
            low = min(DOWN.multiply(self.lo, self.lo), DOWN.multiply(self.hi, self.hi))
        return I(low, max(UP.multiply(self.lo, self.lo), UP.multiply(self.hi, self.hi)))

    def sqrt(self):
        assert self.lo >= 0
        # Decimal.sqrt is correctly rounded; one adjacent number encloses either endpoint.
        low = D(0) if self.lo == 0 else DOWN.next_minus(DOWN.sqrt(self.lo))
        high = D(0) if self.hi == 0 else UP.next_plus(UP.sqrt(self.hi))
        return I(low, high)

    def strings(self):
        return [str(self.lo), str(self.hi)]


def norm(q):
    return sum((x.square() for x in q), I(0)).sqrt()


def input_q(direction, r):
    radius = I(1) / I(r)
    length = I(sum(x * x for x in direction)).sqrt()
    return [(1 - radius.square()).sqrt()] + [radius * I(x) / length for x in direction]


def conjugate(q, p):
    return [q[0]] + [v if i == p else -v for i, v in enumerate(q[1:])]


def multiply(q, s):
    a, x, y, z = q
    b, u, v, w = s
    return [
        a * b - x * u - y * v - z * w,
        a * u + b * x + y * w - z * v,
        a * v + b * y + z * u - x * w,
        a * w + b * z + x * v - y * u,
    ]


def step(q, p):
    a, x, y, z = q
    return [
        [1 - 2 * x.square(), 2 * a * x, -2 * x * z, 2 * x * y],
        [1 - 2 * y.square(), 2 * y * z, 2 * a * y, -2 * x * y],
        [1 - 2 * z.square(), -2 * y * z, 2 * x * z, 2 * a * z],
    ][p]


def distance(q):
    return norm([q[0] - 1] + q[1:])
