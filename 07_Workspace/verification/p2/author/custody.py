"""Verify a frozen P1 exam and supply it to an approved local Python gate."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify(commit, judge):
    record = HERE/'manifest.json'
    check(sha(record)==commit,'Unexpected commitment')
    manifest = json.loads(record.read_bytes())
    for name,digest in manifest['files'].items():
        check(Path(name).name==name and sha(HERE/name)==digest,'Mismatched exam file '+name)
    source = HERE/'input.json'
    if judge:
        with tempfile.TemporaryDirectory() as temporary:
            trial = Path(temporary)/'regenerated.json'
            subprocess.run([sys.executable,'-B','-I',str(HERE/'author.py'),str(judge.resolve()),
                            str(HERE/'keys.json'),str(trial)],check=True,stdout=subprocess.DEVNULL)
            check(trial.read_bytes()==source.read_bytes(),'Regeneration mismatch')
    rows=json.loads(source.read_bytes())
    expected={(d,g,v) for d in ('D21','D04','D17') for g in range(12)
              for v in ('base','tighter','impossible','missing')}
    actual={(r['domain'],r['group'],r['variant']) for r in rows}
    check(actual==expected and len(rows)==len(expected),'Unexpected group coverage')
    check(all((r['measurement'] is not None)==(r['variant']=='missing') for r in rows),'Measurements')
    return source


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('commit',help='Externally recorded SHA-256 of manifest.json')
    parser.add_argument('--judge',type=Path,help='Rebuild and preflight against the public service-1 judge')
    parser.add_argument('--gate',nargs=argparse.REMAINDER,help='Local Python gate path and arguments. Replace @cases with an input path, otherwise use stdin.')
    args=parser.parse_args()
    source=verify(args.commit,args.judge)
    if args.gate is None:
        print('Verified 144 P1 records across 36 groups.')
        return
    check(len(args.gate)>0,'Missing local gate')
    gate=Path(args.gate[0]).resolve(strict=True)
    with tempfile.TemporaryDirectory() as temp:
        here=Path(temp)
        raw=source.read_bytes()
        params=args.gate[1:]
        if '@cases' in params:
            path=here/'cases.json'
            path.write_bytes(raw)
            params=[str(path) if item=='@cases' else item for item in params]
            raw=b''
        subprocess.run([sys.executable,'-B','-I',str(gate),*params],input=raw,cwd=here,check=True)
    verify(args.commit,None)


if __name__=='__main__':
    main()
