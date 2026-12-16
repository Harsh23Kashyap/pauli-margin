# Pauli Margin

A finite gate-word review desk related to Bouland, Shyaka and Zhang’s [inverse-free Solovay–Kitaev work](https://arxiv.org/abs/2610.03655v1).

The original primary study has 72 authored coherent-error scenarios. A conservative bound minimizer chooses 10 gates instead of the fixed 766: **27 simulated residuals are lower, 45 higher**. The ordinary telescoping control makes exactly the same choices. This is a tradeoff diagnostic, not a uniformly better compiler.

[Open the interactive review desk](https://harsh23kashyap.github.io/pauli-margin/)

## What is implemented

Own finite matrix implementations of Equation 2 / Fact 3.6, older f-word controls, a conditional relative-distortion check and the empty-identity control. The original 288 scenarios and a separately registered 48-scenario symmetric follow-up are saved. The follow-up does not replace the original result: at the matching primary noise parameter, all 12 follow-up cases have higher error under the shorter rule.

The app lets you inspect literal words, saved depth curves, conditional bounds, numerical floors and source-bound case records. Notes remain local; text, JSON and escaped HTML reviews can be exported.

## Scope

These are authored dependent simulations, not hardware trials or independent population samples. Full Algorithms 1–4, constant nets, bisection, aiming and the paper’s asymptotic exponents are not reproduced. Bounds assume exact U, unitary gates and known Pauli error limits. The 25% check does not establish the paper’s full aiming accuracy. Empty identity is a trivial zero-residual control, not a nontrivial compiler.

## Verify and run

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python check_intervals.py
python validate.py
python validate_symmetric.py
python scripts/build_site.py
python -m http.server 8000 --directory _site
```

The two independent validators reconstruct 15,456 candidate products and check 1,288 distinct ideal residuals with 500-digit references. Building verifies all 30 protected scientific files and generates 347 explicitly allowed runtime assets. The web app checks catalogue and selected-case SHA-256 hashes before enabling controls. Do not rerun or overwrite the saved first scientific outputs as part of ordinary site maintenance.

Read [findings](FINDINGS.md), [original protocol](PROTOCOL.md), [follow-up registration](SYMMETRIC_FOLLOWUP.md), [reading coverage](SOURCE_READING.md) and [source pin](SOURCE_PIN.json). Private source PDFs and environment/QA files are excluded. Local fonts retain their licenses and provenance. Independent work by Harsh Kashyap; no affiliation implied.
