#!/usr/bin/env python3
"""Run the inherited benchmark and retain a new portable verification record."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
parent=ROOT/'.agent-runtime/verification'
parent.mkdir(parents=True,exist_ok=True)
run=Path(tempfile.mkdtemp(prefix='manuscript_mandel_',dir=parent))/'run'
subprocess.run([sys.executable,str(ROOT/'validation/scripts/check_mandel_implicit_biot.py'),
                '--executable','moose_app/reacting_biot_ad-opt','--artifacts-dir',str(run)],
               cwd=ROOT,check=True)
shutil.copyfile(run/'verification_summary.json',ROOT/'validation/mandel_rebuild_verification.json')
print('Retained Mandel outputs:',run.relative_to(ROOT))
