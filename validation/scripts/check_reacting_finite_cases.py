#!/usr/bin/env python3
"""Finite compression with drainage and reaction controls; separate refinement checks."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / 'moose_app/reacting_biot_ad-opt'
DECK = ROOT / 'moose_app/test/tests/reacting_finite_deformation/compression.i'
FIELDS = ['p_E','M_A','M_B','M_w','B']


def metrics(rows, sealed):
    initial_mass = sum(rows[0][k] for k in ['M_A','M_B','M_w'])
    net_outflow, boundary_error, solid_error, total_drift = 0., 0., 0., 0.
    for previous, row in zip(rows, rows[1:]):
        dt = row['time']-previous['time']
        total_change = sum(row[k] for k in ['M_A','M_B','M_w'])-initial_mass
        total_drift = max(total_drift, abs(total_change))
        net_outflow += dt * (row['flux_right']-row['flux_left'])
        boundary_error = max(boundary_error, abs(total_change+net_outflow)/initial_mass)
        for phase, mass in [('A','M_A'),('B','M_B')]:
            solid_error = max(solid_error, abs(row[mass]-previous[mass]-dt*row[f'source_{phase}']))
        if (row['minimum_water_fraction'] <= 0 or row['minimum_resistance'] <= 0 or
                row['minimum_J'] <= 0 or row['minimum_dissipation'] < -1e-13):
            raise AssertionError(f'Finite-deformation state outside constitutive domain: {row}')
    if solid_error > 2e-10 or (sealed and total_drift > 2e-10):
        raise AssertionError(f'Finite phase conservation failed: solid={solid_error}, total={total_drift}')
    if abs(rows[-1]['end_displacement']+.15) > 1e-12 or abs(rows[-1]['time']-1.5) > 1e-12:
        raise AssertionError('Finite compression did not reach its load and time controls')
    return {'solid_balance_error': solid_error, 'total_mass_change_maximum': total_drift,
            'physical_boundary_flux_balance_error': boundary_error,
            'integrated_physical_boundary_outflow': net_outflow,
            'minimum_resistance_ratio': min(row['minimum_resistance'] for row in rows[1:]),
            'final': {key: rows[-1][key] for key in FIELDS}}


def history_difference(a, b):
    match = {round(row['time'],10):row for row in b}
    return {key:max(abs(row[key]-match[round(row['time'],10)][key]) for row in a) for key in FIELDS}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path)
    parser.add_argument('--csv', type=Path)
    args = parser.parse_args()
    directory = Path(tempfile.mkdtemp(prefix='reacting_finite_'))
    report = {'status':'passed', 'cases':{}}
    curated = []
    for sealed in [False, True]:
        for kr in [0., .2]:
            name = ('sealed' if sealed else 'drained') + ('_reacting' if kr else '_reaction_off')
            histories, measurements = [], []
            for index, (n,dt) in enumerate([(16,.02),(32,.02),(32,.01)]):
                output = directory/f'{name}_{index}'
                command = [str(APP),'-i',str(DECK),'--no-color','--disable-perf-graph-live',
                           f'Mesh/nx={n}',f'dt_value={dt}',f'kr={kr}',f'Outputs/file_base={output}',
                           'Outputs/console=false']
                if sealed:
                    command.append('BCs/active=fixed_left compressed_right')
                with output.with_suffix('.log').open('w') as log:
                    result = subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
                if result.returncode:
                    raise RuntimeError(f'MOOSE failed: {output.with_suffix(".log")}')
                with output.with_suffix('.csv').open() as stream:
                    rows = [{k:float(v) for k,v in row.items()} for row in csv.DictReader(stream)]
                histories.append(rows)
                measurements.append({'elements':n,'dt':dt,**metrics(rows,sealed)})
            spatial = history_difference(histories[0],histories[1])
            temporal = history_difference(histories[1],histories[2])
            if max(spatial.values()) > .002 or max(temporal.values()) > .002:
                raise AssertionError(f'{name}: refinement too large: mesh={spatial}, time={temporal}; outputs {directory}')
            # A face gradient is a physical flux estimate, not the exact weak
            # Dirichlet reaction. Its mass discrepancy must converge with h.
            if not sealed:
                coarse = measurements[0]['physical_boundary_flux_balance_error']
                fine = measurements[1]['physical_boundary_flux_balance_error']
                if fine > .005 or fine >= .75*coarse:
                    raise AssertionError(f'{name}: physical boundary flux does not converge: {coarse}, {fine}')
            report['cases'][name] = {'refinements':measurements,'spatial_history_difference':spatial,
                                    'temporal_history_difference':temporal}
            curated.extend({'case':name,**row} for row in histories[-1])
    # Loading controls should produce a resolvable hydraulic difference.
    drained = report['cases']['drained_reacting']['refinements'][-1]['final']
    sealed = report['cases']['sealed_reacting']['refinements'][-1]['final']
    if sealed['p_E']-drained['p_E'] < .1 or sealed['M_w']-drained['M_w'] < .03:
        raise AssertionError('Drainage comparison did not resolve distinct hydraulic responses')
    if args.csv:
        with args.csv.open('w') as stream:
            writer=csv.DictWriter(stream,fieldnames=list(curated[0]));writer.writeheader();writer.writerows(curated)
    text=json.dumps(report,indent=2)+'\n'
    if args.report:
        args.report.write_text(text)
    print(text)
    shutil.rmtree(directory)


if __name__=='__main__':
    main()
