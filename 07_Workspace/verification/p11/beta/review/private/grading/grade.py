"""Grade answers by opaque slot and question. This tool never imports participant software."""
import argparse
from pathlib import Path

from common import assessment, encoded, load, need, score_structure
from written import score_open


def grades(tasks, key, attempts):
    need(type(attempts) is dict and len(attempts) > 0, 'missing entrants')
    identifiers = ['B%02d' % idx for idx in range(1,15)]
    need([t['id'] for t in tasks] == identifiers, 'question order')
    report = {}
    for name, batch in attempts.items():
        need(type(batch) is dict and set(batch) <= set(identifiers), 'bad slot mapping')
        report[name] = {}
        for task in tasks:
            tid = task['id']
            obj = batch.get(tid)
            if obj is None:
                result = assessment({'delivered':False}, {'reason':'missing, null or invalid delivery'})
            elif task['kind'] == 'structured':
                result = score_structure(task, key[tid], obj)
            else:
                result = score_open(task, key[tid], obj)
            report[name][tid] = result
    return report


if __name__ == '__main__':
    base = Path(__file__).resolve().parent.parent
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('answers', type=Path)
    ap.add_argument('--out', type=Path)
    ap.add_argument('--check', type=Path)
    args = ap.parse_args()
    got = grades(load(base/'tasks.json'), load(base/'key.json'), load(args.answers))
    if args.check:
        need(got == load(args.check), 'mismatch between replay and stored assessment')
    if args.out:
        args.out.write_bytes(encoded(got))
    for name, entries in got.items():
        passed = [task for task, result in entries.items() if result['pass']]
        print(name, len(passed), '/', len(entries), ', '.join(passed))
