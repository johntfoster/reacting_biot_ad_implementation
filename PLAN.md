# Plan: reacting nonlinear-Biot implementation

## Objective

Build a standalone theory, MOOSE implementation, verification package, and
manuscript for the minimal \(A+B+f\) reacting porous mixture: reactant solid
\(A\), product solid \(B\), and water \(f\), with one common finite-deformation
skeleton.

## Phase 1: foundation

1. Rebrand the repository and MOOSE application as `reacting_biot_ad` and
   `ReactingBiotADApp`.
2. Preserve the inherited nonreactive Mandel and poroplastic tests as a named
   regression baseline.
3. Freeze the Phase 1 state set
   \(\{\mbf u,p_E,M_A,M_B,\tau\}\), the mass-based balanced mechanism, the
   fixed-pressure/frozen-reaction tangent, allocation closure, derived water
   storage, flux, and insertion force.
4. Publish the equation-to-MOOSE map and provenance boundary. Do not claim
   that inherited numerical data test reaction kinetics.

## Implementation sequence

1. Add common-skeleton phase-state materials for \(M_A,M_B\), \(\bar v_s\),
   \(a_s\), \(\phi_s\), \(\phi_f\), and \(\bar B_s\).
2. Add aggregate \(B\), double-prime stress assembly, and quasi-static
   reaction-insertion momentum residual.
3. Add the two solid material balances, derived water storage balance, transfer
   potential normalization/recovery, affinity, and nonnegative kinetics.
4. Add the reaction-corrected reference Darcy material and the water residual.
5. Verify local AD phase/aggregate tangents against centered differences;
   verify stoichiometry, zero-reaction reduction, transport/momentum MMS,
   Jacobians, convergence, and drained/undrained limits.
6. Derive a chemical-equilibrium tangent only after defining the water
   reservoir constraint, active inventory set, and finite-difference oracle.

## Data scope

Lawal--Kim HT14/SP14/SP30 are distinct treatment-state endpoint pressure paths.
They may constrain a future endpoint comparison only with explicit source and
checksum provenance. They do not establish a continuous reaction extent or
validate a kinetic law.

## Repository workflow

This repository owns its application, manuscript, tests, and provenance. No
tracked command synchronizes files to another repository. Source material is
read-only theory evidence; dirty source worktrees are never modified.
