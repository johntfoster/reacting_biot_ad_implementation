# Agent workflows

These files route work on the reacting nonlinear-Biot manuscript, its planned
reactant-solid + product-solid + water MOOSE implementation, and the inherited
nonreactive regression package.

- `decision_trees/request_router.md` selects the immediate workflow.
- `decision_trees/manuscript_edit.md` governs scoped manuscript edits.
- `decision_trees/equation_number_lookup.md` resolves rendered equations.
- `checklists/pre_edit_scope.md` and `post_edit_validation.md` protect scope and
  traceability.
- `checklists/citation_verification.md` governs source verification.
- `runbooks/moose_failure_triage.md` diagnoses application, phase-state,
  reaction, and inherited-baseline failures.

Transient output does not belong in this directory.
