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
