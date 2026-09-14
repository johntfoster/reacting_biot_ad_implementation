# Reactive-state constitutive gate report (G1/G2 constitutive layer)

Date: 2026-09-09
Branch: `work/deepseek-reactive-state-biot`
Owner: G1/G2 constitutive coding worker (model: DeepSeek V4 Flash)
Scope authority: `AGENTS.md`, `VISION.md`, `TASKS.md`, `THEORY.md`, `CODE.md`,
`paper/appendices/frozen_reaction_tangent.tex`,
`paper/sections/reactive_biot_transform.tex`,
`paper/sections/implicit_ad_implementation.tex`.

This report is code-owned.  It records what the first reacting constitutive
gate actually implements, the equations behind it, the tests that pass, and
the claims it does **not** make.  Theory, manuscript, and planning files were
not edited; this gate adds no kinetics, no transfer-potential physics, no
reaction-corrected Darcy flux, and no reaction-momentum insertion.

## 1. What was implemented

Two new AD materials in the two-solid (A+B+w) specialization:

| Object | Role | Map id |
|---|---|---|
| `ADReactingPhaseStateMaterial` | two-solid phase state at fixed reacted state: Jbar_s, rho_bar_s, vbar_s, phi_s, a_s, distension rates, phi_w, M_w, C_s, admissibility, and the local residual/partial set | `reacting_phase_mass_allocation` |
| `ADReactingBiotTangentMaterial` | per-phase frozen-reaction tangents and the aggregate coefficient B, with default-on Biot admissibility enforcement | `frozen_reaction_phase_tangent`, `aggregate_biot_and_stress` (partial) |

The aggregate coefficient is consumed by the **inherited**
`ADReferenceSolidStressMaterial` through its `biot_coefficient_name`
parameter (`P = P'' - B p_E J F^{-T}`); the inherited single-solid defaults and
paths are untouched (verified by the untouched 17-test baseline and by the
exact single-solid regression below).

**Scope statement (no overclaim).**  The implemented packing/EOS closure is a
PHASE-DECOUPLED, PROVISIONAL specialization of the first executable gate: each
phase equilibrates independently under the common J and p_E, and the phases
couple only through saturation and the shared deformation.  It is NOT yet
derived from a single common-skeleton free energy (a coupled packing potential
for the two solids is future work).  Consequently, at fixed (J, p_E) the
per-phase frozen tangents are independent of the reacted masses, and reaction
changes the aggregate coefficient only through the volume-fraction weights
phi_s in the rollup B = 1 - sum_s phi_s (1 - Bbar_s).  Nothing here is claimed
about a common-skeleton free-energy closure being complete.

## 2. Local mechanical allocation / packing closure (explicit residual list)

Per phase s in {A, B} the local unknowns are y_s = {Jbar_s, phi_s}; the
distension follows from the Drumheller split, a_s = J/Jbar_s.  The local
system R_s(y_s; J, p_E, M_A, M_B, Fhat, chem, hist) = 0 is

```
R1_s = a_s phi_s rho_bar_s0 - M_s            (mass-allocation identity, eq. T1)
R2_s = K_s ln(Jbar_s) + p_E + q_s(J)         (intrinsic EOS equilibrium, T1/T9)
q_s(J) = -K_sk,s ln(J) / (phi_s0 J)          for phi_s0 > 0 and K_sk,s > 0,
q_s(J) = 0                                   otherwise (declared-inactive phase)
```

with configurable per-phase parameters (rho_bar_s0, phi_s0, K_s, K_sk,s).
R2_s is the barotropic intrinsic-density law
rho_bar_s = rho_bar_s0 exp((p_E + q_s)/K_s) written on
Jbar_s = rho_bar_s0/rho_bar_s.  The state is closed in closed form:
Jbar_s = exp(-(p_E+q_s)/K_s), phi_s = M_s Jbar_s/(J rho_bar_s0).  The provider
publishes the residuals (zero at the state up to machine precision) and their
AD-valued partials dR1_s/dJ, dR1_s/dJbar_s, dR1_s/dphi_s, dR2_s/dJ,
dR2_s/dJbar_s, dR2_s/dphi_s.

