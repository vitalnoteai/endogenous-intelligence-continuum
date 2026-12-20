"""Offline P1 custody checks. No candidate execution or container calls."""
from collections import Counter
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
MANIFEST='9b08416cc81301428ea838454eff5b4978f07eb0502798c57249c7aa95201a41'
RAW='14ba6ccc69ebba44fc1809e1090f81dd85e49fd5390387858f1d300903ceb1eb'
FREEZE='f461e9d7c5803a5074bc3a6babf8c1007a7f6ed7f2746a9c90c935100c7a6937'
FILES={
    'exam':('76cc70f14864e46b9074646a1225ba9ac746cb57077c3ba17705af55656f57dd',
            'f7ae218949b8aaa22ce4df45d97976030b081d7af1e455654c24e16f8fe2975f'),
    'public1':('eec1a51885cf5b36a7296731d7b0dc97fca2207735e79c0c3290585eb561009c',
               '94cffb74826f17f864580cfc47328ef9c87f477e68da4f551e25b47e6c823094'),
    'public2':('6d0f95b43d46bc2ab4a1d5a6ec6f923ccd7d98a59b08c67ce9d9f47fb44fa15c',
               '47053e8bd3587dab935f3f221faf7fa0d892459d25af1c3bf8deb4d4e9b64dbc'),
}
ARMS=('default','global','learned')


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def encode(v):
    return json.dumps(v, sort_keys=True, separators=(',',':'),allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(v):
    return sha(encode(v))


def checked(path,h):
    raw=path.read_bytes()
    check(sha(raw)==h,'Digest mismatch '+path.name)
    return raw


def masked(t):
    if 'jobs' not in t:
        return t
    return dict(t,jobs=[dict(item,id='slot'+str(i)) for i,item in enumerate(t['jobs'])])


def source(w):
    folder=w/'verification/p1'
    frozen=json.loads((folder/'second-freeze.json').read_bytes())
    check(digest(frozen)==FREEZE and frozen['inputs']==RAW,'Frozen identity')
    for path,h in frozen['files'].items():
        checked(w/path,h)
    probes=json.loads(checked(folder/'containment.json','47d570ffab8b099d26b2150851f57ad338a8460c0ab3f1db996c53ba3a56dad7'))
    check([p['status'] for p in probes]==['ok','ok','crash','timeout','oversize'],'Control outcomes')
    check(probes[0]['referee_read'] and len(probes[1]['controls'])==8 and all(probes[1]['controls'].values()),'Isolation flags')
    spec=importlib.util.spec_from_file_location('public_tasks',w/'bridge/continuum/pilots/problems.py')
    tasks=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tasks)
    study=json.loads(gzip.decompress((w/'verification/continuum/pilot-study.json.gz').read_bytes()))
    seed=study['evidence']['result']['seed']
    training=[masked(t) for t in tasks.training(seed)]
    control=[]
    for group in range(12):
        for d,v,t,m in tasks.exam(f'{seed}/{group}'):
            control.append(dict(domain=d,group=group,task=t,variant=v,
                                measurement=dict(field=m[0],value=m[1]) if m else None))
    def text(path):
        return (w/path).read_text(encoding='utf-8')
    prefix='bridge/continuum/pilots/'
    worker=text(prefix+'worker.py')+'\n'+text(prefix+'feasible.py')+'\nadvance = bounded(advance)\n'
    return dict(train=training,control=control,contract=text('pilot_contract.py'),
                worker=worker,judge=text('verification/pilots/judge.py'))


def verify_call(log,i,action,phase,arm,request,result,src):
    begin,end=log[i:i+2]
    for event,kind in ((begin,'start'),(end,'finish')):
        check((event['kind'],event['action'],event['phase'],event['arm'])==(kind,action,phase,arm),'Call order')
    check(end['output']==digest(result),'Incorrect return binding')
    m=end['meter']
    check(m['status']=='ok' and m['returncode']==0 and m['action']==action,'Invocation failed')
    check(m['cpu_max']=='100000 100000' and m['uid']==65534 and m['memory_limit']==134217728
          and m['pids_limit']==8 and m['container_peak_bytes']<=m['memory_limit'],'Container limits')
    check(m['wall_us']<=20_000_000 and m['user_us']+m['system_us']<=10_000_000
          and m['child_bytes']<=4_000_000,'Resource limits')
    if request is not None:
        check(begin['inputs']==digest(request),'Incorrect request binding')
    if src:
        role='judge' if action=='grade' else 'worker'
        frame={'action':action,'request':request,'contract':src['contract'],role:src[role]}
        check(m['wire']==digest(frame) and m['input_bytes']==len(encode(frame)),'Docker input binding')


