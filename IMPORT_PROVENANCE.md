# Import provenance

This repository began as a filesystem snapshot of the nonlinear-Biot AD
working tree on 2026-09-09. The import intentionally
preserved tracked files and non-ignored untracked research artifacts while
excluding Git metadata, ignored caches, build products, and runtime state.

## Source receipt

- Source commit: `d685d143605df759f991f394bb6780798f2e9a49`
- Imported files: 241
- Source porcelain-status SHA-256:
  `6ce77e9cf6fb49998182b6e63a141e290bf12113cf5567af9ee6837d5bc7a2af`
- Source worktree binary-diff SHA-256:
  `1a6aec0331edd2d6e211e23b10226d0303fbae6a102b8e52852776cbf84e56e4`
- Source untracked-manifest SHA-256:
  `0204f23d5bf9fabd25ac10e5618d5b5fc5a8f3e9203209829452b4edb86b4cbc`
- Copied file-content manifest SHA-256 before this receipt was added:
  `200c09645d45cf32ffb770498fb97e38208e5be78e5d1573613c451d10b7a392`

The source repository was not modified by the import. Subsequent commits in
this repository independently rebrand and specialize that baseline for the
reacting nonlinear-Biot paper and MOOSE implementation. The imported code,
records, and documentation are an inherited nonreactive regression baseline
until an explicitly mapped reacting replacement is implemented.

The import receipt is not a source for reaction data or kinetics. The current
repository-root history begins with this snapshot and contains no recoverable
official Lawal--Kim artifact; consequently Phase 1 imports no such data. See
`provenance/inherited_baseline.yml` for the explicit scope and checksums.
