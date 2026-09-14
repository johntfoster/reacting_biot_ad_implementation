#!/usr/bin/env python3
"""Exact reaction-off / single-solid regression of the reacting two-solid path.

With the product phase inactive (M_B = 0, phi_B0 = 0), reference masses M_A =
phi_A0 rho_A0, and phase-A constitutive data matched to the inherited
nonreacting elastic mineral path, the reacting frozen-reaction aggregate
coefficient B = 1 - phi_A (1 - Bbar_A) must equal, at every state, both the
inherited production coefficient of ADConstrainedSkeletonBiotMaterial and the
elastic closed-form oracle of the inherited path.  This is the pure-phase
reduction of the two-solid closure, not a new fit.
"""

from __future__ import annotations

import csv
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
APP_DIR = ROOT / "moose_app"
APP = APP_DIR / "reacting_biot_ad-opt"
DECK = APP_DIR / "test/tests/reacting_phase_state/reaction_off_single_solid_regression.i"

STATES = [
    (1.0, 0.0),
    (1.0, 5e7),
    (0.97, 0.0),
    (0.97, 1e7),
    (0.94, 0.0),
    (0.94, 5e7),
]
LIMIT = 1e-10


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def run_case(stretch: float, pressure: float) -> dict[str, float]:
    # Unique temp output base per invocation to avoid races between concurrent
    # suite runs.
    out_dir = Path(tempfile.mkdtemp(prefix="reacting_reg_"))
    base = out_dir / "out"
    command = [
        str(APP), "-i", str(DECK),
        f"stretch={stretch:.17g}",
        f"pressure_value={pressure:.17g}",
        f"Outputs/file_base={base}",
        "--no-color", "--disable-perf-graph-live",
    ]
    completed = subprocess.run(command, cwd=APP_DIR, check=False,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if completed.returncode or "*** ERROR ***" in completed.stdout:
        shutil.rmtree(out_dir, ignore_errors=True)
        raise SystemExit(f"regression solve failed at s={stretch}, p_E={pressure}:\n"
                         f"{completed.stdout[-2000:]}")
    csv_path = Path(str(base) + ".csv")
    try:
        with csv_path.open(newline="", encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        if not rows:
            raise SystemExit(f"no CSV rows from {csv_path}")
        return {name: float(value) for name, value in rows[-1].items()}
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)


def main() -> int:
    require(APP.is_file(), f"missing executable {APP}")
    worst = 0.0
    for index, (stretch, pressure) in enumerate(STATES):
        row = run_case(stretch, pressure)
        production = row["baseline_production_biot"]
        oracle = row["baseline_oracle_biot"]
        reacting = row["reacting_aggregate_biot"]
        require(abs(reacting - production) <= LIMIT,
                f"s={stretch}, p_E={pressure}: reacting B={reacting} != "
                f"inherited production B={production} (diff {abs(reacting - production):.3e})")
        require(abs(reacting - oracle) <= LIMIT,
                f"s={stretch}, p_E={pressure}: reacting B={reacting} != "
                f"inherited oracle B={oracle} (diff {abs(reacting - oracle):.3e})")
        # Product phase exactly inactive; phase A carries the full solid mass.
        require(row["reacting_phi_B"] == 0.0, "inactive product phase has nonzero phi_B")
        require(row["reacting_phase_B_biot"] == 1.0, "inactive product Bbar_B != 1")
        # The aggregate equals the pure phase-A reduction 1 - (M_A/rho_A0) dJbar_A/dJ.
        require(abs(reacting - (1.0 - row["reacting_phi_A"] *
                                (1.0 - row["reacting_phase_A_biot"]))) <= 1e-12,
                "aggregate is not the pure phase-A rollup")
        require(row["reacting_phase_A_constraint_norm"] < 1e-6, "phase-A constraint norm large")
        worst = max(worst, abs(reacting - production), abs(reacting - oracle))
        print(f"PASS regression s={stretch:.3f} p_E={pressure:.0e}: "
              f"B_prod={production:.12f} B_react={reacting:.12f}")
    print(f"PASS reaction-off single-solid regression (worst |diff| = {worst:.3e} <= {LIMIT})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
