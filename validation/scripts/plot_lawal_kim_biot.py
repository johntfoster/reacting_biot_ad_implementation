#!/usr/bin/env python3
"""Plot the curated Lawal--Kim apparent Biot-coefficient endpoints."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "data" / "lawal_kim" / "lawal_kim_endpoint_curated.csv"
OUTPUT = ROOT / "figures" / "lawal_kim_biot_endpoints.pdf"
STYLE = {
    "HT14": {"color": "black", "marker": "o", "label": "HT14 (dry control)"},
    "SP14": {"color": "#0072BD", "marker": "s", "label": "SP14"},
    "SP30": {"color": "#C00000", "marker": "^", "label": "SP30"},
}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=INPUT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()

    with args.input.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise SystemExit(f"empty curated data: {args.input}")

    figure, axis = plt.subplots(figsize=(5.7, 3.65))
    for specimen, style in STYLE.items():
        points = [
            (float(row["pressure_MPa"]), float(row["alpha"]))
            for row in rows
            if row["specimen"] == specimen and row["plot_status"] == "included"
        ]
        if not points:
            raise SystemExit(f"no plotted observations for {specimen}")
        points.sort()
        pressure, alpha = zip(*points)
        axis.plot(
            pressure,
            alpha,
            color=style["color"],
            marker=style["marker"],
            markerfacecolor="white",
            markeredgewidth=1.15,
            linewidth=1.4,
            markersize=4.7,
            label=style["label"],
        )

    axis.set_xlabel("confining pressure [MPa]")
    axis.set_ylabel(r"apparent $\alpha=1-K/K_s'$ [-]")
    axis.set_xlim(0.0, 42.0)
    axis.set_ylim(0.35, 0.95)
    axis.grid(True, color="0.88", linewidth=0.6)
    axis.legend(frameon=False, loc="upper right")
    figure.tight_layout()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(
        args.output,
        bbox_inches="tight",
        metadata={
            "Title": "Lawal--Kim apparent Biot-coefficient endpoint data",
            "Creator": "validation/scripts/plot_lawal_kim_biot.py",
            "CreationDate": datetime(2026, 9, 9, tzinfo=timezone.utc),
        },
    )
    plt.close(figure)
    print(args.output.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
