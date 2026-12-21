"""Independent audit of the frozen raw comparison. No new sessions, network or candidate imports."""
import hashlib
from pathlib import Path
import json
import sys

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'private'/'grading'))
from common import need,integer_program,encoded,decode,load


ARMS=('first','second','panel','draft','eic','local_parent','local_learned')
MODELS=('gpt-6.3-astra','gpt-6.2-astra')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'),allow_nan=False).encode()


def resource_summary(bundle,kind):
    attempts=bundle['attempts']
    model_times={}
    for key,item in attempts.items():
        if item is None:
            need(key=='repair' and kind=='structured','missing session')
            continue
        need(item['model']==MODELS[int(key=='second')],'requested model')
        need(item['calls']==1 and item['status']=='returned','unexpected session failure')
        need(canonical(decode(item['raw']))==canonical(item['response']),'raw mismatch')
        need(0<=item['seconds']<=item['end']<=bundle['seconds']<=360,'clock order')
        need(all(type(v)==int and v>=0 for v in item['usage'].values()),'invalid usage')
        need(set(item['tools'])<={'command_execution'},'unexpected tool class')
        model_times[key]={k:item[k] for k in ('seconds','end','tools','usage','model')}
    need(len({attempts[k]['prompt'] for k in ('first','second','draft')})==1,'direct prompt parity')
    panel=attempts['panel']
    need(panel['end']-panel['seconds']+.001>=max(attempts[k]['end'] for k in ('first','second')),'panel took early input')
    revision=attempts.get('repair')
    if revision:
        need(revision['end']-revision['seconds']+.001>=attempts['draft']['end'],'revision started too early')
    outputs=bundle['outputs']
    need(outputs['eic']['seconds']>=(revision or attempts['draft'])['end'],'EIC timing')
    for name,rec in outputs.items():
        need(0<=rec['seconds']<=bundle['seconds'] and rec['timed_out'] is False,'delivery clock')
        if name in attempts:
            need(rec['seconds']==attempts[name]['end'] and canonical(rec['delivery'])==canonical(attempts[name]['response']),
                 'session delivery altered')
        elif name.startswith('local'):
            need(rec['seconds']==bundle['local_pair_end']>=bundle['local_pair_start']>=0,'local pair timing')
    return {'bundle_seconds':bundle['seconds'],'through_delivery_seconds':{k:v['seconds'] for k,v in outputs.items()},
            'calls':model_times}


def review(p11):
    locked=ROOT/'private'
    frozen=load(locked/'freeze.json')
    policy=load(p11/'policy.json')
    need(len(policy['ledger'])==26 and policy['retained'] and policy['active']==['max','matches','cost'],'policy')
    best=min(policy['ledger'],key=lambda row:(-row['passed'],row['visits'],len(json.dumps(row['rule']))))
    need(best['rule']==policy['active'] and digest(canonical(best))==policy['selection'],'selection mismatch')
    for path,h in frozen['frozen_documents'].items():
        need(digest((p11/path).read_bytes())==h,'registration changed')
    practice=dict(count=len(best['cases']),parent=policy['ledger'][0]['passed'],selected=best['passed'],
                  retained_batch_size=len(policy['before']['cases']),before=policy['before']['passed'],
                  after=policy['after']['passed'],gains=len(policy['change']['gains']),losses=len(policy['change']['losses']),
                  active=policy['active'],ledger_entries=len(policy['ledger']),development_visits=sum(v['visits'] for v in policy['ledger']))
    details={}
    for suite in ('A','B'):
        folder=p11/'runs'/suite
        review=ROOT/'blind'/suite
        for f in ('answers.json','seal.json'):
            need((review/f).read_bytes()==(folder/f).read_bytes(),'blinding record changed')
        seal=load(review/'seal.json')
        for file,h in seal['sha256'].items():
            need(digest((folder/file).read_bytes())==h,'receipt mismatch')
        labels=load(folder/'labels.json')
        need(sorted(ARMS)==sorted(labels.values()),'roster mismatch')
        assignments=load(folder/'questions.json')
        model=load(folder/'start.json')
        need(model['cap']==360 and model['models']==list(MODELS) and model['revision']==frozen['git'] and
             model['policy']==digest(canonical(policy)) and model['task_digest']==digest(canonical(assignments)),'run card')
        grades=load(review/'grades.json')
        responses=load(review/'answers.json')
        results={labels[k]:[q for q,r in v.items() if r['pass']] for k,v in grades.items()}
        times={}
        work={}
        changes={}
        recovered=[]
        for i,kind in enumerate(('structured','open')):
            bundle=load(folder/(kind+'.json'))
            questions=assignments[i*7:(i+1)*7]
            need(bundle['keys']==[q['id'] for q in questions] and
                 bundle['bundle_sha256']==digest(canonical(questions)),'bundle mismatch')
            times[kind]=resource_summary(bundle,kind)
            for t in questions:
                tid=t['id']
                byarm={labels[s]:r[tid] for s,r in responses.items()}
                for name,item in byarm.items():
                    need(canonical(item)==canonical(bundle['outputs'][name]['delivery'][tid]),'labels or answer altered')
                draft=byarm['draft']
                assisted=byarm['eic']
                if canonical(draft)!=canonical(assisted):
                    changes[tid]={'draft':draft,'final':assisted}
                if kind=='structured':
                    note=bundle['notes'][tid]
                    # Counterfactual independent replay without using either the learned search or model critique.
                    data=t['data']
                    fn=integer_program(draft['program'],len(data['test'][0]))
                    need(all(fn(row[:-1])==row[-1] for row in data['train']),'draft training mismatch')
                    replay={'program':draft['program'],'predictions':[fn(x) for x in data['test']]}
                    need(canonical(replay)==canonical(assisted),'changed program or another source selected')
                    need(note['repair']['selected']=='draft' and all(a['edits']==0 for a in note['repair']['audit']),'unexpected repair')
                    recovered.append(tid)
                    work[tid]={origin:{'expansions':sum(v['expanded'] for v in note[origin]),
                                       'branch_tests':sum(v['branch_tests'] for v in note[origin]),
                                       'final_check':note[origin][-1]['check']}
                               for origin in ['parent','learned']}
                else:
                    need(byarm['local_parent'] is None and byarm['local_learned'] is None and
                         canonical(assisted)==canonical(draft)==canonical(bundle['attempts']['repair']['response'][tid]),
                         'unexpected written-task change')
        details[suite]=dict(solved=results,timing=times,local_work=work,changes=changes,
                            reproduced_by_draft_execution_alone=recovered,seal_sha256=digest((review/'seal.json').read_bytes()))
    return {'candidate':frozen['git'],'practice':practice,'observed':details,
            'inference':{'comparisons':224,'per_cell_lineages':1,'provisional_margin':.10,
                         'simultaneous95_all_cells':[-1,1],'qualification':False}}


if __name__=='__main__':
    folder=Path(sys.argv[1])
    doc=review(folder)
    path=Path(__file__).with_suffix('.json')
    if '--initialize' in sys.argv:
        with path.open('xb') as f: f.write(encoded(doc))
    need(path.read_bytes()==encoded(doc),'audit mismatch')
    print(doc['practice'])
    for k,d in doc['observed'].items():
        print(k,{arm:len(qs) for arm,qs in d['solved'].items()},'changes',list(d['changes']))
