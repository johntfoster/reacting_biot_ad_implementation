#!/usr/bin/env python3
"""Store portable evidence from a completed, unfiltered MOOSE regression suite."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    raw=json.loads((ROOT/'moose_app/.previous_test_results.json').read_text())
    tests=[]
    for group,container in raw['tests'].items():
        for name,entry in container['tests'].items():
            status=entry['status']
            tests.append({'name':group+'.'+name,'status':status['status'],
                          'type':entry['tester']['name'],
                          'command':entry['tester']['command'].replace(str(ROOT)+'/', ''),
                          'seconds':entry['timing']['main']})
    if len(tests)!=43 or any(t['status']!='OK' for t in tests):
        raise RuntimeError('The complete expected suite must pass: 43 tests, no skip or failure')
    paths=[]
    for folder,patterns in [('moose_app/include',['*.h']),('moose_app/src',['*.C']),
                             ('moose_app/test/tests',['*.i','tests']),('validation/scripts',['*.py'])]:
        for pattern in patterns: paths.extend((ROOT/folder).rglob(pattern))
    record={'status':'passed','passed':len(tests),'failed':0,'skipped':0,
        'started':raw['testharness']['start_time'],'completed':raw['testharness']['end_time'],
        'executable':'moose_app/reacting_biot_ad-opt','executable_sha256':digest(ROOT/'moose_app/reacting_biot_ad-opt'),
        'framework_commit':'abafb58b67a6037c6723ffeb19647c84484466da',
        'tests':sorted(tests,key=lambda x:x['name']),
        'source_sha256':{str(p.relative_to(ROOT)):digest(p) for p in sorted(set(paths))}}
    (ROOT/'validation/moose_test_suite.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Recorded 43 passing tests in validation/moose_test_suite.json')


if __name__=='__main__': main()
