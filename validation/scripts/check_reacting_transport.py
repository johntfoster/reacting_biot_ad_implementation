#!/usr/bin/env python3
"""Check full rate/flux feedback against an independent bracketed scalar oracle."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import numpy as np
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'moose_app/reacting_biot_ad-opt'
DECK = ROOT / 'moose_app/test/tests/reacting_transport/material_point.i'
NU = np.array([-.8, 1., -.2])
F = np.diag([1.2, .9, 1.1])
J = np.linalg.det(F)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    directory = Path(tempfile.mkdtemp(prefix='reacting_transport_'))
    report = {'cases': [], 'status': 'passed'}
    base = dict(pgrad_x=.1, pgrad_y=-.08, tgrad_x=.2, tgrad_y=.3, kr=1.,
                velocity=np.array([.1, -.05, .04]), gravity=np.array([.01, .02, -.03]),
                acceleration=np.array([.005, 0, -.01]), mu_A=1., mu_B=.1, mu_w=.02)
    cases = [('full', {}), ('reaction_off', {'kr': 0.}),
             ('reverse', {'mu_A': -.5}), ('strong_feedback', {'kr': 5.}),
             ('body_inertia_only', {'pgrad_x': 0., 'pgrad_y': 0., 'tgrad_x': 0., 'tgrad_y': 0.}),
             ('pressure_only_limit', {'kr': 0., 'gravity': np.zeros(3), 'acceleration': np.zeros(3)})]
    boost = np.array([.4, -.2, 0.])
    cases.append(('galilean_boost', {'velocity': base['velocity'] + boost,
                                    'tgrad_x': base['tgrad_x'] + (F.T @ boost)[0],
                                    'tgrad_y': base['tgrad_y'] + (F.T @ boost)[1]}))
    states = {}
    for index, (name, changed) in enumerate(cases):
        controls = {**base, **changed}
        output = directory / name
        command = [str(APP), '-i', str(DECK), '--no-color', '--disable-perf-graph-live',
                   f'Outputs/file_base={output}', 'Outputs/console=false']
        for key, value in controls.items():
            command.append(f'{key}=' + (' '.join(map(str, value)) if isinstance(value, np.ndarray) else str(value)))
        with output.with_suffix('.log').open('w') as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f'MOOSE failed: {output.with_suffix(".log")}')
        with output.with_suffix('.csv').open() as stream:
            row = {key: float(value) for key, value in list(csv.DictReader(stream))[-1].items()}
        states[name] = row
        phi, rho, D = .5, .5, .25
        gradp = np.linalg.solve(F.T, [controls['pgrad_x'], controls['pgrad_y'], 0.])
        gradtau = np.linalg.solve(F.T, [controls['tgrad_x'], controls['tgrad_y'], 0.])
        t = gradtau - controls['velocity']
        f0 = rho * (controls['gravity'] - controls['acceleration']) - phi * gradp
        affinity = -NU @ np.array([controls['mu_A'], controls['mu_B'], controls['mu_w']])
        # This oracle uses the completed-square rational expression, not the
        # implementation's velocity expression or Newton derivative.
        C = float(np.dot(f0 - D * t, f0 - D * t))
        def work(rate):
            return affinity - .5 * NU[2] * np.dot(t, t) + .5 * NU[2] * C / (D + NU[2] * rate)**2
        def residual(rate):
            return rate - controls['kr'] * work(rate)
        rate = brentq(residual, -100., D / -NU[2] * (1. - 1e-9), xtol=1e-14)
        d = (f0 + NU[2] * rate * t) / (D + NU[2] * rate)
        expected = {'rate': rate, 'G': work(rate), 'affinity': affinity,
                    'resistance': D + NU[2] * rate, 'dissipation': rate * work(rate),
                    'gauge_source': .5 * np.dot(controls['velocity'], controls['velocity']),
                    'water_tau_rate': .5 * np.dot(controls['velocity'], controls['velocity']) + np.dot(d, gradtau)}
        flux, momentum = J * rho * np.linalg.solve(F, d), -NU[2] * rate * d
        for i in range(3):
            expected.update({f'flux_{i}': flux[i], f'momentum_{i}': momentum[i], f'relative_velocity_{i}': d[i]})
        for i, phase in enumerate(['A', 'B', 'w']):
            expected[f'source_{phase}'] = J * NU[i] * rate
        errors = {key: abs(row[key] - value) / max(1., abs(value)) for key, value in expected.items()}
        if max(errors.values()) > 2e-11:
            raise AssertionError(f'{name}: {errors}')
        recovered_G = -sum(NU[i] * (psi + row[f'ell_{phase}'])
                           for i, (phase, psi) in enumerate(zip(['A','B','w'], [.05,.03,.01])))
        if abs(recovered_G - row['G']) > 1e-12 or abs(sum(row[f'source_{phase}'] for phase in ['A','B','w'])) > 1e-12:
            raise AssertionError(f'{name}: transfer-work or signed mass closure failed')
        if row['dissipation'] < -1e-14 or row['resistance'] <= 0 or row['rate_derivative'] < 1:
            raise AssertionError(f'{name}: dissipation, resistance or monotonicity failed')
        report['cases'].append({'case': name, 'maximum_scaled_error': max(errors.values()),
                                **{key: row[key] for key in ['rate','G','affinity','resistance_ratio','dissipation']}})
    for key in ['rate','G'] + [f'{field}_{i}' for field in ['flux','momentum','relative_velocity'] for i in range(3)]:
        if abs(states['full'][key] - states['galilean_boost'][key]) > 2e-12:
            raise AssertionError(f'Galilean invariance failed for {key}')
    if abs(states['full']['G'] - states['full']['affinity']) < .001:
        raise AssertionError('Fixture does not exercise generalized transfer work')
    text = json.dumps(report, indent=2) + '\n'
    if args.report:
        args.report.write_text(text)
    print(text)
    shutil.rmtree(directory)


if __name__ == '__main__':
    main()
