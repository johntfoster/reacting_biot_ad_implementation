# Reacting manuscript and executable-model audit

This record documents the inspection performed before the changes requested
on 9 September 2026, the resulting corrections, and their measured verification.
The initial findings are retained below; the implementation and acceptance
sections record the completed work and link to the passing numerical reports.

## Inspected scope and source control

The initial inventory covers all application C++ sources and headers, all test
specifications, and the associated input decks. The active manuscript rooted
at `paper/main.tex`, its definitions, the theory and code contracts, work plan,
author style, bibliography, prior audit records, and curated experimental data
were reviewed before editing the formulation. The inherited nonreactive
application and staged provisional reacting materials remain separate baselines.
Pre-existing deletions and staged source changes are preserved.

Companion evidence was extracted from committed trees, independently of their
working-tree changes. The source commits and primary-PDF hashes are recorded in
`validation/audit_2026-09-09/source_snapshots.json`. Citations below identify
companion source paths, not machine-local checkout paths. The excluded
`reactive_biot_coefficient_v2` conventions are not used.

The application toolchain is the recorded MOOSE commit
`abafb58b67a6037c6723ffeb19647c84484466da` and the existing `moose` Conda
environment. A cached framework was copied into the repository runtime; it is
not an application-source dependency on a sibling checkout. The sole tracked
framework modification is the recorded premake patch. Status and environment
verification passed; a new application build and verification remain distinct
steps.

## Equation and implementation findings

1. The manuscript's coupled allocation residual has no production implementation.
   `ADReactingPhaseStateMaterial` equilibrates phases independently. Its existing
   tests verify that provisional specialization, not the coupled energy, chemical
   potentials, or mixture double-prime stress. The conflicting map incorrectly
   joins these claims. Preserve the provisional entries and introduce separate
   production mappings before new code.
2. The nonreacting Darcy appendix uses bulk water density where intrinsic density
   is required. Cancelling the two porosity factors in the full resistance and
   pressure force gives `rhobar_w J F^-1 kappa/mu F^-T grad(p_E)`. The inherited
   flux material already uses intrinsic density.
3. A phase-specific Gibbs-volume conjugacy cannot be asserted by independently
   equilibrating each solid when a common packing energy acts on both. Use the
   stationary common potential and its envelope derivative. The definitions of
   single-prime and double-prime stress remain distinct, and the aggregate
   coefficient remains volume-fraction weighted.
4. The allocation-tangent display equates a scalar component to an entire vector.
   Correct the index or write the vector equation. The frozen-reaction oracle
   must hold masses, composition, progress, and declared history fixed; merely
   reevaluating a reaction rate does not make a derivative chemically relaxed.
5. An unspecified nonreactive packing term does not establish recovery of the
   inherited stress. Supply an explicit energy and check state, coefficient,
   stress, and storage using the same reference masses. A coefficient-only
   comparison with mismatched mass controls is insufficient.
6. Allocation-Hessian positivity establishes local allocation stability. It does
   not establish positive drained bulk and shear tangents. Check those separately.
   Phase coefficient bounds define the selected constitutive domain; they are
   not universal consequences of the common-skeleton kinematics.
7. Generalized reaction work depends on water velocity, while corrected Darcy
   velocity depends on reaction rate. Solve this local feedback consistently.
   Independent one-way kinetics and flux materials would leave a circular or
   lagged constitutive dependency.
8. Differentiating nonlinear water storage by a continuous chain rule and then
   applying backward Euler to each primary variable is not conservative backward
   Euler for stored mass. The reacting model must difference the stored reference
   mass itself, using the same discrete balance convention as the solid masses.
9. Reaction momentum must remain AD-coupled in the weak residual. The inherited
   optional force variables are insufficient if an auxiliary field carries a
   reaction force. Add a material-force path or a separate AD kernel.
10. The first executable model uses a positive product seed and an interior
    saturated domain. Hard rejection at a declared mass or water boundary is not
    a phase-disappearance active set or a dry-state model. Do not claim either.
11. Active reproduction scripts still invoke an obsolete cross-repository sync
    contract. Replace that invocation with repository-owned source and equation
    checks; preserve inherited code, data, and regression checks.

## Primary-reference reconciliation

