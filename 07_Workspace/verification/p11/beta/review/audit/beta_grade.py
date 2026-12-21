"""Run the locked grader in preregistered review-stream order."""
import argparse
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'private'/'grading'))
from common import load,encoded,need
from streams import stream
from grade import grades


def beta(answers):
    base=ROOT/'private'
    obj=load(answers)
    names=sorted(obj)
    stream(base,'review','B').shuffle(names)
    need(len(names)==7,'wrong number of arms')
    slots={name:obj[name] for name in names}
    return grades(load(base/'tasks.json'),load(base/'key.json'),slots)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('answers',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--check',type=Path)
    args=p.parse_args()
    result=beta(args.answers)
    for name,cases in result.items():
        print(name,sum(r['pass'] for r in cases.values()),'failed',[k for k,v in cases.items() if not v['pass']])
    if args.out:
        with args.out.open('xb') as out:
            out.write(encoded(result))
    if args.check:
        need(args.check.read_bytes()==encoded(result),'blind grade mismatch')
