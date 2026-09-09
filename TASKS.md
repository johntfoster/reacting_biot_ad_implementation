# Reacting nonlinear-Biot work plan

## Objective

Develop, verify, and document a finite-deformation (A+B+w) reacting-mixture
specialization in which the aggregate nonlinear Biot coefficient changes with
reaction and mechanical state.  The initial reaction is on a mass-progress
basis,

\[
 \nu_A+\nu_B+\nu_w=0,
 \qquad
 \dot M_A=J\nu_A r,
 \qquad
 \dot M_B=J\nu_B r,
 \qquad
 \dot M_w+\operatorname{Div}\mbf W_w=J\nu_w r.
\]

## Staged deliverables and acceptance criteria

### Stage 0 — freeze and rebrand the inherited baseline

- Record the imported nonlinear-Biot tree and retain its nonreacting one-solid
  material-point and Mandel checks.
- Replace paper, theory, and agent instructions with the reacting (A+B+w)
  scope; remove poroplastic/Drucker--Prager claims from the active manuscript.
- **Accept when:** `paper/main.tex`, `THEORY.md`, `CODE.md`, and
  `validation/equation_to_moose_map.yml` use one field set, pressure convention,
  and source hierarchy; the paper builds.

### Stage 1 — kinematic and thermodynamic material layer

- Provide (F,J,F^{-1}), (M_A,M_B), water EOS, phase fractions,
  true-solid density/volume, distensions, and their rates.
- Implement/recover the transfer-potential gauge and phase transfer-work
  potentials; expose generalized reaction force (G), rate (r), and
  (rG\ge0) diagnostics.
- **Accept when:** homogeneous material-point tests satisfy phase-mass
  identities, saturation, true-mass constraints, τ gauge/recovery, positive
  admissible resistance, and dissipation to declared tolerances.

### Stage 2 — frozen-reaction Biot tangent and stress

- For each solid, solve the fixed-(p_E), fixed-(M_A,M_B), fixed-chemical
  state local mechanical allocation problem and differentiate it with inner
  AD.  Assemble the aggregate (B) and stress
  (P=P^{\prime\prime}-Bp_EJF^{-T}).
- **Accept when:** phase tangents agree with centered differences under the
  declared mechanical equilibrium constraints; aggregate (B) matches the
  weighted phase identity; the one-solid/nonreacting limit recovers the
  imported baseline; outer AD Jacobians agree with PETSc finite differences.

### Stage 3 — reacting balances, flux, and momentum

- Add solid source balances, water pressure residual, conversion-corrected
  Darcy flux, and reaction-momentum insertion on the solid reference domain.
- **Accept when:** a sealed 0-D test conserves total reference mass, balances
  signed source terms, and has nonnegative reaction/drag dissipation; a 1-D
  manufactured solution converges under refinement and exercises all source,
  flux, and momentum terms.

### Stage 4 — finite-deformation response

- Solve drained and undrained reaction paths with controlled reaction rate and
  water reservoir conditions.  Report phase fractions, (B_A), (B_B),
  aggregate (B), pressure, reaction-state proxy, and mass/dissipation
  residuals.
- **Accept when:** rate-to-zero and reaction-off limits are documented; total
  mass, local constraints, and nonlinear residuals meet tolerances; mesh/time
  studies show the reported response is insensitive at the stated resolution.

### Stage 5 — data comparison and manuscript release

- Curate the Lawal--Kim control, 14-day, and 30-day pressure-dependent
  coefficient data with provenance, digitization uncertainty, and specimen
  metadata.
- Compare model endpoint states at measured pressures without identifying
  treatment age with reaction extent.  State uncalibrated kinetic/constitutive
  parameters and uncertainty explicitly.
- **Accept when:** figures, scripts, data provenance, and manuscript claims
  agree; all reference links and DOI rendering build; the verification matrix
  separates analytical verification, numerical convergence, and physical
  comparison.

## Deferred decisions

1. A chemically equilibrated (B^{\mathrm{eq}}) requires a declared open or
   closed water reservoir, conserved totals, and (G=0) constraint.  It is not
   inferred from the frozen-reaction code path.
2. Product phase appearance/disappearance needs an active-set or smooth
   regularization policy.  The first executable model uses a positive product
   seed and an admissible lower phase-mass bound.
3. Serpentinization-specific mineral stoichiometry, heat, solute transport,
   and multiple products are follow-on specializations after this neutral
   three-phase closure is verified.
