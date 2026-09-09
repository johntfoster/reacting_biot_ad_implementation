# Minimal reacting nonlinear-Biot theory

## Scope and conventions

The executable model has two solids (s\in\{A,B\}) that share the skeleton
motion \(\mbf x=\bs\chi(\mbf X,t)\), and one neutral, isothermal water phase
(w).  Let \(\mbf F=\nabla_X\bs\chi\), \(J=\det\mbf F>0\), and let
compression-positive (p_E) be the equivalent water/exchange pressure.  The
reference masses per unit skeleton reference volume are

\[
 M_s=J\phi_s\bar\rho_s,\qquad
 M_w=J\phi_w\bar\rho_w(p_E),\qquad
 \phi_w=1-\phi_A-\phi_B.
\]

The formulation uses one mass-progress reaction rate (r), with units of mass
per current mixture volume per time.  One convenient normalized choice is

\[
 (\nu_A,\nu_B,\nu_w)=(-\zeta_A,1,-\zeta_w),
 \qquad \zeta_A>0,\ \zeta_w>0,\ \zeta_A+\zeta_w=1.
\]

Thus (r>0) forms product mass and consumes reactant and water mass.  Another
normalization is admissible only when the same signed coefficients are used in
every source, kinetic law, flux, and diagnostic.  This is the pure-phase
reduction of the source component balance
`multicomponent_reactive_flow/sections/pulled_back_solid_skeleton.tex:374-424`.

## Reacting mass allocation and distension

For each solid, Drumheller kinematics separates mixture-volume allocation from
true-solid deformation,

\[
 \mbf F=\mbf A_s\bar{\mbf F}_s,
 \qquad J=a_s\bar J_s,
 \qquad a_s=\det\mbf A_s,
 \qquad \bar J_s=\det\bar{\mbf F}_s.
\]

The material balance and true-parcel convention are

\[
 M_s=\phi_{s0}\bar\rho_{s0}+C_s,
 \qquad \bar J_s\bar\rho_s=\bar\rho_{s0},
 \qquad a_s\phi_s\bar\rho_{s0}=M_s,
 \tag{T1}\label{eq:theory-reacting-allocation}
\]

where \(\dot C_s=J\nu_s r\).  The true parcel remains mass preserving while
reaction changes (a_s\phi_s), the allocation of material within the skeleton.
The solid-following rate is

\[
 \frac{D_Sa_s/Dt}{a_s}
 =\nabla_x\!\cdot\mbf v_S
 +\frac{D_S\bar\rho_s/Dt}{\bar\rho_s}.
 \tag{T2}\label{eq:theory-distension-rate}
\]

Equations (T1)--(T2) reduce
`multicomponent_reactive_flow/sections/multicomponent_solids.tex:348-392`.
The material layer must return these quantities and their AD derivatives; they
cannot be reconstructed only for postprocessing.

## Coupled allocation closure (new constitutive assumption)

The source theory fixes the common-skeleton kinematics, the true-mass
identity, the phase stress transformation, and the aggregate coefficient.  It
does not choose a joint \(A\)--\(B\) packing energy.  The Phase 1
specialization makes that additional constitutive choice explicitly.

Use isotropic phase allocation and reciprocal allocation variables

\[
 \mbf A_s=z_s^{-1/3}\mbf I,\qquad
 \bar{\mbf F}_s=z_s^{1/3}\mbf F,\qquad
 m_s=M_s\bar v_{s0}=\frac{M_s}{\bar\rho_{s0}},
 \tag{T2a}\label{eq:theory-coupled-allocation-map}
\]

so that

\[
 \bar J_s=Jz_s,\qquad
 \bar v_s=\bar v_{s0}Jz_s,\qquad
 \phi_s=m_sz_s,\qquad
 \phi_w=1-m_Az_A-m_Bz_B.
 \tag{T2b}\label{eq:theory-coupled-allocation-state}
\]

Here \(m_s\) and \(z_s\) are dimensionless.  The source material relation
(T1) follows directly from (T2b).  The allocation potential below is a
new closure; it is not attributed to the source derivation.

The isochoric true deformation is common to both solids:

\[
 \widehat{\bar{\mbf F}}_s
 =\bar J_s^{-1/3}\bar{\mbf F}_s
 =J^{-1/3}\mbf F\equiv\widehat{\mbf F}.
\]

For a declared chemical state \(\eta\), mechanical history \(\mbf h\), and
water specific Helmholtz energy \(\psi_w\), use the full local Helmholtz
density

