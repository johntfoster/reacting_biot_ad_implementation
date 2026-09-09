# Delivery plan: reacting nonlinear-Biot paper and application

The project proceeds as an implementation paper, with theory and verification
advancing together.

| Gate | Deliverable | Evidence required before proceeding |
|---|---|---|
| G0 | Rebranded manuscript, instructions, and traceability contract | Paper build; no active claim that inherited poroplastic tests implement reaction |
| G1 | AD phase-state and transfer-potential materials | Phase allocation, saturation, gauge, and (rG\ge0) material-point tests |
| G2 | Frozen-reaction phase and aggregate Biot tangent | Centered-difference phase-tangent oracle, aggregate rollup, and outer AD Jacobian |
| G3 | Reference balances, corrected flux, and momentum insertion | Sealed 0-D conservation/dissipation and 1-D manufactured-solution convergence |
| G4 | Drained/undrained finite-deformation response | Reaction-off limit, mesh/time sensitivity, mass and residual diagnostics |
| G5 | Lawal--Kim endpoint comparison | Provenanced data, explicit uncertainty, and no treatment-age-as-extent claim |

Each gate receives a six-section process-log commit and an acceptance entry.
The first scientific result is the finite-rate, frozen-reaction coefficient;
the chemically equilibrated tangent remains a separate later study.