Frozen controls held fixed under the tangent: p_E, M_A, M_B, isochoric
F-hat = J^{-1/3} F, chemical composition/progress (no progress unknown), and
declared mechanical history (none in this gate; the packing pressure depends on
J and parameters only).  Allowed to respond: the local mechanical allocation
(Jbar_s, phi_s, and hence a_s).  No chemical equilibrium is imposed.

Admissibility and guards (hard errors with explicit messages):

- J > 0; M_s >= 0 (negative mass rejected);
- active phase (phi_s0 > 0) with phi_s <= 0 rejected (phase
  appearance/disappearance is a deferred, separately verified active-set
  policy, per `scope.phase_selection`);
- declared-inactive phase (phi_B0 = 0) may not carry mass;
- phi_w = 1 - phi_A - phi_B >= 0 (oversaturation rejected);
- `reacting_phase_admissibility` flag = 1 on every admissible state.

Water closure (passive storage output in this gate):
rho_w = rho_w0 (1 + p_E/K_w) for K_w > 0, rho_w = rho_w0 for K_w = 0;
M_w = J phi_w rho_w; disabled when `water_reference_density` = 0.

## 3. Frozen-reaction tangent

At each quadrature point the tangent material assembles, per phase, the local
linearization R_y y_J + R_J = 0 from the provider partials and solves it with
the dense AD pivot elimination of the proven
`ADConstrainedSkeletonBiotMaterial` pattern (inner AD):

```
y_J = -R_y^{-1} R_J,      y_J = {dJbar_s/dJ, dphi_s/dJ}
Bbar_s = 1 - a_s dJbar_s/dJ              (eq. T9, a_s at the unperturbed state)
B      = 1 - sum_s phi_s (1 - Bbar_s)    (eq. T10)
```

Published AD properties: dJbar_s/dJ, dphi_s/dJ, dvbar_s/dJ, Bbar_s, per-phase
constraint norms, and the aggregate B.  Outer AD dependence on J, p_E, M_A,
M_B flows through the AD-valued partials and state properties.

For the chosen closure the implicit tangent reduces analytically to
dJbar_s/dJ = -Jbar_s q'_s/K_s, so Bbar_s = 1 + J q'_s/K_s and the aggregate
B = 1 - (M_A/rho_A0) dJbar_A/dJ - (M_B/rho_B0) dJbar_B/dJ; the numerical
implementation still goes through the local linearization (matrix assembly +
pivot solve), so the tests exercise the implicit machinery, and the incompressible
limit (K_s -> inf) gives Bbar_s -> 1 and B -> 1.

## 3a. Biot-coefficient admissibility (checked against the theory sources)

Sign and scaling of the implemented derivative were re-derived against
THEORY.md (T9) and the mechanism authority
`multicomponent_reactive_flow/sections/multicomponent_solids.tex:4808-5019`
(eq:MC_phase_biot_coefficient, identical form) and the compatible recast
`reactive_biot_coefficient_theory/sections/biot_transform.tex:102-273`
(eq:phase_biot_coefficient).  The recast gives the physically transparent form
(eq:phase_biot_allocation_sensitivity)

    Bbar_s = d ln a_s / d ln J  |_p, fixed masses/chem/Fhat,

whose two endpoints bracket the physical split of a common volumetric
increment: the fixed-allocation endpoint gives Bbar_s = 0 and the intrinsically
incompressible endpoint gives Bbar_s = 1.  A coefficient outside [0,1] means
the true-solid specific volume absorbs more than the entire common volumetric
perturbation, which is not a physical split.  The implemented formula,
Bbar_s = 1 - a_s dJbar_s/dJ, is exactly eq:MC_phase_biot_coefficient; its
sign and scaling are therefore correct, and an early smoke parameter set that
produced Bbar_A = Bbar_B ~= -0.196 was an inadmissible constitutive ratio
(K_sk,s/(phi_s0 K_s) too large: the per-phase skeleton coupling overwhelmed the
intrinsic stiffness), not a tangent error.

