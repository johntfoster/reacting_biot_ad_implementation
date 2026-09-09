#!/usr/bin/env python3
"""Regenerate content hashes for the Phase 1 reacting nonlinear-Biot package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "validation/provenance.yml"

FILES = [
    "AGENTS.md",
    "VISION.md",
    "PLAN.md",
    "README.md",
    "IMPORT_PROVENANCE.md",
    "provenance/inherited_baseline.yml",
    "paper/main.tex",
    "paper/defs.tex",
    "paper/sections/introduction.tex",
    "paper/sections/finite_deformation_biot.tex",
    "paper/sections/implicit_ad_implementation.tex",
    "paper/sections/poroplastic_results.tex",
    "paper/sections/mandel_verification.tex",
    "paper/sections/conclusions.tex",
    "paper/sections/mandel_analytical_appendix.tex",
    "validation/equation_to_moose_map.yml",
    "validation/theory_traceability.yml",
    "validation/acceptance.yml",
    "moose_app/Makefile",
    "moose_app/include/base/ReactingBiotADApp.h",
    "moose_app/src/base/ReactingBiotADApp.C",
    "moose_app/src/main.C",
    "moose_app/testroot",
    "moose_app/test/tests/mandel_implicit_biot/tests",
    "moose_app/test/tests/implicit_poroplastic/tests",
    "validation/mandel_implicit_biot.yml",
    "validation/implicit_poroplastic_verification.json",
    "docs/index.html",
    "docs/reproduction.html",
    "scripts/validate_repository.py",
    "scripts/update_validation_provenance.py",
]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    missing = [name for name in FILES if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit("missing provenance inputs: " + ", ".join(missing))
    record = {
        "schema_version": 2,
        "scope": "Phase 1 formulation, app identity, traceability, and inherited nonreactive baseline",
        "commands": {
            "build": "make build",
            "baseline_tests": "make baseline-test",
            "paper": "make paper",
            "validate": "make validate",
        },
        "sha256": {name: sha256(ROOT / name) for name in FILES},
    }
    OUTPUT.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(OUTPUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
