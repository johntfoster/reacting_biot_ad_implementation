# Reacting nonlinear-Biot theory contract

## Source and notation

The canonical equations are rooted at `paper/main.tex`. This contract uses
those equations without a second set of constitutive symbols. The companion
multicomponent manuscript controls the balance laws, transfer work, and
phase-to-aggregate stress transformation. Its committed source is recorded in
`validation/audit_2026-09-09/source_snapshots.json`.

Use equivalent pressure \(\bar p_E\), accumulated signed production
\(\mathcal C_s\), skeleton velocity \(\mathbf v_{\mathcal S}\), transfer
work \(L_\xi\), and viscosity \(\mu_f^{\mathrm{visc}}\), as in the companion.
The MOOSE primary field named `p_E` represents \(\bar p_E\). The implementation
may cache reciprocal distensions, but these do not replace the manuscript's
\(a_s\), \(\bar J_s\), and \(M_s\).

Source locations:

- `multicomponent_reactive_flow/sections/material_mass.tex:242-289`: signed
  mass production and mechanism conservation.
- `multicomponent_reactive_flow/sections/multicomponent_solids.tex:348-392`:
  true mass, distension, and material production.
- `multicomponent_reactive_flow/sections/multicomponent_solids.tex:477-514`:
  phase Helmholtz energies and the distinct electrical-energy notation.
- `multicomponent_reactive_flow/sections/multicomponent_solids.tex:2828-2939`:
  transfer normalization, gauge, and algebraic recovery.
- `multicomponent_reactive_flow/sections/multicomponent_solids.tex:3031-3061,3642-3700`:
  generalized conversion force and Onsager kinetics.
- `multicomponent_reactive_flow/sections/multicomponent_solids.tex:4808-5019`:
  fixed-pressure phase coefficient, partial stresses, and aggregation.
- `multicomponent_reactive_flow/sections/pulled_back_solid_skeleton.tex:66-160,318-344,374-424,448-486`:
  corrected Darcy resistance, reference flux, and mass/momentum balances.
- `reactive_biot_coefficient_theory/sections/biot_transform.tex:102-273`:
  compatible common-skeleton stress and fixed-pressure tangent recast.

Source theory repositories are read-only evidence. The one-solid nonlinear
Biot application is a nonreacting regression, not the reacting mechanism
source. `reactive_biot_coefficient_v2` is excluded because its true-solid and
stress conventions are not adopted.

## Phase state and balances

The phases are reactant A, seeded product B, and mobile fluid. Both solids
share the deformation gradient F and skeleton motion. Each satisfies
\(\mathbf F=\mathbf A_s\bar{\mathbf F}_s\),
\(J=a_s\bar J_s\), \(\bar J_s\bar\rho_s=\bar\rho_{s0}\), and
\(a_s\phi_s\bar\rho_{s0}=M_s=\phi_{s0}\bar\rho_{s0}+\mathcal C_s\).
Phase fractions and distensions are constitutive outputs consumed by the
residuals. They are not postprocessing-only auxiliary fields.

One signed mechanism uses \(\nu_B=1\), \(\nu_A,\nu_f<0\), and
\(\nu_A+\nu_B+\nu_f=0\). Every source is \(J\nu_\xi r\) per reference
volume. The two solid balances and the fluid balance are all solved. Total
mass is a redundant diagnostic. Saturation and the fluid EOS give
\(M_f=J\phi_f\bar\rho_{f0}\exp(\bar p_E/K_f)\).

## Constitutive specialization

`paper/sections/coupled_allocation_closure.tex` states the two local equilibrium
equations directly in true-solid volumes. The selected isotropic distensions
obey \(\mathbf A_s=a_s^{1/3}\mathbf I\). Intrinsic volumetric moduli, contact
moduli, shear contributions, a nonnegative coupling modulus h, and constant
reference specific energies define the material. They are constitutive choices, not
consequences of the source balance laws. No plastic or chemical-history
variable is present in this executable model.

`paper/appendices/constitutive_energy.tex`, equation
`eq:explicit-phase-helmholtz-energy`, gives the complete specific phase
energies. Each phase includes its contact and chemical energy and half of the
pair interaction. The sum \(\sum_sM_s\psi_s\) is the implemented solid
energy. The fixed contact contribution is independent of phase mass in this
sum; its specific phase representation therefore includes an inverse mass.
The formula is restricted to positive active masses. This common constitutive
energy includes dependence on phase amounts and the partner phase state.
Chemical potentials differentiate the complete sum; a derivative of one
isolated phase energy would omit cross-phase contributions.

