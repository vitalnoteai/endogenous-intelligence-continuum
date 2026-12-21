"""Verify Beta's sealed decisions, cross-review and recorded capacity evidence. No model or entrant runs."""
from pathlib import Path
import sys, json, hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'sealed'/'code'))
pk_beta='a724560f899b1d90af472c722633b157030dfb23c97bf3f1bf2855cbf9d66e1b'
pk_alpha='f70c47d7ce38aa00e50ebe76d903ade17a5f408e155d1fbb4feb0977441e9927'
freeze='9176dd824da6a38d208e4c721163331904a7c19c'
def sha(b):return hashlib.sha256(b).hexdigest()
def check(path,h=None,key=pk_beta):
    pk=bytes.fromhex((path/'public.hex').read_text())
    assert sha(pk)==key
    m=(path/'manifest.json').read_bytes()
    if h:assert sha(m)==h
    Ed25519PublicKey.from_public_bytes(pk).verify(bytes.fromhex((path/'signature.hex').read_text()),m)
    for f,v in json.loads(m)['sha256'].items():
        assert (path/f).resolve().is_relative_to(path) and sha((path/f).read_bytes())==v
def load(path,n):
    import grade
    return grade.decode((path/(n+'.json')).read_bytes())
def inspect(runs):
    import audit
    summary={};locked=base/'blind'
    refs=load(locked,'references')
    assert refs==load(base/'alpha_lock','references')
    for s in 'ABCD':
        external=runs/('retry'+s)
        local=base/'submissions'/s
        expected=load(local,'seal')['sha256']
        for f,v in expected.items():assert sha((external/f).read_bytes())==v
        for f in ['answers.json','seal.json']:assert (external/f).read_bytes()==(local/f).read_bytes()
        src=base/'inputs'/s
        for f in ['initial','change']:
            assert load(external,f)==load(src,f)
            if s=='D':assert load(src,f)==load(base/'sealed',f)
        answers=load(local,'answers');roles=load(external,'labels')
        grades=load(locked,s);other=load(base/'alpha_lock',s)
        assert sorted(roles.values())==['adaptive','dense'] and answers.keys()==roles.keys()==grades.keys()==other.keys()
        raw=load(external,'results')
        assert set(raw)==set(roles.values())
        byrole={role:grades[slot] for slot,role in roles.items()}
        projects={s+'%02d'%i for i in range(1,8 if s in 'AB' else 9)}
        for slot,role in roles.items():
            assert set(grades[slot])==projects==set(other[slot])
            for stage in ['initial','change']:
                assert set(answers[slot][stage])==projects==set(raw[role][stage])
                for k in sorted(projects):
                    assert json.dumps(raw[role][stage][k]['answer'],sort_keys=True)==json.dumps(answers[slot][stage][k],sort_keys=True)
                    assert grades[slot][k][stage]==other[slot][k][stage]
                    assert grades[slot][k]['pass']==other[slot][k]['pass']==(grades[slot][k]['initial'] and grades[slot][k]['change'])
        for k in sorted(projects):
            item={'dense':byrole['dense'][k]['pass'],'adaptive':byrole['adaptive'][k]['pass']}
            for stage in ['initial','change']:
                dense=raw['dense'][stage][k];adaptive=raw['adaptive'][stage][k]
                if s in 'AB':
                    prior=load(runs/s,stage+'_outputs')['outputs']['reuse']
                    assert dense['answer']==prior['delivery'][k]
                assert byrole['adaptive'][k][stage] is True
                trace=adaptive['trace']
                if byrole['dense'][k][stage]:
                    assert dense['answer']==adaptive['answer']
                    assert dense['trace']|{'strategy':'dense'}==trace
                    assert trace['computed']+trace['reused']==trace['plan']['cells']
                    item[stage]={v:trace[v] for v in ['strategy','computed','reused','reused_tables','evaluated_clauses']}
                else:
                    assert dense['answer'] is None and dense['trace']['strategy']=='capacity'
                    assert trace['strategy']=='sparse'
                    assert trace['materialized']==sum(e['rows'] for e in trace['steps'])<=12000000
                    assert trace['probed']<=12000000 and trace['source_entries']<=3200000
                    i=int(k[1:])-1
                    d=audit.read(load(src,'initial')[i],load(src,'change')[i] if stage=='change' else None)
                    assert trace['source_entries']==sum(t[3].size for t in d[1])
                    evaluations=refs[k][stage][0]*sum(t[1].endswith('imize') for t in d[1])
                    assert evaluations<=12000000
                    item[stage]={v:trace[v] for v in ['strategy','probed','materialized','source_entries']}
                    item[stage]['objective_evaluations']=evaluations
                    item[stage]['streamed_steps']=sum(x['rows']>min(1600000,3200000//max(1,x['fields'])) for x in trace['steps'])
            summary[k]=item
    assert len(summary)==30
    assert {k for k,v in summary.items() if not v['dense']}=={'A06','C06','C08','D08'}
    assert all(v['adaptive'] for v in summary.values())
    return summary
def replay():
    assert __debug__
    check(base)
    check(base/'sealed','cf9a9a38cbad86e3cb968c8859a865ae1845f4de3725ba023801d07b69ac52f2')
    check(base/'blind','2e877a673370278cff06d72cac435a30da595e91b28a9e08a58cb609796d338b')
    check(base/'alpha_lock','d9fefbe482e4b5e7694fa21456592b2cfc121fdcc679b873a1cb479d13d6932d',pk_alpha)
    import audit,blind,draw,cross_check
    runs=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base.parents[1]/'runs'
    assert inspect(runs)==load(base,'audit')
    folder=base/'sealed'
    seed=load(folder/'evidence','seed')
    assert seed['freeze']==freeze
    b=hashlib.sha256(bytes.fromhex(seed['nonce_hex'])+freeze.encode('ascii')+b'D').digest()
    assert b.hex()==seed['seed_hex'] and sha(b)==seed['seed_sha256_raw']
    for name,data in zip(['initial','change','orders'],draw.draw(b)):
        assert draw.encode(data)==(folder/(name+'.json')).read_bytes()
    assert audit.run(folder)==load(folder/'evidence','truth')
    assert blind.check(folder)==load(folder/'evidence','pilot')['pilot']
    cross_check.validate()
    for s in 'ABCD':
        grades=blind.score(base/'inputs'/s,(base/'submissions'/s/'answers.json').read_bytes(),s)
        assert grades==load(base/'blind',s)
    print('All transfer scores and recovery checks reproduced.')
if __name__=='__main__':replay()
