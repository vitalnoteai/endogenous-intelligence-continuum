#!/usr/bin/env python3
"""Apply newly authored adapters to separately supplied, hash-checked source.

The portable bundle deliberately excludes the underlying full source files.
"""
import argparse, hashlib, json, shutil, subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser()
parser.add_argument('--datacenter-source',type=Path,required=True,
                    help='Original D14 fastcore.py, supplied separately')
parser.add_argument('--service-source',type=Path,required=True,
                    help='Original D02/D04 systems_experiment.py, supplied separately')
args=parser.parse_args()
expected=json.loads((ROOT/'SOURCE_HASHES.json').read_text())
for path,key in [(args.datacenter_source,'D14_fastcore.py'),
                 (args.service_source,'D02_D04_systems_experiment.py')]:
    actual=hashlib.sha256(path.read_bytes()).hexdigest()
    if actual!=expected[key]:
        raise SystemExit(f'Source hash mismatch for {path}; expected {expected[key]}, got {actual}')
patch=shutil.which('patch')
if not patch:raise SystemExit('The standard patch utility is required')
snapshot=ROOT/'source_snapshot';snapshot.mkdir(exist_ok=True)
original=snapshot/'d14_fastcore_original.py'
shutil.copyfile(args.datacenter_source,original)
revision=ROOT/'d14_fastcore.py'
subprocess.run([patch,'--batch','--forward','--output',str(revision),str(original)],
               input=(ROOT/'d14_engine.patch').read_text(),text=True,check=True)
service=ROOT.parents[1]/'domain_smoke/extracted/shared_D02_D04/BCSO_UBSRL_Systems_Experiment_v3/systems_experiment.py'
service.parent.mkdir(parents=True,exist_ok=True)
if args.service_source.resolve()!=service.resolve():
    shutil.copyfile(args.service_source,service)
print('Prepared hash-checked source; run the two construction scripts from this directory.')
