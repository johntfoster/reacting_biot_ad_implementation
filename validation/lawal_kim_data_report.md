# Lawal--Kim endpoint-data curation report

## Scope

This report documents the public data package used for the planned physical
comparison in the reacting nonlinear-Biot paper.  It does not calibrate the
reaction rate, infer a reaction extent from treatment duration, or identify a
phase-specific coefficient.  The data are three independently prepared,
pressure-dependent treatment endpoints: HT14 (dry heat-treatment control),
SP14 (14-day serpentinization), and SP30 (30-day serpentinization).

## Primary sources and provenance

| Source | Role | Accessed | License |
|---|---|---:|---|
| Lawal and Kim (2026), doi:[10.1029/2025GL120883](https://doi.org/10.1029/2025GL120883) | specimen identities, hydrostatic test interpretation, Figure 3 labels, and apparent-coefficient definition | 2026-09-09 | CC BY 4.0 |
| Zenodo record, doi:[10.5281/zenodo.20089570](https://doi.org/10.5281/zenodo.20089570) | public numerical workbook and Figure 3 image | 2026-09-09 | CC BY 4.0 |

`data/lawal_kim/provenance/source_manifest.json` records the original file
names, direct download URLs, upstream MD5 values, local SHA-256 checksums,
licenses, and the accessed metadata response.  The numerical source is the
released `GRL_Poromechanical Measurements.xlsx` workbook, not a digitization
of the published plot.

## Workbook extraction and label mapping

The curation reads cells from the `Integrated` worksheet.  Pressure and $K$
are given by the listed columns; their units are identified from the axes of
the primary Figure 3 as MPa and GPa, respectively.  The workbook calls its
constant denominator `Km`; the corresponding Figure 3 panel identifies the
quantity as the unjacketed modulus $K_s'$.  The extracted apparent
coefficient is the workbook formula

\[
  \alpha=1-\frac{K}{K_s'}.
\]

It is calculated algebraically from the released $K$ and `Km` cells and is
not an independently measured quantity.

| Paper specimen | Experimental role | Workbook label / columns | Workbook $K_s'$ [GPa] | Figure 3 annotation [GPa] | Article narrative [GPa] |
|---|---|---|---:|---:|---:|
| HT14 | dry heat-treatment control | `2w dry`; N/O/Q | 85.3 | 85.3 | 85.3 |
| SP14 | 14-day serpentinized endpoint | `2w wet`; F/G/I | 65.0 | 65.5 | 55.1 |
| SP30 | 30-day serpentinized endpoint | `4w wet`; V/W/Y | 47.6 | 47.6 | 40.1 |

The mapping follows the unique plateau moduli in Figure 3a: 48.5 GPa for
HT14, 35.2 GPa for SP14, and 23.4 GPa for SP30.  The curated values use the
workbook denominators because they are the operands of the released alpha
formulas.  The difference between the SP14 workbook value and its Figure 3
annotation is preserved in the mapping CSV.  The 55.1 GPa for SP14 and 40.1 GPa
for SP30 in the article narrative disagree with both the released
workbook and Figure 3; they are recorded here and are not silently
substituted into the curves.

## Coverage, missing data, and uncertainty

The generated `lawal_kim_endpoint_curated.csv` contains 47 observations:

- 15 complete SP14 pressure coordinates from 3.64 to 40 MPa;
- 16 complete HT14 pressure coordinates from 2.68 to 38.78 MPa; and
- 15 complete SP30 pressure coordinates from 3.4 to 40 MPa, plus one retained
  record with $K=5$ GPa and an alpha formula but no pressure in cell V33.

The incomplete SP30 row is marked `omitted_missing_pressure` and does not
enter the pressure-dependent figure.  No pointwise uncertainty, replicate
count, or error-bar field appears in the workbook or the primary Figure 3.
The uncertainty columns therefore remain blank.  This is an evidence limit,
not a claim of zero uncertainty.

## Reproduction

Run from the repository root:

```sh
python3 validation/scripts/curate_lawal_kim_data.py --write
python3 validation/scripts/curate_lawal_kim_data.py
MPLCONFIGDIR=.agent-runtime/matplotlib \
  python3 validation/scripts/plot_lawal_kim_biot.py
```

The second command checks that committed CSV files reproduce exactly from the
checksummed workbook.  The plotter consumes the curated CSV and writes
`figures/lawal_kim_biot_endpoints.pdf`.

## Citation audit

Claim: `paper/sections/lawal_kim_comparison.tex` identifies HT14, SP14, and
SP30 as pressure-dependent endpoint states and defines the plotted apparent
coefficient from $K$ and $K_s'$.

Citation: `lawalkim2026`, `lawalkim2026dataset`.

Metadata: pass.  The official publisher identifies Lawal and Kim (2026),
*Geophysical Research Letters*, 53, e2025GL120883, doi:10.1029/2025GL120883.
The official Zenodo record is doi:10.5281/zenodo.20089570, version v1, open,
and CC-BY-4.0.

Evidence: the article's Figure 3 caption identifies drained $K$, unjacketed
$K_s'$, and the corresponding $\alpha$ curves for HT14, SP14, and SP30; its
poromechanical-results text states $\alpha = 1 - K/K_s'$.  The released
workbook's `Integrated` worksheet contains the source pressure--$K$ values
and formulas using the recorded `Km` denominators.

Verdict: supports.

Action: keep the citation-backed endpoint comparison; defer a quantitative
model-data fit until reacting boundary-value results, model controls, and
uncertainty treatment exist.
