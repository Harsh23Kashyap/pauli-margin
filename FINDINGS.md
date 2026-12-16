# Imperfect Paulis: shorter words do not reliably mean smaller residuals

The original primary experiment contains 72 authored scenarios at coherent-error parameter delta=0.0001. The standard bound-minimizing depth rule uses 10 primitive gates rather than the fixed construction’s 766. Its simulated distance from identity is lower in 27 cases and higher in 45. There are no ties under the prespecified 1e-12 comparison floor.

This is not an overall improvement. The mean gate count falls, but the primary comparison has more losses than gains. The ordinary telescoping-budget control makes exactly the same choices and ties every result.

## Work performed

I read the complete 31-page paper, including the proofs and all four algorithms. The implementation covers the finite self-correcting words in Equation 2 and Fact 3.6, with the older f-word cited in that paper as a matched-budget control. It does not implement the full inverse-free compiler, constant-precision nets, stick-parameter bisection or aiming routines.

The prospective freeze is private commit 97cee41. All 288 authored scenarios ran once: 12 deterministic integer directions, two initial radii, four coherent-error parameters and three error-axis profiles. The 72 cases at delta=0.0001 remain primary. Selection uses the known per-gate error bound and ideal residual enclosure, without looking at the simulated error direction.

Each case retains 46 literal candidate words and nine policies, including the empty-word control, the older construction, the identical ordinary bound rule and the relative-distortion eligibility rules. Original outputs are preserved in `results/first-results.json`.

The simulation multiplies every literal 2×2 complex gate matrix. A separate checker rebuilds all 13,248 candidate products and policy choices with NumPy. It also evaluates 1,104 distinct ideal residuals with 500-digit complex arithmetic against the 200-digit outward interval enclosures. The unused fixtures cover 90 candidate words; 368 exact-rational primitive checks test interval containment and square-root endpoints.

## What the controls show

Against the older construction using the same bound-based selection, the paper-family budget word has lower residual in 67 primary cases and higher residual in five. Both use ten gates on average. These are particular authored coherent-error scenarios and literal decompositions; they do not establish a hardware advantage or a better asymptotic compiler.

The ordinary bound control ties all 72 primary choices, as expected. It is the same standard telescoping method, not a new algorithm. The exact empty word has zero gates and zero identity residual in every case. Therefore identity residual alone is not a meaningful full compilation objective.

The paper’s words are intended to generate nontrivial small rotations. The additional relative-distortion rule requires the worst-case Pauli contribution to be at most one quarter of the ideal residual’s lower bound. At delta=0.0001, it retains only the original U word in every primary case. Its zero added-gate distortion is not evidence of useful cancellation: it declines to apply a deeper construction under that conservative condition.

The gate-error bound is deliberately worst-case, while the simulated gate errors are coherent. Such errors can cancel across a long word. Minimizing the bound need not minimize the actual residual in these scenarios; the observed losses are retained.

A posthoc description splits the original primary cases by noise profile: common-X has 9 lower/15 higher residuals, cyclic has 12/12, and hashed has 6/18. This is descriptive subgroup inspection after the primary result, with no tuning or further runs.

## Separate symmetric-seed follow-up

The original directions are generic near-identity inputs to the cancellation identity. They are not all the special symmetric seeds used for the paper’s nontrivial-stick construction. Some produce exact identity at deeper levels. This limitation is explicit and does not refute that construction.

A second prospective registration, commit 305eb14, fixes the symmetric direction (1,1,1), four radii, the same four error levels and three profiles: 48 further authored scenarios. It was registered after the original primary result was known and is not promoted to primary. All 2,208 noisy products and 184 high-precision ideal residuals pass the separate checker.

Across those 48 cases, the bound-minimizing rule has four lower, twelve tied and 32 higher residuals than the fixed deep word. At the matching delta=0.0001 setting, all twelve symmetric cases have higher residual under the shorter rule. At zero error, all twelve tie at the numerical comparison floor. The ordinary control again ties exactly. This follow-up strengthens the caution about treating a conservative bound as an actual coherent-error performance predictor.

## Arithmetic and interpretation

For a word containing m imperfect Pauli gates, the conditional upper bound is the ideal residual enclosure plus m·2delta, capped at two for unitary distance. This is the ordinary product-telescoping inequality. It assumes an exact input U, unitary gates and known individual Pauli errors no larger than 2delta. It does not estimate a real device’s calibration uncertainty.

The independent reference uses an explicit 1e-450 absolute resolution allowance for ideal residuals. Double-precision simulated residuals below 1e-12 are censored for comparisons; the 1e-10 bound-check allowance addresses numerical word-product roundoff. No small floating-point residual is presented as an observed exact zero. The interval implementation and these numerical tests are not a formal machine-checked proof.

The first unused check had a syntax error. A later 260-digit reference could not resolve the interval’s tiny residual coefficients; the disjoint reference was increased to 500 digits before freezing the cohort. Both failures are retained. All cohort runs and their first outputs completed without replacement, filtering or parameter tuning.

## Practical application and remaining work

A review desk can expose the saved literal word, ideal scale, actual simulated residual, worst-case gate contribution and whether a nontrivial-stick bound is available. A user should be able to distinguish “the bound cannot establish this” from “the simulated word failed.” The symmetric follow-up and original primary study should remain visibly separate.

The website and public repository are pending at this research stage. No quantum hardware, full compiler or asymptotic exponent reproduction has been performed. All findings are conditional finite numerical studies, not device-frequency estimates or a quantum advantage claim.
