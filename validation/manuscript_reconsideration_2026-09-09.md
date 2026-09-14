# Manuscript reconsideration: notation and the reacting Biot coefficient

The author rejected the preceding manuscript reorganization. Passing the
existing implementation tests did not establish that the paper used the
author's notation or explained the reaction-induced coefficient changes.
This revision addresses those two deficiencies explicitly.

## Source comparison and impact map

The committed multicomponent source is
`9674548eac2d11f20efcb045ebe5ff344a43794a`; source repositories remain read-only.

| Role | Required source notation | Propagation |
| --- | --- | --- |
| Equivalent pressure | `\bar p_E` | State, fixed-pressure derivatives, flux, stress, tests, captions |
| Skeleton motion | `\mathbf v_{\mathcal S}`, `D_{\mathcal S}/Dt` | Kinematics, transfer gauge, relative motion, momentum |
| Accumulated production | `\mathcal C_s` | Material balance and reaction-path axes; remove the duplicate progress variable |
| Transfer work | `L_\xi` (one component per phase) | Recovery, generalized force, implementation interpretation |
| Water viscosity | `\mu_w^{\mathrm{visc}}` | Resistance and parameter tables; distinguish chemical potential |
| Solid state | `\bar J_s`, `a_s`, `M_s`, `\bar v_s` | Remove manuscript aliases `x_s`, `z_s`, `m_s` |
| Mechanical energy | `\psi_s` and its explicit mass-weighted sum | Remove named common-energy intermediates; give the chosen phase energy in an appendix |
| Local derivatives | Derivatives of the two displayed equilibrium equations | Remove separately named residual matrix and loading vector |
| Relative motion | `\mathbf v_w-\mathbf v_{\mathcal S}` | Remove `D`, `t`, `f_0`, `d(r)`, and `f(r)` from the rate reduction |

Controlling source locations are
`multicomponent_reactive_flow/sections/material_mass.tex:242-289`,
`multicomponent_reactive_flow/sections/multicomponent_solids.tex:348-392,477-514,2828-2939,4808-5019`,
and `multicomponent_reactive_flow/sections/pulled_back_solid_skeleton.tex:16-160`.
The companion uses omega for electrical energy. Mechanical packing will be
included in the stated solid Helmholtz energies rather than assigned another
omega symbol. Half of the pair interaction is assigned to each phase; its
sum is the existing implemented common energy. Chemical potentials continue
to differentiate the complete energy, including its explicit phase-mass
dependence. The MOOSE phase-energy diagnostics must be brought into agreement
with that definition and their mass-weighted sum verified.

## Verification to complete

Use stoichiometric reacted states with fixed J and equivalent pressure. Plot
both phase coefficients, phase volume fractions, and the aggregate
coefficient against accumulated product mass. Independently solve for true
solid volumes, verify phase coefficients by frozen-volume perturbations, and
verify the aggregate through the pressure derivative of total stress. Include
the uncoupled analytic limit and a decomposition that distinguishes changing
phase amounts from changing phase tangents. Preserve every existing test and
its tolerances. Rebuild and verify the resulting manuscript and figures.

## Implemented revision and measured evidence

The canonical paper now uses the source equivalent pressure, skeleton motion,
accumulated production, transfer work, and viscosity notation. The local
closure is written directly in true-solid volumes and distensions. The
manuscript aliases for reciprocal allocation, normalized masses, contact
force, energy containers, derivative matrices, and rate/velocity intermediates
have been removed. The constant chemical energy is written as the reference
specific energy, avoiding reuse of the source's mass-production symbol.
Detailed energy and weak forms appear in appendices. Section 5 presents the
coefficient changes before the transport implementation.

The complete phase energies assign each phase its contact and reference
specific energy and half of the pair interaction. This changes the MOOSE
`psi_A/B` diagnostics and the recovered transfer work together. The total
energy and the mass derivatives that determine chemical potentials are the
same as before the repartition. Stress, storage, reaction force, and flow
therefore retain their constitutive definitions. The phase-energy sum is now
checked explicitly rather than inferred from the total-energy routine.