Drumheller (2000), *International Journal of Engineering Science* 38, 347–382,
supplies reacting immiscible-mixture mass, momentum, and distension structure.
Foster and Xu (2025), *Journal of the Mechanics and Physics of Solids* 204,
106263, supplies the compatible finite-deformation thermodynamic-pressure and
fixed-pressure stress interpretation. Its accessible author manuscript bears a
later preparation date; journal metadata governs the bibliography.

The mechanism-level authority remains
`multicomponent_reactive_flow/sections/material_mass.tex:242-289`,
`sections/multicomponent_solids.tex:348-392,2828-2939,3031-3061,3642-3700,4808-5019,5197-5235`,
and `sections/pulled_back_solid_skeleton.tex:66-160,318-344,374-424,448-486`.
The compatible compact recast is
`reactive_biot_coefficient_theory/sections/kinematics_mass.tex:47-85` and
`sections/biot_transform.tex:102-273`.

Kim, Tchelepi, and Juanes (2013) concerns coupled flow and geomechanics, including
capillarity; it does not supply reaction-rate measurements for this model.
The Lawal–Kim experiment and deposited data supply treatment endpoint
comparisons. Original full texts unavailable in the existing reference audit
remain metadata-only evidence; their equations are not inferred from citations.

## Experimental controls and discrepancies

