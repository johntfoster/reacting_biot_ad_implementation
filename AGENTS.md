# AGENTS.md

## Shared workflow dependency

- This paper repository is the primary context. Read
  `.agent/shared/AGENTS.shared.md`; all model-authority, theory, implementation,
  and validation rules below override shared workflow defaults.
- The reusable core is pinned as the `.agent/shared` Git submodule. Route work
  with `tools/agentctl route "<task>"`; shared skills are canonical under
  `.agent/shared/skills/`, and project-specific skills belong under
  `agent_local/skills/`.
- Do not inspect sibling paper repositories unless John explicitly requests it
  or `research-dependencies.yml` declares the exact pinned source needed.

## Project identity and scope

This repository is the self-contained home of the reacting nonlinear-Biot
formulation, manuscript, MOOSE application, and verification plan for one
reactant solid \(A\), one product solid \(B\), and fluid \(f\).  The two solids
share a finite-deformation skeleton; fluid can move relative to it.  The
repository and application are reacting_biot_ad_implementation and
ReactingBiotADApp.

The imported single-solid poroplastic, sandstone, and Mandel material is an
**inherited nonreactive regression baseline**.  Preserve its code, decks,
curated records, and tests.  Do not present it as the reacting contribution or
extend it as though it implemented the two-solid model.

This repository owns its tracked source.  It has no cross-repository
synchronization contract, required sibling checkout, or authoritative external
MOOSE working tree.  Resolve paths from the repository root and treat source
theory repositories as read-only evidence.

## Start of work

1. Read VISION.md, TASKS.md, THEORY.md, CODE.md, paper/main.tex,
   paper/defs.tex, and author_style_profile_2026-07-27.md before modifying the
   formulation.
2. Run git status --short before editing and preserve unrelated changes.
3. Route substantive work with tools/agentctl route "<task>"; canonical shared
   skills live in `.agent/shared/skills/`.
4. Use the source hierarchy below.  Do not edit source repositories or depend
   on their dirty working trees.

## Theory source hierarchy

1. THEORY.md and the equations rooted at paper/main.tex define this
   repository's executable specialization.
2. The companion multicomponent_reactive_flow manuscript controls signed mass
   production, the transfer-potential gauge, generalized kinetic force,
   conversion-corrected Darcy flux, momentum insertion, and the phase-to-
   aggregate Biot reduction.  Cite companion source paths and line ranges,
   never local checkout paths.
3. The companion reactive_biot_coefficient_theory manuscript may be used for
   the compatible common-skeleton fixed-pressure stress/tangent recast.  Do
   not import reactive_biot_coefficient_v2, whose true-solid and stress
   conventions are not adopted here.
4. The imported nonlinear-Biot AD app is the one-solid/nonreacting regression
   baseline; it is not the mechanism authority for reaction.

## Governing commitments

- The Phase 1 primary fields are \(\mbf u\), \(p_E\), \(M_A\), \(M_B\), and
  \(\tau\).  Derived closures include fluid storage, phase fractions,
  true-solid densities, distensions, phase tangents, aggregate \(B\), reaction
  rate, flux, and stresses.
- Use one signed mass-progress mechanism with
  \(\nu_A+\nu_B+\nu_f=0\).  Every source, flux, and diagnostic must use that
  same stoichiometric convention.  Total mass is a redundant diagnostic, not
  a substitute for the three phase balances.
- Each solid obeys \(\mbf F=\mbf A_s\bar{\mbf F}_s\),
  \(J=a_s\bar J_s\), \(\bar J_s\bar\rho_s=\bar\rho_{s0}\), and
  \(a_s\phi_s\bar\rho_{s0}=M_s\).  Distensions and phase fractions are
  constitutive outputs used by residuals, not AuxVariable-only postprocessing.
- Choose an always-active solid reference for the transfer-potential gauge.
  The first executable model takes \(B\) as reference, requires a nonzero
  product seed, and uses \(D_S\tau/Dt=|\mbf v_S|^2/2\).  Recover other phase
  transfer work algebraically.  A phase-disappearance active-set formulation is
  a later extension.
- Form kinetics from generalized transfer work \(G\), not raw affinity when
  phase mass transfers, and require \(rG\ge0\).
- Use the full neutral/isothermal reaction-corrected Darcy force: body/inertia,
  equivalent-pressure gradient, conversion insertion
  \(\nu_fr(\nabla_X\tau-\mbf F^T\mbf v_S)\), and conversion-corrected
  resistance.  A pressure-gradient-only flux is only the \(r=0\) limit.
