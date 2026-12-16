# Adam Bouland source-reading ledger

16 December 2026. Official Stanford CS profile and personal homepage agree on Assistant Professor of Computer Science. Normalized surname checks against the owner-reported contacted294 and current173candidate register found no match. No Gmail or outreach.

Paper: Bouland, Shyaka and Zhang, arXiv2610.03655v1, *Breaking the cubic barrier for the inverse-free Solovay-Kitaev algorithm*. All31physicalpages and1762extractedlines read in contiguous ranges1–300,301–620,621–950,951–1280,1281–1550,1551–1762. Includes both main theorems, preliminaries, complete Pauli-golf/stick construction, all4algorithms, general inverse-free construction, derivative/fixedpoint proofs, acknowledgments, source statement and allreferences.

Both figures inspected from rendered physicalpages9and21. All4algorithms visually inspected on17and29. Equations2/4,31and33 visually checked on10,19and23. Algorithm1's correction is E=W0^{-1}U; PDF extraction displaced the superscript, resolved from image rather than inventing an error. Poppler reported a font-type mismatch on acquisition; text remained readable and rendered formulas were inspected.

Target for implementation: Equation2's finite self-correcting word families and Fact3.6's quaternion update, plus the older f(U)=XUXYUY ZUZU construction cited in this paper. No sourcecode was linked in the inspected faculty/paper pages; no claim that no repository exists. Implementations will be ours from the formulas, not called a released-code reproduction.

Scope limits: Algorithms1–4, arbitrary-gate-set compilation, constant nets, PauliStick parameter bisection, asymptotic2.138/2.988exponents and quantum hardware are not yet implemented or reproduced. A finite self-correction/noisy-Pauli audit must be named that way. The paper's exactPauli identities and asymptotic assumptions are not claims of robustness to imperfect physicalPaulis.

Conventions: physical X/Y/Z matrices are Hermitian involutions; pairs PWPW have even determinant parity and remainSU2. Do not replace eachPauli by -iP without tracking its scalarphase. Listed product order is the paper's classical word order. W3Y and f(U) are equal under idealPauli algebra, but their different literal words need not be equal whenPaulis are imperfect; retain this distinction in a noisy-gate study.

Potential application: a finite-word depth review tool that combines ideal cancellation with a standard telescoping gate-error bound. Such a bound and depth minimization are ordinary controls, not novel theorems. The study must preserve non-improvements and losses against the older control and identify its authored coherent-noise scenarios as simulation, not realhardwarefrequency.

## Executed finite-word audit

All288originalauthoredscenarios completed after freeze97cee41. The original72-caseprimary atdelta0.0001 has27lower/45higher residuals for the10gatebound-minimizer versus766gatefixedword. Independentchecker passes13248candidateproducts/1104idealresiduals. Ordinarycontrolties; emptyidentitycontrol retained. Separate symmetric48-casefollow-up frozen305eb14afteroriginalprimaryknown, checkerpasses2208products/184idealresiduals. All48results4lower12ties32higher; matchingdelta0.0001all12higher. No primaryreplacement or newhardware/compiler claim.

Prototypefailure1wasownsyntax; failure2was insufficient260digitcomplexreference precision for200digitintervals on tinycoefficients. Both retained privately;500digitunusedreference90words and368exactrationalintervalchecks passed beforefreeze. Cohortfirstoutputs unchanged, no resampling/tuning. Thirtyscientificfiles sealed. App/publication remainpending at thisreading-ledger update.