| Check | Measured maximum | Evidence |
| --- | --- | --- |
| Independent true-volume equilibrium | 4.69e-14 scaled difference | `reaction_biot_path_verification.json` |
| Both frozen phase coefficients, 72 states | 7.46e-9 absolute error | Same report; independent centered true-volume solves |
| Aggregate from total-stress pressure perturbations | 2.39e-10 absolute error | Same report; complete MOOSE pressure re-solves |
| Aggregate from pore-volume perturbations | 4.12e-9 absolute error | Same report |
| Uncoupled analytic phase and aggregate coefficients | 5.2e-15 absolute error | Same report |
| Complete mass-weighted phase-energy sum | 5.2e-14 scaled difference | Same report |
| Frozen perturbation refinement | Orders 2.0000005, 2.0000020, 1.9999566 | Same report; perturbations 8e-4 through 1e-4 |
| Original material-point energy, stresses, chemical potentials, limits | Passed with existing tolerances | `coupled_constitutive_verification.json` |

The sweep performs 217 MOOSE solves for 72 states and a separate refinement
center. At J=1 and zero equivalent pressure, aggregate B decreases from
0.82750000 to 0.80403937 as accumulated product mass increases from zero to
800 kg/m3. Phase-fraction and phase-tangent contributions are -0.01276235 and
-0.01069828. The phase coefficients change from (0.65833333, 0.62500000) to
(0.63163964, 0.60828829). The corresponding pressure-to-mean-stress tangent
magnitude decreases by 2.84%. These are controlled constitutive predictions,
not a fitted trajectory for Lawal--Kim specimens.

## Equation audit

The dependency scan is recorded in
`audit_2026-09-09/reconsidered_derivation_surface.txt`. The complete source
review checks true-mass saturation; the derivative of J/a; phase aggregation;
the exact two-state coefficient difference; stationary true volumes; volume
and pressure tangents; positive local energy curvature; complete phase-energy
mass derivatives; single-prime and double-prime stress transformation; water
storage reciprocity; signed phase sources; transfer recovery; rate/flow
monotonicity; momentum insertion and weak-form signs; backward-Euler sealed
mass; and matched drained/unjacketed moduli. All 74 active numbered equations
are covered by the equation-to-MOOSE map. A source-notation audit rejects the
removed aliases and unbarred equivalent pressure in the active manuscript.

The common energy is an explicit additional constitutive choice. Its phase
partition does not imply individual pressure-volume conjugacy when an
interaction depends on the partner phase state. The paper states conjugacy
for the complete stationary expression and uses complete mass derivatives.
The frozen derivative holds reacted masses fixed. The reaction sweep changes
masses only between measurements. These distinctions are preserved in both
the equations and their independent tests.

## Completed application and document checks

The rebuilt application passed all 43 tests with no skip or failure (421.1 s).
`validation/moose_test_suite.json` records the commands, source hashes, and
binary hash. The full inherited Mandel calculation also passed every retained
gate: normalized pressure error 0.02822142, lateral-displacement error
0.00458973, and the existing mesh/time comparisons. Its new record refers to
the rebuilt binary.

The transport, sealed forward/reverse reaction, manufactured solution,
transient Jacobian, finite-compression histories, and virtual modulus reports
were regenerated with the rebuilt application. Existing acceptance tolerances
were retained. The full Jacobian's largest relative discrepancy is 2.93e-8;
the largest absolute discrepancy is 2.22e-5.

The canonical manuscript was built from the repository root with the required
LuaLaTeX/latexmk recipe. Its 23 pages were rendered for visual inspection.
The application uses the installed Type 1 Latin Modern font fallback because
this TeX installation lacks luaotfload; fonts are embedded and no missing
glyphs occur. No overfull boxes or unresolved references/citations remain.
The two new scientific figures show the controlled coefficient changes and
the independent phase/aggregate errors. Figure axes, legends, equations,
numbering, tables, and bibliography were checked in the rendered pages.

## Fluid-phase notation follow-up

At the author's direction, the active formulation now uses fluid and phase
subscript f. This includes the balances, transfer work, intrinsic and bulk
densities, storage, constitutive parameters, Darcy flux, momentum, weak forms,
parameter tables, and figure labels. Water is first identified as the selected
pore fluid in the computational examples in Section 5; the subscript remains
f there. Equation IDs and the existing MOOSE/CSV property names remain stable,
with their mapping documented in CODE.md and the equation map.

`audit_2026-09-09/fluid_notation_equivalence.json` checks that every active
equation display is identical to its previous form after the phase-symbol
substitution. No numerical model or data were changed. The existing 43-test
source-hash record therefore continues to apply to the executable; this
follow-up rebuilds the figures and paper and runs the repository audits.
