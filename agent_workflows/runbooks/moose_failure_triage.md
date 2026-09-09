# MOOSE Failure Triage Runbook

Diagnose in layers and stop at the first layer explaining the failure.

1. **Input syntax:** blocks, parameters, paths, registrations, and include order.
2. **Missing objects:** confirm the object exists in `moose_app/` and is mapped
   in `validation/equation_to_moose_map.yml`; do not invent input syntax.
3. **Variable/material consistency:** AD properties, units, solid-reference
   measures, displacement, equivalent pressure, two solid material masses,
   transfer potential, and derived water storage.
4. **Solver/executioner:** tolerances, scaling, preconditioning, time step, and
   nonlinear/linear convergence.
5. **Discretization:** proposed reacting FE spaces, mesh compatibility,
   quadrature, and boundary conditions. For inherited Mandel regression, retain
   its Q2/Q1 spaces and no EG enrichment or facet operator.
6. **Model assumptions:** closures, boundary/initial conditions, held-fixed
   variables, and validation target.

Report the first failing layer, exact symptom, controlling file/object, narrow
fix, and affected track.
