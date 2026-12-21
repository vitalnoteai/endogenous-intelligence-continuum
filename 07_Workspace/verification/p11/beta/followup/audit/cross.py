"""Grade the other examiner's follow-up using independent semantics and all sealed probes."""
from pathlib import Path
import argparse
import sys
from peer_reference import reconstruct,value

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'sealed'))
from common import load,need,encoded,score_structure,assessment
from grade import stream


def cross(alpha,answers):
    public=reconstruct(alpha/'tasks.json')
    path=Path(__file__).with_name('peer_reference.json')
    need(path.read_bytes()==public,'pre-key reference mismatch')
    key=load(alpha/'key.json')
    tasks=load(alpha/'tasks.json')
    results={}
    identifiers=[t['id'] for t in tasks]
    refs=load(path)
    for i,t in enumerate(tasks):
        tid=t['id']
        probes=key[tid]['probes']
        rows=t['data']['train']+probes
        inputs=[a[:-1] for a in rows]+t['data']['test']
        need(len(inputs)==len(set(map(tuple,inputs))) and len(probes)>=100,'duplicate or missing cases')
        need(all(value(i,v[:-1])==v[-1] for v in rows),'probe target mismatch')
        need(refs[tid]==key[tid]['targets'],'query mismatch')
        key[tid]['outputs']=refs[tid]
        example=dict(program=key[tid]['program'],predictions=refs[tid])
        need(score_structure(t,key[tid],example)['pass'],'oracle rejected')
    slots=sorted(answers)
    need(len(slots)==3,'expected three submissions')
    stream('peer-review').shuffle(slots)
    for slot in slots:
        batch=answers[slot]
        need(set(batch)<=set(identifiers),'unrecognized IDs')
        results[slot]={}
        for t in tasks:
            tid=t['id']
            obj=batch.get(tid)
            result=assessment({'delivered':False}) if obj is None else score_structure(t,key[tid],obj)
            results[slot][tid]=result
    return results


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('alpha',type=Path)
    ap.add_argument('answers',type=Path)
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    scores=cross(args.alpha,load(args.answers))
    for name,row in scores.items():
        print(name,[k for k,r in row.items() if r['pass']])
    if args.out:
        with args.out.open('xb') as f:f.write(encoded(scores))