- Momentum uses \(\mbf P=\mbf P^{\prime\prime}-Bp_EJ\mbf F^{-T}\) plus the
  reaction-momentum insertion.  Do not move that force through an auxiliary
  variable.
- The first coefficient is a **frozen-reaction** tangent: fix reacted masses,
  chemical composition/progress, and declared chemical history while allowing
  permitted local mechanical allocation/distension equilibrium.  A chemically
  equilibrated coefficient is a separate constrained reservoir problem.

## Manuscript rules

- Use fluid and subscript \(f\) throughout the formulation. Introduce water
  only as the pore-fluid choice in the computational examples.

- paper/main.tex is the canonical root and paper/defs.tex holds macros.  Every
  agent-introduced display is numbered and descriptively labeled.
- Keep single-prime and double-prime stresses distinct.  Report both
  \(\bar B_s^{\mathrm{fr}}\) and
  \(B^{\mathrm{fr}}=1-\sum_{s=A,B}\phi_s(1-\bar B_s^{\mathrm{fr}})\).  Never
  use one phase coefficient in mixture momentum.
- Write for continuum-mechanics readers: physical purpose, equation, local
  definitions, immediate consequence, and limiting interpretation.  Do not
  discuss drafting history in the manuscript.
- Lawal--Kim treatment states are pressure-dependent endpoint comparisons.  Do
  not identify treatment duration with a measured reaction extent or fit a
  kinetic law from it.
- After manuscript-source changes, use the latex-workshop-recompile workflow
  from the repository root.  Generated output remains in paper/build/.

## MOOSE implementation and validation

- Map every new material, kernel, closure, approximation, and test to
  validation/equation_to_moose_map.yml before code.  Kernels consume AD
  materials; materials own phase state, thermodynamics, and local tangents.
- Begin with Q2 displacement and continuous Q1 scalar fields.  Add
  stabilization only after a documented convergence failure and a theory/map
  update.
- Verify in order: material point, sealed 0-D, 1-D MMS, reaction-off Mandel
  regression, then drained/undrained finite-deformation cases.  Keep
  implementation verification, numerical convergence, and physical comparison
  separate.  Do not weaken tests to obtain a pass.
- Before building or testing, read
  `.agent/shared/skills/setup-moose-conda/SKILL.md` and run its nonmutating
  status diagnostic.

## Commit messages as process logs

- Every ordinary commit has a concise header and a substantive body synthesized
  from all development chats used since the preceding commit, across Codex,
  Copilot, OpenClaw, and machines.  Record decisions and evidence, not raw
  transcripts, credentials, or personal data.
- The body headings must be Summary, What changed & why, Alternatives
  considered, Dead ends & backtracks, Open questions, and Next steps, in that
  order with nonempty content.  If a chat window is unavailable, state that
  explicitly and use the diff/verification record.
- Install tracked hooks in a fresh clone or worktree with tools/agentctl hooks
  install.  The hooks validate structure; they do not synthesize distributed
  chat histories.

<!-- shared-research-workflow:start -->
## Shared research workflow

Read this repository's `AGENTS.md` and `.agent/shared/AGENTS.shared.md`.
Local scientific scope, source authority, author decisions and acceptance rules
remain controlling. Shared skills are canonical in `.agent/shared/skills/`;
project-specific skills remain in `agent_local/skills/`.
Route substantive work with `python3 .agent/shared/tools/agentctl route "<task>"`.
Use the four conditional collaboration checkpoints in `AGENTS.shared.md` when
resuming, applying author corrections, diagnosing numerics or repeating reviews.
After cloning and initializing the pinned submodule, run
`python3 .agent/shared/tools/sync_agent_workflows.py`; use `--check` to audit.
Installation does not authorize manuscript edits, simulations or publication.
<!-- shared-research-workflow:end -->

## Compute: use Slurm

All heavy research compute goes through Slurm; read `~/projects/research/COMPUTE.md` in full
before running anything. Heavy means more than 2 cores, more than ~2 GB, or longer than ~5 min
(MOOSE runs, sweeps, convergence studies, MPI, large Python, `make -j` builds). Submit it with
`sbatch` or `srun` and always give `-J`, `-c`/`-n`, `--mem` (past `sacct` MaxRSS + 25%), `-t` and
`-o` (with `%j`). Never use `nohup`, `&`, `setsid`, `systemd-run`, `tmux` or chain/poll-launch
scripts: use job arrays with `%N` for sweeps and `--dependency` for chains. Never size work to
`nproc`; Krige keeps 2 cores and 28 GB reserved for the harnesses. Krige builds are arm64.
Do not submit jobs until a "compute resumed" notice follows the Krige UID maintenance.
