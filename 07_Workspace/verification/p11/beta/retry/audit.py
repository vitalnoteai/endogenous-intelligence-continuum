"""Independent receipt audit. This script never samples tasks or calls the candidate."""
import argparse
import hashlib
import json
from itertools import combinations
from pathlib import Path
import subprocess

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE=Path(__file__).resolve().parent
G='dd516db08ce9aa8e18fdbeaaea37ad024b1f8ecb'
C='86ee4f0ce504191b858aeaac1859e73549592b24'
P='07_Workspace/verification/p11/'
B='07_Workspace/bridge/continuum/self_repair/'
KEYS={
    'alpha':('registration/public.hex','7e764444ccecbb44d7c7ccb431467d6b717d817314f0857a77213fb00525a701','signature.hex'),
    'beta':('beta.pub','3884d375e430eb10abf0b7c4d0fef8231cd206fdd4e1e82bc4c27f41e64914ee','manifest.sig')}


def require(ok,message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(obj):
    return sha(json.dumps(obj,sort_keys=True,separators=(',',':')).encode())


def read(path):
    return json.loads(path.read_bytes())


def verify(folder,key,sig):
    data=(folder/'manifest.json').read_bytes()
    Ed25519PublicKey.from_public_bytes(key).verify(bytes.fromhex((folder/sig).read_text('ascii')),data)
    actual={p.relative_to(folder).as_posix():sha(p.read_bytes()) for p in folder.rglob('*') if p.is_file()
            and p not in (folder/'manifest.json',folder/sig) and '__pycache__' not in p.parts}
    require(actual==json.loads(data)['sha256'],'review files changed')
    return sha(data)


def history(p11):
    root=p11.parents[2]
    def git(*args):
        return subprocess.check_output(['git','-C',str(root),*args])
    hashes={}
    freezes={}
    for rev,missing in [(G,'guard_result.json'),(C,'agreement_result.json')]:
        line=git('show','-s','--format=%H %P %T %G?',rev).decode('ascii').strip().split()
        require(line[0]==rev and line[-1]=='N','changed Git signature status')
        if rev==C:require(line[1]==G,'different ancestry')
        require(not git('ls-tree',rev,'--',P+missing),'outcome already present at freeze')
        freezes[rev]=dict(parent=line[1],tree=line[2],signature=line[-1],absent=missing)
        shared=[B+n+'.py' for n in ('subgoals','language','practice','search','revision','guard')]
        shared+=[P+n for n in ('subgoals.json','validation.json','guard.py','guard_proposal.json',
                               'guard_seed.json','GUARD.md','recovery.py')]
        if rev==C:
            shared+=[B+'consensus.py']+[P+n for n in ('consensus.py','agreement_seed.json',
                                             'agreement_proposal.json','AGREEMENT.md','guard_result.json')]
        for name in shared:
            blob=git('show',rev+':'+name)
            require((root/name).read_bytes()==blob,'source or receipt changed '+name)
            hashes[name]=sha(blob)
    hashes[P+'agreement_result.json']=sha((p11/'agreement_result.json').read_bytes())
    previous={}
    for name,(source,pinned,sig) in KEYS.items():
        p=p11/name/'registration0'/source
        key=bytes.fromhex(p.read_text('ascii'))
        require(sha(key)==pinned,'reviewer identity')
        for stage in ('review','followup'):
            folder=p11/name/stage
            signature=verify(folder,key,sig)
            require(signature==sha(git('show',C+':'+P+name+'/'+stage+'/manifest.json')),'unbound review')
            previous[name+'/'+stage]=signature
    return dict(freezes=freezes,sha256=hashes,earlier_signatures=previous)


def solved(row,n):
    x=row['cases']
    require(len(x)==n and all(type(i)==int and i in (0,1) for i in x),'case vector')
    values={j for j,i in enumerate(x) if i}
    require(len(values)==row.get('passed',row.get('solved')),'count')
    return values


def inspect_results(p11):
    def get(name):
        return read(p11/(name+'.json'))
    retired=get('validation')
    gd,gtest,gs=get('guard_proposal'),get('guard_result'),get('guard_seed')
    cd,ctest,cs=get('agreement_proposal'),get('agreement_result'),get('agreement_seed')
    require(gs['count']==128 and cs['count']==192 and gs['seed']==gtest['seed'] and cs['seed']==ctest['seed']
            and gs['seed']!=cs['seed'],'seed mismatch')
    require(gd['corpus']==retired['data'] and cd['development']==gtest['corpus'] and
            len({gd['corpus'],gtest['corpus'],ctest['corpus']})==3,'retirement boundary')
    rows=gd['strategies']
    require(rows[0]['cases']==retired['arms']['breadth']['cases'],'retired controls')
    for r in rows:solved(r,96)
    choice=min(rows,key=lambda t:(-t['passed'],t['wrong_retries'],t['visits']))
    plan=[gd['first'],choice['extra']]
    require(gd['schedule']==plan and digest(plan)==gd['decision']==gtest['decision'],'guard choice')
    initial,control,proposal=gtest['strategies']
    base,other,chosen=[solved(r,128) for r in gtest['strategies']]
    absent=set(gtest['unresolved'])
    wrong=set(gtest['misleading'])
    require(len(base)+len(wrong)+len(absent)==128 and base|wrong|absent==set(range(128)),'guard partition')
    require(initial['extra'] is None and control['extra']==['closeness'] and proposal['extra']==plan[1]
            and gtest['first']==plan[0],'retry identities')
    for row,a in [(control,other),(proposal,chosen)]:
        require(row['retries']==len(absent) and a-base<=absent and base<=a,'inappropriate retry')
    wins=len(chosen)>max(len(base),len(other)) and base<=chosen
    accepted=wins and proposal['wrong_retries']<=control['wrong_retries']
    require(gtest['retained'] is accepted and gtest['rollback']==plan[:1] and
            gtest['active']==(plan if accepted else plan[:1]),'guard gate')
    candidates=cd['candidates']
    expected={(idx,q,d) for k in [2,3] for idx in combinations(range(len(cd['options'])),k)
              for q in range(2,k+1) for d in [1,2]}
    require(len(candidates)==len(expected) and
            {(tuple(t['indices']),t['quorum'],t['distinct']) for t in candidates}==expected,'voting options')
    best=min(candidates,key=lambda t:(t['new_errors']-t['gains'],t['new_errors'],t['visits']))
    policy=dict(first=gd['first'],retry=[cd['options'][i] for i in best['indices']],
                quorum=best['quorum'],distinct=best['distinct'])
    require(cd['policy']==policy and digest(policy)==cd['decision']==ctest['decision'],'vote choice')
    a,b,c=[ctest[k] for k in ('initial','plurality','consensus')]
    plain,vote,safe=[solved(r,192) for r in (a,b,c)]
    require(b['indices']==c['indices']==list(range(len(policy['retry']))) and b['visits']==c['visits']
            and (b['quorum'],b['distinct'])==(1,1) and
            (c['quorum'],c['distinct'])==(policy['quorum'],policy['distinct']),'equal work')
    for row,s in [(b,vote),(c,safe)]:
        require(plain<=s and len(s-plain)==row['gains'] and
                row['gains']+row['new_errors']+row['withheld']==a['withheld'],'agreement accounting')
    trust=(c['gains']>c['new_errors'] and c['new_errors']<b['new_errors'] and
           c['gains']-c['new_errors']>b['gains']-b['new_errors'] and plain<=safe)
    rollback=dict(policy,retry=[])
    require(ctest['retained'] is trust and ctest['rollback']==rollback and
            ctest['active']==(policy if trust else rollback),'agreement gate')
    return dict(guard=dict(retain=accepted,base=len(base),misleading=len(wrong),unanswered=len(absent),
                           recovered=sorted(chosen-base),new_errors=proposal['wrong_retries'],
                           control_errors=control['wrong_retries'],vs_control_lost=sorted(other-chosen),
                           vs_control_gained=sorted(chosen-other)),
                consensus=dict(retain=trust,original=len(plain),original_errors=192-len(plain)-a['withheld'],
                               recovered=sorted(safe-plain),new_errors=c['new_errors'],withheld=c['withheld'],
                               plurality_only=sorted(vote-safe),plurality_new_errors=b['new_errors'],
                               vote_work=c['visits'],initial_work=a['visits']))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--p11',type=Path,default=HERE.parent.parent)
    ap.add_argument('--initialize',action='store_true')
    args=ap.parse_args()
    p11=args.p11.resolve()
    doc=dict(history=history(p11),comparison=inspect_results(p11))
    archive=HERE/'evidence.json'
    if args.initialize:
        with archive.open('xb') as f:
            f.write((json.dumps(doc,sort_keys=True,indent=2)+'\n').encode())
    else:
        key=bytes.fromhex((p11/'beta'/'registration0'/'beta.pub').read_text('ascii'))
        print('Signed review',verify(HERE,key,'manifest.sig'))
    require(read(archive)==doc,'evidence changed')
    print(json.dumps(doc['comparison'],indent=2))