\[
 \mathcal H=
 \sum_sM_s\psi_s(\widehat{\bar{\mbf F}}_s,\bar v_s,\eta,\mbf h)
 +M_w\psi_w(\bar v_w)
 +J\omega_{\mathrm{pk}}(J,\mbf z,\widehat{\mbf F},\mbf h,\eta)
 +\mathcal E_{\mathrm{chem}}(\eta),
 \qquad M_w\bar v_w=J\phi_w.
 \tag{T2c}\label{eq:theory-coupled-allocation-helmholtz}
\]

The packing energy \(\omega_{\mathrm{pk}}\) has units of pressure.  The
neutral water equation of state sets
\(p_E=-\partial\psi_w/\partial\bar v_w\).  At fixed \(p_E\), fixed
\(M_A,M_B,\eta,\widehat{\mbf F}\), and fixed \(\mbf h\), the mechanical
allocation problem is the pressure-controlled potential

\[
 \psi_s=\psi_s^{\mathrm{dev}}(\widehat{\mbf F},\eta,\mbf h)
 +\psi_s^{\mathrm{vol}}(\bar v_s,\eta),\qquad
 \omega_{\mathrm{pk}}
 =\omega_{\mathrm{pk}}^{\mathrm{vol}}(J,\mbf z,\mbf h,\eta)
 +\omega_{\mathrm{pk}}^{\mathrm{dev}}(\widehat{\mbf F},\mbf h,\eta).
\]

This additive split is a further new closure assumption.  It permits a common
distortional packing stress while requiring the allocation-coupled energy to
depend on \(J\) and \(\mbf z\), not on an independently varied
\(\widehat{\mbf F}\).  It is the condition that retains a spherical Biot
pressure correction; a general \(\psi_s(\bar{\mbf F}_s,\bar v_s)\) would add
a true-deformation contribution to the allocation residual.

\[
 \mathcal G^{\mathrm{fr}}
 =\sum_sM_s(\psi_s+p_E\bar v_s)
 +J\omega_{\mathrm{pk}}+\mathcal E_{\mathrm{chem}}-p_EJ
 =\sum_sM_s\psi_s+J\omega_{\mathrm{pk}}
 +\mathcal E_{\mathrm{chem}}-p_EJ\phi_w.
 \tag{T2d}\label{eq:theory-coupled-allocation-potential}
\]

The last term is water-volume reservoir work.  It is a fixed-pressure
mechanical potential, not a substitute for the full Helmholtz energy when
chemical potentials or reaction kinetics are derived.

The equivalent-pressure multiplier form is

\[
 \mathscr L=\sum_sM_s\psi_s+J\omega_{\mathrm{pk}}
 +\mathcal E_{\mathrm{chem}}-p_EJ\phi_w
 +J\sum_s\Lambda_s(\phi_s-m_sz_s)
 -J\lambda(\phi_A+\phi_B+\phi_w-1).
 \tag{T2e}\label{eq:theory-coupled-allocation-multiplier}
\]

Its phase-fraction variations give
\(\lambda=\Lambda_A=\Lambda_B=-p_E\), recovering (T2b).  The coupled
allocation residuals are

\[
 R_s\equiv J^{-1}\frac{\partial\mathcal G^{\mathrm{fr}}}{\partial z_s}
 =m_s\left(\frac{\partial\psi_s}{\partial\bar v_s}+p_E\right)
 +\frac{\partial\omega_{\mathrm{pk}}^{\mathrm{vol}}}{\partial z_s}=0,
 \qquad s\in\{A,B\}.
 \tag{T2f}\label{eq:theory-coupled-allocation-residual}
\]

With \(\bar p_s=-\partial\psi_s/\partial\bar v_s\), (T2f) balances
intrinsic-solid pressure, water equivalent pressure, and a common packing
force.  There is no independent per-phase packing-pressure closure in the
production model.  Write
\(\mbf z^{\mathrm{loc}}(J,p_E,M_A,M_B,\eta,\mbf h)\) for the interior
solution of (T2f); the target \(\mbf z^\star\) below is not generally this
loaded stationary state.

An admissible initial parameterization is

\[
 \psi_s^{\mathrm{vol}}
 =K_s\bar v_{s0}\bar J_s^0(\eta)[x_s\ln x_s-x_s+1],\quad
 x_s=\frac{Jz_s}{\bar J_s^0(\eta)},\quad K_s>0,
 \tag{T2g}\label{eq:theory-coupled-intrinsic-energy}
\]

