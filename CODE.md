# Reacting nonlinear-Biot implementation contract

## Field set and configuration

The first MOOSE specialization solves on the solid reference domain for

| Field | Symbol | Initial finite-element choice | Role |
|---|---|---:|---|
| displacement | \(\mbf u\) | Q2 | skeleton motion and momentum |
| equivalent water pressure | \(p_E\) | Q1 | water EOS and water balance |
| reactant reference mass | \(M_A\) | Q1 | reactant source balance |
| product reference mass | \(M_B\) | Q1 | product source balance |
| transfer potential | \(\tau\) | Q1 | gauge evolution and reaction/flux insertion |

Q2/Q1 is the starting discretization.  A stabilization term is forbidden until
a documented instability, its consistency analysis, and an equation-map entry
exist.

## Materials

The following are planned contracts.  No production reacting material has been
implemented on this branch.  Names may be adjusted before code creation only
by updating validation/equation_to_moose_map.yml.

| Planned material | Equations | Inputs | Required AD outputs |
|---|---|---|---|
| ADCoupledAllocationPackingMaterial | T2a--T2i | \(F,J,M_A,M_B,p_E,\eta,\mbf h\) | \(u_s=\ln z_s\), \(z_s\), \(\mathsf K\), \(\mbf b\), local residuals, multiplier, curvature, and active-set diagnostics |
| ADReactingCoupledPhaseStateMaterial | T1--T2b | coupled allocation state, water EOS | \(\phi_A,\phi_B,\phi_w,\bar\rho_s,\bar v_s,a_s,\dot a_s/a_s,M_w\), true-mass and saturation constraints |
| ADTransferPotentialMaterial | T4 | \(\tau,\dot u,\mbf W_w,\widehat\mu_\xi,\psi_\xi\) | gauge residual, \(\ell_A,\ell_B,\ell_w\), phase rates |
| ADReactingKineticsMaterial | T5 | potentials, stoichiometry, state | \(G,r,q_\xi,rG\), admissibility flags |
| ADReactingCoupledBiotTangentMaterial | T2j, T9--T10 | coupled local state, fixed-pressure controls | \(\bar B_A,\bar B_B,B\), \(\mbf z_{,J}\), phase/aggregate admissibility |
| ADReactingFixedPressureStressMaterial | T2k, T8--T10 | stored energies, coupled phase state, \(B,p_E\) | common \(P^{\prime\prime}\), \(P=P^{\prime\prime}-Bp_EJF^{-T}\), packing-stress diagnostic |
| ADReactionCorrectedDarcyMaterial | T6--T7 | \(F,p_E,\tau,r,\phi_w,\rho_w,\kappa,\mu\) | \(W_w\), resistance eigenvalue margin |

Existing ADSolidReferenceKinematics and generic AD residual/flux kernels are
reused where their equation-map entries remain valid.  Do not embed kinetic,
thermodynamic, or local implicit-solve logic into a weak-form kernel.

ADCoupledAllocationPackingMaterial owns the inner local solve.  It uses
\(u_s=\ln z_s\), evaluates the residual and partial derivatives with inner
AD, and exposes \(\mathsf K\), \(\mbf b\), and the converged state as
AD-valued properties.  ADReactingCoupledBiotTangentMaterial applies
\(\mbf z_{,J}=-\mathsf K^{-1}\mbf b\) without erasing dependence on the
outer primary fields.  MOOSE then forms the outer automatic-differentiation
Jacobian of the coupled residuals.

The planned Phase~1 solve uses only the \(J,\mbf z\)-dependent portion of the
new packing potential in its residual.  A \(\widehat{\mbf F}\)-dependent
common packing energy may contribute to the fixed-pressure stress, but it may
not change the allocation solve in this first spherical-Biot specialization.
The material must report failure if a parameter set violates the curvature,
\(\mbf b\succeq\mbf0\), or water-volume admissibility conditions; it must not
clip phase or aggregate coefficients.

The provisional G1/G2 phase-state and phase-tangent implementation is a
plumbing test only.  Its independent per-phase \(q_s(J)\) laws, inherited
one-solid double-prime stress, and hard phase-disappearance guard do not
implement the coupled potential in T2d--T2k.  Its focused tests may be reused
as regression harnesses for property publication, inner-AD differentiation,
and rejection of inadmissible states.  A coding branch may reuse that harness
only after replacing the local residual by T2f and the stress path by T2k.

## Kernels and residuals

| Planned residual object | Equation | Variable | Contract |
|---|---|---|---|
| reference material-storage rate plus source | T3 | \(M_A\) | consumes the coupled phase state and \(r\): \(\dot M_A-J\nu_A r=0\) |
| reference material-storage rate plus source | T3 | \(M_B\) | consumes the coupled phase state and \(r\): \(\dot M_B-J\nu_B r=0\) |
| water storage/flux/source residual | T3, T7 | \(p_E\) | consumes the coupled phase state: \(\dot M_w+\mathrm{Div}W_w-J\nu_w r=0\) |
| transfer-potential evolution residual | T4 | \(\tau\) | reference-solid gauge; other transfer work is material recovery |
| ADReferenceSolidMomentum extension | T8 | \(\mbf u\) | total Piola stress plus reaction-momentum insertion |

Every residual consumes AD material properties and returns a weak-form
contribution.  The test layer must expose source, mass, dissipation, and
resistance diagnostics independently; no conservation result may be inferred
solely from Newton convergence.

## Verification ladder

1. **Material point:** T1, T2, T2a--T2k, T4--T6, T9--T10; verify the energy
   gradient, multiplier result, curvature, saturation, distension rate, Biot
   bounds without clipping, and \(B=\phi_w+J\partial_J\phi_w\).  Compare the
   nested inner-AD tangent and the fixed-pressure stress with centered finite
   differences while fixing chemical masses/progress.
2. **Sealed 0-D:** T3/T5; check signed source closure, total mass, reaction
   dissipation, water-floor response, and pressure response at prescribed
   strain.
3. **1-D MMS:** T3/T7/T8; manufacture all fields, include nonzero \(r\),
   \(\nabla\tau\), pressure gradient, and momentum insertion, and demonstrate
   refinement.
4. **Boundary-value problems:** reaction-off Mandel regression, then drained
   and undrained finite-deformation reacting cases with rate and mesh/time
   sensitivity.
5. **Physical comparison:** Lawal--Kim endpoint curves only after a curated
   data/provenance record and an admissible endpoint calibration exist.

The code may implement a chemically equilibrated tangent only after a separate
equation-map entry specifies its reservoir controls, local residuals,
finite-difference oracle, and verification case.
