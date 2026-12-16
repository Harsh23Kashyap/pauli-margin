"""First frozen complete-census finite-word simulation; never overwrite results."""

from pathlib import Path
from decimal import Decimal as D
import json, hashlib
from intervals import input_q, UP
from words import candidates
from simulate import gates, evaluate, error, opnorm, IDENTITY

R = Path(__file__).resolve().parent
for p, h in json.loads((R / "FREEZE.json").read_text())["files"].items():
    assert hashlib.sha256((R / p).read_bytes()).hexdigest() == h, p
for p, h in json.loads((R / "SYMMETRIC_FREEZE.json").read_text())["files"].items():
    assert hashlib.sha256((R / p).read_bytes()).hexdigest() == h, p
folder = R / "results"
folder.mkdir(exist_ok=True)
dest = folder / "symmetric-first-results.json"
assert not dest.exists(), "Retain first results; do not overwrite"
progress = (folder / "symmetric-first-progress.jsonl").open("x")
cohort = json.loads((R / "symmetric-cohort.json").read_text())["cases"]
base = {}
reports = []
for spec in cohort:
    key = (tuple(spec["direction"]), spec["radius_denominator"])
    if key not in base:
        base[key] = candidates(input_q(*key))
        ideal_gates = gates(spec | {"delta": "0"})
        for c in base[key]:
            c["ideal_matrix_float"] = evaluate(c["word"], ideal_gates)
    options = base[key]
    d = D(spec["delta"])
    values = gates(spec)
    rows = []
    for c in options:
        bound = min(
            D(2),
            UP.add(c["ideal"].hi, UP.multiply(D(c["paulis"]), UP.multiply(D(2), d))),
        )
        noise_upper = UP.multiply(D(c["paulis"]), UP.multiply(D(2), d))
        matrix = evaluate(c["word"], values)
        distortion = opnorm(
            tuple(a - b for a, b in zip(matrix, c["ideal_matrix_float"]))
        )
        assert distortion <= float(noise_upper) + 1e-10
        observed = error(matrix)
        assert observed <= float(bound) + 1e-10, (
            spec["id"],
            c["id"],
            observed,
            str(bound),
        )
        rows.append(
            {
                k: c[k]
                for k in ["id", "family", "depth", "axis", "word", "length", "paulis"]
            }
            | {
                "ideal_interval": c["ideal"].strings(),
                "noise_upper": str(noise_upper),
                "quarter_relative_eligible": c["ideal"].lo > 0
                and UP.multiply(D(4), noise_upper) <= c["ideal"].lo,
                "observed_distortion": distortion,
                "bound_upper": str(bound),
                "observed_error": observed,
                "observed_below_floor": observed < 1e-12,
                "matrix": [[v.real, v.imag] for v in matrix],
            }
        )

    rows.append(
        {
            "id": "empty-control",
            "family": "empty",
            "depth": 0,
            "axis": "none",
            "word": "",
            "length": 0,
            "paulis": 0,
            "ideal_interval": ["0", "0"],
            "noise_upper": "0",
            "quarter_relative_eligible": False,
            "observed_distortion": 0.0,
            "bound_upper": "0",
            "observed_error": 0.0,
            "observed_below_floor": True,
            "matrix": [[v.real, v.imag] for v in IDENTITY],
        }
    )

    def nontrivial(family):
        allowed = [
            c for c in rows if c["family"] == family and c["quarter_relative_eligible"]
        ]
        return min(
            allowed, key=lambda c: (D(c["ideal_interval"][1]), c["length"], c["id"])
        )["id"]

    def pick(family, fixed=False):
        allowed = [
            c
            for c in rows
            if c["family"] == family
            and (not fixed or c["depth"] == (9 if family == "paper" else 4))
        ]
        return min(
            allowed,
            key=lambda c: (
                D(c["ideal_interval"][1]) if fixed else D(c["bound_upper"]),
                c["length"],
                c["id"],
            ),
        )["id"]

    selected = {
        "paper_fixed": pick("paper", True),
        "paper_budget": pick("paper"),
        "ordinary_budget": pick("paper"),
        "older_fixed": pick("older", True),
        "older_budget": pick("older"),
        "no_refocusing": "paper-n1-X",
        "paper_relative": nontrivial("paper"),
        "older_relative": nontrivial("older"),
        "empty_control": "empty-control",
    }
    reports.append({"case": spec, "candidates": rows, "selected": selected})
    progress.write(
        json.dumps(reports[-1], separators=(",", ":"), allow_nan=False) + "\n"
    )
    progress.flush()
    if len(reports) % 24 == 0:
        print("Recorded", len(reports), "of48", flush=True)
result = {
    "complete": True,
    "cases": reports,
    "primary_count": 0,
    "floor": 1e-12,
    "bound_check_numerical_tolerance": 1e-10,
    "scope": "Authored coherent-error numerical simulation; conditional telescoping bounds, exact inputU, bounded unitaryPaulierrors. Not fullcompiler, hardware or asymptotic proof.",
}
progress.close()
dest.write_text(json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n")
print("Terminal48cases; allcandidatebounds checked", flush=True)