def verify(folder,split,rows,src):
    a,b=FILES[split]
    doc=json.loads(gzip.decompress(checked(folder/(split+'.json.gz'),a)))
    events=[json.loads(s) for s in checked(folder/(split+'.jsonl'),b).splitlines()]
    check(len(events)==28 and doc['events']==events,'Journal mismatch')
    previous=None
    for i,e in enumerate(events):
        check(e['trial']==events[0]['trial'] and e['n']==i and e['previous']==previous,'Broken chain')
        previous=digest(e)
    check(events[0]['kind']=='open' and events[0]['frozen']==FREEZE and events[0]['split']==split,'Trial opening')
    ev=doc['evidence']
    check(events[27]['kind']=='closed' and not events[27]['external_qualified']
          and events[27]['evidence']==digest(ev),'Closing digest')
    check(events[5]['kind']=='freeze' and events[6]['kind']=='tasks','Policy order')
    frozen=events[5]['policies']
    train=ev['training']
    check(frozen['default']==[],'Default order')
    check(train['global']==train['learned'] and frozen['global']==train['global']['value']['rule']
          and frozen['learned']==train['learned']['value']['conditional'],'Acquisition mismatch')
    training=dict(mode='train',tasks=src['train'],budget=48) if src else None
    if src:
        check(events[5]['training']==digest(src['train']),'Training digest')
    for i,arm in enumerate(ARMS[1:]):
        visits=train[arm]['visits']
        check(len(visits)==1224 and all(0<=v<=48 for v in visits),'Training budget')
        verify_call(events,1+2*i,'train','training',arm,training,train[arm],src)
    check(events[6]['commitment']==digest(rows) and events[6]['initial']==len(rows)==144,'Canonical inputs')
    stages=[(r['domain'],r['group'],r['variant'],r['task']) for r in rows]
    for r in rows:
        if r['variant']=='missing':
            m=r['measurement']
            check(r['task'][m['field']] is None,'Unexpected sensor')
            stages.append((r['domain'],r['group'],'measured',dict(r['task'],**{m['field']:m['value']})))
        else:
            check(r['measurement'] is None,'Unexpected disclosure')
    records=ev['result']['records']
    check(len(records)==len(stages)==180,'Stage count')
    for item,stage in zip(records,stages,strict=True):
        check((item['domain'],item['cohort'],item['variant'],item['task'])==stage,'Raw case mismatch')
    for p,(phase,part,start) in enumerate((('initial',records[:144],7),('measured',records[144:],17))):
        tasks=[row['task'] for row in part]
        for k,arm in enumerate(ARMS):
            request=dict(policy=frozen[arm],tasks=[masked(t) for t in tasks],budget=48)
            result=ev['evaluations'][p][k]
            verify_call(events,start+2*k,'apply',phase,arm,request,result,src)
            for raw,row,n in zip(result['value'],part,result['visits'],strict=True):
                check(0<=n<=48 and n==raw['visits'],'Evaluation budget')
                if 'jobs' in row['task'] and raw['status']=='plan':
                    names={'slot'+str(i):j['id'] for i,j in enumerate(row['task']['jobs'])}
                    raw=dict(raw,plan=[names[j] for j in raw['plan']])
                check(raw==row['pair'][k],'Recorded submission mismatch')
        batch=dict(tasks=tasks,submissions=[r['pair'] for r in part],budget=48)
        grades=[r['score'] for r in part]
        check(events[start+6]['predictions']==digest(batch),'Submission seal')
        verify_call(events,start+7,'grade',phase,'examiner',batch,grades,src)
        check(events[start+9]['result']==digest(grades) and events[start+9]['permitted']==(0 if p else 36),'Adjudication')
    for k,arm in enumerate(ARMS):
        assessments=[r['score']['assessments'][k] for r in records]
        count=Counter(s['verdict'] for s in assessments)
        check(count==dict(valid=108,request=36,proved=36),'Service floor')
        totals=ev['independent']['totals'][arm]
        check(totals==dict(plans=count['valid'],requests=count['request'],proved=count['proved'],unresolved=0,
                          optimal=sum(a.get('optimal',False) for a in assessments),
                          declared_visits=sum(r['pair'][k]['visits'] for r in records)),'Totals')
    check(ev['independent']['full_service'] is True,'Full service')
    print(split,'verified 28 events, 180 stages and 540 submissions')
    return events[0]['trial'],ev


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('records',type=Path,help='Folder containing exam.json.gz and exam.jsonl')
    parser.add_argument('--workspace',type=Path,help='Frozen 07_Workspace to check training and Docker input digests')
    parser.add_argument('--controls',type=Path,help='Folder containing both public receipts and journals')
    args=parser.parse_args()
    manifest=json.loads(checked(HERE/'manifest.json',MANIFEST))
    for name,h in manifest['files'].items():
        checked(HERE/name,h)
    raw=checked(HERE/'input.json',RAW)
    rows=json.loads(raw)
    check(raw==encode(rows)+b'\n','Expected exactly one final newline')
    src=source(args.workspace) if args.workspace else None
    exam,body=verify(args.records,'exam',rows,src)
    if args.controls:
        check(src is not None,'Pass --workspace for public checks')
        a,x=verify(args.controls,'public1',src['control'],src)
        b,y=verify(args.controls,'public2',src['control'],src)
        check(len({a,b,exam})==3 and x==y,'Control agreement or trial IDs')
        check(x['training']==body['training'],'Public/private training mismatch')
        print('Public runs agree. All 30 Docker input frames verified.')


if __name__=='__main__':
    main()
