# Vision

This repository develops a reproducible finite-deformation reacting-mixture
paper and MOOSE application for the reaction

\[
 A+f\rightleftharpoons B,
\]

where \(A\) and \(B\) are load-bearing solids sharing a skeleton motion and
\(f\) is fluid mobile relative to that skeleton.  The paper derives how
reaction changes the nonlinear Biot coefficient through intrinsic
compressibility, phase volume allocation, and current reacted mass.  The first
numerical result is the frozen-reaction coefficient used by finite-rate
transient simulations; a chemically equilibrated coefficient is a later,
separately controlled constitutive limit.

The unknowns are Q2 displacement, continuous Q1 equivalent fluid pressure,
and continuous scalar reference masses \(M_A\) and \(M_B\), together with the
transfer potential \(\tau\).  Fluid storage is obtained from saturation and a
barotropic fluid EOS.  The implementation retains the imported nonlinear-Biot
AD/Mandel path as a nonreacting regression while adding only the reacting
closures required by the three-phase specialization.

The work has four coupled tracks:

1. **Theory and manuscript.** Derive reacting mass allocation, the
   transfer-potential gauge, generalized dissipative kinetics, reaction-aware
   flux/momentum, phase and aggregate nonlinear-Biot tangents, and their
   physical limits.
2. **AD implementation.** Add small, traceable materials and residual kernels
   for phase masses, reaction sources, transfer-potential recovery,
   conversion-corrected flux, and mixture momentum.  Each object remains tied
   to one manuscript equation and one focused test.
3. **Verification.** Establish material-point identities, sealed 0-D reaction
   mass/energy/dissipation checks, a manufactured 1-D reacting transport
   solution, and drained/undrained finite-deformation response.  Retain Mandel
   and one-solid tests as limiting regressions.
4. **Physical comparison.** Compare pressure-dependent coefficient shifts
   among the Lawal--Kim control, 14-day, and 30-day reaction states only after
   documenting data extraction and uncertainty.  Those states are endpoint
   comparisons, not a continuous reaction-extent calibration.

The final archive must build the paper, reproduce every reported verification
result, preserve source-to-object traceability, and state clearly which
constitutive limits and physical data comparisons have been demonstrated.
