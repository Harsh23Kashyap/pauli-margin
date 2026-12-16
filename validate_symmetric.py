"""Reconstruct literal words, numerical products, bounds and choices independently."""

from pathlib import Path
from functools import lru_cache
from itertools import permutations
from decimal import Decimal, Context, ROUND_CEILING
import json, hashlib, math
import numpy as np
import mpmath as mp

R = Path(__file__).resolve().parent
mp.mp.dps = 500
UP = Context(prec=200, rounding=ROUND_CEILING)


@lru_cache(None)
def source_word(family, depth, axis):
    if family == "empty":
        return ""
    if family == "paper":
        if depth == 1:
            return "U"
        previous = ("ZXY" if (depth - 1) % 2 else "YZX")["XYZ".index(axis)]
        child = source_word(family, depth - 1, previous)
        return axis + child + axis + child
    if depth == 0:
        return "U"
    child = source_word(family, depth - 1, axis)
    return (
        axis[0]
        + child
        + axis[0]
        + axis[1]
        + child
        + axis[1]
        + axis[2]
        + child
        + axis[2]
        + child
    )


P = {
    "X": np.array([[0, 1], [1, 0]], dtype=complex),
    "Y": np.array([[0, -1j], [1j, 0]], dtype=complex),
    "Z": np.array([[1, 0], [0, -1]], dtype=complex),
}


def phi(a, v, library=np):
    x, y, z = v
    return library.array([[a - 1j * z, -y - 1j * x], [y - 1j * x, a + 1j * z]])


def values(spec):
    direction = np.array(spec["direction"], dtype=float)
    r = 1 / spec["radius_denominator"]
    u = phi(math.sqrt(1 - r * r), r * direction / np.linalg.norm(direction))
    gates = {"U": u}
    delta = float(spec["delta"])
    for p, direction in zip("XYZ", spec["error_axes"]):
        direction = np.array(direction, dtype=float)
        gates[p] = (
            phi(
                math.sqrt(1 - delta * delta),
                delta * direction / np.linalg.norm(direction),
            )
            @ P[p]
        )
        assert np.linalg.norm(gates[p] - P[p], 2) <= 2 * delta + 1e-14
    for gate in gates.values():
        assert np.linalg.norm(gate.conj().T @ gate - np.eye(2), 2) < 1e-14
    return gates


def ideal_error(spec, word):
    direction = spec["direction"]
    radius = mp.mpf(1) / spec["radius_denominator"]
    length = mp.sqrt(sum(x * x for x in direction))
    a = mp.sqrt(1 - radius * radius)
    x, y, z = [radius * x / length for x in direction]
    u = mp.matrix([[a - 1j * z, -y - 1j * x], [y - 1j * x, a + 1j * z]])
    gates = {p: mp.matrix(P[p].tolist()) for p in P} | {"U": u}
    matrix = mp.eye(2)
    for p in word:
        matrix = matrix * gates[p]
    # For an SU(2) matrix minus identity, its two singular values coincide.
    return mp.sqrt(
        sum(abs(matrix[i, j] - int(i == j)) ** 2 for i in range(2) for j in range(2))
        / 2
    )


for name, digest in json.loads((R / "FREEZE.json").read_text())["files"].items():
    assert hashlib.sha256((R / name).read_bytes()).hexdigest() == digest, name
for name, digest in json.loads((R / "SYMMETRIC_FREEZE.json").read_text())[
    "files"
].items():
    assert hashlib.sha256((R / name).read_bytes()).hexdigest() == digest, name
