#!/usr/bin/env python3
"""Curate the public Lawal--Kim Figure 3 endpoint data without digitization.

The authoritative numerical source for this repository is the CC-BY workbook
released with Zenodo record 20089570.  This script reads its ``Integrated``
worksheet, retains every populated K observation (including the one SP30
observation that lacks a pressure coordinate), and derives the apparent
coefficient from the exact workbook relation ``alpha = 1 - K / Km``.

It deliberately does not infer reaction extent, kinetic parameters, phase
coefficients, or experimental uncertainty.  Those quantities are absent from
the released workbook.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from dataclasses import dataclass
from io import StringIO
from pathlib import Path
try:
    from openpyxl import load_workbook
except ImportError as error:  # pragma: no cover - environment diagnosis
    raise SystemExit(
        "openpyxl is required to read the released .xlsx workbook; "
        "install it in the analysis environment before running this script."
    ) from error


ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data" / "lawal_kim"
RAW_WORKBOOK = DATA_DIR / "raw" / "GRL_Poromechanical Measurements.xlsx"
SOURCE_MANIFEST = DATA_DIR / "provenance" / "source_manifest.json"
CURATED_CSV = DATA_DIR / "lawal_kim_endpoint_curated.csv"
MAPPING_CSV = DATA_DIR / "lawal_kim_specimen_mapping.csv"
SHEET_NAME = "Integrated"
FIRST_DATA_ROW = 32
LAST_DATA_ROW = 47


@dataclass(frozen=True)
class Specimen:
    """Workbook columns and paper-facing identity for one experimental state."""

    specimen: str
    experimental_role: str
    workbook_label: str
    pressure_column: str
    modulus_column: str
    alpha_column: str
    k_s_cell: str
    figure3_k_s_gpa: float
    article_text_k_s_gpa: float
    mapping_evidence: str


SPECIMENS = (
    Specimen(
        specimen="SP14",
        experimental_role="serpentinized endpoint treated for 14 days",
        workbook_label="2w wet",
        pressure_column="F",
        modulus_column="G",
        alpha_column="I",
        k_s_cell="G28",
        figure3_k_s_gpa=65.5,
        article_text_k_s_gpa=55.1,
        mapping_evidence=(
            "Workbook K plateau is about 35.2 GPa, matching the blue SP14 "
            "curve and annotation in primary Figure 3a."
        ),
    ),
    Specimen(
        specimen="HT14",
        experimental_role="dry heat-treatment control",
        workbook_label="2w dry",
        pressure_column="N",
        modulus_column="O",
        alpha_column="Q",
        k_s_cell="O28",
        figure3_k_s_gpa=85.3,
        article_text_k_s_gpa=85.3,
        mapping_evidence=(
            "Workbook K plateau is 48.5 GPa, matching the black HT14 "
            "control curve and annotation in primary Figure 3a."
        ),
    ),
    Specimen(
        specimen="SP30",
        experimental_role="serpentinized endpoint treated for 30 days",
        workbook_label="4w wet",
        pressure_column="V",
        modulus_column="W",
        alpha_column="Y",
        k_s_cell="W28",
        figure3_k_s_gpa=47.6,
        article_text_k_s_gpa=40.1,
        mapping_evidence=(
            "Workbook K plateau is 23.4 GPa, matching the red SP30 curve "
            "and annotation in primary Figure 3a."
        ),
    ),
)


CURATED_FIELDS = (
    "specimen",
    "experimental_role",
    "workbook_label",
    "source_sheet",
    "source_row",
    "pressure_cell",
    "K_cell",
    "alpha_formula_cell",
    "alpha_formula",
    "pressure_MPa",
    "K_GPa",
    "K_s_prime_workbook_GPa",
    "alpha",
    "pressure_uncertainty_MPa",
    "K_uncertainty_GPa",
    "K_s_prime_uncertainty_GPa",
    "alpha_uncertainty",
    "pressure_status",
    "plot_status",
    "quantity_note",
)

MAPPING_FIELDS = (
    "specimen",
    "experimental_role",
    "workbook_label",
    "source_sheet",
    "pressure_column",
    "K_column",
    "alpha_column",
    "K_s_prime_workbook_cell",
    "K_s_prime_workbook_GPa",
    "K_s_prime_figure3_annotation_GPa",
    "K_s_prime_article_text_GPa",
    "mapping_evidence",
    "selected_alpha_denominator",
    "discrepancy_note",
)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def compact_number(value: float | int | None) -> str:
    if value is None:
        return ""
    return f"{float(value):.12g}"


def csv_text(rows: list[dict[str, str]], fields: tuple[str, ...]) -> str:
    output = StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue()


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def validate_sources() -> None:
    require(RAW_WORKBOOK.is_file(), f"missing released workbook: {RAW_WORKBOOK}")
    require(SOURCE_MANIFEST.is_file(), f"missing source manifest: {SOURCE_MANIFEST}")
    manifest = json.loads(SOURCE_MANIFEST.read_text(encoding="utf-8"))
    files = {entry["local_path"]: entry for entry in manifest["downloaded_files"]}
    local_path = RAW_WORKBOOK.relative_to(ROOT).as_posix()
    require(local_path in files, f"manifest lacks workbook entry: {local_path}")
    expected = files[local_path]["sha256"]
    observed = sha256(RAW_WORKBOOK)
    require(observed == expected, f"workbook SHA-256 differs from source manifest: {observed}")


def read_rows() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    """Return curated observations and the explicit paper-to-workbook mapping."""
    validate_sources()
    formula_book = load_workbook(RAW_WORKBOOK, data_only=False, read_only=True)
    cached_book = load_workbook(RAW_WORKBOOK, data_only=True, read_only=True)
    require(SHEET_NAME in formula_book.sheetnames, f"missing worksheet {SHEET_NAME!r}")
    formula_sheet = formula_book[SHEET_NAME]
    cached_sheet = cached_book[SHEET_NAME]

    curated: list[dict[str, str]] = []
    mapping: list[dict[str, str]] = []
    for specimen in SPECIMENS:
        require(
            formula_sheet[f"{specimen.pressure_column}29"].value == specimen.workbook_label,
            f"workbook label drift for {specimen.specimen}",
        )
        k_s = formula_sheet[specimen.k_s_cell].value
        require(isinstance(k_s, (float, int)), f"missing K_s' denominator {specimen.k_s_cell}")
        k_s = float(k_s)
        discrepancy = (
            "Workbook denominator agrees with the Figure 3 annotation."
            if math.isclose(k_s, specimen.figure3_k_s_gpa, rel_tol=0.0, abs_tol=1.0e-12)
            else (
                "Workbook denominator differs from the Figure 3 annotation "
                f"({k_s:g} versus {specimen.figure3_k_s_gpa:g} GPa)."
            )
        )
        if not math.isclose(k_s, specimen.article_text_k_s_gpa, rel_tol=0.0, abs_tol=1.0e-12):
            discrepancy += (
                " The article narrative reports "
                f"{specimen.article_text_k_s_gpa:g} GPa; that value is retained "
                "as a provenance discrepancy and is not used to reproduce alpha."
            )
        mapping.append(
            {
                "specimen": specimen.specimen,
                "experimental_role": specimen.experimental_role,
                "workbook_label": specimen.workbook_label,
                "source_sheet": SHEET_NAME,
                "pressure_column": specimen.pressure_column,
                "K_column": specimen.modulus_column,
                "alpha_column": specimen.alpha_column,
                "K_s_prime_workbook_cell": specimen.k_s_cell,
                "K_s_prime_workbook_GPa": compact_number(k_s),
                "K_s_prime_figure3_annotation_GPa": compact_number(specimen.figure3_k_s_gpa),
                "K_s_prime_article_text_GPa": compact_number(specimen.article_text_k_s_gpa),
                "mapping_evidence": specimen.mapping_evidence,
                "selected_alpha_denominator": (
                    "workbook K_m cell; alpha is reproduced from the workbook formula"
                ),
                "discrepancy_note": discrepancy,
            }
        )
        for row in range(FIRST_DATA_ROW, LAST_DATA_ROW + 1):
            pressure = formula_sheet[f"{specimen.pressure_column}{row}"].value
            modulus = formula_sheet[f"{specimen.modulus_column}{row}"].value
            alpha_formula = formula_sheet[f"{specimen.alpha_column}{row}"].value
            cached_alpha = cached_sheet[f"{specimen.alpha_column}{row}"].value
            if pressure is None and modulus is None and alpha_formula is None:
                continue
            require(isinstance(modulus, (float, int)), (
                f"{specimen.specimen} row {row} has a partial source record without K"
            ))
            require(isinstance(alpha_formula, str) and alpha_formula.startswith("="), (
                f"{specimen.specimen} row {row} lacks a workbook alpha formula"
            ))
            alpha = 1.0 - float(modulus) / k_s
            if isinstance(cached_alpha, (float, int)):
                require(
                    math.isclose(alpha, float(cached_alpha), rel_tol=0.0, abs_tol=1.0e-12),
                    f"cached alpha disagrees with formula at {specimen.alpha_column}{row}",
                )
            pressure_is_reported = isinstance(pressure, (float, int))
            curated.append(
                {
                    "specimen": specimen.specimen,
                    "experimental_role": specimen.experimental_role,
                    "workbook_label": specimen.workbook_label,
                    "source_sheet": SHEET_NAME,
                    "source_row": str(row),
                    "pressure_cell": f"{specimen.pressure_column}{row}",
                    "K_cell": f"{specimen.modulus_column}{row}",
                    "alpha_formula_cell": f"{specimen.alpha_column}{row}",
                    "alpha_formula": alpha_formula,
                    "pressure_MPa": compact_number(float(pressure)) if pressure_is_reported else "",
                    "K_GPa": compact_number(float(modulus)),
                    "K_s_prime_workbook_GPa": compact_number(k_s),
                    "alpha": compact_number(alpha),
                    "pressure_uncertainty_MPa": "",
                    "K_uncertainty_GPa": "",
                    "K_s_prime_uncertainty_GPa": "",
                    "alpha_uncertainty": "",
                    "pressure_status": "reported" if pressure_is_reported else "missing_in_workbook",
                    "plot_status": "included" if pressure_is_reported else "omitted_missing_pressure",
                    "quantity_note": (
                        "K and pressure units are identified from the primary Figure 3 axes; "
                        "the source provides no uncertainty or replicate field. Alpha is "
                        "algebraically calculated, not independently measured."
                    ),
                }
            )
    formula_book.close()
    cached_book.close()
    return curated, mapping


def compare_or_write(path: Path, content: str, write: bool) -> None:
    if write:
        path.write_text(content, encoding="utf-8")
        return
    require(path.is_file(), f"missing generated output: {path}")
    require(path.read_text(encoding="utf-8") == content, f"stale generated output: {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--write",
        action="store_true",
        help="write curated CSV files; without this option the script fail-closes on drift",
    )
    args = parser.parse_args()
    curated, mapping = read_rows()
    compare_or_write(CURATED_CSV, csv_text(curated, CURATED_FIELDS), args.write)
    compare_or_write(MAPPING_CSV, csv_text(mapping, MAPPING_FIELDS), args.write)
    complete = sum(row["plot_status"] == "included" for row in curated)
    incomplete = len(curated) - complete
    mode = "wrote" if args.write else "verified"
    print(f"{mode} {len(curated)} workbook observations ({complete} plotted, {incomplete} retained incomplete)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(f"FAIL {error}")
        raise SystemExit(1)
