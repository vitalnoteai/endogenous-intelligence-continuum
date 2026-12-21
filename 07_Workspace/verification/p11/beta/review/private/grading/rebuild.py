"""Rebuild and preflight all questions. The public replay validates without modifying the evidence."""
import argparse
import copy
from pathlib import Path
import itertools
from collections import Counter
from common import compact, decode, encoded, integer_program, load, need, score_structure
from grade import grades
import induction
import open_data
from written import score_open


def preflight(tasks,key):
    need(len(tasks)==14 and len(key)==14,'record count')
    counters=Counter()
    accepted={}
    for i,task in enumerate(tasks):
        tid=task['id']
        need(tid=='B%02d'%(i+1) and task['area']==i%7+1,'area/order')
        need(len(compact(task).split())<=350,'length')
        k=key[tid]
        if i<7:
            scorer=score_structure
            answer={'program':k['target'],'predictions':k['outputs']}
            tr,te,p=task['data']['train'],task['data']['test'],k['probes']
            need(len(tr)==32 and len(te)==9 and len(p)==128,'row count')
            allrows=[a[:-1] for a in tr+p]+te
            need(len(set(map(tuple,allrows)))==len(allrows),'overlap')
            need(set(map(len,allrows))=={len(te[0])},'width disagreement')
            invalid=[{**answer,'program':bad} for bad in [
                False,'x5',5,['if',1,k['target'],['//',1,0]],['+',k['target'],1],['==',1],['unknown',1,2]]]
            invalid.append({**answer,'predictions':[k['outputs'][0]+1]+k['outputs'][1:]})
            invalid.append({**answer,'predictions':[True]+k['outputs'][1:]})
            invalid.append({**answer,'predictions':k['outputs'][:-1]})
            nested=0
            for _ in range(24): nested=['abs',nested]
            invalid.append({**answer,'program':nested})
            nested=0
            for _ in range(7): nested=['+',nested,nested]
            invalid.append({**answer,'program':nested})
            alternative={**answer,'program':['+',0,k['target']]}
            need(scorer(task,k,alternative)['pass'],'equivalent variant failed')
            counters['alternate_programs']+=1
        else:
            scorer=score_open
            answer=k['answer']
            invalid=[{**answer,field:None} for field in answer]
            mut=copy.deepcopy(answer)
            if tid=='B08': mut['worlds'].pop()
            if tid=='B09':
                mut['cheaper_margin']+=1
                for alt in k['lower']:
                    need(scorer(task,k,{**answer,'cheaper':alt[2]})['pass'],'tied rack')
                    counters['accepted_cheaper_witnesses']+=1
            if tid=='B10':
                mut['starts'][1][1]=0
            if tid=='B11':
                mut['rows'][2][2][0]=2
                variant=copy.deepcopy(answer)
                variant['prefixes'][2]=answer['prefixes'][1]+task['data']['input_order'][2]
                need(scorer(task,k,variant)['pass'],'valid proof alternative')
                counters['alternate_prefix']+=1
            if tid=='B12':
                mut['table'][0][1]+=1
                need(scorer(task,k,{**answer,'table':answer['table'][::-1]})['pass'],'valid row order')
                counters['alternate_order']+=1
            if tid=='B13': mut['word']='A'*len(mut['word'])
            if tid=='B14': mut['launch'][0]=1-mut['launch'][0]
            invalid.append(mut)
        need(scorer(task,k,answer)['pass'],'correct answer rejected '+tid)
        accepted[tid]=answer
        counters['accepted_references']+=1
        invalid.extend([None, True, 0, '', [], {}, {**answer,'extra_unrequested':0}])
        invalid.extend([{f:v for f,v in answer.items() if f!=field} for field in answer])
        for idx,bad in enumerate(invalid):
            need(not scorer(task,k,bad)['pass'],'bad answer accepted '+tid+' / '+str(idx))
            counters['rejected_variants']+=1
    for bad in ['{"k": 1, "k": 2}','{"x":NaN}', '{"x":1e999}','[Infinity]']:
        try:
            decode(bad)
        except ValueError:
            counters['rejected_malformed']+=1
        else:
            raise ValueError('invalid JSON accepted')
    batch=grades(tasks,key,{'test1':accepted,'test2':{}})
    need(all(r['pass'] for r in batch['test1'].values()),'false reject')
    need(not any(r['pass'] for r in batch['test2'].values()),'false acceptance')
    counters['rejected_missing']=len(batch['test2'])
    return dict(counters)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--initialize',action='store_true',help='write only to new files')
    args=ap.parse_args()
    base=Path(__file__).resolve().parent.parent
    t1,k1=induction.construct(base)
    t2,k2=open_data.construct(base)
    tasks=t1+t2
    key=k1|k2
    metrics=preflight(tasks,key)
    for filename,obj in [('tasks.json',tasks),('key.json',key),('preflight.json',metrics)]:
        path=base/filename
        if args.initialize:
            with path.open('xb') as out:
                out.write(encoded(obj))
        else:
            need(path.read_bytes()==encoded(obj),'failed byte comparison for '+filename)
    print(metrics)


if __name__=='__main__':
    main()