\[
 \omega_{\mathrm{pk}}^{\mathrm{vol}}=\omega_{\mathrm{NB}}(J,z_A;m_A)
 +\sum_sm_sq_s^{\mathrm{back}}(J,\eta)z_s
 +\frac12(\mbf z-\mbf z^\star)^T\mbf H(\eta)(\mbf z-\mbf z^\star)
 +\sum_s\theta_s(\eta)
 \left(\frac{z_s}{z_s^\star}-1-\ln\frac{z_s}{z_s^\star}\right).
 \tag{T2h}\label{eq:theory-coupled-packing-energy}
\]

Here \(\mbf z^\star>0\), \(\theta_s>0\), and \(\mbf H\) is symmetric.
\(\omega_{\mathrm{NB}}\) and the two-solid terms must reduce exactly to the
verified one-solid nonreacting law when \(B\) is inactive.  No
\(\phi_w\)-dependent packing term is included in this first closure, retaining
the neutral no-capillarity identification of \(p_E\) with water pressure.

For (T2g), define

\[
 \mathsf K_{st}=\frac{\partial R_s}{\partial z_t}
 =\delta_{st}\frac{m_sK_s}{z_s}
 +\frac{\partial^2\omega_{\mathrm{pk}}^{\mathrm{vol}}}
 {\partial z_s\partial z_t},
 \qquad
 b_s=\frac{\partial R_s}{\partial J}
 =\frac{m_sK_s}{J}
 +\frac{\partial^2\omega_{\mathrm{pk}}^{\mathrm{vol}}}
 {\partial z_s\partial J}.
 \tag{T2i}\label{eq:theory-coupled-allocation-curvature}
\]

The fixed-reaction tangent is the implicit derivative

\[
 \mbf z_{,J}=-\mathsf K^{-1}\mbf b,\qquad
 \bar B_s^{\mathrm{fr}}=-\frac{Jz_{s,J}}{z_s},\qquad
 B^{\mathrm{fr}}=1-\sum_s\phi_s(1-\bar B_s^{\mathrm{fr}})
 =\phi_w+J\partial_J\phi_w.
 \tag{T2j}\label{eq:theory-coupled-biot}
\]

It holds \(p_E,M_A,M_B,\eta,\widehat{\mbf F}\), and declared history fixed;
the chemical state is frozen but mechanical allocation is not.  The source
phase-to-aggregate identity is used in the second equality.  The final
equality is an independent water-volume diagnostic.

Let
\(\mathcal E_S=\sum_sM_s\psi_s+J\omega_{\mathrm{pk}}+
\mathcal E_{\mathrm{chem}}\).  The resulting stress split is

\[
 \mbf P^{\prime\prime}
 =\left.\frac{D\mathcal E_S
 (\mbf F,\mbf z^{\mathrm{loc}}(\mbf F))}{D\mbf F}\right|_
 {p_E,M_A,M_B,\eta,\mbf h},
 \qquad
 \mbf P
 =\left.\frac{D\mathcal G^{\mathrm{fr}}
 (\mbf F,\mbf z^{\mathrm{loc}}(\mbf F))}{D\mbf F}\right|_
 {p_E,M_A,M_B,\eta,\mbf h}
 =\mbf P^{\prime\prime}-B^{\mathrm{fr}}p_EJ\mbf F^{-T}.
 \tag{T2k}\label{eq:theory-coupled-stress}
\]

The energy split above gives
\(D(J\phi_w)/D\mbf F=B^{\mathrm{fr}}J\mbf F^{-T}\) on the stationary path.
The packing contribution is common-skeleton double-prime stress; it is not
assigned arbitrarily to either phase partial stress.

### Admissibility and active-set policy

The exact local acceptance conditions are \(J>0\), \(m_s>0\), \(z_s>0\),
\(\phi_s>0\), \(\phi_w\ge\phi_{w,\min}>0\),
\(\bar\rho_w(p_E)>0\), \(\mathsf K\succ0\),
\(0\le\bar B_s^{\mathrm{fr}}\le1\), and
\(\phi_w\le B^{\mathrm{fr}}\le1\).  No coefficient is clipped after the
local solve.  A linear water EOS additionally requires \(p_E>-K_w\).

For the parameterization (T2h), a useful sufficient design certificate is
\(H_{AA}>0\), \(H_{BB}>0\), \(H_{AA}H_{BB}-H_{AB}^2>0\),
\(H_{AB}\le0\), \(\mbf b\succeq\mbf0\), and
\(\mathsf K\mbf z-J\mbf b\succeq\mbf0\).  It makes
\(\mathsf K\) inverse positive and provides nonnegative and bounded phase
tangents.  The code must test the exact conditions, not merely this
sufficient certificate.

