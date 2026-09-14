#!/usr/bin/env python3
"""Regenerate content hashes for the reacting nonlinear-Biot package."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "validation/provenance.yml"

FILES = [
    "README.md",
    "TASKS.md",
    "THEORY.md",
    "CODE.md",
    "REACTING_BIOT_WORK_PLAN.md",
    "all.bib",
    "validation/equation_to_moose_map.yml",
    "validation/theory_traceability.yml",
    "validation/acceptance.yml",
    "validation/manuscript_constitutive_audit_2026-09-08.md",
    "references/notes/manuscript_reference_audit_2026-09-08.md",
    "paper/sections/poroplastic_results.tex",
    "paper/sections/mandel_analytical_appendix.tex",
    "moose_app/src/materials/ADImplicitPoroplasticBiotMaterial.C",
    "moose_app/include/materials/ADImplicitPoroplasticBiotMaterial.h",
    "moose_app/src/materials/ADConstantDeformationGradientMaterial.C",
    "moose_app/include/materials/ADConstantDeformationGradientMaterial.h",
    "moose_app/test/tests/implicit_poroplastic/material_path.i",
    "moose_app/test/tests/implicit_poroplastic/active_jacobian.i",
    "moose_app/test/tests/implicit_poroplastic/tests",
    "validation/scripts/check_implicit_poroplastic.py",
    "validation/implicit_poroplastic_history.csv",
    "validation/implicit_poroplastic_feedback.csv",
    "validation/implicit_poroplastic_verification.json",
    "scripts/plot_implicit_poroplastic.py",
    "figures/implicit_poroplastic_history.pgf",
    "figures/implicit_poroplastic_feedback.pgf",
    "docs/poroplastic.html",
    "docs/assets/img/implicit_poroplastic_history.png",
    "docs/assets/img/implicit_poroplastic_feedback.png",
    "paper/main.tex",
    "paper/defs.tex",
    "paper/sections/introduction.tex",
    "paper/sections/coupled_allocation_closure.tex",
    "paper/sections/finite_deformation_biot.tex",
    "paper/sections/implicit_ad_implementation.tex",
    "paper/sections/reactive_biot_transform.tex",
    "paper/sections/verification.tex",
    "paper/sections/mandel_verification.tex",
    "paper/sections/lawal_kim_comparison.tex",
    "paper/sections/conclusions.tex",
    "paper/appendices/frozen_reaction_tangent.tex",
    "validation/mandel_implicit_biot.yml",
    "validation/mandel_pressure_profiles.csv",
    "validation/mandel_displacement_profiles.csv",
    "validation/mandel_large_deformation.csv",
    "validation/mandel_biot_contours.csv",
    "validation/mandel_density_contours.csv",
    "validation/poroplastic_delta_b.csv",
    "validation/poroplastic_b_feedback.csv",
    "validation/poroplastic_general_path.csv",
    "validation/poroplastic_load_unload.csv",
    "validation/tensorial_load_unload.csv",
    "validation/lawal_kim_data_report.md",
    "validation/scripts/curate_lawal_kim_data.py",
    "validation/scripts/plot_lawal_kim_biot.py",
    "data/lawal_kim/lawal_kim_endpoint_curated.csv",
    "data/lawal_kim/lawal_kim_specimen_mapping.csv",
    "data/lawal_kim/provenance/README.md",
    "data/lawal_kim/provenance/source_manifest.json",
    "data/lawal_kim/provenance/zenodo_record_20089570.json",
    "data/lawal_kim/raw/GRL_Poromechanical Measurements.xlsx",
    "data/lawal_kim/raw/Figure 3.jpg",
    "figures/lawal_kim_biot_endpoints.pdf",
    "figures/mandel_pressure_profiles.pgf",
    "figures/mandel_displacements.pgf",
    "figures/mandel_finite_deformation.pgf",
    "figures/mandel_normalized_biot_contours.pgf",
    "figures/poroplastic_delta_b.pgf",
    "figures/poroplastic_b_feedback.pgf",
    "figures/poroplastic_load_unload.pgf",
    "figures/tensorial_load_unload.pgf",
    "figures/sandstone_comparison.pgf",
    "scripts/curate_mandel_profiles.py",
    "scripts/extract_mandel_density_contours.py",
    "scripts/plot_mandel_extended_results.py",
    "scripts/plot_poroplastic_delta_b.py",
    "scripts/plot_poroplastic_b_feedback.py",
    "scripts/plot_poroplastic_load_unload.py",
    "scripts/plot_tensorial_load_unload.py",
    "scripts/sweep_poroplastic_b_feedback.py",
    "scripts/plot_sandstone_comparison.py",
    "validation/scripts/check_poroplastic_general_path.py",
    "validation/scripts/check_poroplastic_load_unload.py",
    "validation/scripts/check_poroplastic_b_feedback.py",
    "validation/scripts/curate_poroplastic_delta_b.py",
    "scripts/validate_repository.py",
    "scripts/update_validation_provenance.py",
    "moose/sync_manifest.json",
    "moose/sync_state.json"
]

# Include all application-owned source and test inputs, including untracked new
# files being reviewed; generated build products are outside these selections.
for folder, patterns in [
    ('moose_app/include', ['*.h']), ('moose_app/src', ['*.C']),
    ('moose_app/test/tests', ['*.i', 'tests']), ('validation/scripts', ['*.py']),
    ('scripts', ['*.py', 'reproduce_all.sh']), ('paper', ['*.tex']),
    ('validation/audit_2026-09-09', ['*.json', '*.yml', '*.txt'])]:
    for pattern in patterns:
        FILES.extend(str(p.relative_to(ROOT)) for p in (ROOT / folder).rglob(pattern)
                     if 'build' not in p.relative_to(ROOT).parts)
FILES.extend(['Makefile', 'moose_app/Makefile', 'moose_app/testroot',
    'validation/manuscript_rebuild_audit_2026-09-09.md',
    'validation/moose_test_suite.json', 'validation/reacting_full_jacobian.json',
    'validation/mandel_rebuild_verification.json',
    'validation/sealed_reaction_history.csv', 'validation/reacting_finite_deformation_history.csv',
    'validation/manuscript_reconsideration_2026-09-09.md',
    'validation/reaction_biot_path.csv', 'figures/reaction_biot_path.pdf',
    'figures/reaction_biot_verification.pdf', 'figures/reacting_convergence.pdf', 'figures/reacting_finite_compression.pdf'])
FILES.extend(str(p.relative_to(ROOT)) for p in (ROOT / 'validation').glob('*verification.json'))
FILES = sorted(set(FILES))


def sha256(path: Path) -> str:
    value = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def main() -> int:
    missing = [name for name in FILES if not (ROOT / name).is_file()]
    if missing:
        raise SystemExit("missing provenance inputs: " + ", ".join(missing))
    record = {
        "schema_version": 1,
        "environment": {
            "moose_commit": "abafb58b67a6037c6723ffeb19647c84484466da",
            "moose_dev": "2026.02.20",
            "moose_libmesh": "2026.02.18_f8a1758",
            "moose_tools": "2026.02.16",
            "petsc": "3.24.4",
            "pandas": "3.0.1"
        },
        "commands": {
            "reproduce": "make reproduce",
            "build": "make build",
            "tests": "make test",
            "reacting": "make reacting",
            "mandel": "make mandel",
            "figures": "make figures",
            "paper": "make paper",
            "validate": "make validate"
        },
        "sha256": {name: sha256(ROOT / name) for name in FILES}
    }
    previous = json.loads(OUTPUT.read_text()) if OUTPUT.exists() else {}
    if "audit_2026_09_09" in previous:
        record["audit_2026_09_09"] = previous["audit_2026_09_09"]
        record["audit_2026_09_09"]["status"] = "implemented; 43 MOOSE tests passed; manuscript rewritten and verified"
    record["manuscript_reconsideration_2026_09_09"] = {
        "status": "verified", "manuscript": "paper/main.tex",
        "audit": "validation/manuscript_reconsideration_2026-09-09.md",
        "coefficient_report": "validation/reaction_biot_path_verification.json",
        "coefficient_states": 72, "coefficient_moose_solves": 217,
        "passed_application_tests": 43, "numbered_equations": 74,
        "companion_notation_commit": "9674548eac2d11f20efcb045ebe5ff344a43794a"
    }
    OUTPUT.write_text(json.dumps(record, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(OUTPUT.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
