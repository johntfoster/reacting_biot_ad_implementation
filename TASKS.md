# Reacting nonlinear-Biot work plan

## Active objective

Develop and verify the finite-deformation \(A+B+w\) reacting-mixture
specialization in which a coupled common-skeleton allocation potential changes
the frozen-reaction aggregate nonlinear Biot coefficient.  The controlling
project plan is REACTING_BIOT_WORK_PLAN.md.

## Current theory status

- The common-skeleton kinematics, true-mass relation, transfer-potential
  convention, reaction-corrected flux, and phase-to-aggregate Biot identity
  are source-grounded.
- The isotropic reciprocal-allocation \(z_A,z_B\) potential in T2a--T2k is an
  explicit new constitutive assumption for this repository.
- The production coupled allocation, phase state, tangent, and stress
  materials are planned.  The provisional independent-phase G1/G2 work is a
  plumbing harness, not an implementation of the coupled potential.
- The inherited one-solid Mandel and poroplastic assets remain nonreacting
  regression evidence only.

## Next gates

1. Implement and test the coupled allocation-packing and phase-state material
   layer, including the multiplier, curvature, positive seed, water floor, and
   one-solid reduction.
2. Implement and test the frozen-reaction coupled tangent and common
   fixed-pressure stress with nested and outer AD checks.
3. Derive full-Helmholtz chemical potentials, then implement transfer
   potential, kinetics, balances, corrected flux, and reaction momentum.
4. Verify sealed 0-D, 1-D manufactured, drained, and undrained paths.
5. Calibrate Lawal--Kim endpoint states only after independent state
   constraints are available; do not interpret treatment duration as reaction
   extent.

## Deferred decisions

1. A chemically equilibrated coefficient requires stated water-reservoir,
   inventory, and \(G=0\) controls plus a separate finite-difference oracle.
2. Phase appearance/disappearance requires the explicit active-set and gauge
   transition stated in THEORY.md.
3. Serpentinization-specific heat, solute, mineral stoichiometry, and multiple
   products follow the verified neutral three-phase closure.
