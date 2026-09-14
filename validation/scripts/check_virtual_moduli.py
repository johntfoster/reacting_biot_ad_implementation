#!/usr/bin/env python3
"""Virtual drained and unjacketed loading, using complete MOOSE re-solves."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
from scipy.optimize import brentq
from check_coupled_constitutive import Runs


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    directory=Path(tempfile.mkdtemp(prefix='virtual_moduli_'))
    runs=Runs(directory)
    report={'status':'passed','states':[]}
    for J,p,masses in [(1.,0.,(1215.,160.)),(.94,2e6,(1119.,280.)),(1.06,1e7,(1175.,210.))]:
        def state(volume,pressure):
            return runs.run(stretch=(volume**(1/3),)*3,p=pressure,masses=masses)
        center=state(J,p)
        h=1e-5
        Kd=J*(state(J+h,p)['sigma_mean']-state(J-h,p)['sigma_mean'])/(2*h)
        delta=2e4
        volumes=[]
        for sign in [-1.,1.]:
            # Compression-positive confining pressure is minus mean Cauchy
            # stress. Increase it and pore pressure by the same amount.
            target=center['sigma_mean']-sign*delta
            volume=brentq(lambda j:state(j,p+sign*delta)['sigma_mean']-target,
                          J-.002,J+.002,xtol=2e-14)
            volumes.append(volume)
        Ku=-2*delta*J/(volumes[1]-volumes[0])
        alpha=1.-Kd/Ku
        error=abs(alpha-center['B'])
        if Kd<=0 or Ku<=0 or error>2e-7:
            raise AssertionError(f'Virtual loading controls failed: Kd={Kd}, Ku={Ku}, alpha={alpha}, B={center["B"]}')
        report['states'].append({'J':J,'p_E_Pa':p,'M_A':masses[0],'M_B':masses[1],
                                 'confining_pressure_Pa':-center['sigma_mean'],
                                 'drained_modulus_Pa':Kd,'unjacketed_modulus_Pa':Ku,
                                 'measured_alpha':alpha,'B':center['B'],'coefficient_error':error})
    report['moose_runs']=runs.count
    text=json.dumps(report,indent=2)+'\n'
    if args.report:
        args.report.write_text(text)
    print(text)
    shutil.rmtree(directory)


if __name__=='__main__':
    main()