The first two-solid model uses a positive product seed
\(M_B\ge M_{B,\min}\) because \(B\) is the transfer-potential reference.
It solves for \(u_s=\ln z_s\).  A phase reaching its mass bound is an explicit
future active-set transition: remove that phase's local equation, recover the
verified one-solid potential, and transition the transfer reference only with
a verified gauge rule.  Water is retained only while
\(\phi_w\ge\phi_{w,\min}\).  At the water floor, a water-consuming reaction
must be limited by a complementarity condition or replaced by a separately
specified dry/unsaturated model; the saturated Darcy law is not extrapolated
to \(\phi_w=0\).

### Chemical-state and data implications

The full Helmholtz potential (T2c) determines the constrained neutral
chemical potentials used by (T5).  A fixed-pressure derivative
\(\partial\mathcal G^{\mathrm{fr}}/\partial M_s\) contains
\(\psi_s+p_E\bar v_s+\partial(J\omega_{\mathrm{pk}})/\partial M_s\), but
does not by itself replace the kinetic chemical potential.  Future reaction
force work must retain \(\partial_\eta\omega_{\mathrm{pk}}\),
\(\partial_\eta\mathcal E_{\mathrm{chem}}\), and stress-free-map
derivatives.

The Lawal--Kim HT14, SP14, and SP30 records calibrate separate pressure-path
endpoints subject to these stability/bound constraints and independent
porosity, mineral-fraction, and elastic-modulus data.  Treatment duration is
not reaction extent, and the endpoint curves do not identify a kinetic rate
or either phase coefficient.  A continuous \(\eta\) interpolation requires
an independent conversion or composition measurement.

## Reference balances and water closure

The two solid fields and the water-pressure residual are

\[
 \dot M_A=J\nu_A r,
 \qquad
 \dot M_B=J\nu_B r,
 \qquad
 \dot M_w+\operatorname{Div}\mbf W_w=J\nu_w r.
 \tag{T3}\label{eq:theory-reference-balances}
\]

Adding them gives \(\dot M_A+\dot M_B+\dot M_w+
\operatorname{Div}\mbf W_w=0\), a redundant total-mass diagnostic.  It must
not replace any phase balance because phase masses determine distinct phase
fractions and mechanics.  Water storage is derived only after the neutral,
single-water, no-capillarity specialization identifies (p_E) with water
pressure.

## Transfer-potential gauge and generalized kinetic force

Let \(\ell_\xi\) be the specific transfer-work potential for phase
\(\xi\in\{A,B,w\}\), \(\psi_\xi\) its specific Helmholtz energy, and
\(\widehat\mu_\xi\) its neutral chemical potential.  Select product (B) as
the always-active transfer reference, with a positive seed mass.  The gauge
normalization gives

\[
 \frac{D_S\tau}{Dt}=\frac{1}{2}|\mbf v_S|^2,
 \qquad
 \ell_\xi=\widehat\mu_\xi-\psi_\xi+
 \frac{D_\xi\tau}{Dt}-\frac{1}{2}|\mbf v_\xi|^2.
 \tag{T4}\label{eq:theory-transfer-gauge}
\]

For water, \(\mbf v_w=\mbf v_S+\mbf w_w/\rho_w\), so
\(D_w\tau/Dt=D_S\tau/Dt+(\mbf v_w-\mbf v_S)\cdot\nabla_x\tau\).
This is a recovery of phase transfer work, not the older scalar \(\tau\)
shortcut.  It follows from
`multicomponent_reactive_flow/sections/multicomponent_solids.tex:2832-2939`.

Define the isothermal generalized reaction force and an Onsager kinetic law by

\[
 G=-\sum_{\xi\in\{A,B,w\}}\nu_\xi(\psi_\xi+\ell_\xi),
 \qquad r=K_rG,
 \qquad K_r\ge0,
 \qquad rG\ge0.
 \tag{T5}\label{eq:theory-generalized-kinetics}
\]

Here the constant temperature factor in the parent entropy-production
convention is absorbed in \(K_r\).  The raw affinity is
\(\mathcal A=-\sum_\xi\nu_\xi\widehat\mu_\xi\).  From
(T4), \(G=\mathcal A-\sum_\xi\nu_\xi(D_\xi\tau/Dt-
|\mbf v_\xi|^2/2)\).  Thus (G=0), rather than raw-affinity zero, is the
reversible condition when net mass is moved between phases.  This distinction
is required by the source conversion-affinity identity and Onsager closure:
`multicomponent_solids.tex:3031-3061` and `:3642-3700`.

## Reaction-corrected Darcy flux and momentum insertion

Let \(q_w=\nu_w r\) be the water mass source per current mixture volume,
\(\mu_w\) water viscosity, and \(\bs\kappa_w\) its permeability.  The
conversion-corrected current mobility and its reference pull-back are

