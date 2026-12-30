# Pauli Margin

A finite gate-word review desk related to Bouland, Shyaka and Zhang’s [inverse-free Solovay–Kitaev work](https://arxiv.org/abs/2610.03655v1).

The primary study covers 72 authored coherent-error scenarios. The bound-minimizing word uses 10 gates, compared with 766 for the fixed word. Its simulated residual is lower in **27 cases** and higher in **45**. The ordinary telescoping control makes the same choices and ties exactly. This study measures that tradeoff, without establishing a general compiler advantage.

[Open the interactive review desk](https://harsh23kashyap.github.io/pauli-margin/)

## What is implemented

The review desk includes finite-matrix implementations of Equation 2 and Fact 3.6, older f-word controls, a conditional relative-distortion check and the empty-identity control. It contains 288 original scenarios and a separately registered 48-scenario symmetric follow-up. At the matching primary noise parameter, the shorter rule has a higher residual in all 12 follow-up cases.

The app lets you inspect literal words, saved depth curves, conditional bounds, numerical floors and source-bound case records. Text-size and theme controls are available in the header. Notes stay in this browser, and reviews can be exported as text, JSON or HTML.

## Scope

The results come from authored, dependent simulations. No device measurements or independent population sample are included. The full compiler, constant nets, bisection, aiming routines and asymptotic exponents are outside this study. Bounds assume exact U, unitary gates and known Pauli error limits. Passing the 25% check does not establish the paper’s full aiming accuracy. Empty identity reports zero residual and zero gates, so it serves as a trivial control.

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
