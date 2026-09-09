#!/usr/bin/env python3
"""Audit the self-contained Phase 1 reacting nonlinear-Biot package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def audit_identity() -> None:
    makefile = (ROOT / "moose_app/Makefile").read_text(encoding="utf-8")
    header = (ROOT / "moose_app/include/base/ReactingBiotADApp.h").read_text(encoding="utf-8")
    source = (ROOT / "moose_app/src/main.C").read_text(encoding="utf-8")
    testroot = (ROOT / "moose_app/testroot").read_text(encoding="utf-8")
    require("APPLICATION_NAME := reacting_biot_ad" in makefile, "MOOSE application name is stale")
    require("class ReactingBiotADApp" in header, "ReactingBiotADApp header is absent")
    require("Moose::main<ReactingBiotADApp>" in source, "main does not instantiate ReactingBiotADApp")
    require("app_name = reacting_biot_ad" in testroot, "test root app name is stale")


def audit_self_containment() -> None:
    forbidden_paths = (
        ROOT / "tools/sync_biot_moose.py",
        ROOT / "moose/sync_manifest.json",
        ROOT / "moose/sync_state.json",
    )
    require(not any(path.exists() for path in forbidden_paths), "removed cross-repository sync contract remains")
    forbidden_text = ("sync_biot_moose.py", "moose/sync_manifest.json", "moose/sync_state.json")
    paths = [ROOT / "AGENTS.md", ROOT / "README.md", ROOT / "VISION.md", ROOT / "PLAN.md"]
    combined = "\n".join(path.read_text(encoding="utf-8") for path in paths)
    require(not any(token in combined for token in forbidden_text), "top-level instructions still require source synchronization")


def audit_phase_one_traceability() -> None:
    map_text = (ROOT / "validation/equation_to_moose_map.yml").read_text(encoding="utf-8")
    theory_text = (ROOT / "validation/theory_traceability.yml").read_text(encoding="utf-8")
    manuscript_paths = (
        ROOT / "paper/main.tex",
        ROOT / "paper/sections/mandel_verification.tex",
        ROOT / "paper/sections/mandel_analytical_appendix.tex",
    )
    manuscript = "\n".join(path.read_text(encoding="utf-8") for path in manuscript_paths)
    for token in ("M_A", "M_B", "tau", "reaction-corrected", "aggregate", "frozen"):
        require(token in map_text or token in theory_text, f"Phase 1 traceability lacks {token}")
    for token in ("ReactingBiotADApp", "two-solid", "frozen-reaction"):
        require(token in manuscript or token in theory_text, f"Phase 1 manuscript/traceability lacks {token}")
    acceptance = (ROOT / "validation/acceptance.yml").read_text(encoding="utf-8")
    require("status: planned" in acceptance, "future reacting checks must remain explicitly planned")
    require("inherited_nonreactive_regression" in acceptance, "inherited baseline classification is absent")


def audit_provenance() -> None:
    scope = (ROOT / "provenance/inherited_baseline.yml").read_text(encoding="utf-8")
    require("Lawal--Kim HT14" in scope, "endpoint-data scope is absent")
    require("kinetics_claim: prohibited" in scope, "endpoint kinetic restriction is absent")
    record = json.loads((ROOT / "validation/provenance.yml").read_text(encoding="utf-8"))
    require(record.get("schema_version") == 2, "unsupported Phase 1 provenance schema")
    for name, expected in record.get("sha256", {}).items():
        path = ROOT / name
        require(path.is_file(), f"missing provenance input: {name}")
        require(sha256(path) == expected, f"provenance drift: {name}")


def main() -> int:
    for audit in (audit_identity, audit_self_containment, audit_phase_one_traceability, audit_provenance):
        audit()
        print(f"PASS {audit.__name__}")
    print("PASS Phase 1 reacting nonlinear-Biot repository audit")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (AssertionError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"FAIL {error}", file=sys.stderr)
        raise SystemExit(1)
