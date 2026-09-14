# Reacting nonlinear-Biot A+B+fluid implementation paper

> **Current scope.** The active formulation is the reacting common-skeleton
> \(A+B+f\) specialization rooted at paper/main.tex, THEORY.md, CODE.md, and
> validation/equation_to_moose_map.yml.  The inherited one-solid, poroplastic,
> and Mandel material described below is retained solely as a nonreacting
> regression baseline.  It does not implement the coupled allocation closure,
> reaction kinetics, or reacting flux and momentum terms.

## Reacting contribution

The five primary fields are Q2 displacement and continuous Q1 equivalent
pressure, reactant mass, product mass, and transfer potential. A common energy
selects the coupled solid allocations and supplies stress, fluid storage,
chemical potentials, and frozen-reaction phase and aggregate Biot coefficients.
A simultaneous local solve couples generalized reaction kinetics to the full
isotropic conversion-corrected Darcy flux and reaction momentum insertion.

The controlled reaction sweep reports both phase coefficients and their
aggregate at fixed volume and pressure. Independent true-volume and
total-stress perturbations verify 72 reacted states.

The implemented model is verified by independent energy derivatives, sealed
forward and reverse reaction, manufactured spatial convergence, the complete
AD Jacobian, and drained/sealed 15% compression. Virtual drained and unjacketed
loading tests verify the modulus-ratio observable used to interpret the curated
Lawal–Kim treatment endpoints. These data are not used to infer a kinetic law.

The canonical manuscript is [paper/main.tex](paper/main.tex); the compiled
artifact is `paper/build/main.pdf`. [CODE.md](CODE.md) describes object ownership,
and [the equation map](validation/equation_to_moose_map.yml) links the manuscript
to implementation and verification. The [rebuild audit](validation/manuscript_rebuild_audit_2026-09-09.md)
records equation decisions, source snapshots, and numerical evidence. The
[manuscript reconsideration](validation/manuscript_reconsideration_2026-09-09.md)
records the notation corrections and direct coefficient verification.
[Reaction curves](figures/reaction_biot_path.pdf) and
[coefficient verification](figures/reaction_biot_verification.pdf) reproduce
the central manuscript results from the [state table](validation/reaction_biot_path.csv).

## Inherited nonreacting baseline archive

This repository contains the manuscript, minimal MOOSE application, validation
data, and agent workflow for computing a finite-deformation Biot coefficient
from a general fixed-pressure local constitutive update.  The elastic mineral
response supplies an analytical verification specialization. An implicit
poroplastic material verifies active history and pressure coupling.

The physical specialization contains one deformable solid and one water phase.
The global fields are Q2 displacement, continuous Q1 water pressure, and Q2
solid partial density. Spatial solid mass balance evolves the partial density;
the local constitutive update supplies intrinsic solid density, solid volume
fraction, and any inelastic internal variables. Implicit differentiation of the
complete local residual system supplies the fixed-pressure Biot coefficient.
The elastic closure supplies analytical and centered-difference tests of this
general path. Spatial water mass balance
uses a barotropic pressure--density equation of state. The Biot transform maps
the constitutive double-prime stress to the single-prime material stress and
the total mixture stress. These local dependencies remain in the outer MOOSE
automatic-differentiation Jacobian.

The water-filled Mandel benchmark compares spatial pressure and displacement
profiles with the analytical plane-strain solution. A finite-deformation
continuation reports the departure of the Biot coefficient from its reference
value and provides two-dimensional Biot-coefficient and solid-density
snapshots. The discretization has no pressure enrichment or EG operators.

The plastic demonstration uses `ADImplicitPoroplasticBiotMaterial`. Its current
plastic state remains active in the outer AD calculation, while the derivative
defining B fixes that state. Run `make plastic` to verify the physical identities
and regenerate the material-point data. Earlier plastic prototypes remain in
the archive; their physical limitations are recorded in
`validation/manuscript_constitutive_audit_2026-09-08.md`.

## Repository layout

- `paper/` — canonical LaTeX manuscript rooted at `paper/main.tex`
- `moose_app/` — standalone minimal MOOSE application and focused tests
- `moose/` — historical import/synchronization records, retained as evidence
- `validation/` — analytical comparisons, curated data, and traceability
- `scripts/` — figure, extraction, provenance, and repository-validation tools
- `agent_environment/` — portable manuscript, research, and MOOSE skills
- `agent_workflows/` — Biot-specific routing, checklists, and failure triage

## Agentic work

Start every repository task with:

```sh
tools/agentctl route "describe the task"
```

The repository can be used as a complete manuscript workspace without another
checkout. `AGENTS.md` identifies `paper/main.tex` as the source of truth and
defines the manuscript build, citation, equation, and MOOSE workflows.

This repository owns all tracked application source. Companion manuscripts
and the inherited nonlinear-Biot repository are read-only theory and regression
evidence. The old synchronization tool and records are historical assets; the
active build, tests, and validation have no sibling-checkout dependency.

## Reproduce

The setup skill pins MOOSE commit
`abafb58b67a6037c6723ffeb19647c84484466da` and the tested Conda package
versions. Inspect the environment without changing it:

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh status
```

Provision missing dependencies only when authorized:

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh setup
```

Build, run the reacting and inherited regression suites, regenerate figures and manuscript,
and validate the package with:

```sh
make reproduce
```

Useful focused targets are `make build`, `make test`, `make reacting`, `make mandel`,
`make figures`, `make paper`, and `make validate`. The optional `make plastic`
and `make baseline-figures` targets regenerate inherited archive artifacts.

The numerical results constitute implementation verification, analytical
benchmark comparison, and synthetic finite-deformation discrimination. They do
not constitute material-specific physical validation.
