# Finite Pauli cancellation under bounded imperfect Pauli gates

Prospective protocol frozen before cohort execution. Implement Equation2/Fact3.6 of arXiv2610.03655v1 and retain the literal words. Scope is the self-correction subroutine, not a full inverse-free compiler.

## Inputs and arms

Freeze12 integer direction triples from SHA256("pauli-budget-direction-2026-12-16:"+index+":"+suffix), starting suffix0, generated deterministically without filtering by outcomes. Nonzero duplicates, if any, are handled by a recorded deterministic suffix before freeze. For r in{1/32,1/128}, set U=(sqrt(1-r²),r*d/||d||) in quaternion conventionPhi(a,v)=aI-i(vxX+vyY+vzZ).

Use4coherent-error sizes delta in{0,1e-6,1e-4,1e-2} and3noiseprofiles: allPaulis left-multiplied by an X-axis error; cyclicaxes(X,Y,Z); independently hashed integeraxes perPauli/casebase. Define E_P=(sqrt(1-delta²),delta*n_P) and imperfectphysicalPauli=Phi(E_P)*P. Each is unitary and has operatorerror<=2delta for delta<=0.01, a deliberately conservative known bound. Do not claim these are measured device errors. Fullfactorial12*2*4*3=288authoreddependentcases,primary72cases atdelta1e-4 acrossbothr andallprofiles. No population statisticalinference.

Paper candidate words: all3families atn1,3,5,7,9, matching primitive gate budgets1,10,46,190,766. Oldercontrol: k0..4repetitions of f, with all6axispermutations, same budgets. No adjacentPauli optimization or globalphase dropping. InputU is ideal/exact; onlyPaulis perturbed. Depthcount and literalPcounts retained.

Arms:
- Paper fixed depth9, family selected by smallest ideal upperbound, tielexicographic.
- Paper budget: choose among15candidates by ideal residual upperbound +PauliCount*(2delta), tie shorterwordthenlexicographic.
- Ordinary telescoping-budget control: same rule, expectedexacttie. No novelalgorithmclaim.
- Older fixed k4, permutation selected by smallest ideal upperbound.
- Older budget: choose amongall30candidates by the same bound.
- No refocusing: U, noPaulis.

Noisy error directions are not used for policyselection. Primary endpoint: paired operator-distance change and literalgatesused for Paperbudget vsPaperfixed across72primarycases, reportingall lower/tie/higher and ratios, with numericalfloor1e-12. Secondary strongestOlderbudget comparison and allnoiselevels retained regardlessdirection. Valuesbelowfloorare censoredfornumericalcomparison, not interpreted as observedzero/perfectcancellation. No fit/search against testoutcomes or positivegainrequirement.

## Arithmetic and validation

Ideal residual bounds use our200decimaldigit outwardinterval quaternion arithmetic, withdirectedrounding and sqrtendpointexpansion. For a word with mPaulis, idealupper+m*2delta is the standard product-telescoping bound under statedunitarity/exactUassumptions. Independently compare quaternionrecurrence/literalwordvalues using highprecision complex2x2 arithmetic on unusedfixtures and selectedfrozenidealinputs. No claim of an intervalproof until these checks and intervalprimitives verified.

Noisy results use explicit2x2complex matrix multiplication of everyliteralword, with independently reconstructed matrices/operatornorms. Save allcandidate values and policychoices, wordcounts and percaseoutcomes. Numericalchecks allow stated1e-10simulationroundingtolerance for highdepthwordproducts; it is not a hardwareerrorcertificate. Validate everyactualerror against the conditional bound plus that numericaltolerance. Retain fullprecision idealintervals so machineprecisionplateaus do not imply theoreticalfailure.

## Freeze and stop conditions

Run only disjointunusedfixtures first; write ownrunner,inputprojection,sourcepin/protocolhashes and commit before cohortexecution. Preserve firstoutputs/failures. If interval/sourcewordidentities fail, fix beforefreeze; afterfreeze stopandrecord thenprospectivelyamend ifneeded. NoMPS/GPU/modelservices. No email/forms.

A later application may expose saved cancellation curves, noisefloor, chosenword/count/bound and downloadablegateword/memo. It must make allconditionsvisible, preserve theoldercontrol and disclose no fullcompiler/hardware/asymptoticreproduction.

The separately retained INTERPRETATION_AMENDMENT.md adds the emptyword control and relative-distortion application policies before cohortexecution, without changing the original primary contrast.
