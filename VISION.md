# Vision

This repository develops a reproducible reacting nonlinear-Biot formulation
and MOOSE implementation for a water-saturated porous body containing reactant
solid \(A\) and product solid \(B\). The solids share one finite-deformation
skeleton but retain phase-specific true-solid deformation, intrinsic density,
and distension/allocation. Water moves relative to the skeleton. The first
implementation tangent is frozen with respect to reaction: it is evaluated at
fixed reacted phase masses and fixed pore pressure.

The primary unknowns are the skeleton displacement \(\mbf u\), equivalent pore
pressure \(p_E\), referential reactant and product masses \(M_A,M_B\), and the
transfer potential \(\tau\). Common-skeleton kinematics and the material mass
identities derive the phase allocations, true-solid states, volume fractions,
and water storage. A single balanced mass-based mechanism supplies the three
phase sources. A fixed-pressure Legendre reduction supplies per-phase tangents
and the aggregate coefficient

\[
B=1-\sum_{s\in\{A,B\}}\phi_s(1-\bar B_s).
\]

Reference water storage, a reaction-corrected Darcy flux, and momentum
insertion complete the initial mechanics--transport system. Reaction kinetics
must be dissipative. A chemically equilibrated tangent is a later control
problem, not an interpolation of treatment-state endpoint data.

## Controlling theory

1. The current `material_mass.tex`, `pulled_back_solid_skeleton.tex`, and
   `multicomponent_solids.tex` in the multicomponent reacting-flow manuscript
   control phase mass, common-skeleton distension, reference flux, momentum,
   transfer potential, and aggregate-Biot conventions.
2. The `reactive_biot_coefficient_theory` manuscript provides the compact
   fixed-pressure common-skeleton recast. Its two-solid bookkeeping is audited
   here against the controlling mass identities; its dirty worktree is neither
   copied nor modified.
3. `reactive_biot_coefficient` is an optional template only for an explicitly
   posed chemical-relaxation calculation.
4. `reactive_biot_coefficient_v2` is not a source for this project because its
   altered true-solid convention and stress push-forward are outside the
   adopted formulation.

## Phased work

1. **Foundation (current):** independent rebrand; theory manuscript;
   closures; provenance scope; equation-to-MOOSE plan; preserved nonreactive
   regression baseline.
2. **Reactive local state:** two-solid masses, allocations, fixed-pressure
   phase tangents, and aggregate \(B\), verified against centered differences.
3. **Reaction and transport:** transfer potential, reaction force/kinetics,
   reference balances, reaction-corrected Darcy flux, and insertion force.
4. **Verification and paper:** zero-dimensional mass closure, nonreactive
   reduction, manufactured solutions, Jacobians, mesh/time convergence,
   drained/undrained cases, and clearly scoped endpoint data treatment.

The imported poroplastic, Mandel, and sandstone material remains a nonreactive
regression baseline. It is useful for protecting app identity and existing AD
paths, but it is not evidence for the reacting formulation or reaction
kinetics.
