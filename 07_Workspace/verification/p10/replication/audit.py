"""Verify the registered P10 comparisons and prospective additional vetoes."""
import argparse
from verify import ROOT, compare, compare_raw, load, locked_inputs, replay, require, signed

LATER_B = 'ac5eee268decd65f310f9afc59ac424b64125f629ebe0e7536b0f5f6d20b61c3'


def veto_files(run):
    files = ['audit.py', 'CONTINUATION.md', 'P10-continuation.json']
    for i in range(1, int(run[1])):
        prefix = run[0]+str(i)
        files.extend([prefix+'-decision.json', prefix+'-candidate.json'])
    if run[0] == 'B':
        files.append('B-later.json')
    return files


def challenge_controls(run):
    initial, freeze, candidate, original = locked_inputs(run)
    require(run[1] in '23', 'additional controls apply prospectively')
    continuation = signed('P10', 'continuation')
    require(initial['utc'] < continuation['utc'] < freeze['utc'], 'continuation order')
    for filename in veto_files(run):
        require(filename in freeze['files'], 'omitted additional check '+filename)
    controls = {}
    for i in range(1, int(run[1])):
        prefix = run[0]+str(i)
        previous = signed(prefix, 'decision')
        require(previous['utc'] < freeze['utc'], 'premature reserve opening')
        previous_freeze = signed(prefix, 'freeze')
        name = prefix+'-candidate.json'
        require(previous_freeze['files'][name] == freeze['files'][name], 'changed previous graph')
        controls['retired_'+prefix] = load(ROOT/name)
    if run[0] == 'B':
        require(freeze['files']['B-later.json'] == LATER_B, 'changed prospective benchmark')
        controls.update(load(ROOT/'B-later.json'))
    require(not set(original).intersection(controls), 'duplicate controls')
    return candidate, {**original, **controls}


def audit(run, full=True):
    replay(run, full)
    vote = signed(run, 'decision')
    lock = signed(run, 'freeze')
    require(lock['utc'] <= vote['started'] <= vote['utc'], 'time order')
    if run[1] == '1':
        return
    candidate, controls = challenge_controls(run)
    record_name = run+'-expanded.json'
    data_name = run+'-expanded.csv.gz'
    for filename in (record_name, data_name):
        require(filename in vote['files'], 'missing supplementary veto evidence')
    expanded = load(ROOT/record_name)
    require(expanded['task'] == run, 'wrong supplementary evidence')
    require(vote['verdict'] != 'approve' or expanded['numerical_pass'], 'ignored prospective veto')
    if full:
        from replicate import replicate
        fresh, raw = replicate(run, bytes.fromhex(vote['seed']), candidate, controls, timed=False)
        compare(expanded, fresh)
        compare_raw((ROOT/data_name).read_bytes(), raw)
    print(run, 'expanded controls', 'pass' if expanded['numerical_pass'] else 'veto', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('runs', nargs='*')
    parser.add_argument('--signatures-only', action='store_true')
    args = parser.parse_args()
    completed = sorted(p.name[:2] for p in ROOT.glob('??-decision.json'))
    frozen = sorted(p.name[:2] for p in ROOT.glob('??-freeze.json'))
    if not args.runs:
        require(completed and completed == frozen, 'incomplete evidence')
        require({'A1', 'B1', 'C1'} <= set(completed), 'initial attempts missing')
    for run in (args.runs or completed):
        audit(run, not args.signatures_only)
    print('All requested numerical replications and signed vetoes verified.')


if __name__ == '__main__':
    main()