Mechanical equilibrium is stationarity of the solid energy minus
\(\bar p_E J\phi_f\), with respect to the two true volumes, at fixed common
deformation, pressure, and phase masses. Its curvature is positive definite
for positive masses and intrinsic moduli. Local convexity alone does not
establish admissible saturation or positive macroscopic drained stiffness.

Total stress differentiates that stationary pressure-controlled expression.
Double-prime stress differentiates the stationary solid energy on the same
fixed-pressure path. Their difference is
\(-B^{\mathrm{fr}}\bar p_EJ\mathbf F^{-T}\). Phase single-prime and
double-prime stresses remain distinct, as shown in
`paper/appendices/phase_pressure_work.tex`.

## Frozen coefficient and independent checks

For each phase,
\(\bar B_s^{\mathrm{fr}}=1-a_s(\partial\bar J_s/\partial J)_{
\bar p_E,M_A,M_B,J^{-1/3}\mathbf F}\). The perturbation freezes reaction,
composition, temperature, and declared history while allowing local mechanical
equilibrium. The aggregate is
\(B^{\mathrm{fr}}=1-\sum_s\phi_s(1-\bar B_s^{\mathrm{fr}})\).
It is the coefficient in mixture momentum, not either phase coefficient.

Independent checks use the derivative of pore volume with respect to J and
the negative pressure derivative of mean total Cauchy stress. Both equal the
aggregate at the same frozen state. Fluid storage satisfies
\(M_{f,J}=\bar\rho_fB^{\mathrm{fr}}\) and has positive pressure compliance.
The uncoupled h=0 model gives closed expressions for both true volumes and
phase coefficients. In that limit, reacted masses change phase weights but
not the phase coefficients at fixed J. With h positive, the local tangent
also changes with phase amounts.

The reaction sweep in `paper/sections/reaction_biot_results.tex` is a sequence
of prescribed reacted states at fixed J and pressure. Reservoir exchange
maintains pressure. Each derivative within that sweep freezes both masses.
Its accumulated product mass is not a measured treatment duration. The exact
coefficient-difference identity separates phase-weight and phase-tangent
changes with a stated ordering of the comparison.

## Transfer, kinetics, Darcy flux, and momentum

Product B is the always-active transfer reference. Its normalization gives
\(D_{\mathcal S}\tau/Dt=|\mathbf v_{\mathcal S}|^2/2\).
Recover the other transfer work algebraically:
\(L_\xi=\hat\mu_\xi-\psi_\xi+D_\xi\tau/Dt-|\mathbf v_\xi|^2/2\).
The generalized force is \(G=-\sum_\xi\nu_\xi(\psi_\xi+L_\xi)\),
and the isothermal law \(r=K_rG\), \(K_r\geq0\), guarantees \(rG\geq0\).
Replacing G by raw chemical affinity is generally invalid with relative fluid
motion.

The reference Darcy flux retains body force and fluid inertia, the equivalent
pressure gradient, and conversion insertion proportional to
\(\nu_fr(\nabla_X\tau-\mathbf F^T\mathbf v_{\mathcal S})\).
The current resistance is
\(\phi_f^2\mu_f^{\mathrm{visc}}\boldsymbol\kappa_f^{-1}+\nu_fr\mathbf I\).
The implemented isotropic closure stays on its positive-resistance branch.
The simultaneous rate and relative-flow residual is strictly increasing
there; its complete implicit derivative enters the global Jacobian.

The mixture momentum insertion reduces to
\(-J\nu_fr\mathbf w_f/\rho_f\) by the same zero-sum stoichiometry.
It remains an AD material force in the momentum residual. Boundary-value
examples are quasi-static and set body and fluid acceleration to zero;
material-point fixtures verify prescribed nonzero accelerations.

## Discretization, domain, and deferred extensions

Use Q2 displacement and continuous Q1 pressure, both reference solid masses,
and transfer potential. No stabilization has been justified or added.
Backward Euler differences each stored reference mass directly, including the
constitutive fluid mass. All phase balances use the same signed source and
quadrature, giving exact discrete sealed total mass up to solver tolerance.

Accepted states have positive J, active masses, true volumes, and densities;
fluid fraction exceeds its positive floor. The model checks phase coefficients
in [0,1] without clipping; the aggregate then lies between fluid fraction and
one. A separate one-solid nonreacting verification mode omits absent-phase
energy terms. It is not a phase-disappearance transition.

A chemically equilibrated coefficient requires a new constrained chemical
problem with specified reservoirs and inventory. Phase disappearance requires
an active set and transfer-reference transition. Unsaturated states,
chemically evolving intrinsic properties, anisotropic allocation, thermal
coupling, and additional components require separate equations and tests.
Lawal--Kim observations are pressure-dependent treatment endpoints; they do
not identify a reaction trajectory or a kinetic parameter.
