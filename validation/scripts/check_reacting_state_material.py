#!/usr/bin/env python3
"""Material-point verification of the reacting two-solid phase-state material and
the frozen-reaction per-phase/aggregate Biot tangent.

Modes
-----
identities     phase-mass/allocation/saturation/water identities, positivity,
               aggregate rollup, residual and constraint-norm diagnostics
tangent        per-phase frozen tangents vs centered differences of the local
               solve (successive h), vs the analytic tangent, and aggregate FD
saturation     a near-saturated valid state plus positivity margins
incompressible per-phase coefficients approach 1 and the aggregate B -> 1 as
               the intrinsic bulk moduli grow

The input deck prescribes one uniform isotropic state F = s I (Fhat = I exactly
fixed), uniform p_E, and uniform M_A, M_B.  Each app run is an independent
solve of the local closed-form state; the centered-difference oracle re-solves
the local problem at J +/- h under identical frozen controls (p_E, M_A, M_B,
Fhat, chemical state), matching the manuscript oracle.
"""

from __future__ import annotations

import argparse
import csv
import math
import shlex
import shutil
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
APP_DIR = ROOT / "moose_app"
APP = APP_DIR / "reacting_biot_ad-opt"
DECK = APP_DIR / "test/tests/reacting_phase_state/reacting_state_material_point.i"

# Deck constitutive parameters (kg-m-s-Pa units; rho in kg/m^3).
# Admissible set: stiff minerals with a softer per-phase skeleton coupling so
# that the fixed-pressure allocation sensitivity Bbar_s = d ln a_s/d ln J lies
# in [0, 1] (soft-frame/stiff-mineral split; see the gate report).
RHO_A0 = 2700.0
PHI_A0 = 0.45
K_A = 1.0e10
KSK_A = 1.5e9
RHO_B0 = 3200.0
PHI_B0 = 0.05
K_B = 3.0e10
KSK_B = 6.0e8
RHO_W0 = 1000.0
K_W = 2.2e9
M_A0 = PHI_A0 * RHO_A0  # 1215
M_B0 = PHI_B0 * RHO_B0  # 160


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def coupling_pressure(jacobian: float, ksk: float, phi0: float) -> tuple[float, float]:
    """q_s(J) and dq_s/dJ of the configurable packing closure."""
    if phi0 > 0.0 and ksk > 0.0:
        q = -ksk * math.log(jacobian) / (phi0 * jacobian)
        qprime = -ksk * (1.0 - math.log(jacobian)) / (phi0 * jacobian * jacobian)
        return q, qprime
    return 0.0, 0.0


def local_state(j, p_e, m_s, rho0, phi0, k, ksk):
    """Closed-form solution of the local system R_s(y_s) = 0."""
    q, qprime = coupling_pressure(j, ksk, phi0)
    jbar = math.exp(-(p_e + q) / k)
    phi = m_s * jbar / (j * rho0)
    a = j / jbar
    return {
        "Jbar": jbar,
        "phi": phi,
        "a": a,
        "rho": rho0 / jbar,
        "vbar": jbar / rho0,
        "ratio": 1.0 / jbar,
        "q": q,
        "qprime": qprime,
        "dJbar_dJ": -jbar * qprime / k,
        "dphi_dJ": phi * (-qprime / k - 1.0 / j),
    }


def phase_biot(j, p_e, m_s, rho0, phi0, k, ksk):
    """Bbar_s = 1 - a_s dJbar_s/dJ evaluated at the unperturbed state."""
    st = local_state(j, p_e, m_s, rho0, phi0, k, ksk)
    return 1.0 - st["a"] * st["dJbar_dJ"]


