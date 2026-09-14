# Reacting nonlinear-Biot work plan

## Active objective

Develop and verify the finite-deformation \(A+B+f\) reacting-mixture
specialization in which a coupled common-skeleton allocation potential changes
the frozen-reaction aggregate nonlinear Biot coefficient.  The controlling
project plan is REACTING_BIOT_WORK_PLAN.md.

## Current manuscript reconsideration

The author rejected the preceding notation and presentation of coefficient
changes. The revision restores the companion symbols, removes constitutive
helper aliases, and adds direct phase/aggregate coefficient curves with
independent verification. The rebuilt application passes all 43 tests and the full Mandel regression.
The revised coefficient curves and all active equations are verified; the
23-page manuscript has been rebuilt and visually inspected.
See `validation/manuscript_reconsideration_2026-09-09.md`.

## Current theory status

- The common-skeleton kinematics, true-mass relation, transfer-potential
  convention, reaction-corrected flux, and phase-to-aggregate Biot identity
  are source-grounded.
- The isotropic two-solid energy in the constitutive appendix is an
  explicit new constitutive assumption for this repository.
- The coupled common-energy constitutive material and simultaneous rate/flux
  material are implemented. Material-point energy, frozen tangents, chemical
  potentials, transfer work, and Jacobian checks pass. The provisional independent-phase G1/G2 work is a
  plumbing harness, not an implementation of the coupled potential.
- The inherited one-solid Mandel and poroplastic assets remain nonreacting
  regression evidence only.

## Completed implementation and manuscript gates

1. Coupled allocation, state, frozen tangent, both stresses, and full-energy
   chemical potentials; independent energy and complete one-solid checks.
2. Transfer work, simultaneous kinetics/flux, reaction momentum, conservative
   stored-mass backward Euler, and all five primary-field residuals.
3. Forward/reverse sealed phase conservation and first-order time convergence;
   second-order manufactured spatial convergence and full transient Jacobian.
4. Inherited Mandel regression and drained/sealed 15% compression with mesh,
   time, phase-mass, dissipation, and physical boundary-flux checks. All 43
   application tests pass, with no failures or skips.
5. Whole-paper reorganization using the companion notation, with verified
   phase and aggregate coefficient changes in Section 5, constitutive and weak
   forms in appendices, and matched experimental loading controls.
6. Lawal–Kim endpoint curation and independent virtual drained/unjacketed
   modulus tests. No kinetic or underidentified endpoint parameter fit is
   claimed. Mineral-specific calibration requires additional state constraints.

## Deferred decisions

1. A chemically equilibrated coefficient requires stated fluid-reservoir,
   inventory, and \(G=0\) controls plus a separate finite-difference oracle.
2. Phase appearance/disappearance requires the explicit active-set and gauge
   transition stated in THEORY.md.
3. Serpentinization-specific heat, solute, mineral stoichiometry, and multiple
   products follow the verified neutral three-phase closure.
