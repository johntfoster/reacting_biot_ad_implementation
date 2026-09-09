# Archived baseline plan: Drucker-Prager-type poroplasticity with implicit B

Status: inherited nonreactive baseline record. It is not a Phase 1 reacting
implementation plan; the authoritative two-solid plan is `PLAN.md` and the
equation-to-MOOSE map. Retain this record only to preserve existing regression
context.
Date: 2026-09-04.  Owner: reacting nonlinear-Biot MOOSE app (`moose_app/`), Biot-side
patch retained as a self-contained inherited baseline record.
Authoritative theory: manuscript `finite_deformation_biot.tex` Sec. 2.4-2.6 and
`implicit_ad_implementation.tex` Sec. 3; model spec `plastic_biot_model_spec.md`
(Sec. 1b, 3, 3b, 5); validated equations map in `validation/equation_to_moose_map.yml`.

## 0. Inherited baseline registration facts

- The application is `ReactingBiotADApp` (binary `reacting_biot_ad-opt`).
  `registerAll` and every local `registerMooseObject` use the
  `ReactingBiotADApp` label.
- New `moose_app/` sources build automatically (wildcard) and belong to this
  repository alone. No external checkout, manifest, or sharing workflow is
  required.
- Do not weaken or redefine existing tests (AGENTS.md).  The elastic Mandel
  results are the E-1 collapse oracle and must be reproduced by the new material
  in its inactive-yield limit.

## 1. Existing architecture (what the prototype plugs into)

- `ADLocalElasticMineralBiotMaterial`: value/residual *provider*.  At the
  quadrature point it computes intrinsic-density ratio (mineral EOS),
  phi_s, and publishes the local material-mass and mineral-EOS residuals plus
  their partial derivatives wrt the state and wrt J (fixed referential solid
  mass).  Registration app label as above.
- `ADConstrainedSkeletonBiotMaterial`
  (`DerivativeMaterialInterface<Material>`): generic fixed-pressure tangent
  assembler.  It does NOT Newton-solve R(y)=0; it assumes the state y is already
  determined (algebraically, by providers) and solves only the linearized
  tangent `R_y * dy/dJ = -R_J` by AD Gaussian elimination
  (`solveImplicitTangent`), then publishes
  `B = 1 - (d/dJ)(J*phi/accumulation)/v0` (repo eq. 35-37 equivalents).
- Supporting: `ADSolidReferenceKinematics` (J_s), `ADBinarySolidSpatialMassMaterial`,
  drained/volumetric skeleton stress materials feeding sigma'' and its
  volumetric part; kernels consume AD material properties (momentum, mass
  storage, Darcy flux).
- Consequence: the elastic case has no true implicit unknown.  Poroplasticity
  introduces one (the integrated plastic increment Delta_gamma; plus Fbar^p/a^p
  updates and hardening), so the fixed-pressure local solve must become a real
  Newton on R(y)=0 before the tangent is taken.

## 2. Design choice (route A, recommended for the prototype)

