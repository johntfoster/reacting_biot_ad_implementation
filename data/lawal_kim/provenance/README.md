# Lawal--Kim source package

This directory preserves the public source material used for the paper's
endpoint comparison.  The record is Zenodo version v1,
doi: [10.5281/zenodo.20089570](https://doi.org/10.5281/zenodo.20089570),
released under CC BY 4.0 and accessed on 2026-09-09.  The companion article is
Lawal and Kim's 2026 *Geophysical Research Letters* paper,
doi: [10.1029/2025GL120883](https://doi.org/10.1029/2025GL120883).

`source_manifest.json` records the exact remote URLs, original names,
upstream MD5 values when Zenodo supplies them, local SHA-256 values, licenses,
and uses.  `validation/scripts/curate_lawal_kim_data.py` fail-closes if the
released workbook differs from the recorded SHA-256 before producing the two
curated CSV files.

The curated `alpha` values reproduce the workbook relation
\(\alpha=1-K/K_s'\).  They are apparent experimental coefficients, not
phase-specific coefficients and not a direct measurement of the
finite-deformation frozen-reaction tangent in this paper.
