"""Strict three-arm scoring for the separate follow-up. Never execute submitted code."""
from pathlib import Path
import argparse
import hashlib
import random
from common import score_structure,assessment,need,load,encoded


HERE=Path(__file__).resolve().parent


def stream(label):
    reg=load(HERE.parent/'registration'/'freeze.json')
    seed=bytes.fromhex((HERE/'seed.hex').read_text('ascii'))
    need(len(seed)==32 and hashlib.sha256(seed).hexdigest()==reg['seed_sha256'],'seed mismatch')
    digest=hashlib.sha256(seed+b'\x00'+reg['git'].encode('ascii')+b'\x00'+label.encode('ascii')).digest()
    return random.Random(int.from_bytes(digest,'big'))


def grade(answers):
    tasks=load(HERE/'tasks.json')
    key=load(HERE/'key.json')
    ordered=sorted(answers)
    need(len(ordered)==3,'three anonymous slots expected')
    stream('review-order').shuffle(ordered)
    out={}
    for slot in ordered:
        batch=answers[slot]
        need(set(batch)<=set(key),'unrecognized ID')
        out[slot]={}
        for t in tasks:
            tid=t['id']
            answer=batch.get(tid)
            out[slot][tid]=assessment({'delivered':False}) if answer is None else score_structure(t,key[tid],answer)
    return out


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('answers',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--check',type=Path)
    args=parser.parse_args()
    scores=grade(load(args.answers))
    for name,row in scores.items():
        print(name,[k for k,r in row.items() if r['pass']])
    if args.out:
        with args.out.open('xb') as f:
            f.write(encoded(scores))
    if args.check:
        need(encoded(scores)==args.check.read_bytes(),'grade mismatch')