Enforcement (in ADReactingBiotTangentMaterial): with `enforce_biot_admissibility =
true` (the project default) every phase coefficient must satisfy 0 <= Bbar_s <= 1
and the aggregate 0 <= B <= 1 within `biot_bounds_tolerance` (default 1e-8); a
violation raises a hard error, aggregate checked first, then each phase (each
message names the value, the endpoint interpretation, and the local condition).
The `reacting_biot_admissibility` diagnostic property reports 1/0.  For the
implemented closure the coefficient has the closed form

    Bbar_s = 1 - [K_sk,s/(phi_s0 K_s)] (1 - ln J)/J ,

so Bbar_s <= 1 holds automatically for K_sk,s >= 0 and J > 0, and Bbar_s >= 0
requires K_sk,s/(phi_s0 K_s) <= J/(1 - ln J) at the evaluated state.  With the
phase bounds and phi_w >= 0 the aggregate lies in [phi_w, 1] subset [0, 1], so
the aggregate check is a corollary enforced defensively.  Disabling the guard
is exploratory only and is not an endorsed regime.  The nominal test parameters
were changed to an admissible soft-frame/stiff-mineral set (K_A = 1e10 with
K_sk,A = 1.5e9 at phi_A0 = 0.45, ratio 1/3; K_B = 3e10 with K_sk,B = 6e8 at
phi_B0 = 0.05, ratio 0.4), admissible over the tested interval J in [0.83, 1.23]
because J/(1 - ln J) >= 0.70 there while the ratios times (1 - ln J)/J peak at
0.476 (reactant) and 0.57 (product).  Compressed state (J = 0.857, p_E = 2e6):
Bbar_A ~= 0.551, Bbar_B ~= 0.462, B ~= 0.749.  The originally committed set
(K_sk,A/(phi_A0 K_A) = K_sk,B/(phi_B0 K_B) = 8/9, giving Bbar_A = Bbar_B ~=
-0.196) is rejected by a dedicated guard test, as is an aggregate-violating set
(reactant_Ksk = 2.5e10 -> B ~= -0.477).

## 4. Tests and results

New test directory `moose_app/test/tests/reacting_phase_state/` and three
repo-owned drivers under `validation/scripts/`.  All app runs used the built
`moose_app/reacting_biot_ad-opt`.

| Test | What it checks | Result |
|---|---|---|
| `reacting_phase_state_identities` | mass/allocation identities, saturation, water storage, C_s, residuals, rollup at 4 states (virgin, compressed, reacted, swollen) | PASS (analytic agreement ~1e-10; residuals ~1e-13; rollup error ~4e-18) |
| `reacting_phase_saturation_and_positivity` | near-saturated admissible states stay positive with flag 1 | PASS |
| `reacting_negative_mass_guard` | M_A < 0 rejected | PASS (expected error) |
| `reacting_phase_disappearance_guard` | active B with M_B = 0 rejected | PASS (expected error) |
| `reacting_oversaturation_guard` | phi_w < 0 rejected | PASS (expected error) |
| `reacting_inactive_phase_mass_guard` | phi_B0 = 0 with M_B > 0 rejected | PASS (expected error) |
| `reacting_nonadmissible_biot_guard` | K_sk,A raised so Bbar_A < 0 (aggregate still admissible); hard rejection with endpoint/ratio guidance | PASS (expected error) |
| `reacting_prior_inadmissible_set_guard` | the originally committed parameter set (Bbar_A = Bbar_B ~= -0.196) rejected by the phase guard | PASS (expected error) |
| `reacting_aggregate_biot_guard` | reactant_Ksk = 2.5e10 drives the rollup B ~= -0.477 < 0; rejected by the aggregate guard (checked first) | PASS (expected error) |
| `reacting_phase_tangent_centered_difference` | AD vs analytic tangent and centered-difference re-solves at J +/- h at fixed p_E, M_A, M_B, Fhat; second-order convergence | PASS; e.g. reacted state reactant errors 6.4e-8, 1.6e-8, 4.0e-9, 9.6e-10, 2.6e-10 as h: 4e-4 -> 2.5e-5 |
| `reacting_phase_incompressible_limit` | K_s -> inf gives B -> 1 monotonically | PASS; |B-1| = 5.55e-1 (K=2.5e9/2e10) -> 2.04e-5 (1e14) -> 2.04e-7 (1e16) |
| `reacting_single_solid_reaction_off_regression` | product inactive, reactant matched to inherited elastic mineral path: reacting aggregate == inherited production coefficient == elastic closed-form oracle at 6 states | PASS; worst |diff| = 0 (machine precision) |
| `reacting_outer_ad_jacobian` | PETSc AD-vs-FD Jacobian of momentum through the aggregate B | PASS (ratio_tol 1e-7, difference_tol 1e-5) |

