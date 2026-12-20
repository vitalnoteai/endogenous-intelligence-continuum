"""P4 custody review. Read saved evidence and reconstruct envelopes without running a worker."""
from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
import zlib

HERE=Path(__file__).resolve().parent
MANIFESTS={
    'A':'d3ca62f892af8b6800b25d01840ce1d60717ca9fcecffae36aaec3bbc69919fa',
    'B':'5884462047ee472b5eed2923b76ba86d2d681891ab49f3fb16fb40c102529d9d',
    'C':'0f73931958be4e58fe180f70211de37ac7e6fdea3b3e6a00953f96ed6f7f19b0',
}
DECISIONS={
    'A':'76fc1f5f6e48dd9c2052f0f3a32ca28c35fc89606654c05cdc50437e3373593d',
    'B':'58accc4e6a643ef0a787e6ce64f26c82b95376f62d1e46974c2110cfbebaeba3',
    'C':'2d5391279c516816a2ecba7038e265825d3225bcdbf436254254391086dbdf01',
}
KERNEL='de2e6adccbb9eabe1d7c4a59a0e93ede003b23e7056793443d5a3ccee31aa959'
IMAGE='python@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b'
ARMS=('original','old','raw','representation','procedure','disabled','substitute',
      'restored','full','withheld','conventional')


