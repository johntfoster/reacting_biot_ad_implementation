# AGENTS.md

## Project identity and scope

This repository is the self-contained home of the reacting nonlinear-Biot
formulation, manuscript, MOOSE application, and verification plan for one
reactant solid \(A\), one product solid \(B\), and water \(f\). The two solids
share a finite-deformation skeleton; water can move relative to it. The
repository name, application identity, and public package identity are
`reacting_biot_ad_implementation` and `ReactingBiotADApp`.

The imported single-solid poroplastic and sandstone material is an
**inherited nonreactive regression baseline**. Keep its code, decks, curated
records, and tests executable. Do not present it as the new reacting
contribution or extend it as though it implemented the two-solid model.

This repository owns all tracked source. It has no cross-repository
synchronization contract, no required sibling checkout, and no authoritative
external MOOSE working tree. Resolve tracked paths from the repository root.

## Start of work

1. Read `VISION.md`, `PLAN.md`, `paper/main.tex`, `paper/defs.tex`, and
   `author_style_profile_2026-07-27.md` before interpreting or changing the
   formulation.
2. Run `git status --short` before editing and preserve unrelated work.
3. Route substantive work with `tools/agentctl route "<task>"`; the canonical
   skills are in `agent_environment/skills/`.
4. Use the controlling-theory order recorded in `VISION.md`. Do not edit the
   source repositories that supplied that theory or depend on their dirty
   working trees.

## Manuscript source and theory rules

- `paper/main.tex` is the canonical root and `paper/defs.tex` defines shared
  notation. Read both before changing equations, labels, citations, or prose.
- The Phase 1 formulation uses primary fields
  \(\mbf u\), \(p_E\), \(M_A\), \(M_B\), and \(\tau\). Water storage,
  volume fractions, true-solid densities, distensions, per-phase tangents,
  aggregate \(B\), reaction rate, flux, and stresses are closures or derived
  quantities unless a later approved formulation promotes one to a field.
- Hold the reacted phase masses fixed in every frozen-reaction fixed-pressure
  tangent. A chemically equilibrated tangent is deferred until its reservoir
  control problem, active inventory constraints, and finite-difference oracle
  are specified.
- Keep the single-prime and double-prime stresses distinct. Use the
  common-skeleton, two-solid bookkeeping of the controlling formulation; do
  not import the altered true-solid convention or stress push-forward from the
  `reactive_biot_coefficient_v2` work.
- Every introduced display must be numbered and descriptively labeled. State
  its physical purpose, definitions, immediate consequence, and relevant
  limiting interpretation in nearby prose.

## MOOSE implementation and traceability

- `moose_app/` is a standalone application. Its current nonreactive objects
  and Mandel/poroplastic decks are regression assets, not evidence that the
  reacting implementation exists.
- Map every new object, weak residual, constitutive closure, approximation,
  and test to `validation/equation_to_moose_map.yml` and
  `validation/theory_traceability.yml` before implementation. Kernels consume
  AD material properties; materials own phase-state, thermodynamic, and
  tangent closures.
- The required Phase 1 reacting map covers common-skeleton kinematics,
  reactant/product material balances, derived water storage, transfer
  potential, frozen fixed-pressure phase tangents, aggregate Biot coefficient,
  reaction-corrected Darcy flux, and reaction momentum insertion.
- Before building or testing, read
  `agent_environment/skills/setup-moose-conda/SKILL.md` and run its nonmutating
  `status` diagnostic. Do not create, replace, or delete a MOOSE environment
  without authorization.

## Provenance and data

- `IMPORT_PROVENANCE.md` and `provenance/` record the inherited snapshot and
  the scope of any historical data. Preserve hashes and source receipts.
- Lawal--Kim HT14/SP14/SP30 are treatment-state endpoint pressure paths. They
  are not a continuous measured reaction extent and do not validate kinetic
  laws. Import no historical data unless its repository-root history source
  and checksum are recorded explicitly.

## Builds and commits

- Build the manuscript from the repository root with
  `latexmk -lualatex -interaction=nonstopmode -halt-on-error -outdir=paper/build paper/main.tex`.
  Keep generated outputs in `paper/build/` and do not commit them.
- Use focused checks before broader checks. `make baseline-test` runs the
  inherited nonreactive test suite after an app build; `make paper` builds the
  Phase 1 manuscript; `make validate` audits the self-contained package.
- Install tracked hooks after a fresh clone or worktree with
  `tools/agentctl hooks install`.
- Every ordinary commit needs a concise header and a substantive body with,
  in order: `Summary`, `What changed & why`, `Alternatives considered`, `Dead
  ends & backtracks`, `Open questions`, and `Next steps`. Base the narrative
  on recoverable session history and verification; never fabricate a transcript
  or include credentials, personal data, or private chat content.