Representative states (kg-m-s-Pa): phi_A0 = 0.45, rho_A0 = 2700,
K_A = 1.0e10, K_sk,A = 1.5e9; phi_B0 = 0.05, rho_B0 = 3200, K_B = 3.0e10,
K_sk,B = 6e8; water rho_w0 = 1000, K_w = 2.2e9 (admissible soft-frame/
stiff-mineral set).  Compressed state (s = 0.95, p_E = 2e6, M_A = 1215,
M_B = 160): Bbar_A = 0.5514, Bbar_B = 0.4617, B = 0.7490; every identity,
bound, and oracle in the test matrix passes with these parameters.  The
near-saturation state (phi_w ~= 0.045) keeps all coefficients inside [0,1]; an
inadmissible set (K_sk,A = 4e9) is rejected by the tangent material.

## 5. Scope limits and deferred items

- Kinetics (G, r, q_s), tau/transfer-potential recovery, reaction-corrected
  Darcy flux, momentum insertion, and the reacting source/storage balance
  kernels are **not** implemented (later gates).
- The mixture double-prime stress P'' with a two-solid split and the per-phase
  partial-stress transform are not implemented; decks reuse the inherited
  single-solid volumetric skeleton stress purely as a Jacobian/stress carrier
  in the material-point and Jacobian tests.
- Phase appearance/disappearance remains a deferred active-set policy; the
  first executable model requires a positive product seed (or a declared
  inactive product phase with M_B = 0).
- The closure's packing pressure is volumetric in J with no deviatoric or
  history dependence; extending it requires a map update and new oracle tests.
- In-deck parsed-material oracles using exp() of negative arguments were
  dropped because the AD parsed-expression evaluator returns ~1e-8 value
  errors on that branch (verified against C++ exp, which matches the analytic
  value to ~1e-15); centered differences are therefore executed as independent
  solves at J +/- h in the Python drivers.

## 6. Files changed by this gate

New:
- `moose_app/include/materials/ADReactingPhaseStateMaterial.h`
- `moose_app/src/materials/ADReactingPhaseStateMaterial.C`
- `moose_app/include/materials/ADReactingBiotTangentMaterial.h`
- `moose_app/src/materials/ADReactingBiotTangentMaterial.C`
- `moose_app/test/tests/reacting_phase_state/{reacting_state_material_point.i,
  reaction_off_single_solid_regression.i, reacting_momentum_jacobian.i, tests}`
- `validation/scripts/check_reacting_state_material.py`
- `validation/scripts/check_reacting_single_solid_regression.py`
- `validation/reactive_state_biot_report.md`

Updated (statuses only, claims bounded by passing tests):
- `validation/equation_to_moose_map.yml`

## 7. Blocker log

- Parsed-AD-material exp() inaccuracy on negative arguments (see Section 5) —
  worked around with independent-solve centered differences; no code blocker
  remains.  No theory, manuscript, or planning blockers.
