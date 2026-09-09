#!/usr/bin/env bash
# Reproduce the available Phase 1 package from a clean clone.
#
# Runs, in order:
#   0. environment status
#   1. MOOSE application build
#   2. inherited nonreactive MOOSE regression suite
#   3. inherited material-point and Mandel baseline checks
#   4. figure regeneration for inherited documentation
#   5. Phase 1 manuscript build
#   6. provenance hashes and repository validation
#
# Stops on the first failing step. Requirements are pinned by the
# setup-moose-conda skill; run its `setup` once if the environment is missing.

set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "${repo_root}"

env_script="agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh"

step() { printf '\n\033[1;34m== %s ==\033[0m\n' "$*"; }

step "0. Environment status"
"${env_script}" status || true

step "1. Build the MOOSE application"
make build

step "2. Run inherited nonreactive MOOSE tests"
make baseline-test

step "3. Verify inherited material-point and Mandel baselines"
make baseline-poroplastic
make baseline-mandel

step "4. Regenerate inherited baseline figures"
make figures

step "5. Build the Phase 1 manuscript"
make paper

step "6. Provenance and repository validation"
make provenance
make validate

printf '\n\033[1;32mReproduction complete.\033[0m\n'
