# Reacting nonlinear-Biot AD implementation

`reacting_biot_ad_implementation` is a standalone manuscript and MOOSE
workspace for a water-saturated reacting porous mixture with a reactant solid,
a product solid, and one common finite-deformation skeleton. The Phase 1
formulation uses displacement, equivalent pore pressure, two referential solid
masses, and a transfer potential as primary fields. It derives water storage,
phase allocations, volume fractions, fixed-pressure frozen-reaction phase
tangents, aggregate nonlinear Biot coupling, a reaction-corrected Darcy flux,
and reaction momentum insertion.

The app is named `ReactingBiotADApp`; its executable is
`moose_app/reacting_biot_ad-opt`.

## Current status

Phase 1 establishes the rebrand, governing-equation manuscript, implementation
map, and data/provenance boundary. The imported single-solid Mandel,
poroplastic, and sandstone artifacts are retained as an **inherited nonreactive
regression baseline**. They are not the reacting implementation and do not
verify reaction kinetics.

The first reacting tangent is frozen at fixed reacted phase masses and fixed
pore pressure. Chemical-equilibrium/relaxation tangents are deferred until a
water-reservoir control problem, inventory active set, and finite-difference
oracle are stated.

## Layout

- `paper/` — canonical six-section Phase 1 manuscript rooted at `paper/main.tex`
- `moose_app/` — standalone `ReactingBiotADApp` plus inherited baseline tests
- `validation/` — Phase 1 equation map, traceability plan, baseline records,
  and future acceptance gates
- `provenance/` — import receipt, AI disclosure, and historical-data scope
- `docs/` — repository landing and inherited-baseline documentation
- `agent_environment/`, `agent_workflows/`, `tools/` — self-contained workflow

## Reproduce available baselines

Inspect the local MOOSE toolchain without changing it:

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh status
```

If it is configured, build the app and run the inherited regression suite:

```sh
make build
make baseline-test
```

Build the Phase 1 manuscript and audit repository structure:

```sh
make paper
make validate
```

`make reproduce-baseline` performs only the currently available nonreactive
checks. The future reacting verification sequence is recorded in
`validation/acceptance.yml`; it must not be represented as completed.

## Provenance

The repository was created from a documented nonlinear-Biot snapshot. See
`IMPORT_PROVENANCE.md` and `provenance/inherited_baseline.yml`. Historical
Lawal--Kim data are not included in Phase 1 because the current repository-root
history does not recover an official source artifact with a checksum.
