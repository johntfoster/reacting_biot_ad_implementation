#!/usr/bin/env python3
"""Verify reaction-induced phase and aggregate Biot changes with independent true volumes.

The reference solves in log(Jbar), holds reacted masses fixed during volume
perturbations, and never calls the application's derivative implementation.
Pressure perturbations are complete MOOSE re-solves of total stress.
"""
import argparse
import csv
import json
import math
from pathlib import Path
import shutil
import tempfile

import numpy as np
from scipy.optimize import root
from check_coupled_constitutive import Runs, RHO, PHI0, K, KSK, require_close

MASS0 = RHO * PHI0


def reference(J, p, masses, coupling):
    def equations(log_true_volume):
        true_volume = np.exp(log_true_volume)
        return (K * log_true_volume + p - KSK * math.log(J) / (PHI0 * J) +
                coupling * (masses / RHO)[::-1] / J *
                (true_volume - true_volume[::-1])) / K
    solved = root(equations, np.zeros(2), tol=1e-11)
    if np.max(np.abs(equations(solved.x))) > 2e-12:
        raise AssertionError(f'Independent true-volume equilibrium failed: {solved.message}')
    return np.exp(solved.x)


def phase_difference(J, p, masses, coupling, step):
    center = reference(J, p, masses, coupling)
    derivative = (reference(J + step, p, masses, coupling) -
                  reference(J - step, p, masses, coupling)) / (2 * step)
    return 1. - J / center * derivative


def verify(runs):
    rows = []
    checks = dict(phase_difference=0., independent_true_volume=0., pressure_stress=0.,
                  pore_volume_difference=0., phase_energy_sum=0., analytic_uncoupled=0.,
                  decomposition_identity=0.)
    for J, p in [(0.85, 0.), (1., 0.), (1.1, 0.), (1., 20e6)]:
        for coupling in [0., 5e10]:
            initial = None
            for production in np.linspace(0., 800., 9):
                masses = MASS0 + np.array([-.8, 1.]) * production
                center = runs.run(stretch=(J**(1/3),)*3, p=p, masses=masses, coupling=coupling)
                true_volume = reference(J, p, masses, coupling)
                phase_B = phase_difference(J, p, masses, coupling, 1e-4)
                fractions = masses / RHO * true_volume / J
                phase_actual = np.array([center[f'Bbar_{s}'] for s in ['A', 'B']])
                checks['independent_true_volume'] = max(checks['independent_true_volume'],
                    require_close([center[f'Jbar_{s}'] for s in ['A', 'B']], true_volume,
                                  2e-11, 'true solid volumes'))
                checks['phase_difference'] = max(checks['phase_difference'],
                    require_close(phase_actual, phase_B, 3e-8, 'phase frozen Biot coefficients'))
                plus = reference(J + 1e-4, p, masses, coupling)
                minus = reference(J - 1e-4, p, masses, coupling)
                pore_tangent = 1. - np.dot(masses / RHO, plus - minus) / 2e-4
                checks['pore_volume_difference'] = max(checks['pore_volume_difference'],
                    require_close(center['B'], pore_tangent, 3e-8, 'pore-volume tangent'))
                dp = 2e4
                low = runs.run(stretch=(J**(1/3),)*3, p=p-dp, masses=masses, coupling=coupling)
                high = runs.run(stretch=(J**(1/3),)*3, p=p+dp, masses=masses, coupling=coupling)
                measured = -(high['sigma_mean'] - low['sigma_mean']) / (2*dp)
                checks['pressure_stress'] = max(checks['pressure_stress'],
                    require_close(center['B'], measured, 2e-8, 'pressure-stress coefficient'))
                checks['phase_energy_sum'] = max(checks['phase_energy_sum'],
                    require_close(masses[0]*center['psi_A'] + masses[1]*center['psi_B'],
                                  center['solid_energy'], 2e-11, 'complete solid energy', scale=1e6))
                if coupling == 0.:
                    exact_phase = 1. - KSK * (1. - math.log(J)) / (PHI0 * K * J)
                    exact_volume = np.exp(-p/K + KSK * math.log(J)/(PHI0*K*J))
                    exact_B = 1. - np.dot(masses/RHO*exact_volume/J, 1.-exact_phase)
                    checks['analytic_uncoupled'] = max(checks['analytic_uncoupled'],
                        require_close(phase_actual, exact_phase, 2e-12, 'analytic phase limit'),
                        require_close(center['B'], exact_B, 2e-12, 'analytic aggregate limit'))
                if initial is None:
                    initial = (center['B'], fractions.copy(), phase_actual.copy())
                amount_change = -np.dot(fractions - initial[1], 1. - initial[2])
                tangent_change = np.dot(fractions, phase_actual - initial[2])
                checks['decomposition_identity'] = max(checks['decomposition_identity'],
                    require_close(center['B'] - initial[0], amount_change + tangent_change,
                                  2e-12, 'reaction-induced coefficient decomposition'))
                rows.append(dict(J=J, p_E_Pa=p, coupling_Pa=coupling, C_B_kg_m3=production,
                    M_A=masses[0], M_B=masses[1], phi_A=fractions[0], phi_B=fractions[1],
                    phi_w=center['phi_w'], Bbar_A=phase_actual[0], Bbar_B=phase_actual[1],
                    B=center['B'], independent_B=1.-np.dot(fractions,1.-phase_B),
                    pressure_stress_B=measured, amount_contribution=amount_change,
                    tangent_contribution=tangent_change))
    # A separate perturbation sequence establishes truncation order at a
    # reacted state; agreement at one arbitrarily selected step is insufficient.
    masses = MASS0 + np.array([-.8, 1.])*400.
    state = runs.run(stretch=(1.,)*3, p=20e6, masses=masses)
    refinements=[]
    for step in [8e-4, 4e-4, 2e-4, 1e-4]:
        measured = phase_difference(1., 20e6, masses, 5e10, step)
        error = float(np.max(np.abs(measured - [state['Bbar_A'],state['Bbar_B']])))
        refinements.append(dict(step=step, maximum_phase_error=error))
    orders = [math.log(a['maximum_phase_error']/b['maximum_phase_error'],2)
              for a,b in zip(refinements,refinements[1:])]
    if not all(1.9 < order < 2.1 for order in orders):
        raise AssertionError(f'Frozen coefficient perturbations did not converge at second order: {orders}')
    report = dict(status='passed', moose_runs=runs.count, state_count=len(rows),
                  controls='J, equivalent pressure, isochoric deformation fixed across each mass sweep; both solid masses also fixed within each tangent perturbation',
                  stoichiometry=[-.8,1.,-.2], units='SI', checks=checks,
                  refinements=refinements, observed_orders=orders, states=rows)
    return report


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--report',type=Path)
    parser.add_argument('--csv',type=Path)
    args=parser.parse_args()
    directory=Path(tempfile.mkdtemp(prefix='reacting_biot_path_'))
    report=verify(Runs(directory))
    if args.report:
        args.report.write_text(json.dumps(report,indent=2)+'\n')
    if args.csv:
        with args.csv.open('w') as stream:
            writer=csv.DictWriter(stream,fieldnames=report['states'][0].keys())
            writer.writeheader(); writer.writerows(report['states'])
    print(json.dumps({k:v for k,v in report.items() if k!='states'},indent=2))
    shutil.rmtree(directory)


if __name__=='__main__': main()
