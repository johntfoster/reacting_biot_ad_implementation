# Coding baseline report: reacting-Biot AD app rebrand

- Branch: `work/deepseek-reacting-biot-baseline` (worktree of
  `johntfoster/reacting_biot_ad_implementation`)
- Base commit: `c166743` ("Import nonlinear-Biot AD working-tree baseline")
- Date: 2026-09-09
- Active model gate: verified `deepseek/deepseek-v4-flash` before any edit.

## Scope

Rebrand the imported nonlinear-Biot MOOSE application into a clean reacting-Biot
baseline: application class and registration identity `ReactingBiotADApp`,
executable `reacting_biot_ad-opt`, build metadata, and code-only script/test
paths. Constitutive physics is untouched (no source under `moose_app/src/`
materials, kernels, or postprocessors changed), no reaction kernels are ported,
and protected paths (`paper/`, `AGENTS.md`, `TASKS.md`, `THEORY.md`, `CODE.md`,
`VISION.md`, `validation/equation_to_moose_map.yml`) are unmodified.

## Rebrand inventory

Renamed application identity:

- `moose_app/include/base/NonlinearBiotADApp.h` ->
  `moose_app/include/base/ReactingBiotADApp.h` (class renamed)
- `moose_app/src/base/NonlinearBiotADApp.C` ->
  `moose_app/src/base/ReactingBiotADApp.C` (class, `validParams`, constructor,
  `registerApps`, `registerAll`, and the `extern "C"`
  `ReactingBiotADApp__registerAll` / `ReactingBiotADApp__registerApps` symbols)
- `moose_app/src/main.C`: `Moose::main<ReactingBiotADApp>`
- `moose_app/Makefile`: `APPLICATION_NAME := reacting_biot_ad`
- `moose_app/testroot`: `app_name = reacting_biot_ad`
- `.gitignore` / `moose_app/.gitignore`: react to the new executable, library
  resource (`reacting_biot_ad.yaml`), and snapshot outputs

Updated code-only paths (binary references in local drivers/config):

- `validation/scripts/check_implicit_poroplastic.py`
- `validation/scripts/check_poroplastic_b_feedback.py`
- `validation/scripts/check_poroplastic_general_path.py`
- `validation/scripts/check_poroplastic_load_unload.py`
- `validation/scripts/check_tensorial_load_unload.py`
- `validation/scripts/curate_poroplastic_delta_b.py`
- `scripts/sweep_poroplastic_b_feedback.py`
- `scripts/validate_repository.py` (executable path and repository-audit label)
- `validation/mandel_implicit_biot.yml` (recorded `executable:` field)
- `validation/provenance.yml` (regenerated content hashes for the edited files)

New focused tests and helper:

- `moose_app/test/tests/app_identity/tests` (two tests, see Test results)
- `moose_app/test/tests/app_identity/gold/baseline_elastic_out.csv`
  (bit-for-bit nonreactive snapshot reference)
- `validation/scripts/check_app_identity.py`
- `moose_app/.gitignore`: ignore the snapshot test run output

Aliases preserved intentionally (only where necessary):

- Registration label `MulticomponentReactiveFlowApp` on every synchronized
  physics object: those files are byte-identical with the authoritative
  repository (32-file sync manifest) and must not diverge locally.
  `ReactingBiotADApp::registerAll` keeps importing objects under that label
  and declares both known labels, exactly mirroring the pre-rebrand wiring.
- Executable alias `moose_app/nonlinear_biot_ad-opt` -> `reacting_biot_ad-opt`:
  the master-synchronized Mandel verification driver
  (`validation/scripts/check_mandel_implicit_biot.py`) enumerates legacy binary
  names in `APP_CANDIDATES` and cannot be edited without diverging the sync
  manifest. The alias is produced by the committed `app_alias` make target
  (`moose_app/Makefile`), invoked by the root `make build`/`make test` targets,
  and its name stays gitignored.
- `tools/sync_biot_moose.py` keeps `release_specs/nonlinear_biot_ad_sync.json`:
  that is the master-side manifest path inside the authoritative repository and
  is outside this repository's naming scope.

Left untouched as historical or publication-track artifacts: `docs/*.html`
(website links to the old source file names), `notes/`, `IMPORT_PROVENANCE.md`.

## Environment and exact commands

Setup diagnostics (non-mutating) via the bundled skill script:

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh status
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh verify
```

Result: conda env `moose`; `moose-dev 2026.02.20`; `moose-libmesh
2026.02.18_f8a1758` (libMesh 1.9.0-pre); `moose-tools 2026.02.16`; pandas
3.0.1; framework checkout at `.agent-runtime/moose`, commit
`abafb58b67a6037c6723ffeb19647c84484466da` with the recorded patch applied
(verified "VERIFIED conda activation, MPI compiler, libMesh, pandas, and
framework checkout").

Execution-environment note: the shared framework and solid-mechanics libraries
embed compile-time file paths from their original build tree, so MOOSE
data-directory resolution requires that path to exist. This run restored it
with a symlink pointing at the current framework checkout. This is a runtime
provisioning step only; nothing tracked records a machine-specific path.

Build against the installed MOOSE checkout:

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- make -C moose_app -j2
```

