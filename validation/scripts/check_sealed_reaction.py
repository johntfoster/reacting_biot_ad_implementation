#!/usr/bin/env python3
"""Discrete phase conservation and temporal convergence to a homogeneous DAE oracle."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'moose_app/reacting_biot_ad-opt'
DECK = ROOT / 'moose_app/test/tests/sealed_reaction/sealed.i'
NU = np.array([-.8, 1., -.2])
M0 = np.array([1.215, .16, .5])
RHO = np.array([2.7, 3.2])
K = np.array([10., 30.])


def independent_state(progress, chemical_A=1.):
    """Solve log allocations and pressure from two equilibria and water inventory.

    This solves the continuous algebraic conservation constraint, independently
    of the application's time discretization and material derivative paths.
    """
    masses = M0 + NU * progress
    m = masses[:2] / RHO
    def equations(x):
        z, p = np.exp(x[:2]), x[2]
        R = m * (K * np.log(z) + p) + 50. * m[0] * m[1] * (z - z[::-1])
        water = (1. - np.dot(m, z)) * np.exp(p / 2.2)
        return np.r_[R / (m * K), water - masses[2]]
    answer = root(equations, np.zeros(3), tol=1e-11)
    if np.max(np.abs(equations(answer.x))) > 2e-12:
        raise AssertionError(f'Independent homogeneous equilibrium failed: {answer.message}')
    z, p = np.exp(answer.x[:2]), answer.x[2]
    # Direct mass derivative of the unreduced energy (J=1, Fhat=I, q=0).
    mu_s = (K * (z * np.log(z) - z + 1.) + p * z +
            .5 * 50. * m[::-1] * (z[0] - z[1])**2) / RHO + [chemical_A, 0.]
    mu_w = 2.2 * (1. - np.exp(-p / 2.2))
    affinity = -NU @ np.r_[mu_s, mu_w]
    curvature = np.diag(m * K / z) + 50. * m[0] * m[1] * np.array([[1., -1.], [-1., 1.]])
    zJ = np.linalg.solve(curvature, -m * (K - np.array([1.5/.45, .6/.05])))
    B = 1. - np.dot(m, z) - np.dot(m, zJ)
    return {'p': p, 'rate': .2 * affinity, 'B': B, 'masses': masses}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path)
    parser.add_argument('--csv', type=Path)
    args = parser.parse_args()
    oracle = solve_ivp(lambda t, x: [independent_state(x[0])['rate']], (0., 1.), [0.],
                       method='DOP853', rtol=2e-11, atol=1e-13, dense_output=True)
    if not oracle.success:
        raise AssertionError(oracle.message)
    exact = float(oracle.y[0, -1])
    directory = Path(tempfile.mkdtemp(prefix='sealed_reaction_'))
    report = {'status': 'passed', 'oracle_final_progress': exact, 'refinements': []}
    for index, dt in enumerate([.1, .05, .025, .0125]):
        base = directory / f'step_{index}'
        command = [str(APP), '-i', str(DECK), '--no-color', '--disable-perf-graph-live',
                   f'dt_value={dt}', f'Outputs/file_base={base}', 'Outputs/console=false']
        with base.with_suffix('.log').open('w') as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f'MOOSE failed: {base.with_suffix(".log")}')
        with base.with_suffix('.csv').open() as stream:
            rows = [{k: float(v) for k, v in row.items()} for row in csv.DictReader(stream)]
        if len(rows) != round(1/dt) + 1:
            raise AssertionError('Missing initial state or unexpected number of accepted time steps')
        if max(abs(rows[0][key] - value) for key, value in zip(['M_A','M_B','M_w'], M0)) > 2e-12:
            raise AssertionError(f'Incorrect reference-mass initialization: {rows[0]}')
        conservation = max(abs(sum(row[k] for k in ['M_A','M_B','M_w']) - sum(M0)) for row in rows)
        balance_error = 0.
        state_error = 0.
        for previous, row in zip(rows, rows[1:]):
            actual_dt = row['time'] - previous['time']
            for phase, mass in [('A','M_A'), ('B','M_B'), ('w','M_w')]:
                balance_error = max(balance_error, abs(row[mass] - previous[mass] - actual_dt * row[f'source_{phase}']))
            progress = row['M_B'] - M0[1]
            independent = independent_state(progress)
            state_error = max(state_error, abs(row['p_E'] - independent['p']),
                              abs(row['rate'] - independent['rate']), abs(row['B'] - independent['B']))
            if row['dissipation'] < -1e-14 or row['resistance_ratio'] <= 0:
                raise AssertionError('Invalid dissipation or resistance')
            if abs(row['J'] - 1.) > 1e-12 or abs(row['tau']) > 1e-12:
                raise AssertionError('Sealed fixed-volume/gauge conditions failed')
        if conservation > 2e-11 or balance_error > 2e-11 or state_error > 2e-9:
            raise AssertionError(f'Conservation/phase balance/state errors: {conservation}, {balance_error}, {state_error}')
        error = abs(rows[-1]['M_B'] - M0[1] - exact)
        report['refinements'].append({'dt': dt, 'progress_error': error, 'total_mass_error': conservation,
                                      'phase_balance_error': balance_error, 'independent_state_error': state_error,
                                      'final_pressure': rows[-1]['p_E'], 'final_B': rows[-1]['B']})
        if index == 3 and args.csv:
            with args.csv.open('w') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                writer.writeheader()
                writer.writerows(rows)
    errors = [row['progress_error'] for row in report['refinements']]
    rates = [float(np.log2(a/b)) for a,b in zip(errors, errors[1:])]
    report['observed_time_orders'] = rates
    if min(rates) < .9 or max(rates) > 1.1 or errors[-1] > 5e-5:
        raise AssertionError(f'Backward Euler convergence failed: errors={errors}, orders={rates}')
    # Reverse conversion produces water while retaining a positive product seed.
    reverse_oracle = solve_ivp(lambda t,x: [independent_state(x[0],-1.)['rate']],
                               (0.,.25),[0.],method='DOP853',rtol=2e-11,atol=1e-13)
    if not reverse_oracle.success:
        raise AssertionError(reverse_oracle.message)
    base = directory/'reverse'
    command = [str(APP),'-i',str(DECK),'--no-color','--disable-perf-graph-live',
               'Materials/state/chemical_A=-1','dt_value=.0125','end_time=.25',
               f'Outputs/file_base={base}','Outputs/console=false']
    with base.with_suffix('.log').open('w') as log:
        result = subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:
        raise RuntimeError(f'MOOSE failed: {base.with_suffix(".log")}')
    with base.with_suffix('.csv').open() as stream:
        rows=[{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
    balance, state_error = 0., 0.
    for previous,row in zip(rows,rows[1:]):
        dt=row['time']-previous['time']
        for phase,mass in [('A','M_A'),('B','M_B'),('w','M_w')]:
            balance=max(balance,abs(row[mass]-previous[mass]-dt*row[f'source_{phase}']))
        exact_state=independent_state(row['M_B']-M0[1],-1.)
        state_error=max(state_error,abs(row['p_E']-exact_state['p']),abs(row['rate']-exact_state['rate']),
                        abs(row['B']-exact_state['B']))
        if row['rate']>=0 or row['M_w']<=M0[2] or row['M_B']<=0 or row['dissipation']<0 or row['resistance_ratio']<=1:
            raise AssertionError('Reverse reaction sign, phase, or dissipation guard failed')
    drift=max(abs(sum(row[k] for k in ['M_A','M_B','M_w'])-sum(M0)) for row in rows)
    progress_error=abs(rows[-1]['M_B']-M0[1]-reverse_oracle.y[0,-1])
    if len(rows)!=21 or balance>2e-11 or drift>2e-11 or state_error>2e-9 or progress_error>5e-5:
        raise AssertionError(f'Reverse reaction failed: {balance}, {drift}, {state_error}, {progress_error}')
    report['reverse_water_producing']={'phase_balance_error':balance,'total_mass_error':drift,
        'independent_state_error':state_error,'progress_error':progress_error,
        'final_pressure':rows[-1]['p_E'],'final_product_mass':rows[-1]['M_B'],
        'final_water_mass':rows[-1]['M_w'],'final_B':rows[-1]['B']}
    text = json.dumps(report, indent=2) + '\n'
    if args.report:
        args.report.write_text(text)
    print(text)
    shutil.rmtree(directory)


if __name__ == '__main__':
    main()