def require(condition,message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(x):
    return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()


def read(file,digest=None):
    b=file.read_bytes()
    if file.suffix=='.zlib':
        b=zlib.decompress(b)
    if digest is not None:
        require(sha(b)==digest,'Changed bytes '+file.name)
    return json.loads(b)


def meter(record,stage,jobs,output):
    payload=encode(dict(step=stage,jobs=jobs))
    require(record['stage']==stage and record['kernel']==KERNEL,'Kernel or stage changed')
    require(record['sent']==len(payload)<=32_000_000 and record['request']==sha(payload),'Input binding '+stage)
    require(record['received']<=64_000_000 and record['response']==sha(encode(output)),'Output binding '+stage)
    require(record['net']==['lo'] and record['uid']==65534 and record['cpu_limit']=='100000 100000','Isolation')
    require(0<record['cpu']<=120_000_000 and record['memory']==384*1024**2,'CPU or memory limit')
    require(0<record['peak_kib']<=384*1024,'Memory use')


def confirm_files(letter,work,regenerate):
    folder=HERE/letter
    manifest=read(folder/'manifest.json',MANIFESTS[letter])
    for name,h in manifest['files'].items():
        require(Path(name).name==name and sha((folder/name).read_bytes())==h,'Changed exam file '+name)
    name='commitment'+('' if letter=='A' else '-'+letter)+'.json'
    require((work/name).read_bytes()==(folder/'manifest.json').read_bytes(),'Wrong registered manifest')
    if regenerate:
        with tempfile.TemporaryDirectory() as temp:
            subprocess.run([sys.executable,'-IB',str(folder/'author.py'),'--entropy',str(folder/'entropy.hex'),
                            '--groups','64','--out',temp],check=True,stdout=subprocess.DEVNULL)
            for name in ('input.json','keys.json'):
                require((Path(temp)/name).read_bytes()==(folder/name).read_bytes(),'Regeneration')
        subprocess.run([sys.executable,'-IB',str(folder/'validate.py'),str(folder),'--groups','64'],check=True)
    return manifest


def verify(letter,folder,manifest,configure,judge):
    root=HERE/letter
    groups=read(root/'input.json')
    identities=[dict(domain=g['domain'],group=g['group']) for g in groups]
    require(identities==[dict(domain=d,group=i) for d in ('D21','D04','D17') for i in range(64)],'Coverage')
    start=read(folder/'start.json')
    require(start['draw']==manifest['files']['input.json'] and start['image']==IMAGE,'Raw input or image')
    require(start['kernel']==KERNEL and tuple(start['arms'])==ARMS,'Worker identities')
    log=read(folder/'ledger.json')
    seal=read(folder/'seal.json')
    require(set(log)==set(ARMS)|{'shared'} and len(log['shared'])==1,'Unexpected invocation')
    require(set(seal['arms'])==set(ARMS) and seal['decisions']==DECISIONS[letter],'Unexpected decision seal')
    decisions=read(folder/'decisions.json',DECISIONS[letter])
    for identity,r in zip(identities,decisions,strict=True):
        require(r==dict(identity,arms=r['arms']) and set(r['arms'])==set(ARMS),'Arm identity')
    history=read(folder/'training.zlib',seal['training'])
    meter(log['shared'][0],'prepare',[g['sources'] for g in groups],history)
    parents=read(folder/'parents.json')
    for identity,h,p in zip(identities,history,parents,strict=True):
        require(len(h['support'])==3 and p==dict(identity,programs=[s['program'] for s in h['support']]),'Parents')
        for s in h['support']:
            require(s['proposals']==len(s['trace'])==540 and s['exact']==1,'Source search')
            require(s['checks']==sum(len(row[1]) for row in s['trace'])<=540*32,'Source checks')
    matrices=[]
    for g in groups:
        m=[[judge.evaluate(w,p)[0] for p in g['plans']] for w in g['worlds']]
        require(len(m)==2 and all(len(row)==2 and row[i]<row[1-i] for i,row in enumerate(m)),'Plan cost')
        matrices.append(m)
    counters=Counter()
    cpu={}
    for arm in ARMS:
        fit_meter,apply_meter=log[arm]
        cpu[arm]=log['shared'][0]['cpu']+fit_meter['cpu']+apply_meter['cpu']
        fits=read(folder/(arm+'-fit.zlib'),seal['arms'][arm]['fit'])
        fit_jobs=[dict(rows=g['target'],spec=configure(arm,h)) for g,h in zip(groups,history,strict=True)]
        meter(fit_meter,'fit',fit_jobs,fits)
        jobs=[]
        for g,f,m in zip(groups,fits,matrices,strict=True):
            if 'evidence' in f:
                record=f['evidence']['fit']
                require(record['proposals']==len(record['trace'])<=18,'Proposal count')
                require(record['checks']==sum(len(v[1]) for v in record['trace'])<=18*32,'Target checks')
                if arm in ('full','restored','withheld'):
                    require(record['exact']==1,'Unsupported fitted rule')
            policy=dict(program=f['program'])
            examples=[]
            if 'distance' in f.get('spec',{}):
                policy['distance']=f['spec']['distance']
                examples=g['target']
            jobs.append(dict(policy=policy,losses=m,tests=g['tests'],probe=g['probe'],
                             rows=examples,budget=int(arm!='withheld')))
        runs=read(folder/(arm+'-apply.zlib'),seal['arms'][arm]['application'])
        meter(apply_meter,'apply',jobs,runs)
        for result,fitted,submitted in zip(runs,fits,decisions,strict=True):
            decision=submitted['arms'][arm]
            require(decision==result['decision'] and decision['program']==fitted['program'],'Decision binding')
            require(len(result['traces'])<=13 and len(result['predictions'])==13,'Final evaluations')
            require(all(0<t['steps']<=225 for t in result['traces']),'Steps')
            for i,b,actions,calls in zip(range(2),result['branches'],decision['actions'],decision['calls'],strict=True):
                require(type(calls) is int and 0<=calls<=int(arm!='withheld') and calls==b['calls'],'Calls')
                require(len(actions)==12 and all(type(k) is int and k in (0,1) for k in actions),'Incomplete decision')
                require(len(b.get('history',[]))==calls,'Missing observation')
                if calls:
                    step=b['history'][0]
                    require(step['observed']==i and step['question']['authorized_by']==b['seal'],'Calibration')
                counters[arm]+=calls
    # The answer bits enter this audit only after all worker envelopes have been matched.
    keys=read(root/'keys.json')
    errors=Counter()
    for key,identity,record in zip(keys,identities,decisions,strict=True):
        require((key['domain'],key['group'])==(identity['domain'],identity['group']),'Key identity')
        for arm,d in record['arms'].items():
            for bit,actions in enumerate(d['actions']):
                for j,a in enumerate(actions):
                    actual=key['tests'][j//2]^(j%2)^key['probe']^bit
                    errors[arm]+=int(actual!=a)
    return dict(worker_count=sum(map(len,log.values())),diagnostic_calls=dict(counters),
                attributed_cpu_us=cpu,errors=dict(errors),decision_seal=seal['decisions'])


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workspace',type=Path,default=HERE.parents[2],help='Frozen 07_Workspace')
    p.add_argument('--results',type=Path,default=HERE.parent/'results')
    p.add_argument('--regenerate',action='store_true',help='Regenerate and independently check all three draws')
    p.add_argument('--report',type=Path,help='New output file for custody statistics')
    args=p.parse_args()
    work=args.workspace.resolve()/'verification/p4'
    for name,h in {
        'trial.py':'e9ed25844cef49c912fa6e1dc314f3c85e7dbb978aa6d5422550f5606e44aff0',
        'isolated.py':'f587a58ecc1aa2d4e68a7d16e60acfd5d03763b2c51252d32b7ec8666adfce27',
        'arms.py':'04e9ce15944466383aee8036e8281bce6607eca50ccac89830acefdea6ac44db',
    }.items():
        require(sha((work/name).read_bytes())==h,'Changed controller '+name)
    manifests={k:confirm_files(k,work,args.regenerate) for k in 'ABC'}
    sys.path.insert(0,str(work))
    import isolated,arms
    require(sha((isolated.source()+isolated.ENTRY).encode())==KERNEL and isolated.IMAGE==IMAGE,'Kernel digest')
    sys.path.insert(0,str(HERE/'A'))
    import service_judge
    report={k:verify(k,args.results/k,manifests[k],arms.configure,service_judge) for k in 'ABC'}
    registered=HERE/'custody-summary.json'
    if registered.is_file():
        require(read(registered)==report,'Custody summary changed')
    if args.report:
        with args.report.open('xb') as f:
            f.write((json.dumps(report,sort_keys=True,indent=2)+'\n').encode())
    print('Verified',sum(d['worker_count'] for d in report.values()),'worker envelopes across A, B and C.')
    print('Full-arm errors',sum(d['errors']['full'] for d in report.values()))


if __name__=='__main__':
    main()
