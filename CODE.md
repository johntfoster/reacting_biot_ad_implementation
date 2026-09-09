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

The following are planned contracts; names may be adjusted before code creation
only by updating `validation/equation_to_moose_map.yml`.

| Planned material | Equations | Inputs | Required AD outputs |
|---|---|---|---|
| `ADReactingPhaseStateMaterial` | T1--T3 | (F,J,M_A,M_B,p_E) | \(\phi_A,\phi_B,\phi_w,\bar\rho_s,\bar v_s,a_s,\dot a_s/a_s,M_w\), constraints |
| `ADTransferPotentialMaterial` | T4 | \(\tau,\dot u,\mbf W_w,\widehat\mu_\xi,\psi_\xi\) | gauge residual, \(\ell_A,\ell_B,\ell_w\), phase rates |
| `ADReactingKineticsMaterial` | T5 | potentials, stoichiometry, state | \(G,r,q_\xi,rG\), admissibility flags |
| `ADReactingBiotTangentMaterial` | T9--T10 | phase state, fixed-pressure local system | \(\bar B_A,\bar B_B,B,P^{\prime\prime}\), inner residuals/tangent |
| `ADReactionCorrectedDarcyMaterial` | T6--T7 | \(F,p_E,\tau,r,\phi_w,\rho_w,\kappa,\mu\) | \(W_w\), resistance eigenvalue margin |
| `ADReactingMixtureStressMaterial` | T8--T10 | \(P^{\prime\prime},B,p_E\) | \(P=P^{\prime\prime}-Bp_EJF^{-T}\), reaction insertion |

Existing `ADSolidReferenceKinematics` and generic AD residual/flux kernels are
reused where their equation-map entries remain valid.  Do not embed kinetic,
thermodynamic, or local implicit-solve logic into a weak-form kernel.

## Kernels and residuals

| Planned residual object | Equation | Variable | Contract |
|---|---|---|---|
| reference material-storage rate plus source | T3 | (M_A) | \(\dot M_A-J\nu_A r=0\) |
| reference material-storage rate plus source | T3 | (M_B) | \(\dot M_B-J\nu_B r=0\) |
| water storage/flux/source residual | T3, T7 | (p_E) | \(\dot M_w+\mathrm{Div}W_w-J\nu_w r=0\) |
| transfer-potential evolution residual | T4 | \(\tau\) | reference-solid gauge; other transfer work is material recovery |
| `ADReferenceSolidMomentum` extension | T8 | \(\mbf u\) | total Piola stress plus reaction-momentum insertion |

Every residual consumes AD material properties and returns a weak-form
contribution.  The test layer must expose source, mass, dissipation, and
resistance diagnostics independently; no conservation result may be inferred
solely from Newton convergence.

## Verification ladder

1. **Material point:** T1, T2, T4--T6, T9--T10; compare inner AD tangent to
   centered differences while fixing chemical masses/progress.
2. **Sealed 0-D:** T3/T5; check signed source closure, total mass, reaction
   dissipation, and pressure response at prescribed strain.
3. **1-D MMS:** T3/T7/T8; manufacture all fields, include nonzero (r),
   \(\nabla\tau\), pressure gradient, and momentum insertion, and demonstrate
   refinement.
4. **Boundary-value problems:** reaction-off Mandel regression, then drained
   and undrained finite-deformation reacting cases with rate and mesh/time
   sensitivity.
5. **Physical comparison:** Lawal--Kim endpoint curves only after a curated
   data/provenance record exists.

The code may implement a chemically equilibrated tangent only after a separate
equation-map entry specifies its reservoir controls, local residuals,
finite-difference oracle, and verification case.