Self-contained AD poroplastic material that performs the return mapping
internally, following the MOOSE `ADSingleVariableReturnMappingSolution` pattern
(rate-independent backward-Euler: elastic predictor, trial f; if f<=0 the step
is elastic and Delta_gamma=0; else Newton on the scalar discrete-consistency
residual f(sigma'(Delta_gamma), p, H_{n+1})=0 in AD types).  It declares, as AD
properties with full AD dependency, the single-prime driving stress
sigma' = sigma'' + (1-B) p I (manuscript eq:single-prime-...), the implicit
B of the active local system, a^p, and diagnostics (yield f, Delta_gamma).

- E-1 collapse requirement: with yield inactive (Delta_gamma=0, a^p=1) the
  material must reproduce, to the existing Mandel tolerances, the B and sigma''
  of `ADLocalElasticMineralBiotMaterial` + `ADConstrainedSkeletonBiotMaterial`.
  A dedicated poroplastic Mandel deck with a very high yield limit (or a
  single-element unit test) is compared against the existing reference CSVs
  (`mandel_pressure_profiles.csv`, `mandel_displacement_profiles.csv`).
- The route keeps `ADConstrainedSkeletonBiotMaterial` untouched for the elastic
  verification path; the poroplastic deck routes momentum/storage through the
  new material's properties.

Route B (defer): extend the generic assembler to iterate Newton on an augmented
R(y)=0 (add plastic residual providers and state-derivative lists).  More
intrusive and harder to validate; only pursue if route A cannot express the
active-set tangent cleanly.

## 3. Local state and residuals (mapping to manuscript equations)

Active-set local system at fixed (p, J*rho_s, H_n), state y = (rho_bar_s, a^p,
Delta_gamma, [Fbar^p or reduced equivalent], [hardening]):
  (i)   mineral-EOS / pressure equilibrium (elastic mineral, existing);
  (ii)  solid material mass (existing);
  (iii) volumetric scalar flow eta-dot = beta gamma-dot, i.e.
        ln(a^p/a^p_n) = beta*Delta_gamma  (reconstruction eq:reconstruct-pore-allocation);
  (iv)  discrete consistency f(sigma'(Delta_gamma),p,H_{n+1}) = 0 on the active
        set (eq:discrete-consistency), with Kuhn-Tucker eq:kuhn-tucker selecting
        active/inactive.
The driving invariants p', q' come from the single-prime Kirchhoff/Mandel
measures (eq:single-prime-kirchhoff-stress .. eq:finite-plastic-stress-invariants);
q''=q', p' = p''-(1-B)p in the observable form (eq:dp-yield-observable).
B follows from the fixed-pressure tangent of this converged system (repo eq. 37).

## 4. Objects to add (first prototype, Biot-side)

- `moose_app/include/materials/ADDruckerPragerPoroplasticBiotMaterial.h`
- `moose_app/src/materials/ADDruckerPragerPoroplasticBiotMaterial.C`
  (registerMooseObject("ReactingBiotADApp", ...)).
- Test deck under `moose_app/test/tests/poroplastic_biot/`: a drained/undrained
  uniform compression case and an inactive-yield collapse case against the
  existing elastic reference; jacobian test analogous to
  `implicit_biot_q2_q1_jacobian.i`.
- Params (spec defaults): friction slope M (e.g. 1.2), dilation beta (e.g.
  0.4), cohesion 0; drained K, G and mineral K_s, phi_s0 as in the Mandel deck.

## 5. Gates this plan addresses

- E-1 (elastic collapse): the inactive-yield unit/Mandel comparison above gives
  the missing numeric verification.
- E-4 (DP translation into MOOSE): object/residual map above.

## 6. Out of scope for the prototype (later)

10/20/30% platen-compression continuation studies and the Delta-B-vs-elastic
figure; provenance/records update; and any future reacting implementation.

## 7. M3 (B feedback) - design, verified constraint, route decision

Status: planned; verified M1/M2 (commit d6d538d).  M3 = make B a function of the
plastic pore allocation a^p through the constrained local-system tangent, then
verify E-1 (a^p=1 reproduces elastic B) and demonstrate Delta B = B_plastic -
B_elastic under compression.

VERIFIED CONSTRAINT: `ADLocalElasticMineralBiotMaterial` and
`ADConstrainedSkeletonBiotMaterial` are inherited nonreactive baseline objects.
Do not change their single-solid semantics while establishing the Phase 1
reacting plan; any later local change requires an equation-map update and a
baseline regression, but never an external checkout or export.

M3 routes:
- Route A-additive (recommended): new app-local (non-shared) self-contained
  material that supersedes the local-state + B role for the poroplastic branch:
  defines ratio = exp((p+q_s)/K_s), phi_s = phi_s0*r/(ratio*a^p) (spec decision
  #1: a^p maps to phi_s, plastic distension = inelastic porosity mechanism),
  material-mass and mineral-EOS residuals including a^p, and computes
  B = 1 - phi_s0*dv/dJ at fixed (p, J rho_s, a^p) using the same v = J*phi_s/Sum
  tangent formula as the shared generic material.  New deck wires this material
  (not the shared chain).  E-1: set a^p=1 and compare B against the shared
  elastic chain / closed-form oracle in a single element; then a^p>1 gives B(a^p).
- Route baseline-edit (deferred): thread a^p into the inherited local-state
  material only after defining and verifying the new local semantics in this
  repository.

Decision needed before implementing M3: Route A-additive (new local object) vs
Route baseline-edit (change the inherited object after traceability review).
Neither route relies on another repository.
