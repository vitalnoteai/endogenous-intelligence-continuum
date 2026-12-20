"""Independent structural and key audit for the P4 author's sealed files. No learner code."""
import argparse
from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import pilot_contract as service
import service_judge as judge

OPS=(lambda a,b:abs(a-b),lambda a,b:a*b,lambda a,b:a-b,lambda a,b:int(a<b),lambda a,b:int(a==b))
RED=(sum,min,max)
GRAMMAR=list(product(range(3),range(5),range(1,5),range(3),range(3)))


def check(ok,msg):
    if not ok:
        raise ValueError(msg)


def label(g,rule):
    reducer,op,k,a,b=rule
    rows=g['values']
    totals=[]
    for edge in g['links']:
        terms=[]
        for i,v in enumerate(rows):
            j=i
            for _ in range(k):
                j=edge[j]
            terms.append(OPS[op](v[a],rows[j][b]))
        totals.append(RED[reducer](terms))
    return None if totals[0]==totals[1] else int(totals[0]<totals[1])


def graph(g,late):
    check(set(g)=={'values','links'},'Graph format')
    n=len(g['values'])
    check(11<=n<=14 if late else 7<=n<=10,'Size')
    check(all(len(v)==3 and all(type(x) is int for x in v) and 0<=v[0]<=2
              and 1<=v[1]<=20 and 1<=v[2]<=20 for v in g['values']),'Values')
    check(len(g['links'])==2 and all(len(path)==n and all(type(j) is int and 0<=j<n for j in path)
                                     for path in g['links']),'Edges')
    return tuple(map(tuple,g['values'])),tuple(map(tuple,g['links']))


def task(rows,seen):
    check(len(rows)==32 and Counter(i['label'] for i in rows)=={0:16,1:16},'Task size')
    found={}
    candidates=GRAMMAR
    for row in rows:
        check(set(row)=={'graph','label'} and type(row['label']) is int,'Example format')
        key=graph(row['graph'],False)
        check(key not in seen,'Repeated graph')
        seen.add(key)
        found[key]=row['label']
        candidates=[rule for rule in candidates if label(row['graph'],rule)==row['label']]
        check(candidates,'No matching expression')
    opposite={v for (v,edges),bit in found.items() if found.get((v,edges[::-1]))==1-bit}
    check(len(opposite)>=2,'Missing reversed links')
    check(len(candidates)==1,'Non-unique expression')
    return candidates[0]


def audit(folder,count):
    data=json.loads((folder/'input.json').read_bytes())
    keys=json.loads((folder/'keys.json').read_bytes())
    check(len(GRAMMAR)==540 and len(data)==len(keys)==3*count,'Batch size')
    check({(r['domain'],r['group']) for r in data}==set(product(['D21','D04','D17'],range(count))),'Coverage')
    seen=set()
    for row,truth in zip(data,keys,strict=True):
        check(set(row)=={'domain','group','worlds','plans','sources','target','probe','tests'},'Input schema')
        check(set(truth)=={'domain','group','probe','tests'} and truth['domain']==row['domain']
              and truth['group']==row['group'],'Key schema')
        check(len(row['worlds'])==len(row['plans'])==2,'Service dimensions')
        for i,t in enumerate(row['worlds']):
            service.task(t)
            check(t['kind']==dict(D21='track',D04='tank',D17='machine')[row['domain']],'Service kind')
            if 'jobs' in t:
                check([j['id'] for j in t['jobs']]==[j['id'] for j in row['worlds'][0]['jobs']],'Job identity')
            costs=[judge.evaluate(t,p)[0] for p in row['plans']]
            check(costs[1-i]-costs[i]>=1,'Service margin')
        check(len(row['sources'])==3,'Source count')
        fit=[task(t,seen) for t in row['sources']+[row['target']]]
        check(len(set(fit))==4 and len({e[:3] for e in fit})==1,'Motif')
        check(all(len({e[k] for e in fit[:3]})>=2 for k in (3,4)),'Insufficient source variation')
        check(len(row['tests'])==len(truth['tests'])==6 and set(truth['tests'])=={0,1},'Test dimensions')
        for g,bit in zip([row['probe']]+row['tests'],[truth['probe']]+truth['tests'],strict=True):
            key=graph(g,True)
            check(key not in seen,'Reused test')
            seen.add(key)
            check(type(bit) is int and label(g,fit[-1])==bit,'Test key')
    check(len(seen)==3*count*(4*32+7),'Unique graph count')
    print(len(data),'groups,',len(data)*4,'unique fits,',len(seen),'graphs,',7*len(data),'hidden labels verified')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--groups',type=int,required=True)
    args=p.parse_args()
    audit(args.folder,args.groups)