report = json.loads((R / "results/symmetric-first-results.json").read_text())
cohort = json.loads((R / "symmetric-cohort.json").read_text())["cases"]
assert report["complete"] and len(report["cases"]) == len(cohort) == 48
ideal_checked = set()
matrices = 0
for spec, case in zip(cohort, report["cases"]):
    assert spec == case["case"]
    expected_ids = {f"paper-n{n}-{p}" for n in [1, 3, 5, 7, 9] for p in "XYZ"} | {
        f"older-k{k}-" + "".join(p) for k in range(5) for p in permutations("XYZ")
    }
    assert {c["id"] for c in case["candidates"]} == expected_ids | {"empty-control"}
    gates = values(spec)
    for c in case["candidates"]:
        word = source_word(c["family"], c["depth"], c["axis"])
        assert word == c["word"] and len(word) == c["length"]
        assert len(word) - word.count("U") == c["paulis"]
        product = np.eye(2, dtype=complex)
        for p in word:
            product = product @ gates[p]
        saved = np.array([complex(a, b) for a, b in c["matrix"]]).reshape((2, 2))
        assert np.max(np.abs(saved - product)) < 2e-12
        error = float(np.linalg.norm(product - np.eye(2), 2))
        assert abs(error - c["observed_error"]) < 2e-12
        assert c["observed_below_floor"] == (c["observed_error"] < 1e-12)
        bound = min(
            Decimal(2),
            UP.add(
                Decimal(c["ideal_interval"][1]),
                UP.multiply(
                    Decimal(c["paulis"]),
                    UP.multiply(Decimal(2), Decimal(spec["delta"])),
                ),
            ),
        )
        assert bound == Decimal(c["bound_upper"])
        noise = UP.multiply(
            Decimal(c["paulis"]), UP.multiply(Decimal(2), Decimal(spec["delta"]))
        )
        assert noise == Decimal(c["noise_upper"])
        assert c["quarter_relative_eligible"] == (
            Decimal(c["ideal_interval"][0]) > 0
            and UP.multiply(Decimal(4), noise) <= Decimal(c["ideal_interval"][0])
        )
        ideal_product = np.eye(2, dtype=complex)
        ideal_gates = values(spec | {"delta": "0"})
        for symbol in word:
            ideal_product = ideal_product @ ideal_gates[symbol]
        distortion = float(np.linalg.norm(product - ideal_product, 2))
        assert abs(distortion - c["observed_distortion"]) < 2e-12
        assert distortion <= float(noise) + 1e-10
        assert error <= float(bound) + 1e-10
        key = (tuple(spec["direction"]), spec["radius_denominator"], c["id"])
        if key not in ideal_checked:
            exact = ideal_error(spec, word)
            lo, hi = [mp.mpf(x) for x in c["ideal_interval"]]
            assert lo - mp.mpf("1e-450") <= exact <= hi + mp.mpf("1e-450")
            ideal_checked.add(key)
        matrices += 1

    def choose(family, fixed=False):
        options = [
            x
            for x in case["candidates"]
            if x["family"] == family
            and (not fixed or x["depth"] == (9 if family == "paper" else 4))
        ]
        return min(
            options,
            key=lambda x: (
                Decimal(x["ideal_interval"][1]) if fixed else Decimal(x["bound_upper"]),
                x["length"],
                x["id"],
            ),
        )["id"]

    def nontrivial(family):
        options = [
            x
            for x in case["candidates"]
            if x["family"] == family and x["quarter_relative_eligible"]
        ]
        return min(
            options,
            key=lambda x: (Decimal(x["ideal_interval"][1]), x["length"], x["id"]),
        )["id"]

    assert case["selected"] == {
        "paper_fixed": choose("paper", True),
        "paper_budget": choose("paper"),
        "ordinary_budget": choose("paper"),
        "older_fixed": choose("older", True),
        "older_budget": choose("older"),
        "no_refocusing": "paper-n1-X",
        "paper_relative": nontrivial("paper"),
        "older_relative": nontrivial("older"),
        "empty_control": "empty-control",
    }
    if matrices % 1080 == 0:
        print("Validated", matrices, "candidate products", flush=True)
result = {
    "passed": True,
    "cases": 48,
    "candidate_products": matrices,
    "high_precision_ideal_residuals": len(ideal_checked),
    "independent_precision": 500,
    "ideal_reference_tolerance": "1e-450",
    "scope": "Independently rebuilt literal words, NumPy products/norms and choices; 500dps direct ideal products vs intervals. Conditional mathematical bounds, not a hardware or fullcompiler proof.",
}
(R / "results/symmetric-independent-validation.json").write_text(
    json.dumps(result, indent=2) + "\n"
)
print(result, flush=True)
