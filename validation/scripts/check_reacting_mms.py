#!/usr/bin/env python3
"""Spatial verification of all five primary fields with independent forcing."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import numpy as np
from numpy.polynomial import Chebyshev
from reacting_verification_oracle import manufactured_state, NU

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'moose_app/reacting_biot_ad-opt'
DECK = ROOT / 'moose_app/test/tests/reacting_mms/manufactured.i'


def forcing_polynomials(order):
    nodes = .5 * (1. + np.cos(np.pi * (np.arange(order) + .5) / order))
    states = [manufactured_state(x) for x in nodes]
    profiles = {key: Chebyshev.fit(nodes, [s[key] for s in states], order-1, domain=[0., 1.])
                for key in ['P', 'W']}
    source = Chebyshev.fit(nodes, [s['J'] * s['rate'] for s in states], order-1, domain=[0., 1.])
    momentum = Chebyshev.fit(nodes, [s['J'] * s['momentum'] for s in states], order-1, domain=[0., 1.])
    return {'u': -profiles['P'].deriv() - momentum,
            'p_E': profiles['W'].deriv() - NU[2]*source,
            'M_A': -NU[0]*source, 'M_B': -NU[1]*source}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path)
    parser.add_argument('--jacobian', action='store_true')
    parser.add_argument('--meshes', nargs='+', type=int, default=[8,16,32,64])
    args = parser.parse_args()
    directory = Path(tempfile.mkdtemp(prefix='reacting_mms_'))
    low, high = forcing_polynomials(32), forcing_polynomials(48)
    comparison = np.linspace(0., 1., 1001)
    spectral_error = max(float(np.max(np.abs(low[key](comparison)-high[key](comparison)))) for key in low)
    if spectral_error > 5e-9:
        raise AssertionError(f'Forcing spectral differentiation not converged: {spectral_error}')
    grid = np.linspace(0., 1., 16385)
    interpolation_error = 0.
    file_options = []
    for key, polynomial in low.items():
        values = polynomial(grid)
        path = directory / f'forcing_{key}.csv'
        np.savetxt(path, np.column_stack([grid, values]), delimiter=',', fmt='%.17g')
        mid = .5*(grid[1:]+grid[:-1])
        interpolation_error = max(interpolation_error, float(np.max(np.abs(.5*(values[1:]+values[:-1])-polynomial(mid)))))
        file_options.append(f'Functions/forcing_{key}/data_file={path}')
    if interpolation_error > 2e-8:
        raise AssertionError(f'Forcing table interpolation error too large: {interpolation_error}')
    report = {'status': 'passed', 'forcing_spectral_error': spectral_error,
              'forcing_table_error': interpolation_error, 'refinements': []}
    for n in ([8] if args.jacobian else args.meshes):
        output = directory / f'mesh_{n}'
        command = [str(APP), '-i', str(DECK), '--no-color', '--disable-perf-graph-live',
                   f'Mesh/nx={n}', f'Outputs/file_base={output}', 'Outputs/console=false'] + file_options
        if args.jacobian:
            command += ['Executioner/num_steps=1', '-snes_test_jacobian', '-snes_test_err', '1e-9']
        with output.with_suffix('.log').open('w') as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f'MOOSE failed: {output.with_suffix(".log")}')
        if args.jacobian:
            matches = re.findall(r'\|\|J - Jfd\|\|_F/\|\|J\|\|_F\s*=\s*(\S+), \|\|J - Jfd\|\|_F\s*=\s*(\S+)', output.with_suffix('.log').read_text())
            if not matches:
                raise AssertionError('No PETSc Jacobian comparisons were executed')
            checks = [[float(a), float(b)] for a,b in matches]
            if any(a > 1e-7 or b > 1e-4 for a,b in checks):
                raise AssertionError(f'Full reacting Jacobian failed: {checks}; log {output.with_suffix(".log")}')
            report['jacobian_relative_absolute_errors'] = checks
            continue
        with output.with_suffix('.csv').open() as stream:
            final = {key: float(value) for key, value in list(csv.DictReader(stream))[-1].items()}
        if abs(final['time']-.2) > 1e-12:
            raise AssertionError('Manufactured solve did not reach the final time')
        report['refinements'].append({'elements': n, **{key:final[key] for key in final if key.startswith('error_')}})
    if not args.jacobian and len(args.meshes) >= 3:
        report['observed_spatial_orders'] = {}
        for field in ['u','p_E','M_A','M_B','tau']:
            errors = [r[f'error_{field}'] for r in report['refinements']]
            orders = [float(np.log(a/b)/np.log(n2/n1)) for a,b,n1,n2 in zip(errors,errors[1:],args.meshes,args.meshes[1:])]
            report['observed_spatial_orders'][field] = orders
            if min(orders[-2:]) < 1.8 or not all(a > b for a,b in zip(errors,errors[1:])):
                raise AssertionError(f'{field} did not achieve second-order spatial convergence: {errors}, {orders}; outputs {directory}')
    text = json.dumps(report, indent=2)+'\n'
    if args.report:
        args.report.write_text(text)
    print(text)
    shutil.rmtree(directory)


if __name__ == '__main__':
    main()
