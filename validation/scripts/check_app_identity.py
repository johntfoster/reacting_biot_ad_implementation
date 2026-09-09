#!/usr/bin/env python3
"""Focused identity audit for the rebranded reacting-Biot application."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
APP_DIR = ROOT / "moose_app"
EXECUTABLE = APP_DIR / "reacting_biot_ad-opt"
LIBRARY = APP_DIR / "lib" / "libreacting_biot_ad-opt.so"


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def exported_symbols(path: Path) -> set[str]:
    nm = shutil.which("nm")
    require(nm is not None, "nm is not available on PATH")
    result = subprocess.run([nm, "-D", str(path)], text=True, capture_output=True, check=False)
    require(result.returncode == 0, f"nm failed on {path}: {result.stderr}")
    return {line.split()[-1] for line in result.stdout.splitlines() if line.split()}


def main() -> int:
    require(
        EXECUTABLE.is_file(),
        "renamed executable missing: moose_app/reacting_biot_ad-opt",
    )
    require(os.access(EXECUTABLE, os.X_OK), "renamed executable is not executable")

    version = subprocess.run(
        [str(EXECUTABLE), "--version"], text=True, capture_output=True, check=False
    )
    require(version.returncode == 0, "reacting_biot_ad-opt --version failed")
    require("Application Version" in version.stdout, "unexpected --version output")

    require(
        LIBRARY.is_file(),
        "renamed application library missing: moose_app/lib/libreacting_biot_ad-opt.so",
    )
    symbols = exported_symbols(LIBRARY)
    require(
        "ReactingBiotADApp__registerAll" in symbols,
        "ReactingBiotADApp__registerAll registration symbol missing",
    )
    require(
        "ReactingBiotADApp__registerApps" in symbols,
        "ReactingBiotADApp__registerApps registration symbol missing",
    )
    stale = sorted(name for name in symbols if "NonlinearBiotADApp__" in name)
    require(not stale, "stale NonlinearBiotADApp registration symbols exported: " + ", ".join(stale))

    print("PASS reacting-Biot app identity: executable, library, and registration symbols")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
