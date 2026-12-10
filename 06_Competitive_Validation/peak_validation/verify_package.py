#!/usr/bin/env python3
"""Run software tests and verify captured native/normalized artifact integrity."""
from __future__ import annotations
from datetime import datetime,timezone
import io
import json
import os
from pathlib import Path
import platform
import unittest

from peak_assessor import HERE,artifact_path,check_artifact,sha_file


def now():return datetime.now(timezone.utc).isoformat()


def main():
    started=now();stream=io.StringIO()
    suite=unittest.defaultTestLoader.discover(str(HERE),pattern='test_peak_assessor.py')
    run=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
    (HERE/'software_validation.log').write_text(stream.getvalue())
    receipts=json.loads((HERE/'examples/actual_source_receipts.json').read_text())['receipts']
    artifacts={}
    for receipt in receipts:
        for spec in receipt['native_artifacts']+[receipt['trace_artifact'],receipt['normalizer_artifact']]:
            artifacts[spec['path']]=spec
    integrity_errors=[{'path':spec['path'],'error':error} for spec in artifacts.values()
                      if (error:=check_artifact(HERE,spec))]
    register=json.loads((HERE/'domain_contracts.json').read_text())
    source_files=[]
    for spec in register['sources']:
        path=HERE.parents[1]/spec['path']
        if not path.exists() or sha_file(path)!=spec['sha256']:
            integrity_errors.append({'path':str(path),'error':'REGISTER_SOURCE_HASH_MISMATCH'})
        else:source_files.append(path)
    outcome=json.loads((HERE/'existing_evidence_assessment.json').read_text())
    assumptions=json.loads((HERE/'CAPACITY_ASSUMPTIONS.json').read_text())
    excluded_names={'systems_experiment.py','grid_engine.py'}
    if any(p.is_file() and p.name in excluded_names for p in HERE.rglob('*')):
        raise RuntimeError('excluded original simulator source is present in public subtree')
    receipt={'schema_version':'peak-software-validation/1.0','started_at':started,'finished_at':now(),
        'python':platform.python_version(),'tests_run':run.testsRun,'failures':len(run.failures),'errors':len(run.errors),
        'tests_passed':run.wasSuccessful(),'actual_source_receipts':len(receipts),
        'publicly_verified_native_assumption_and_trace_artifacts':len(artifacts),
        'author_held_simulator_hashes_recorded':len(assumptions['author_held_sources']),
        'private_simulator_files_verified_in_public_checkout':0,
        'artifact_integrity_errors':integrity_errors,
        'source_reanalysis':{'D03':outcome['D03']['status'],'D13':outcome['D13']['status']},
        'market_evidence_result':outcome['all_domain_assessment_summary']['status'],
        'scope':'Public files are hash-verified. Two original simulator hashes are author-held provenance, not source-byte verification. The 24 MW bound is conditional on declared model assets and balance assumptions. Software fixtures are not product evidence.'}
    (HERE/'TEST_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    files=set(p for p in HERE.rglob('*') if p.is_file() and '__pycache__' not in p.parts
              and p.name!='PUBLIC_SAFE_MANIFEST.json')
    files.update(artifact_path(HERE,s) for s in artifacts.values())
    files.update(source_files)
    files.add(HERE/'shared/benchmark_evidence.py')
    files.add(HERE/'native_evidence/grid_matrix_reuse/persistent_highs.py')
    copy_receipt=HERE/'COPY_INTEGRITY_RECEIPT.json'
    preserved_native=[]
    if copy_receipt.exists():
        for item in json.loads(copy_receipt.read_text())['files']:
            if '/native_evidence/' in item['to']:
                path=HERE.parents[1]/item['to']
                if sha_file(path)!=item['sha256']:
                    raise RuntimeError('archived native evidence changed during public integration: '+item['to'])
                preserved_native.append(item['to'])
    manifest={'purpose':'Exact public-safe reproduction inputs for the peak assessor and existing-source reanalysis.',
        'excludes':'No original domain simulator source or commercial_solver/internal_evaluation file is read or included. Original simulator hashes remain author-held metadata only.',
        'author_held_source_hashes':assumptions['author_held_sources'],
        'private_simulator_files_verified_in_public_checkout':0,
        'source_repository_reference_commit':register['source_repository_reference_commit'],
        'preserved_native_files_byte_identical_to_original':len(preserved_native),
        'files':[{'path':os.path.relpath(p,HERE),'sha256':sha_file(p),'bytes':p.stat().st_size}
                 for p in sorted(files)],
        'total_bytes':sum(p.stat().st_size for p in files)}
    if any('internal_evaluation' in f['path'] for f in manifest['files']):raise RuntimeError('private path in public set')
    (HERE/'PUBLIC_SAFE_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(receipt))
    if not run.wasSuccessful() or integrity_errors:raise SystemExit(1)

if __name__=='__main__':main()
