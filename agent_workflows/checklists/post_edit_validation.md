# Post-Edit Validation Checklist

## Manuscript

- Reopen the edited source and nearby displays.
- Search for stale labels, references, notation, and duplicated identities.
- Rebuild from `paper/main.tex`; inspect undefined references, citation failures,
  overfull boxes, and affected pages.
- Scan for rhetorical negative positioning and development-note language.
- Check every numerical or validation claim against the authoritative result.

## Implementation

- Confirm source-equation traceability for every changed MOOSE object.
- Run the narrowest relevant optimized build and quantitative test.
- Update `validation/theory_traceability.yml` and the equation map for durable
  reacting changes or open gaps.
- State whether the result is a reacting check or an inherited nonreactive
  baseline regression.

## Validation

- Update `validation/acceptance.yml` and the equation/code map.
- Do not label calibration as independent validation.
- Keep transient outputs out of curated reference-data locations.

## Agent workflow

- Validate routing, path, or synchronization changes with a representative
  local command.