def run_case(stretch: float, p_e: float, m_a: float, m_b: float,
             k_a: float = K_A, k_b: float = K_B) -> dict[str, float]:
    # Unique output base per invocation so parallel/concurrent suite runs cannot
    # race on shared CSV paths.
    out_dir = Path(tempfile.mkdtemp(prefix="reacting_mp_"))
    base = out_dir / "out"
    command = [
        str(APP),
        "-i",
        str(DECK),
        f"stretch={stretch:.17g}",
        f"pressure_value={p_e:.17g}",
        f"M_A_value={m_a:.17g}",
        f"M_B_value={m_b:.17g}",
        f"reactant_K={k_a:.17g}",
        f"product_K={k_b:.17g}",
        f"Outputs/file_base={base}",
        "--no-color",
        "--disable-perf-graph-live",
    ]
    completed = subprocess.run(
        command,
        cwd=APP_DIR,
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    if completed.returncode or "*** ERROR ***" in completed.stdout:
        shutil.rmtree(out_dir, ignore_errors=True)
        raise SystemExit(f"reacting material-point solve failed at s={stretch}, p_E={p_e}:\n"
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


def check_identities(state: dict[str, float], j: float, p_e: float, m_a: float, m_b: float,
                     tag: str) -> None:
    a = local_state(j, p_e, m_a, RHO_A0, PHI_A0, K_A, KSK_A)
    b = local_state(j, p_e, m_b, RHO_B0, PHI_B0, K_B, KSK_B)

    def close(actual: float, expected: float, tol: float, label: str) -> None:
        require(abs(actual - expected) <= tol * max(1.0, abs(expected)),
                f"[{tag}] {label}: {actual} vs {expected}")

    close(state["reactant_Jbar"], a["Jbar"], 1e-10, "Jbar_A")
    close(state["reactant_density_ratio"], a["ratio"], 1e-10, "ratio_A")
    close(state["reactant_intrinsic_density"], a["rho"], 1e-10, "rho_A")
    close(state["reactant_specific_volume"], a["vbar"], 1e-10, "vbar_A")
    close(state["reactant_volume_fraction"], a["phi"], 1e-10, "phi_A")
    close(state["reactant_distension"], a["a"], 1e-10, "a_A")
    close(state["reactant_accumulation"], m_a - M_A0, 1e-9, "C_A")
    close(state["product_Jbar"], b["Jbar"], 1e-10, "Jbar_B")
    close(state["product_volume_fraction"], b["phi"], 1e-10, "phi_B")
    close(state["product_distension"], b["a"], 1e-10, "a_B")
    close(state["product_accumulation"], m_b - M_B0, 1e-9, "C_B")

    # Mass/allocation identities: a_s phi_s rho_s0 = M_s = J phi_s rho_bar_s.
    close(state["reactant_distension"] * state["reactant_volume_fraction"] * RHO_A0,
          m_a, 1e-9 * max(1.0, m_a), "a_A phi_A rho_A0 = M_A")
    close(state["product_distension"] * state["product_volume_fraction"] * RHO_B0,
          m_b, 1e-9 * max(1.0, m_b), "a_B phi_B rho_B0 = M_B")
    close(j * state["reactant_volume_fraction"] * state["reactant_intrinsic_density"],
          m_a, 1e-9 * max(1.0, m_a), "J phi_A rho_A = M_A")
    close(j * state["product_volume_fraction"] * state["product_intrinsic_density"],
          m_b, 1e-9 * max(1.0, m_b), "J phi_B rho_B = M_B")

    # Saturation and water storage.
    phi_w = 1.0 - state["reactant_volume_fraction"] - state["product_volume_fraction"]
    close(state["water_volume_fraction"], phi_w, 1e-10, "phi_w = 1 - phi_A - phi_B")
    require(phi_w > 0.0 and phi_w < 1.0, f"[{tag}] water fraction outside (0,1): {phi_w}")
    require(state["reactant_volume_fraction"] > 0.0, f"[{tag}] phi_A not positive")
    require(state["product_volume_fraction"] > 0.0, f"[{tag}] phi_B not positive")
    require(state["reactant_distension"] > 0.0 and state["product_distension"] > 0.0,
            f"[{tag}] distension not positive")
    rho_w = RHO_W0 * (1.0 + p_e / K_W)
    close(state["water_intrinsic_density"], rho_w, 1e-10, "rho_w(p_E)")
    close(state["water_reference_storage"], j * phi_w * rho_w, 1e-9, "M_w = J phi_w rho_w")
    require(state["phase_admissibility"] == 1.0, f"[{tag}] admissibility flag != 1")

    # Frozen-reaction Biot admissibility: every phase coefficient and the
    # aggregate lie in [0, 1] (allocation-sensitivity endpoints 0 and 1).
    for phase in ("reactant", "product"):
        bbar = state[f"{phase}_phase_biot"]
        require(0.0 - 1e-8 <= bbar <= 1.0 + 1e-8,
                f"[{tag}] {phase} Bbar = {bbar} outside [0, 1]")
    b_agg = state["aggregate_biot"]
    require(0.0 - 1e-8 <= b_agg <= 1.0 + 1e-8,
            f"[{tag}] aggregate B = {b_agg} outside [0, 1]")

    # Residual and rollup diagnostics.
    require(state["reactant_residual_l2"] < 1e-9, f"[{tag}] R1_A not machine zero")
    require(state["product_residual_l2"] < 1e-9, f"[{tag}] R1_B not machine zero")
    require(state["aggregate_rollup_error_l2"] < 1e-10, f"[{tag}] aggregate rollup mismatch")
    rollup = 1.0 - state["reactant_volume_fraction"] * (1.0 - state["reactant_phase_biot"]) \
                 - state["product_volume_fraction"] * (1.0 - state["product_phase_biot"])
    close(state["aggregate_biot"], rollup, 1e-12, "B = 1 - sum phi_s (1 - Bbar_s)")


def mode_identities() -> None:
    states = [
        # (stretch, p_E, M_A, M_B, tag)
        (1.0, 0.0, M_A0, M_B0, "virgin-seed"),
        (0.95, 2e6, M_A0, M_B0, "compressed-seed"),
        (0.95, 2e7, 1100.0, 220.0, "reacted-compressed"),
        (1.07, -5e6, 900.0, 300.0, "swollen-reacted"),
    ]
    for stretch, p_e, m_a, m_b, tag in states:
        j = stretch**3
        row = run_case(stretch, p_e, m_a, m_b)
        check_identities(row, j, p_e, m_a, m_b, tag)
        print(f"PASS identities {tag}: B={row['aggregate_biot']:.9f} "
              f"phi_w={row['water_volume_fraction']:.6f}")


def mode_saturation() -> None:
    # Near-saturated but admissible states must remain positive, keep every
    # phase coefficient and the aggregate inside [0, 1], and pass.
    states = [
        (0.95, 1e7, 2000.0, 420.0, "near-saturation"),
        (0.94, 1e7, M_A0, M_B0, "compressed-nominal"),
    ]
    for stretch, p_e, m_a, m_b, tag in states:
        row = run_case(stretch, p_e, m_a, m_b)
        j = stretch**3
        a = local_state(j, p_e, m_a, RHO_A0, PHI_A0, K_A, KSK_A)
        b = local_state(j, p_e, m_b, RHO_B0, PHI_B0, K_B, KSK_B)
        phi_w = 1.0 - a["phi"] - b["phi"]
        require(phi_w > 0.0, f"[{tag}] expected admissible state, phi_w = {phi_w}")
        require(row["water_volume_fraction"] > 0.0, f"[{tag}] negative water fraction")
        require(row["reactant_volume_fraction"] > 0.0 and row["product_volume_fraction"] > 0.0,
                f"[{tag}] nonpositive phase fraction")
        require(row["phase_admissibility"] == 1.0, f"[{tag}] admissibility flag != 1")
        for phase in ("reactant", "product"):
            bbar = row[f"{phase}_phase_biot"]
            require(0.0 - 1e-8 <= bbar <= 1.0 + 1e-8,
                    f"[{tag}] {phase} Bbar = {bbar} outside [0, 1]")
        b_agg = row["aggregate_biot"]
        require(0.0 - 1e-8 <= b_agg <= 1.0 + 1e-8,
                f"[{tag}] aggregate B = {b_agg} outside [0, 1]")
        print(f"PASS saturation {tag}: phi_w={phi_w:.6f} B={row['aggregate_biot']:.6f}")


def mode_tangent() -> None:
    states = [
        (0.95, 2e6, 1100.0, 220.0, "reacted"),
        (1.02, 1e7, M_A0, M_B0, "seed"),
    ]
    h_values = [4e-4, 2e-4, 1e-4, 5e-5, 2.5e-5]
    for stretch, p_e, m_a, m_b, tag in states:
        j = stretch**3
        center = run_case(stretch, p_e, m_a, m_b)
        phases = {
            "reactant": dict(rho0=RHO_A0, phi0=PHI_A0, k=K_A, ksk=KSK_A, m=m_a),
            "product": dict(rho0=RHO_B0, phi0=PHI_B0, k=K_B, ksk=KSK_B, m=m_b),
        }
        analytic = {}
        for phase, cfg in phases.items():
            st = local_state(j, p_e, cfg["m"], cfg["rho0"], cfg["phi0"], cfg["k"], cfg["ksk"])
            dJbar_dJ = -st["Jbar"] * st["qprime"] / cfg["k"]
            analytic[phase] = (dJbar_dJ, 1.0 - st["a"] * dJbar_dJ)
            require(abs(center[f"{phase}_Jbar_tangent"] - dJbar_dJ) <= 1e-9 * max(1.0, abs(dJbar_dJ)),
                    f"[{tag}] {phase} dJbar/dJ vs analytic")
            require(abs(center[f"{phase}_vbar_tangent"] - dJbar_dJ / cfg["rho0"]) <= 1e-12,
                    f"[{tag}] {phase} dvbar/dJ vs analytic")
            require(abs(center[f"{phase}_phase_biot"] - analytic[phase][1])
                    <= 1e-9 * max(1.0, abs(analytic[phase][1])),
                    f"[{tag}] {phase} Bbar vs analytic")

        # Centered-difference oracle: one re-solve pair per h for both phases.
        fd_errors = {phase: [] for phase in phases}
        for h in h_values:
            s_plus = (j + h) ** (1.0 / 3.0)
            s_minus = (j - h) ** (1.0 / 3.0)
            plus = run_case(s_plus, p_e, m_a, m_b)
            minus = run_case(s_minus, p_e, m_a, m_b)
            for phase in phases:
                jbar_fd = (plus[f"{phase}_Jbar"] - minus[f"{phase}_Jbar"]) / (2.0 * h)
                bbar_fd = 1.0 - center[f"{phase}_distension"] * jbar_fd
                fd_errors[phase].append(abs(bbar_fd - center[f"{phase}_phase_biot"]))
        for phase in phases:
            errors = fd_errors[phase]
            require(errors[-1] <= 2e-9, f"[{tag}] {phase} FD error not small: {errors}")
            # Second-order scaling over the clean halvings; the final interval may
            # reach the CSV/round-off floor, so its ratio is not constrained.
            for i in range(1, len(errors) - 2):
                ratio = errors[i] / max(errors[i + 1], 1e-30)
                require(2.5 <= ratio <= 7.5,
                        f"[{tag}] {phase} FD error does not scale ~h^2: {errors} "
                        f"(ratio {ratio})")
            print(f"  [{tag}] {phase}: FD errors {['%.1e' % e for e in errors]}")

        bbar_a_fd = 1.0 - center["reactant_distension"] * (
            (run_case((j + h_values[-1]) ** (1.0 / 3.0), p_e, m_a, m_b)["reactant_Jbar"]
             - run_case((j - h_values[-1]) ** (1.0 / 3.0), p_e, m_a, m_b)["reactant_Jbar"]) /
            (2.0 * h_values[-1]))
        bbar_b_fd = 1.0 - center["product_distension"] * (
            (run_case((j + h_values[-1]) ** (1.0 / 3.0), p_e, m_a, m_b)["product_Jbar"]
             - run_case((j - h_values[-1]) ** (1.0 / 3.0), p_e, m_a, m_b)["product_Jbar"]) /
            (2.0 * h_values[-1]))
        b_fd = (1.0 - center["reactant_volume_fraction"] * (1.0 - bbar_a_fd)
                - center["product_volume_fraction"] * (1.0 - bbar_b_fd))
        require(abs(center["aggregate_biot"] - b_fd) <= 1e-8, f"[{tag}] aggregate B vs FD")
        print(f"PASS tangent {tag}: B={center['aggregate_biot']:.9f} "
              f"Bbar_A={center['reactant_phase_biot']:.6f} Bbar_B={center['product_phase_biot']:.6f}")



def mode_incompressible() -> None:
    stretch, p_e, m_a, m_b = 0.95, 1e7, M_A0, M_B0
    errors = []
    for k_pair in ((K_A, K_B), (1e14, 1e14), (1e16, 1e16)):
        row = run_case(stretch, p_e, m_a, m_b, k_a=k_pair[0], k_b=k_pair[1])
        errors.append(abs(row["aggregate_biot"] - 1.0))
        if k_pair[0] > 1e15:
            require(abs(row["aggregate_biot"] - 1.0) <= 1e-6,
                    f"incompressible limit: B - 1 = {row['aggregate_biot'] - 1.0}")
            require(abs(row["reactant_phase_biot"] - 1.0) <= 1e-5,
                    f"incompressible limit: Bbar_A - 1 = {row['reactant_phase_biot'] - 1.0}")
            require(abs(row["product_phase_biot"] - 1.0) <= 1e-5,
                    f"incompressible limit: Bbar_B - 1 = {row['product_phase_biot'] - 1.0}")
    require(errors[0] > 50.0 * errors[2] and errors[1] > 40.0 * errors[2],
            f"incompressible limit not monotone: {errors}")
    print(f"PASS incompressible limit: |B-1| = {errors[0]:.4e} -> {errors[1]:.4e} -> {errors[2]:.4e}")


def main() -> int:
    require(APP.is_file(), f"missing executable {APP}")
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", required=True,
                        choices=["identities", "saturation", "tangent", "incompressible"])
    args = parser.parse_args()
    {"identities": mode_identities,
     "saturation": mode_saturation,
     "tangent": mode_tangent,
     "incompressible": mode_incompressible}[args.mode]()
    print("PASS reacting material-point verification")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