\[
 \widetilde{\bs\lambda}_w=
 \left(\phi_w^2\mu_w\bs\kappa_w^{-1}+q_w\mbf I\right)^{-1},
 \qquad
 \widetilde{\bs\Lambda}_w=J\mbf F^{-1}
 \widetilde{\bs\lambda}_w\mbf F^{-T}.
 \tag{T6}\label{eq:theory-corrected-mobility}
\]

The neutral, isothermal reference flux is

\[
 \mbf W_w=\rho_w\widetilde{\bs\Lambda}_w
 \left[
 \rho_w\mbf F^T(\mbf g-\mbf a_w)
 -\phi_w\nabla_Xp_E
 +q_w\left(\nabla_X\tau-\mbf F^T\mbf v_S\right)
 \right].
 \tag{T7}\label{eq:theory-reacting-darcy}
\]

For isotropic permeability, the resistance is positive only if
\(q_w> -\phi_w^2\mu_w/\kappa_{w,\max}\).  Equation (T7) reduces to standard
Darcy flow when (r=0) and inertia is neglected.  Its resistance and
source-insertion terms follow
`multicomponent_reactive_flow/sections/pulled_back_solid_skeleton.tex:66-160`
and `:318-344`.

The aggregate fixed-pressure Cauchy stress is
\(\bs\sigma=\bs\sigma^{\prime\prime}-Bp_E\mbf I\).  In the neutral,
isothermal case, quasi-static momentum on the skeleton reference configuration
is

\[
 \operatorname{Div}\left(
 \mbf P^{\prime\prime}-Bp_EJ\mbf F^{-T}\right)
 +J\rho\mbf g
 +J\sum_{\xi\in\{A,B,w\}}\nu_\xi r
 \left(\nabla_x\tau-\mbf v_\xi\right)=\mbf0.
 \tag{T8}\label{eq:theory-reacting-momentum}
\]

The final term remains in the momentum residual.  It is the reduced form of
the overall balance in
`multicomponent_reactive_flow/sections/multicomponent_solids.tex:5197-5235`.

## Frozen-reaction nonlinear Biot tangent

For a fixed reacted state, let \(\widehat{\mbf F}=J^{-1/3}\mbf F\) be held
fixed while (J) changes.  For each solid, solve the local mechanical
allocation/intrinsic-volume equations at fixed \(p_E\), fixed
\(M_A,M_B\), fixed chemical composition/progress, and fixed declared internal
mechanical history.  Mechanical allocation and distension are permitted to
equilibrate on this path.  Define

\[
 \bar B_s^{\mathrm{fr}}
 =1-\frac{a_s}{\bar v_{s0}}
 \left.
 \frac{\partial\bar v_s}{\partial J}
 \right|_{p_E,M_A,M_B,\widehat{\mbf F},\mathrm{chem}},
 \qquad s\in\{A,B\},
 \tag{T9}\label{eq:theory-phase-biot}
\]

and

\[
 B^{\mathrm{fr}}
 =1-\sum_{s\in\{A,B\}}\phi_s(1-\bar B_s^{\mathrm{fr}}).
 \tag{T10}\label{eq:theory-aggregate-biot}
\]

The phase pressure transformation is
\(\bs\sigma'_s=\bs\sigma_s^{\prime\prime}+
\phi_s(1-\bar B_s^{\mathrm{fr}})p_E\mbf I\); summing it gives (T10) and then
the stress in (T8).  These are the authoritative phase and aggregate results
of `multicomponent_reactive_flow/sections/multicomponent_solids.tex:4808-5019`.

Frozen reaction means that chemical masses/progress do not change under the
derivative.  It does **not** mean every local mechanical allocation variable is
frozen.  A chemically equilibrated tangent would add (G=0), reaction
progress, water-reservoir, and total-mass constraints to the local implicit
system.  It has a different physical meaning and is deferred until that
control problem has a finite-difference oracle.

## Limiting checks

1. If (r=0), (M_B) is absent/inactive, and one solid is retained, (T3),
   (T7), and (T10) recover the imported nonlinear-Biot/Mandel regression.
2. If both solid intrinsic volumes are incompressible on the allowed tangent
   path, \(\bar B_A=\bar B_B=1\), so (B=1).
3. If reaction is spatially uniform in a sealed body, \(\operatorname{Div}
   \mbf W_w=0\) and total reference mass is constant, while phase masses and
   (B) may change.
4. If water is removed by reaction, the positive-resistance condition in (T6)
   must be checked before algebraically eliminating its momentum balance.
