"""Offline verification of the transfer evidence. Optional replay uses local Git history."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HERE = Path(__file__).resolve().parent
PRECOMMIT = '18fd76e7e19124a99e379d2ef30fdb1511ab0bd15f07cb4ab924166761583cc9'
BASELINE = 'd70e8e14ab050c483cdae46daaf9c58056285e39'
BASE_PATHS = ['bridge', 'verification/continuum/language-study.json.gz']


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def restore(workspace, revision, paths, tmp, name):
    check(re.fullmatch('[0-9a-f]{40}', revision), 'Expected a full Git commit ID')
    archive = tmp / (name + '.zip')
    subprocess.run(['git', '-C', str(workspace), 'archive', '--format=zip', '-o',
                    str(archive), revision, '--', *paths], check=True)
    directory = tmp / name
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(directory)
    return directory


def check_release():
    for line in (HERE / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        expected, name = line.split('  ', 1)
        check(Path(name).name == name and sha(HERE / name) == expected, 'Changed release file ' + name)
    check(sha(HERE / 'commit.json') == PRECOMMIT, 'Changed original commitment')
    release = read_json(HERE / 'release.json')
    check(release['baseline'] == BASELINE, 'Unexpected baseline')
    check(re.fullmatch('[0-9a-f]{40}', release['candidate']), 'Expected a full candidate commit ID')
    return release, read_json(HERE / 'commit.json')


def rebuild(tmp, hashes):
    for filename in ['generate.py', 'lineages.json', 'predict.py', 'score.py', 'spec.md']:
        check(sha(HERE / filename) == hashes[filename], 'Changed precommitted file ' + filename)
        shutil.copyfile(HERE / filename, tmp / filename)
    subprocess.run([sys.executable, '-B', '-I', str(tmp / 'generate.py')], check=True, cwd=tmp)
    for filename, expected in hashes.items():
        if filename != 'frozen.zip' and not filename.startswith('frozen/'):
            check(sha(tmp / filename) == expected, 'Precommit mismatch for ' + filename)
    spec = importlib.util.spec_from_file_location('transfer_score', tmp / 'score.py')
    scorer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(scorer)
    return scorer


def audit(split, tmp, scorer, baseline, candidate, release):
    payload = (tmp / (split + '.inputs.json')).read_bytes()
    cases = json.loads(payload)
    keys = read_json(tmp / (split + '.key.json'))
    path = HERE / (split + '.outputs.json')
    table = read_json(path)
    report = read_json(HERE / (split + '.report.json'))
    names = {'d70e8e1', 'plurality', 'exact', 'last'}
    if split == 'final':
        names.add('candidate')
    check(len(keys) == len(cases) == 400 and set(table) == names, 'Unexpected table structure')
    check(all(isinstance(p, list) and len(p) == len(keys) for p in table.values()), 'Prediction count')
    check(table['plurality'] == [scorer.vote(case, False) for case in cases], 'Pooled vote mismatch')
    check(table['exact'] == [scorer.vote(case, True) for case in cases], 'Exact vote mismatch')
    check(table['last'] == [case['events'][-1][0] for case in cases], 'Last token mismatch')
    invalid = {name: sum(not isinstance(p, str) or p not in {e[0] for e in case['events']}
                         for p, case in zip(predictions, cases))
               for name, predictions in table.items()}
    expected = dict(baseline=BASELINE, split=split, commit_sha256=PRECOMMIT,
                    predictions_sha256=sha(path), invalid_predictions=invalid,
                    scores=scorer.score(keys, table))
    check(expected == report, 'Score report mismatch in ' + split)
    if baseline is not None:
        check(scorer.predict(payload, baseline, 'd70e8e1') == table['d70e8e1'], 'Baseline replay mismatch')
        if split == 'final':
            check(scorer.predict(payload, candidate, release['entry']) == table['candidate'],
                  'Candidate replay mismatch')
    print(split, 'verified', report['scores']['all']['correct'], 'of', len(keys))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', action='store_true', help='Also replay both models from Git history')
    parser.add_argument('--repo', type=Path, help='Repository root containing 07_Workspace')
    args = parser.parse_args()
    release, hashes = check_release()
    with tempfile.TemporaryDirectory(prefix='eic-transfer-') as directory:
        tmp = Path(directory).resolve()
        scorer = rebuild(tmp, hashes)
        baseline = candidate = None
        if args.replay:
            root = args.repo
            if root is None:
                root = next((p for p in (Path.cwd(), *HERE.parents)
                             if (p / '07_Workspace').is_dir()), None)
            check(root is not None, 'Provide --repo pointing to a checkout with both commits')
            workspace = root.resolve() / '07_Workspace'
            baseline = restore(workspace, BASELINE, BASE_PATHS, tmp, 'frozen')
            for name, expected in hashes.items():
                if name.startswith('frozen/'):
                    check(sha(tmp / name) == expected, 'Baseline file mismatch ' + name)
            candidate = restore(workspace, release['candidate'], release['candidate_paths'], tmp, 'candidate')
            snapshot = candidate / 'bridge/continuum/invention/candidate.json'
            check(sha(snapshot) == release['candidate_snapshot_sha256'], 'Candidate snapshot mismatch')
            print('Baseline files match the precommit. ZIP container hash is informational only.')
        for split in ['development', 'final']:
            audit(split, tmp, scorer, baseline, candidate, release)
    print('Verified saved predictions and reports.' if not args.replay else 'Verified reports and model replays.')


if __name__ == '__main__':
    main()
