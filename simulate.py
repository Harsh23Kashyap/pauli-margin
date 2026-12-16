"""Explicit complex 2x2 products with physical Pauli symbols; no inverse gates."""

from math import sqrt

IDENTITY = (1 + 0j, 0j, 0j, 1 + 0j)
PAULI = {
    "X": (0j, 1 + 0j, 1 + 0j, 0j),
    "Y": (0j, -1j, 1j, 0j),
    "Z": (1 + 0j, 0j, 0j, -1 + 0j),
}


def mul(a, b):
    return (
        a[0] * b[0] + a[1] * b[2],
        a[0] * b[1] + a[1] * b[3],
        a[2] * b[0] + a[3] * b[2],
        a[2] * b[1] + a[3] * b[3],
    )


def phi(q):
    a, x, y, z = q
    return (a - 1j * z, -y - 1j * x, y - 1j * x, a + 1j * z)


def q_input(direction, r):
    length = sqrt(sum(x * x for x in direction))
    v = [x / (r * length) for x in direction]
    return (sqrt(1 - 1 / r**2), *v)


def gates(spec):
    u = phi(q_input(spec["direction"], spec["radius_denominator"]))
    d = float(spec["delta"])
    out = {"U": u}
    for p, direction in zip("XYZ", spec["error_axes"]):
        length = sqrt(sum(x * x for x in direction))
        error = phi((sqrt(1 - d * d), *[d * x / length for x in direction]))
        out[p] = mul(error, PAULI[p])
    return out


def evaluate(word, values):
    value = IDENTITY
    for p in word:
        value = mul(value, values[p])
    return value


def opnorm(a):
    # Largest eigenvalue of A* A, evaluated without a library SVD.
    b0 = abs(a[0]) ** 2 + abs(a[2]) ** 2
    b1 = abs(a[1]) ** 2 + abs(a[3]) ** 2
    c = a[0].conjugate() * a[1] + a[2].conjugate() * a[3]
    return sqrt(max(0, (b0 + b1 + sqrt((b0 - b1) ** 2 + 4 * abs(c) ** 2)) / 2))


def error(value):
    return opnorm(tuple(v - i for v, i in zip(value, IDENTITY)))
