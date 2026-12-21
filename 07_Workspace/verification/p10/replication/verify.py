"""Verify signed custody, then replay all finalized numerical replications."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import math
from pathlib import Path
import re

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ROOT = Path(__file__).resolve().parent
PUBLIC = '658bf49752f4dca225f948d8ef63fd05c97c37cf7be6cfcded298f8f2bf4b2ef'
PREFIX = b'EIC/P10/REPLICATION/Ed25519-1\n'
INITIAL = 'd7f4e4fc0fe7e61a8ae3a3a15f4f33bd0ba7d61833431282c33495a1e59bbd67'
RIVALS = {'A': 'd24a55f6e7b223022ba76054b0c827bbdbec164d09df336adde72a6937240903',
          'B': '58d1ebd3e044425c7ca9a9b29725aed1269118f53161ed5e68ca68dcd44ead32',
          'C': '76e94e775155667cedebc8719ba3d97bffc4cf8c24c6feff82df76f1b5972dfd'}
SOURCES = ('circuit.py', 'oracles.py', 'published.py', 'replicate.py', 'verify.py')
EXTRA_A = '36cad96f902d0bb0dc8ab755a5e894a163af8f7181fb75d1d4a5718ddf66d684'


def require(test, reason):
    if not test:
        raise ValueError(reason)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def unique_dict(items):
    values = dict(items)
    require(len(items) == len(values), 'duplicate JSON field')
    return values


def load(path):
    return json.loads(path.read_bytes(), object_pairs_hook=unique_dict)


def signed(run, stage):
    document = load(ROOT / f'{run}-{stage}.json')
    require(set(document) == {'payload', 'signature', 'public'} and document['public'] == PUBLIC,
            'unexpected signature envelope')
    data = document['payload']
    message = json.dumps(data, ensure_ascii=True, sort_keys=True, separators=(',', ':'),
                         allow_nan=False).encode('ascii')
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC)).verify(
        bytes.fromhex(document['signature']), PREFIX+message)
    require(data['task'] == run and data['stage'] == stage and data['examiner'] == 'replication_lab',
            'wrong role or trial')
    for name, expected in data['files'].items():
        require(Path(name).name == name and not (ROOT/name).is_symlink(), 'bad evidence path')
        require(digest((ROOT/name).read_bytes()) == expected, 'changed file '+name)
    return data


def registration():
    require(digest((ROOT / 'P10-registration.json').read_bytes()) == INITIAL, 'registration pin')
    return signed('P10', 'registration')


def locked_inputs(run):
    require(re.fullmatch('[ABC][123]', run) is not None, 'unknown attempt')
    initial = registration()
    lock = signed(run, 'freeze')
    graphfile = run+'-candidate.json'
    controlsfile = run[0]+'-controls.json'
    for path in [*SOURCES, 'P10-registration.json', graphfile, controlsfile]:
        require(path in lock['files'], 'incomplete freeze '+path)
    require(lock['files'][controlsfile] == RIVALS[run[0]], 'unexpected control commitment')
    require(lock['utc'] > initial['utc'], 'custody order')
    controls = load(ROOT/controlsfile)
    if run[0] == 'A':
        require(lock['files']['A-extra.json'] == EXTRA_A, 'supplemental veto control')
        supplemental = load(ROOT/'A-extra.json')
        require(not set(supplemental).intersection(controls), 'duplicate control names')
        controls.update(supplemental)
    return initial, lock, load(ROOT/graphfile), controls


def close(a, b, label):
    require(math.isclose(a, b, rel_tol=1e-9, abs_tol=2e-12), f'{label}: {a} vs {b}')


def compare(old, new):
    for key in ('inventory', 'task', 'numerical_pass', 'independent_interval_check'):
        require(new[key] == old[key], key)
    require(new['shape']['sample_pass'] == old['shape']['sample_pass'], 'shape regrade')
    require(new['cases']['draw'] == old['cases']['draw'] == 2048, 'draw count')
    for m, details in old['criteria'].items():
        require(new['criteria'][m]['passes'] == details['passes'], 'criterion '+m)
    for precision in ('binary64', 'binary32'):
        for arm in old['inventory']:
            for metric, observed in old[precision][arm].items():
                current = new[precision][arm][metric]['error']
                expected = observed['error']
                # Binary32 transcendental implementations can vary across platforms.
                if precision == 'binary32' and old['task'][0] == 'A':
                    require(math.isclose(current, expected, abs_tol=3e-6, rel_tol=1e-3),
                            'binary32 transcendental diagnostic')
                else:
                    close(current, expected, f'{precision} {arm} {metric}')
    for arm, figures in old['high_precision']['random_maxima_error_and_x'].items():
        for metric, (e, x) in figures.items():
            current = new['high_precision']['random_maxima_error_and_x'][arm][metric]
            close(current[0], e, f'held maximum {arm} {metric}')


def compare_raw(old, new):
    def independent_rows(content):
        reader = csv.reader(io.StringIO(gzip.decompress(content).decode('ascii')))
        return [row[:3] for row in reader if row[0] in ('draw', 'boundary')]
    require(independent_rows(old) == independent_rows(new), 'held inputs or high-precision truths')


def replay(run, full):
    initial, lock, candidate, controls = locked_inputs(run)
    vote = signed(run, 'decision')
    recordfile = run+'-results.json'
    rawfile = run+'-paired.csv.gz'
    for path in (run+'-freeze.json', recordfile, rawfile):
        require(path in vote['files'], 'incomplete verdict')
    seed = bytes.fromhex(vote['seed'])
    require(len(seed) == 32 and digest(seed) == initial['seed_sha256'][run], 'seed opening')
    require(vote['utc'] > lock['utc'], 'verdict predates freeze')
    record = load(ROOT/recordfile)
    require(record['task'] == run, 'record name')
    require(vote['verdict'] in ('approve', 'veto', 'inconclusive'), 'unknown decision')
    if vote['verdict'] == 'approve':
        require(record['numerical_pass'] and vote['shape_confirmed'] and vote['originality_confirmed'],
                'insufficient grounds for approval')
    if full:
        from replicate import replicate
        again, raw = replicate(run, seed, candidate, controls, timed=False)
        compare(record, again)
        compare_raw((ROOT/rawfile).read_bytes(), raw)
    print(f"{run} {vote['verdict']}  {'recomputed' if full else 'signed'}  "
          f"numerical_pass={record['numerical_pass']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', nargs='*', help='e.g. A1 B1 C1')
    parser.add_argument('--signatures-only', action='store_true', help='skip numerical recomputation')
    args = parser.parse_args()
    registration()
    if args.runs:
        jobs = args.runs
    else:
        jobs = sorted(p.name.split('-')[0] for p in ROOT.glob('??-decision.json'))
        frozen = sorted(p.name.split('-')[0] for p in ROOT.glob('??-freeze.json'))
        require(jobs == frozen and jobs, 'a signed verdict is missing')
        for job in jobs:
            for number in range(1, int(job[1])):
                require(job[0]+str(number) in jobs, 'missing earlier attempt')
    for job in jobs:
        replay(job, not args.signatures_only)
    print('Verified', len(jobs), 'independent P10 replications.')


if __name__ == '__main__':
    main()