Sources: [Lawal and Kim, article](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2025GL120883)
and [Zenodo record 20089570](https://zenodo.org/records/20089570).
The load coordinate in the measured curves is confining pressure. A drained
comparison must hold pore pressure fixed and change deformation under confining
load; varying pore pressure at fixed deformation is a different experiment.
The article's prose identifies drained and unjacketed controls, despite a
conflicting printed pressure-increment condition in its first displayed formula.

The poromechanical workbook, figure annotation, and article text disagree on
some unjacketed moduli. Preserve the existing workbook-based curation and the
reported alternatives. The SP14 mineral components sum to 100%, with 36.6%
secondary minerals, while the printed secondary total is 37.6%. Preserve both
the components and the discrepant reported total. Mineral measurements on
additional pulverized material and endpoint porosity constrain interpretation;
they do not identify a unique reaction extent or a kinetic law. Treatment
duration is not used as a reaction-progress observation.

## Rewrite and verification plan

The physical organizing result is that the same mechanically equilibrated
allocation determines water pore volume and pressure coupling in stress. Place
that result and its measurable loading controls before implementation details.
Specify one complete energy, derive chemical potentials consistently, retain
the full transfer-work and Darcy corrections, then present measured verification
results before carefully delimited experimental endpoint comparisons.

Verification proceeds through material-point derivatives and identities,
conservative sealed reaction, one-dimensional manufactured solutions,
reaction-off Mandel regression, and drained/undrained finite-deformation cases.
The final paper may report only gates actually executed and passed. Subsequent
reports must include commands, parameter domains, tolerances, and numerical
results, with implementation verification separate from convergence and
physical comparison.

## Implemented corrections and acceptance

The findings above record the initial state. All eleven implementation and
manuscript corrections are now resolved in the active specialization.
`ADReactingCoupledConstitutiveMaterial` owns the complete common energy,
allocation, state, frozen tangent, both stresses, chemical potentials and water
storage. `ADReactingTransportMaterial` solves generalized kinetics and corrected
Darcy velocity together and returns every signed source and the AD momentum
insertion. `ADReactingStoredMassTimeDerivative` differences actual stored water
mass with backward Euler. The active map covers all 84 numbered equations,
including analytical identities, verification forcing, and limiting cases.
The provisional implementation record and original resolved planning map are
preserved separately; no independent-phase test is relabeled as a coupled test.

| Verification | Measured result | Durable evidence |
|---|---|---|
| Complete MOOSE suite | 42 passed, 0 skipped, 0 failed; source hashes retained | `validation/moose_test_suite.json` |
| Coupled allocation and energy | Allocation error 3.6e-14; Hessian relative error 3.6e-11; stress/chemical scaled errors below 2e-9; objectivity below 1e-14 | `validation/coupled_constitutive_verification.json` |
| Frozen phase tangents | Centered errors 3.06e-7 to 4.77e-9, second order; matched pressure, masses and isochoric deformation | same report |
| Intrinsic and domain limits | Complete anisotropic one-solid stress/storage; incompressible coefficient; tiny positive product seed; positive near-water-floor state; zero-product and oversaturation guards pass | same report and complete suite |
| Rate/flux feedback | Independent bracketed forward/reverse solutions, full forces, transfer work, Galilean invariance, sources, resistance and momentum within 5e-14 scaled error | `validation/reacting_transport_verification.json` |
| Sealed reaction | Individual balance error below 1e-13; total drift 5.1e-14; time orders 1.0006, 1.0003, 1.0002; reverse water production also passes | `validation/sealed_reaction_verification.json` |
| Manufactured solution | Scalar L2 order approximately 2; displacement asymptotic order 2.042; forcing errors below discretization errors | `validation/reacting_mms_verification.json` |
| Full transient Jacobian | Three relative matrix errors below 3e-8, absolute below 2.3e-5; unchanged limits 1e-7 and 1e-4 | `validation/reacting_full_jacobian.json` |
| Full inherited Mandel horizon | Pressure error 0.02822 < 0.04; lateral displacement 0.004590 < 0.008; all original convergence and analytical-truncation gates pass | `validation/mandel_rebuild_verification.json` |
| Finite compression | 15% compression, four reaction/drainage controls, 12 runs; mean-field mesh difference <2.4e-4 and time difference <1.4e-3; sealed mass error <1.8e-12 | `validation/reacting_finite_deformation_verification.json` |
| Virtual experimental controls | Independent drained/unjacketed modulus-ratio coefficient agrees with B within 1.8e-10; positive moduli at the tested states | `validation/virtual_moduli_verification.json` |

The full Mandel calculation is distinct from the short-horizon Mandel test
inside the 42-test suite. The complete horizon and its four refinement runs
were executed separately. Its raw files remain in the repository-owned runtime
at the path recorded by the benchmark report. The preserved one-solid material
and its complete constitutive reduction are checked independently; no claim is
made that the inherited Mandel deck itself exercises active two-solid reaction.

## Numerical failures resolved without weaker acceptance

The first global constitutive Jacobian comparison exposed cancellation in
stress and chemical-potential expressions near reference equilibrium. Reducing
those expressions algebraically with the converged allocation residual and
using `expm1` removed the cancellation. The independent energy-difference
checks still pass. The PETSc perturbation scale was set to 1e-9 to control
finite-difference truncation; the acceptance limits were retained.

The first fine-mesh compression trial prescribed displacement at the end node
before the interior Newton update, producing a highly localized inadmissible
trial strain. Setting `preset=false` on the prescribed displacement condition
assembles that boundary row in the global Newton system. The original 15% load,
phase coefficient bounds, water domain, and refinement limits were retained.
The resulting twelve runs pass. The drained face-gradient flux is explicitly
reported as a convergent physical estimate, separately from a weak Dirichlet
reaction; its first-order boundary error is not called exact conservation.

Initial generated library objects contained stale paths from a different
machine. Only those generated objects and unity sources were regenerated.
No inherited application source or curated regression record was overwritten
to fix the build. The existing Conda environment was used, and the cached
framework was copied into this repository with no sibling Git alternates.

## Rewritten paper and reproducibility

The active paper now leads with allocation and pressure/storage coupling,
derives the explicit common energy, establishes simultaneous rate/flux
feedback, explains conservative AD discretization, and reports measured
verification and finite-deformation response. The experimental section derives
and verifies the drained/unjacketed observable before discussing the curated
endpoint data. Supporting phase pressure-work and frozen-difference derivations
are in appendices. The six directly used references support the stated model,
implementation, and dataset; the wider inspected bibliography is preserved.

The LuaLaTeX/latexmk workflow builds `paper/build/main.pdf` from the repository
root. All pages were rendered for visual inspection; equation widths, figure
legends, convergence-axis labels, citations, and cross-references were checked.
`make reproduce` now uses only repository-owned source, an existing/provisioned
runtime, the full test suite, numerical report regeneration, figure generation,
LaTeX compilation, provenance hashing and fail-closed repository checks. The
legacy synchronization tool and its records remain historical evidence and
are not invoked by active reproduction.

The physical scope remains a constant-property, saturated, positive-seed
A+B+water specialization. The Lawal–Kim curves are curated pressure-dependent
endpoints and the measured-loading identity is verified. They do not identify
all packing/phase parameters or a kinetic law. A mineral-specific calibration,
phase-disappearance transition, dry-state continuation, and chemically
relaxed coefficient therefore require separate data and equations; none is
claimed in this paper.