Result: exit 0; "Skipping premake check"; compiled the renamed sources; linked
`moose_app/reacting_biot_ad-opt`; created the resource file
`moose_app/reacting_biot_ad.yaml`.

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- make -C moose_app app_alias -j1
```

Result: exit 0; created `moose_app/nonlinear_biot_ad-opt -> reacting_biot_ad-opt`
(legacy-name alias, gitignored).

Smoke check of the renamed binary:

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- ./moose_app/reacting_biot_ad-opt --version
```

Result: exit 0, "Application Version: abafb58b". A representative input run
(`poroplastic_biot/poroplastic_delta_b_elastic.i`) converged to completion, and
console diagnostics identify the running app as "Application of type
ReactingBiotADApp".

## Test results

Full regression suite (all pre-existing tests plus the two new focused tests):

```sh
cd moose_app && python3 ../.agent-runtime/moose/python/run_tests --no-color -j1
```

Result: "Ran 17 tests in 54.5 seconds ... 17 passed, 0 skipped, 0 failed"
(exit 0).

Breakdown:

| Test group | Tests | Result |
| --- | --- | --- |
| `mandel_implicit_biot` (RunApp smoke, BDF2, Petsc Jacobian, Mandel verification driver `--quick`) | 4 | pass |
| `implicit_poroplastic` (PetscJacobianTester, independent consistency driver `--quick`) | 2 | pass |
| `poroplastic_biot` (10 RunApp single-element regressions) | 10 | pass |
| `app_identity.reacting_biot_app_identity` (new) | 1 | pass |
| `app_identity.nonreactive_elastic_baseline_snapshot` (new, CSVDiff) | 1 | pass |

The pre-existing baseline alone (before adding the focused tests) passed 15/15
in 53.2 s. The Mandel smoke/BDF2 runs regenerate committed reference CSVs
in place; the regenerated files are byte-identical (no tracked drift after the
suite), which is direct evidence that the name-only rebrand did not change the
nonreactive response.

New focused test coverage:

- `reacting_biot_app_identity`: asserts `moose_app/reacting_biot_ad-opt` exists
  and is executable, `--version` exits 0, and the application library
  (`moose_app/lib/libreacting_biot_ad-opt.so`) exports exactly the
  `ReactingBiotADApp__registerAll` / `ReactingBiotADApp__registerApps`
  registration symbols with no stale `NonlinearBiotADApp__` symbols.
- `nonreactive_elastic_baseline_snapshot`: CSVDiff with zero tolerances pins the
  drained elastic-collapse response bit-for-bit (yield inactive: `a^p = 1`,
  `Delta_gamma = 0`, `B = B_el`). The gold file was produced by the renamed
  binary from the same input the suite runs and is byte-identical to that run's
  output.

Repository checks:

```sh
tools/sync_biot_moose.py check
```

Result: "PASS 32 synchronized MOOSE files" (no shared file drifted).

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 scripts/update_validation_provenance.py
```

Result: regenerated `validation/provenance.yml`; a re-hash audit reports no
drift. Only the eight edited files' hashes changed.

```sh
agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh run -- python3 scripts/validate_repository.py
```

Result: PASS `audit_portability`, `audit_q2_q1_scope`, `audit_sync`,
`audit_curated_data`, `audit_finite_deformation_results`,
`audit_implicit_poroplastic_results`, `audit_provenance`; FAIL only at
`audit_manuscript` on the missing compiled manuscript artifact
(`paper/build/main.pdf`), which this import snapshot does not contain.

## Open questions

- When should the authoritative repository adopt the reacting app name? Until
  it does, this repository keeps two local aliases (registration label
  `MulticomponentReactiveFlowApp`; legacy executable symlink) so the
  synchronized physics files and the synchronized Mandel driver remain
  byte-identical with the master.
- The shared MOOSE libraries' baked-in build-tree path is an environment quirk
  of the copied toolchain; a rebuild in place (same commit, same patch) would
  remove the need for the runtime symlink.

## Next steps

- Full `make validate` once manuscript build artifacts exist.
- Port the reaction kernels and multi-solid state on top of this baseline,
  preserving the nonreactive reduction pinned by the new snapshot test.
- When the master repository adopts `ReactingBiotADApp`/`reacting_biot_ad`
  naming, export the sync manifest through the normal push path, drop the
  executable alias, and refresh `docs/` website artifacts and `notes/`.
