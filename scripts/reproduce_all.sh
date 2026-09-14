#!/usr/bin/env bash
# Reproduce the reacting manuscript using this repository's source and runtime.
set -euo pipefail
repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "${repo_root}"
env_script="agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh"
"${env_script}" status
make test
make reacting
make mandel
make figures
make paper
make provenance
make validate
