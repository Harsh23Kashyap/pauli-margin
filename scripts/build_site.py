"""Build a hash-linked catalogue and one small data asset per saved case."""

from pathlib import Path
from html.parser import HTMLParser
import hashlib
import json
import shutil

R = Path(__file__).resolve().parents[1]
site = R / "site"
case_dir = site / "case-data"
case_dir.mkdir(exist_ok=True)
seal = json.loads((R / "SCIENCE_SEAL.json").read_text())["files"]
for p, h in seal.items():
    assert hashlib.sha256((R / p).read_bytes()).hexdigest() == h, p
words = {}
catalog = []
for dataset, filename in [
    ("original", "first-results.json"),
    ("symmetric", "symmetric-first-results.json"),
]:
    raw = json.loads((R / "results" / filename).read_text())
    assert raw["complete"]
    for row in raw["cases"]:
        slim = []
        for c in row["candidates"]:
            if c["id"] in words:
                assert words[c["id"]] == c["word"]
            words[c["id"]] = c["word"]
            slim.append({k: v for k, v in c.items() if k not in ["word", "matrix"]})
        payload = {
            "case": row["case"],
            "dataset": dataset,
            "selected": row["selected"],
            "candidates": slim,
            "source_file": "results/" + filename,
        }
        blob = (
            json.dumps(payload, separators=(",", ":"), allow_nan=False) + "\n"
        ).encode()
        asset = "case-data/" + row["case"]["id"] + ".json"
        (site / asset).write_bytes(blob)
        catalog.append(
            {
                "id": row["case"]["id"],
                "dataset": dataset,
                "direction": row["case"]["direction"],
                "radius_denominator": row["case"]["radius_denominator"],
                "delta": row["case"]["delta"],
                "profile": row["case"]["profile"],
                "primary": row["case"]["primary"],
                "asset": asset,
                "sha256": hashlib.sha256(blob).hexdigest(),
            }
        )
assert len(catalog) == 336 and len(words) == 46
primary = json.loads((R / "results/first-analysis.json").read_text())
follow = json.loads((R / "results/symmetric-first-analysis.json").read_text())
for obj in [primary, follow]:
    for value in obj.values():
        if isinstance(value, dict):
            value.pop("records", None)
    for value in obj.get("by_noise", {}).values():
        value.pop("records", None)
index = {
    "catalog": catalog,
    "words": words,
    "primary": primary,
    "followup": follow,
    "freeze": "97cee41",
    "followup_freeze": "305eb14",
    "paper": "https://arxiv.org/abs/2610.03655v1",
    "floor": 1e-12,
    "scope": "Finite-word coherent-error simulations. The full compiler, quantum-hardware trials and asymptotic analysis are outside this study.",
}
blob = (json.dumps(index, separators=(",", ":"), allow_nan=False) + "\n").encode()
(site / "study.json").write_bytes(blob)
sha = hashlib.sha256(blob).hexdigest()
(site / "data-hash.txt").write_text(sha + "\n")
html = (
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><link rel="icon" href="favicon.svg" type="image/svg+xml"><meta name="description" content="Inspect finite Pauli cancellation words, modeled gate errors and the limits of a conservative stopping rule."><meta name="study-sha256" content="'
    + sha
    + '"><title>Pauli Margin — what survives imperfect gates?</title><style id="app-style">'
    + (site / "screen.css").read_text()
    + "</style></head><body>"
    + (site / "body.html").read_text()
    + "</body></html>"
)
for asset in ["app.js"]:
    html = html.replace(
        'src="' + asset + '"',
        'src="'
        + asset
        + "?v="
        + hashlib.sha256((site / asset).read_bytes()).hexdigest()[:16]
        + '"',
    )
(site / "index.html").write_text(html)


class Check(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []

    def handle_starttag(self, t, attrs):
        if "id" in dict(attrs):
            self.ids.append(dict(attrs)["id"])


c = Check()
c.feed(html)
assert len(c.ids) == len(set(c.ids))
files = (
    ["index.html", "app.js", "study.json", "data-hash.txt", "favicon.svg"]
    + [str(p.relative_to(site)) for p in sorted((site / "fonts").iterdir())]
    + [x["asset"] for x in catalog]
)
assert len(files) == len(set(files))
out = R / "_site"
if out.exists():
    shutil.rmtree(out)
out.mkdir()
manifest = {}
for name in files:
    p = out / name
    p.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(site / name, p)
    manifest[name] = hashlib.sha256(p.read_bytes()).hexdigest()
(R / "SITE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
print(
    "All30scientificseals match; built",
    len(files),
    "runtime files; catalogue",
    len(blob),
    "bytes",
)
