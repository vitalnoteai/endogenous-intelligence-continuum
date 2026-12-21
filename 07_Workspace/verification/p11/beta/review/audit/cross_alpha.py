"""Beta's second-reader grading of Alpha using an independent prompt-only reconstruction."""
from fractions import Fraction
from pathlib import Path
from math import gcd
import argparse
import sys
import hashlib
import json
from alpha_reference import lineage,rebuild

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'private'/'grading'))
from common import score_structure, assessment, load, encoded, need, keys, ints, compact
from streams import stream


def same(a,b):
    return encoded(a)==encoded(b)


def dfa_equivalent(answer,expected):
    if not keys(answer,'transitions','accept'):
        return False
    n=len(expected['transitions'])
    table=answer['transitions']
    accept=answer['accept']
    if type(table)!=list or len(table)!=n or not all(ints(row,3) and min(row)>=0 and max(row)<n for row in table):
        return False
    if type(accept)!=list or not ints(accept,len(accept)) or accept!=sorted(set(accept)) or any(not 0<=v<n for v in accept):
        return False
    # An equivalent minimal total DFA must be isomorphic to the reachable reference.
    mapping={}
    pending=[(0,0)]
    while pending:
        l,r=pending.pop()
        if l in mapping:
            if mapping[l]!=r:
                return False
            continue
        if (l in accept)!=(r in expected['accept']):
            return False
        mapping[l]=r
        pending.extend(zip(table[l],expected['transitions'][r]))
    return len(mapping)==len(set(mapping.values()))==n


def bound(answer,data,expected):
    if not keys(answer,'p','abc','upper'):
        return False
    def read(x):
        need(ints(x,2) and x[1]>0 and gcd(*x)==1,'fraction')
        return Fraction(*x)
    try:
        need(type(answer['p'])==type(answer['abc'])==list,'lists')
        p=list(map(read,answer['p']))
        a,b,c=map(read,answer['abc'])
        high=read(answer['upper'])
    except (TypeError,ValueError):
        return False
    return (len(p)==8 and min(p)>=0 and sum(p)==1 and
            sum(i*v for i,v in enumerate(p))==data['m'] and sum(i*i*v for i,v in enumerate(p))==data['q'] and
            sum(u*v for u,v in zip(p,data['payoff']))==high==a+b*data['m']+c*data['q'] and
            all(a+b*i+c*i**2>=v for i,v in enumerate(data['payoff'])) and
            same(answer['upper'],expected['upper']))


def score(task,obj,ref,hidden):
    if obj is None:
        return assessment({'delivered':False})
    tid=task['id']
    if task['kind']=='structured':
        return score_structure(task,{'probes':hidden['probes'],'outputs':ref},obj)
    checks={'words':len(compact(obj).split())<=350}
    if tid=='A09':
        checks['record']=keys(obj,'H','imbalance','layout','ties')
        if checks['record']:
            checks['objective']=all(same(ref[k],obj[k]) for k in ['H','imbalance','ties'])
            checks['geometry']=any(same(x,obj['layout']) for x in ref['layouts'])
    elif tid=='A11':
        checks['minimal_equivalent']=dfa_equivalent(obj,ref)
    elif tid=='A12':
        checks['dual_certificate']=bound(obj,task['data'],ref)
    else:
        checks['fields']=keys(obj,*ref)
        if checks['fields']:
            checks.update({k:same(ref[k],obj[k]) for k in ref})
    return assessment(checks)


def cross(alpha,answers):
    src=alpha/'tasks.json'
    refpath=HERE/'alpha_reference.json'
    need(rebuild(src)==refpath.read_bytes(),'independent reference regeneration')
    public=load(refpath)
    tasks=load(src)
    oracle=load(alpha/'oracle.json')
    for i,t in enumerate(tasks):
        tid=t['id']
        ref=public[tid]
        sealed=oracle[tid]
        if i<7:
            need(same(sealed['targets'],ref),'target disagreement '+tid)
            rows=t['data']['train']+sealed['probes']
            x=[r[:-1] for r in rows]+t['data']['test']
            need(len(x)==len(set(map(tuple,x))) and len(sealed['probes'])==192,'probe independence '+tid)
            need(all(lineage(i,r[:-1])==r[-1] for r in rows),'hidden target mismatch '+tid)
        need(score(t,sealed['answer'],ref,sealed)['pass'],'reference rejection '+tid)
    blind=load(answers)
    need(len(blind)==7,'wrong arm count')
    names=sorted(blind)
    stream(HERE.parent/'private','review','A').shuffle(names)
    out={}
    for name in names:
        batch=blind[name]
        need(set(batch)==set(public),'incorrect IDs')
        out[name]={t['id']:score(t,batch[t['id']],public[t['id']],oracle[t['id']]) for t in tasks}
    return out


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('alpha',type=Path)
    p.add_argument('answers',type=Path)
    p.add_argument('--out',type=Path)
    p.add_argument('--check',type=Path)
    args=p.parse_args()
    scores=cross(args.alpha,args.answers)
    if args.out:
        with args.out.open('xb') as f:
            f.write(encoded(scores))
    if args.check:
        need(args.check.read_bytes()==encoded(scores),'cross-grade mismatch')
    for slot,res in scores.items():
        print(slot,sum(v['pass'] for v in res.values()),'failed',[k for k,v in res.items() if not v['pass']])
