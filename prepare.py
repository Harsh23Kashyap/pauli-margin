"""Deterministic authored directions and fixed coherent-noise scenarios."""

from pathlib import Path
import hashlib, json

R = Path(__file__).resolve().parent
axes = []
for i in range(12):
    suffix = 0
    while True:
        digest = hashlib.sha256(
            f"pauli-budget-direction-2026-12-16:{i}:{suffix}".encode()
        ).digest()
        v = [int(digest[j]) % 31 - 15 for j in range(3)]
        if any(v) and v not in axes:
            break
        suffix += 1
    axes.append(v)
rows = []
for i, direction in enumerate(axes):
    for radius in [32, 128]:
        for delta in ["0", "0.000001", "0.0001", "0.01"]:
            for profile in ["common_x", "cyclic", "hashed"]:
                if profile == "common_x":
                    error_axes = [[1, 0, 0]] * 3
                elif profile == "cyclic":
                    error_axes = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
                else:
                    error_axes = []
                    for p in "XYZ":
                        h = hashlib.sha256(
                            f"pauli-budget-noise-2026-12-16:{i}:{radius}:{p}".encode()
                        ).digest()
                        v = [b % 19 - 9 for b in h[:3]]
                        assert any(v)
                        error_axes.append(v)
                rows.append(
                    {
                        "id": f"d{i:02}-r{radius}-e{delta}-{profile}",
                        "direction": direction,
                        "radius_denominator": radius,
                        "delta": delta,
                        "profile": profile,
                        "error_axes": error_axes,
                        "primary": delta == "0.0001",
                    }
                )
assert len(rows) == 288 and sum(x["primary"] for x in rows) == 72
(R / "cohort.json").write_text(
    json.dumps(
        {
            "cases": rows,
            "scope": "Authored dependent coherent-gate scenarios, not device measurements. No outcome-selected inputs.",
            "direction_namespace": "pauli-budget-direction-2026-12-16:{i}:{suffix}",
        },
        indent=2,
    )
    + "\n"
)
print("Prepared288authoredcases/72primary")
