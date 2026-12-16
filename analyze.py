"""Summarize all prespecified contrasts, including losses and trivial controls."""

from pathlib import Path
from statistics import median, mean
import json

R = Path(__file__).resolve().parent
raw = json.loads((R / "results/first-results.json").read_text())
assert raw["complete"] and len(raw["cases"]) == 288
floor = raw["floor"]


def chosen(case, policy):
    return next(x for x in case["candidates"] if x["id"] == case["selected"][policy])


def contrast(cases, left, right, field="observed_error"):
    counts = {"lower": 0, "tie": 0, "higher": 0}
    records = []
    for case in cases:
        a, b = chosen(case, left), chosen(case, right)
        av, bv = a[field], b[field]
        direction = (
            "tie"
            if (av < floor and bv < floor) or abs(av - bv) <= floor
            else ("lower" if av < bv else "higher")
        )
        counts[direction] += 1
        records.append(
            {
                "id": case["case"]["id"],
                "left_error": av,
                "right_error": bv,
                "direction": direction,
                "left_length": a["length"],
                "right_length": b["length"],
            }
        )
    return {
        "left": left,
        "right": right,
        "metric": field,
        "cases": len(cases),
        "directions": counts,
        "median_left_error": median(r["left_error"] for r in records),
        "median_right_error": median(r["right_error"] for r in records),
        "mean_left_length": mean(r["left_length"] for r in records),
        "mean_right_length": mean(r["right_length"] for r in records),
        "records": records,
    }


primary = [c for c in raw["cases"] if c["case"]["primary"]]
assert len(primary) == 72
out = {
    "primary": contrast(primary, "paper_budget", "paper_fixed"),
    "stronger_older_control": contrast(primary, "paper_budget", "older_budget"),
    "ordinary_control": contrast(primary, "paper_budget", "ordinary_budget"),
    "relative_policy_vs_fixed_distortion": contrast(
        primary, "paper_relative", "paper_fixed", "observed_distortion"
    ),
    "by_noise": {},
    "relative_policy_choices": {},
    "empty_control": "All empty words have zero length and zero identity residual. This audit is not an identity compiler comparison or full synthesis result.",
    "scope": "Complete authored dependent coherent-error census; no population inference, hardware trial or full compilation/asymptotic result.",
}
for delta in ["0", "0.000001", "0.0001", "0.01"]:
    cases = [c for c in raw["cases"] if c["case"]["delta"] == delta]
    out["by_noise"][delta] = contrast(cases, "paper_budget", "paper_fixed")
    picks = {}
    for c in cases:
        row = chosen(c, "paper_relative")
        assert row["quarter_relative_eligible"]
        assert row["observed_distortion"] <= float(row["ideal_interval"][0]) / 4 + 1e-10
        picks[row["id"]] = picks.get(row["id"], 0) + 1
    out["relative_policy_choices"][delta] = picks
out["ordinary_control_exact_choice_tie"] = all(
    c["selected"]["paper_budget"] == c["selected"]["ordinary_budget"]
    for c in raw["cases"]
)
assert out["ordinary_control_exact_choice_tie"]
(R / "results/first-analysis.json").write_text(json.dumps(out, indent=2) + "\n")
print(
    json.dumps(
        {
            k: {z: v for z, v in out[k].items() if z != "records"}
            for k in [
                "primary",
                "stronger_older_control",
                "ordinary_control",
                "relative_policy_vs_fixed_distortion",
            ]
        },
        indent=2,
    )
)
print("Relative choices", json.dumps(out["relative_policy_choices"]))
