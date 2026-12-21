"""Independent reviewer replay of the separate local capacity experiment."""
from pathlib import Path
import hashlib
import sys
import json
import numpy as np
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HOME=Path(__file__).resolve().parent
C_KEY='f70c47d7ce38aa00e50ebe76d903ade17a5f408e155d1fbb4feb0977441e9927'
D_KEY='a724560f899b1d90af472c722633b157030dfb23c97bf3f1bf2855cbf9d66e1b'
STAGES=('initial','change')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def signed(folder,key):
    raw=(folder/'manifest.json').read_bytes()
    pk=bytes.fromhex((folder/'public.hex').read_text(encoding='ascii'))
    assert hashlib.sha256(pk).hexdigest()==key
    sig=bytes.fromhex((folder/'signature.hex').read_text(encoding='ascii'))
    Ed25519PublicKey.from_public_bytes(pk).verify(sig,raw)
    tracked={p.relative_to(folder).as_posix():sha(p) for p in folder.rglob('*')
             if p.is_file() and p.relative_to(folder).as_posix() not in ('manifest.json','signature.hex')}
    assert json.loads(raw)=={'sha256':tracked}
    return sha(folder/'manifest.json')

def check_limits(init,change,trace,truth):
    """Infer chunk sizes and totals from the logged traversal and clause supports."""
    import frontier
    d=init['domains']
    lines=init['goal'].splitlines()+(change['goal'].splitlines() if change else [])
    rel=[]
    used=set()
    source=objective=stored=0
    for line in lines:
        kind,names,values=frontier.local(d,line)
        source+=values.size
        if kind in ['Maximize','Minimize']:
            objective+=1
            stored+=values.size
        else:
            ok=values!=0 if kind=='Require' else values==0
            if not np.all(ok):
                rows=int(np.count_nonzero(ok))
                rel.append((set(names),rows))
                stored+=max(1,rows*len(names))
                used.update(names)
    for name in d:
        if name not in used:
            rel.append(({name},len(d[name])))
            stored+=len(d[name])
    assert source==trace['source_entries']<=3_200_000 and stored<=3_200_000
    steps=iter(trace['steps'])
    probes=materialized=total=peak_rows=peak_entries=0
    def descend(names,rows,left):
        nonlocal probes,materialized,total,peak_rows,peak_entries
        if not left:
            assert names==set(d)
            total+=rows
            return
        step=next(steps)
        k=step['relation']
        assert k in left
        probes+=sum(rows+rel[i][1] for i in left)
        expanded=names|rel[k][0]
        columns=len(expanded)
        assert columns==step['fields']
        nr=step['rows']
        assert 0<=nr<=rows*rel[k][1]
        materialized+=nr
        limit=min(1_600_000,3_200_000//max(1,columns))
        for start in range(0,nr,limit):
            n=min(limit,nr-start)
            peak_rows=max(peak_rows,n)
            peak_entries=max(peak_entries,n*columns)
            descend(expanded,n,left-{k})
    descend(set(),1,set(range(len(rel))))
    assert next(steps,None) is None and total==truth['feasible']
    assert probes==trace['probed']<=12_000_000
    assert materialized==trace['materialized']<=12_000_000
    assert total*objective<=12_000_000 and peak_rows<=1_600_000 and peak_entries<=3_200_000
    return dict(feasible=total,source_entries=source,probes=probes,materialized=materialized,
                objective_terms=total*objective,peak_chunk_rows=peak_rows,peak_chunk_indices=peak_entries)

def audit(home,runs):
    sys.path.insert(0,str(home/'commitment'))
    sys.path.insert(0,str(home))
    import examine, followup, frontier, cross, generate, author
    read=examine.read
    ours=home/'anonymous-lock'
    peer=home/'peer-lock'
    assert signed(home/'commitment',C_KEY)=='0fc2a1ce1ff9ea2bfed273ee40fdd68f570926e48204c2c2eaf815e660e3266a'
    assert signed(home/'registration',C_KEY)=='52a852712259cef0d60b93e8d426380e47d270d10db3baae54a08e1691d75a08'
    assert signed(ours,C_KEY)=='d9fefbe482e4b5e7694fa21456592b2cfc121fdcc679b873a1cb479d13d6932d'
    assert signed(peer,D_KEY)=='2e877a673370278cff06d72cac435a30da595e91b28a9e08a58cb609796d338b'
    triples=read(ours/'references.json')
    assert triples==read(peer/'references.json') and len(triples)==30
    assert read(ours/'inputs.json')['grader_sha256']==sha(home/'commitment'/'examine.py')
    for name,digest in read(ours/'inputs.json')['sources'].items():
        assert sha(home/name)==digest
    expected_c=generate.build()
    measures={}
    gains=[]
    lost=[]
    errors=[]
    fallback={}
    kept=0
    reused={}
    for tag in 'ABCD':
        print('Verifying',tag,flush=True)
        path=runs/('retry'+tag)
        packet=home/'submissions'/tag
        for name in ['answers.json','seal.json']:
            assert sha(path/name)==sha(packet/name)
        seal=read(packet/'seal.json')
        assert {name:sha(path/name) for name in ['answers.json','labels.json','initial.json','change.json','results.json']}==seal['sha256']
        if tag in 'AB':
            for stage in STAGES:
                assert sha(path/(stage+'.json'))==sha(runs/tag/(stage+'.json'))
        elif tag=='C':
            for i,stage in enumerate(STAGES):
                assert author.render(expected_c[i])==(path/(stage+'.json')).read_bytes()==(home/'commitment'/(stage+'.json')).read_bytes()
        else:
            for stage in STAGES:
                assert (home/'crosscheck'/(stage+'.json')).read_bytes()+b'\n'==(path/(stage+'.json')).read_bytes()
        a,b=read(path/'initial.json'),read(path/'change.json')
        truth=followup.reference(tag,a,b)
        if tag in 'CD':
            assert truth==read(home/('commitment' if tag=='C' else 'crosscheck')/'reference.json')
        if tag in 'AC':
            routes=frontier.ROUTES+['a h b i c j d k e l f m g n']
        else:
            routes=cross.routes+[' '.join(f'y{x}' for x in range(1,13))]
        for i,(q,upd) in enumerate(zip(a,b)):
            ident=f'{tag}{i+1:02d}'
            for stage,delta in [('initial',None),('change',upd)]:
                ans=truth[ident][stage]
                assert triples[ident][stage]==[ans[k] for k in ['feasible','best','optimal']]
                assert list(frontier.count(q,delta,routes[i]))==triples[ident][stage]
        inputs=read(packet/'answers.json')
        blind=examine.grade(a,b,truth,inputs,tag)
        assert examine.render(blind)==(home/'blind'/(tag+'.json')).read_bytes()==(ours/(tag+'.json')).read_bytes()
        other=read(peer/(tag+'.json'))
        labels=read(path/'labels.json')
        assert sorted(labels.values())==['adaptive','dense'] and set(labels)==set(blind)==set(other)
        outcomes=read(path/'results.json')
        assert set(outcomes)==set(labels.values())
        score={}
        for slot,arm in labels.items():
            score[arm]=blind[slot]
            assert set(blind[slot])==set(other[slot])==set(truth)
            for ident,row in blind[slot].items():
                for field in ['initial','change','pass']:
                    assert row[field] is other[slot][ident][field]
                for stage in STAGES:
                    case=outcomes[arm][stage][ident]
                    assert examine.render(inputs[slot][stage][ident])==examine.render(case['answer'])
                    if case['answer'] is not None and not row[stage]:
                        errors.append([arm,stage,ident])
        reused[tag]={stage:0 for stage in STAGES}
        for stage in STAGES:
            if tag in 'AB':
                original=read(runs/tag/(stage+'_outputs.json'))['outputs']['reuse']['delivery']
                assert examine.render(original)==examine.render({k:v['answer'] for k,v in outcomes['dense'][stage].items()})
            for i,ident in enumerate(truth):
                old=outcomes['dense'][stage][ident]
                new=outcomes['adaptive'][stage][ident]
                if old['answer'] is not None:
                    assert new['trace']['strategy']=='dense'
                    assert {k:v for k,v in new['trace'].items() if k!='strategy'}==old['trace']
                    assert examine.render(new['answer'])==examine.render(old['answer'])
                    assert score['dense'][ident][stage] and score['adaptive'][ident][stage]
                    kept+=1
                    reused[tag][stage]+=new['trace']['reused']
                else:
                    assert old['trace']['strategy']=='capacity' and not score['dense'][ident][stage]
                    assert new['trace']['strategy']=='sparse'
                    fallback[ident+'_'+stage]=check_limits(a[i],b[i] if stage=='change' else None,new['trace'],truth[ident][stage])
        for ident in truth:
            group='regression' if tag in 'AB' else 'stress' if ident.endswith('08') else 'variant'
            count=measures.setdefault(group,{'dense':0,'adaptive':0,'total':0})
            count['total']+=1
            for arm in score:
                count[arm]+=score[arm][ident]['pass']
            if score['dense'][ident]['pass']!=score['adaptive'][ident]['pass']:
                (gains if score['adaptive'][ident]['pass'] else lost).append(ident)
    retain='A06' in gains and any(x[0] in 'CD' and not x.endswith('08') for x in gains) and not lost and not errors
    return dict(groups=measures,gains=gains,losses=lost,errors=errors,sparse=fallback,identical_dense_stages=kept,
                reused_dense_cells=reused,accepted=retain)

if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Use Python without -O')
    if len(sys.argv) not in (2,3) or sys.argv[1]!=C_KEY:
        raise SystemExit('Usage: python -B replay.py EXPECTED_RAW_PUBLIC_KEY_SHA256 [RUNS_DIRECTORY]')
    print('Transfer signature and manifest',signed(HOME,sys.argv[1]))
    runs=Path(sys.argv[2]) if len(sys.argv)==3 else HOME.parents[1]/'runs'
    result=audit(HOME,runs)
    assert result==json.loads((HOME/'measurements.json').read_bytes())
    print('Verified 120 stage judgments, 60 independent reference triples, sparse limits and dense preservation.')
    print('Optional capacity fallback accepted:',result['accepted'])
