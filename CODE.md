# Reacting nonlinear-Biot implementation

## Fields and discretization

ReactingBiotADApp solves on the skeleton reference domain. Displacement uses
continuous Q2; equivalent fluid pressure, reference masses of A and B, and the
transfer potential use continuous Q1. No stabilization is present. The reacting
time discretization is backward Euler applied to each stored reference mass.

## Constitutive ownership

`validation/equation_to_moose_map.yml` maps the following repository-owned
objects to the manuscript equations and verification cases.

| Object | Responsibility |
|---|---|
| `ADReactingReferenceKinematics` | Inherited reference kinematics with initialization from displacement ICs for stored-mass history |
| `ADReactingCoupledConstitutiveMaterial` | Coupled positive allocation solve, phase state, frozen phase and aggregate Biot coefficients, common energy, both stress definitions, fluid storage, constrained chemical potentials |
| `ADReactingTransportMaterial` | Simultaneous generalized reaction rate and full isotropic conversion-corrected Darcy flux; transfer-work recovery, all three signed sources, gauge source, reaction momentum and gravity |
| `ADReactingStoredMassTimeDerivative` | Backward-Euler difference of the fluid reference-mass property; rejects other time integrators |
| `ADReferenceSolidMomentum` | Weak total-Piola momentum balance, including an optional AD material vector force |
| `ADTimeDerivative`, `ADMaterialPropertyResidual`, `ADReferenceComponentFluxTerm` | Solid mass and gauge time derivatives, signed material sources, and reference flux divergence |

The common constitutive material owns the complete energy so its packing-mass
terms cannot be omitted from chemical potentials or stress. The two allocation
unknowns are solved with a positive line search and the exact coupled Hessian.
The frozen volume derivative solves `K z_J = -b` at fixed pressure and masses.
Every Newton operation retains outer AD values; one final correction at a
converged local state restores the implicit derivative even when the initial
local guess is already an equilibrium. Equilibrium-reduced stress and chemical
potential formulas, including `expm1`, avoid cancellation near the reference
state. Independent energy differences check these formulas.

Kinetics and Darcy flow share a scalar local solve because each depends on the
other. On positive corrected resistance the rate residual has derivative
`1 + K_r nu_w^2 |grad(tau)-v_S-d|^2 / resistance`, which is strictly positive.
A safeguarded Newton solve supplies a consistent rate, flux, and outer AD
Jacobian. Material sources are per reference volume, `J nu_xi r`; the momentum
material force is per current volume and the momentum kernel multiplies it by
`J`. The same stoichiometry is used throughout.

## Domain and time history

The reacting model requires positive A and B masses, positive allocations,
positive intrinsic densities, and a fluid fraction above the declared floor.
The phase coefficients must lie in [0,1]; the aggregate then lies between fluid
fraction and one. Violations are rejected without clipping. Positive allocation
curvature is distinct from macroscopic mechanical stability.

`single_solid_verification` is a separately selected nonreacting reduction. It
omits absent-phase energy contributions and requires exactly zero product mass.
It is not a disappearance transition. Phase appearance/disappearance, dry or
unsaturated states, chemically equilibrated tangents, and chemical-history
variables are outside this executable specialization.

Fluid storage is differenced directly. A continuous chain-rule approximation
of its rate would generally lose exact discrete total-mass conservation.
Reference kinematics and the constitutive fluid property initialize history
from the initial primary fields before the first time step.

## Verification and regression separation

The new material-point, transport, sealed-reaction, and manufactured-solution
checks live in `validation/scripts/check_coupled_constitutive.py`,
`check_reacting_transport.py`, `check_sealed_reaction.py`, and
`check_reacting_mms.py`. Their JSON reports contain measured errors and
convergence orders. The inherited Mandel benchmark, drained/sealed finite-deformation refinement,
and virtual drained/unjacketed loading pass. All 43 application tests pass. The complete
suite record includes source hashes in `validation/moose_test_suite.json`.

The preserved `ADReactingPhaseStateMaterial` and
`ADReactingBiotTangentMaterial` implement an independent-phase provisional
specialization. Its tests do not establish the coupled common-energy model.
The inherited one-solid elastic, poroplastic, sandstone, and Mandel assets
remain nonreactive regression evidence. Application source is owned by this
repository and does not synchronize with a sibling checkout.

## Manuscript-to-code notation

The MOOSE field `p_E` represents the companion's equivalent pressure
\(\bar p_E\). Properties `Jbar_A/B`, `a_A/B`, `Bbar_A/B`, and `B` represent
\(\bar J_s\), \(a_s\), \(\bar B_s^{\mathrm{fr}}\), and
\(B^{\mathrm{fr}}\), respectively. The internal arrays `m` and `z` cache
`M_s/rho0_s` and `1/a_s`; their names are implementation details, not additional
manuscript variables. `ell_A/B/w` represents source transfer work \(L_\xi\),
and `chemical_A/B` are the reference specific energies \(\psi_{A0},\psi_{B0}\).
The property `sigma_mean` is one third of the trace of total Cauchy stress.

The `psi_A/B` diagnostics now include contact and chemical energy and half of
the pair energy, matching the manuscript's complete specific Helmholtz
energies. Their mass-weighted sum must equal `solid_energy`. This partition
changes the reported phase energies and recovered transfer work together;
it preserves total energy, chemical potentials, stress, storage, generalized
force, reaction rate, and flux.

`check_reaction_biot_path.py` verifies both phase coefficients and the
aggregate over 72 prescribed reacted states. Its independent solver uses true
volumes, while complete MOOSE pressure perturbations test the aggregate
through total stress. It also checks the analytic uncoupled limit, energy
partition, and second-order convergence of the frozen volume perturbation.

The manuscript uses phase subscript f, including in the water examples.
Existing MOOSE properties and CSV fields with suffix `_w` represent that same
fluid phase: `M_w` maps to \(M_f\), `phi_w` to \(\phi_f\), `rho_w` to
\(\bar\rho_f\) in the constitutive outputs, `psi_w` to \(\psi_f\),
and `ell_w` to \(L_f\). The code's water EOS parameters select the pore-fluid
properties for the computational examples. This notation change does not
change an equation of state, parameter value, residual, or numerical result.
