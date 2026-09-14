# Delivery plan: reacting nonlinear-Biot paper and application

The project proceeds as an implementation paper, with theory and verification
advancing together.  The common-skeleton kinematics and phase-to-aggregate
Biot identity are source-derived.  The common two-solid energy in the constitutive appendix is an explicit
new specialization for this repository.

| Gate | Deliverable | Evidence required before proceeding |
|---|---|---|
| G0 | Rebranded manuscript, instructions, and traceability contract | Paper build; no active claim that inherited poroplastic tests implement reaction |
| G1 | Coupled allocation and phase-state material layer | Potential gradient, multiplier, true-mass/saturation, water storage, curvature, positive-seed, water-floor, and one-solid-reduction material-point tests |
| G2 | Frozen-reaction coupled Biot tangent and fixed-pressure stress | Inner AD versus \(O(h^2)\) centered tangent, aggregate and water-volume identities, stress finite difference, phase/aggregate bounds without clipping, and outer AD Jacobian |
| G3 | Transfer potential, kinetics, reference balances, corrected flux, and momentum insertion | Full-Helmholtz chemical-potential audit, sealed 0-D conservation/dissipation, and 1-D manufactured-solution convergence |
| G4 | Drained/undrained finite-deformation response | Reaction-off limit, mesh/time sensitivity, mass, admissibility, and residual diagnostics |
| G5 | Lawal--Kim endpoint comparison | Provenanced data, explicit uncertainty, admissible endpoint calibration, independent state constraints, and no treatment-age-as-extent claim |

## Manuscript reconsideration

The active manuscript uses the companion pressure, transfer-work, production,
and skeleton-motion notation. Its constitutive equations use true-solid
volumes and distensions directly. Section 5 gives controlled reaction curves
for both phase coefficients and the aggregate, verified across 72 states by
independent true-volume and stress-pressure perturbations. The phase-energy
diagnostics now include every term in their specified mass-weighted sum.
See `validation/manuscript_reconsideration_2026-09-09.md` for the correction
and evidence. The original gate interfaces below are planning history, not an
additional notation contract.

## Execution record, 9 September 2026

G0–G4 are implemented and verified. The common constitutive and transport
materials, direct stored-mass kernel, and all 43 MOOSE tests pass. Production
allocation solves positive `z_A,z_B` directly with a safeguarded Newton method;
the independent reference calculation uses logarithmic variables. No separate
chemical history is present in this constant-property specialization.
The active equation map and CODE.md give the implemented object ownership.

G5 is completed as a curated endpoint and observable-control comparison.
Independent drained and unjacketed MOOSE loading tests verify the coefficient
ratio. The released curves do not identify all phase/packing parameters or a
kinetic law, so the revised paper makes no mineral-specific calibration claim.
The original calibration proposal below remains a future study requiring
additional specimen-state constraints. Phase disappearance and dry-state
continuation are also separate extensions; the present model rejects those
boundaries and verifies the one-solid limit as a separately declared mode.

The original gate design below is retained as planning history. Current
implementation and measured acceptance are recorded in
`validation/manuscript_rebuild_audit_2026-09-09.md` and the production equation map.

## Gate interfaces

### G1 — coupled allocation and phase state

G1 introduces the local variables \(u_s=\ln z_s\), the fixed-pressure
potential in T2d, and the coupled residual/Hessian in T2f--T2i.  The material
must return allocation, true-solid volume, phase fractions, water storage,
multiplier result, curvature, and the distension rate.  Its active domain has
\(M_B\ge M_{B,\min}\) and \(\phi_w\ge\phi_{w,\min}\).  The B-inactive
one-solid active set is a separately tested reduction rather than an
unannounced fallback.

The provisional independent-phase G1 implementation is not a G1 acceptance
artifact for this plan.  It may provide property-publication and hard-failure
tests only.  Its per-phase \(q_s(J)\) laws must be replaced by the stationary
coupled potential before a production G1 claim is made.

### G2 — coupled tangent and stress

G2 uses the converged G1 state to calculate
\(\mbf z_{,J}=-\mathsf K^{-1}\mbf b\), phase coefficients, and the aggregate
coefficient.  It also constructs the common double-prime stress, including
the packing contribution, before applying
\(\mbf P=\mbf P^{\prime\prime}-Bp_EJ\mbf F^{-T}\).  Acceptance includes a
fixed-\(\widehat{\mbf F}\) finite-difference oracle, the independent
\(B=\phi_w+J\partial_J\phi_w\) diagnostic, and phase/aggregate admissibility
checks.  The earlier inherited one-solid stress reuse remains plumbing until
this common-energy stress test passes.

### G3 -- G5

G3 derives the constrained neutral chemical potentials from the full
Helmholtz energy, including the \(\eta\)-derivatives of packing, chemical
energy, and stress-free maps.  It then adds the generalized reaction force,
reference balances, corrected Darcy flux, and momentum insertion.  G4 carries
those verified objects to drained and undrained problems.  G5 calibrates
endpoint states rather than reaction time: HT14, SP14, and SP30 are separate
pressure-path constraints until independent conversion/mineral measurements
support an interpolation in \(\eta\).

Each gate receives a six-section process-log commit and an acceptance entry.
The first scientific result is the finite-rate, frozen-reaction coefficient;
the chemically equilibrated tangent remains a separate later study.
