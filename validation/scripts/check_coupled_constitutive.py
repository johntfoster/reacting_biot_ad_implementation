#!/usr/bin/env python3
"""Independent finite differences of complete MOOSE constitutive re-solves.

Checks energy derivatives, common-potential reciprocity, mass identities,
rotational objectivity, and an analytic inherited one-solid reduction. Every
perturbation launches the application; no MOOSE derivative is used as its own
oracle. Failed-run logs remain in the reported temporary directory.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import subprocess
import tempfile

import numpy as np
from scipy.optimize import root

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "moose_app/reacting_biot_ad-opt"
DECK = ROOT / "moose_app/test/tests/coupled_constitutive/material_point.i"
RHO = np.array([2700., 3200.])
PHI0 = np.array([.45, .05])
K = np.array([1e10, 3e10])
KSK = np.array([1.5e9, 6e8])
G = np.array([1e9, 2e8])


def require_close(actual, expected, tolerance, label, scale=1.):
    error = float(np.max(np.abs(np.asarray(actual) - np.asarray(expected))))
    denominator = max(scale, float(np.max(np.abs(expected))))
    if error > tolerance * denominator:
        raise AssertionError(f"{label}: {actual} != {expected}; scaled error={error / denominator}")
    return error / denominator


class Runs:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.count = 0

    def run(self, stretch=(1.02, .97, 1.01), p=2e6, masses=(1215., 160.), **options):
        self.count += 1
        base = self.directory / f"point_{self.count:04d}"
        controls = dict(sx=stretch[0], sy=stretch[1], sz=stretch[2],
                        p_value=p, ma_value=masses[0], mb_value=masses[1])
        controls.update(options)
        command = [str(APP), "-i", str(DECK), "--no-color", "--disable-perf-graph-live",
                   f"Outputs/file_base={base}", "Outputs/console=false"]
        command += [f"{key}={value}" for key, value in controls.items()]
        with base.with_suffix('.log').open('w') as log:
            result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError(f"MOOSE failed: {base.with_suffix('.log')}")
        with base.with_suffix('.csv').open() as stream:
            row = list(csv.DictReader(stream))[-1]
        return {key: float(value) for key, value in row.items()}


def tensor(state, name):
    return np.array([[state[f"{name}_{i}{j}"] for j in range(3)] for i in range(3)])


def verify(runs):
    report = {"parameter_units": "SI", "checks": {}, "finite_difference_volume": []}
    checks = report["checks"]
    stretch = np.array([1.02, .97, 1.01])
    p, masses = 2e6, np.array([1215., 160.])
    J = float(np.prod(stretch))
    center = runs.run()
    m = masses / RHO
    z = np.array([center['z_A'], center['z_B']])
    q = -KSK * math.log(J) / (PHI0 * J)

    def residual(logz):
        allocation = np.exp(logz)
        return (m * (K * np.log(J * allocation) + p + q) +
                5e10 * m[0] * m[1] * np.array([1., -1.]) *
                (allocation[0] - allocation[1])) / (m * K)

    independent = root(residual, np.zeros(2), method='hybr', tol=1e-11)
    if np.max(np.abs(residual(independent.x))) > 1e-11:
        raise AssertionError(f"Independent allocation solve failed: {independent.message}")
    checks['independent_allocation'] = require_close(z, np.exp(independent.x), 1e-10, 'allocation')
    hessian = np.array([[center['K_AA'], center['K_AB']], [center['K_AB'], center['K_BB']]])
    numerical_hessian = np.zeros((2, 2))
    for s in range(2):
        dz = np.eye(2)[s] * 1e-5
        numerical_hessian[:, s] = ((residual(np.log(z + dz)) - residual(np.log(z - dz))) *
                                   m * K / 2e-5)
    checks['hessian_difference'] = require_close(hessian, numerical_hessian, 2e-9, 'Hessian')
    if np.linalg.eigvalsh(hessian)[0] <= 0.:
        raise AssertionError('Hessian not positive definite')
    for s, name in enumerate(['A', 'B']):
        require_close(center[f'a_{name}'] * center[f'phi_{name}'] * RHO[s], masses[s], 2e-12, 'allocation mass')
        require_close(J * center[f'phi_{name}'] * center[f'rho_{name}'], masses[s], 2e-12, 'true mass')
    require_close(center['phi_A'] + center['phi_B'] + center['phi_w'], 1., 2e-13, 'saturation')
    require_close(center['M_w'], J * center['phi_w'] * center['rho_w'], 2e-13, 'water mass')
    require_close(center['B'], 1. - sum(center[f'phi_{s}'] * (1. - center[f'Bbar_{s}']) for s in ['A', 'B']), 2e-13, 'Biot rollup')

    # Fixed Fhat: scale every principal stretch when changing J.
    for delta in [8e-4, 4e-4, 2e-4, 1e-4]:
        plus = runs.run(stretch * ((J + delta) / J) ** (1/3))
        minus = runs.run(stretch * ((J - delta) / J) ** (1/3))
        fd = lambda key: (plus[key] - minus[key]) / (2 * delta)
        phase_error = max(abs(1. - center[f'a_{s}'] * fd(f'Jbar_{s}') - center[f'Bbar_{s}']) for s in ['A', 'B'])
        require_close(fd('V_w'), center['B'], 2e-6, 'pore volume derivative')
        require_close(fd('M_w'), center['M_w_J'], 2e-6, 'water storage derivative')
        require_close(fd('energy'), center['sigma_mean'], 4e-4, 'common energy stress', scale=1e7)
        require_close(fd('solid_energy'), center['sigma_mean'] + p * center['B'], 4e-4, 'double-prime energy stress', scale=1e7)
        report['finite_difference_volume'].append({'h': delta, 'phase_B_error': phase_error})
    errors = [row['phase_B_error'] for row in report['finite_difference_volume']]
    for a, b in zip(errors, errors[1:]):
        if not 3.5 < a / b < 4.5:
            raise AssertionError(f'Frozen tangent convergence is not second order: {errors}')
    if errors[-1] > 1e-8:
        raise AssertionError(f'Frozen tangent difference too large: {errors[-1]}')
    checks['frozen_tangent_final_error'] = errors[-1]

    # Pressure envelope and Maxwell reciprocity use an independent pressure path.
    dp = 1e4
    plus, minus = runs.run(p=p + dp), runs.run(p=p - dp)
    for field, expected in [('energy', -center['V_w']), ('sigma_mean', -center['B']), ('M_w', center['M_w_p'])]:
        checks[f'pressure_{field}'] = require_close((plus[field] - minus[field]) / (2 * dp), expected, 2e-7,
                                                  f'pressure derivative of {field}', scale=abs(expected))
    for s, name in enumerate(['A', 'B']):
        dm = .02
        pert = np.eye(2)[s] * dm
        plus, minus = runs.run(masses=masses + pert), runs.run(masses=masses - pert)
        checks[f'chemical_{name}'] = require_close((plus['energy'] - minus['energy']) / (2 * dm),
                                                   center[f'mu_{name}'], 2e-7, f'chemical potential {name}')

    # Full diagonal deformation differences include distortional energy.
    for i in range(3):
        df = np.eye(3)[i] * 1e-5
        plus, minus = runs.run(stretch + df), runs.run(stretch - df)
        for energy, stress in [('energy', 'first_piola'), ('solid_energy', 'double_prime_first_piola')]:
            checks[f'{stress}_{i}{i}'] = require_close((plus[energy] - minus[energy]) / 2e-5,
                                                      center[f'{stress}_{i}{i}'], 2e-7, stress, scale=1e8)
    angle = .63
    rotated = runs.run(rotation=angle)
    Q = np.array([[math.cos(angle), -math.sin(angle), 0], [math.sin(angle), math.cos(angle), 0], [0, 0, 1]])
    for name in ['first_piola', 'double_prime_first_piola']:
        checks[f'objectivity_{name}'] = require_close(tensor(rotated, name), Q @ tensor(center, name), 2e-12, name)
    require_close(rotated['energy'], center['energy'], 2e-12, 'objective energy')

    # Actual fixed reference mass and complete stress/storage, unlike a
    # coefficient-only baseline comparison with current solid mass fixed.
    checks['single_solid_maximum_error'] = 0.
    for one_stretch, pressure in [((1., 1., 1.), 0.), ((.88 ** (1/3),) * 3, 2e7),
                                  ((1.12 ** (1/3),) * 3, -1e6), ((1.08, .91, 1.03), 3e6)]:
        Jone = float(np.prod(one_stretch))
        one = runs.run(stretch=one_stretch, p=pressure, masses=(1215., 0.),
                       **{'Materials/state/single_solid_verification': 'true'})
        qone = -KSK[0] * math.log(Jone) / (PHI0[0] * Jone)
        qprime = -KSK[0] * (1. - math.log(Jone)) / (PHI0[0] * Jone**2)
        y, y0 = math.exp(-(pressure + qone) / K[0]), math.exp(-qone / K[0])
        expected = {'Jbar_A': y, 'phi_A': PHI0[0] * y / Jone,
                    'B': 1. + PHI0[0] * y * qprime / K[0],
                    'sigma_mean': KSK[0] * math.log(Jone) / Jone + PHI0[0] * (y - y0) * qprime - pressure,
                    'M_w': (Jone - PHI0[0] * y) * 1000. * math.exp(pressure / 2.2e9)}
        for name, value in expected.items():
            error = require_close(one[name], value, 2e-10, f'one-solid {name}', scale=1.)
            checks['single_solid_maximum_error'] = max(checks['single_solid_maximum_error'], error)
        F = np.diag(one_stretch)
        cofactor = Jone * np.linalg.inv(F).T
        P = (expected['sigma_mean'] * cofactor + G[0] * Jone**(-2/3) *
             (F - np.sum(F*F)/3 * np.linalg.inv(F).T))
        for name, expected_P in [('first_piola', P), ('double_prime_first_piola',
                                 P + expected['B'] * pressure * cofactor)]:
            error = require_close(tensor(one, name), expected_P, 2e-10,
                                  f'one-solid {name}', scale=1.)
            checks['single_solid_maximum_error'] = max(checks['single_solid_maximum_error'], error)

    # Active interior limits exercise small mass and small water capacity without
    # changing the transfer reference or selecting an unsaturated extension.
    seed = runs.run(stretch=(1., 1., 1.), p=0., masses=(1215., 1e-8))
    near_floor = runs.run(stretch=(1., 1., 1.), p=0., masses=(2700.*(.95-2e-8), 160.))
    if seed['phi_B'] <= 0. or not 1e-8 < near_floor['phi_w'] < 3e-8:
        raise AssertionError('Positive seed or water-floor interior limit failed')
    checks['positive_seed_fraction'] = seed['phi_B']
    checks['near_floor_water_fraction'] = near_floor['phi_w']
    stiff = runs.run(**{'Materials/state/K_A':1e16, 'Materials/state/K_B':3e16})
    checks['incompressible_coefficient_error'] = max(abs(stiff[key]-1.) for key in ['B','Bbar_A','Bbar_B'])
    if checks['incompressible_coefficient_error'] > 1e-6:
        raise AssertionError('Intrinsic incompressible limit failed')

    # Both masses affect phase coefficients in the coupled model.
    reacted = runs.run(masses=(1119., 280.))
    if max(abs(reacted[f'Bbar_{s}'] - center[f'Bbar_{s}']) for s in ['A', 'B']) < 1e-5:
        raise AssertionError('Coupled phase tangents did not respond to mass allocation')
    report['material_states'] = [{key: state[key] for key in ['J','B','Bbar_A','Bbar_B','phi_w','M_w','sigma_mean']}
                                 for state in [center, reacted]]
    report['moose_runs'] = runs.count
    report['status'] = 'passed'
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    directory = tempfile.mkdtemp(prefix='coupled_constitutive_')
    report = verify(Runs(directory))
    report['source_sha256'] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                               for path in [DECK, Path(__file__), ROOT / 'moose_app/src/materials/ADReactingCoupledConstitutiveMaterial.C']}
    text = json.dumps(report, indent=2) + '\n'
    if args.report:
        args.report.write_text(text)
    print(text)
    import shutil
    shutil.rmtree(directory)


if __name__ == '__main__':
    main()
