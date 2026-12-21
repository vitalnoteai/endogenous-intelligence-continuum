"""Verify the published run logs, labels, clocks and agreement with Alpha's signed anonymous review."""
from pathlib import Path
from datetime import datetime
import hashlib, json, sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'sealed'/'code'))
import grade
def load(p,n):return grade.decode((p/(n+'.json')).read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def inspect(runs):
    alpha=base/'alpha_lock'
    assert sha(alpha/'manifest.json')=='805daa02c3619b0f4d45deff84d2135689638fe09b2ab84821b3bc4c23cf0917'
    pk=bytes.fromhex((alpha/'public.hex').read_text())
    assert hashlib.sha256(pk).hexdigest()=='f70c47d7ce38aa00e50ebe76d903ade17a5f408e155d1fbb4feb0977441e9927'
    Ed25519PublicKey.from_public_bytes(pk).verify(bytes.fromhex((alpha/'signature.hex').read_text()),(alpha/'manifest.json').read_bytes())
    for f,h in load(alpha,'manifest')['sha256'].items():assert sha(alpha/f)==h
    assert load(base/'blind','references')==load(alpha,'stage-triples')
    out={}
    local=['listed','minfill','learned','reuse']
    for s,sub in [('A','cross'),('B','sealed')]:
        path=runs/s
        for stage in ['initial_seal','change_seal','seal']:
            for f,h in load(path,stage)['sha256'].items():assert sha(path/f)==h
        for name in ['answers.json','seal.json']:
            assert sha(base/'submissions'/s/name)==sha(path/name)
        for name in ['initial.json','change.json']:
            assert (base/sub/name).read_bytes()+(b'\n' if s=='B' else b'')==(path/name).read_bytes()
        settings=load(path,'settings')
        assert settings['revision']=='0d3e50df74904a4a9baaf1e9c13414ba6ee86901'
        assert settings['tag']==s and settings['cap']==360
        assert settings['models']==['gpt-6.3-astra','gpt-6.2-astra']
        assert settings['policy']==sha(runs.parent/'validate.json')
        labels=load(path,'labels')
        assert sorted(labels.values())==sorted(local+['first','second','panel'])
        truth=load(base/'blind',s);other=load(alpha/'blind',s)
        answers=load(path,'answers')
        assert truth.keys()==other.keys()==labels.keys()==answers.keys()
        rows={};raw={}
        prev=datetime.fromisoformat(settings['started'])
        for stage in ['initial','change']:
            clock=load(path,stage+'_outputs')
            end=datetime.fromisoformat(load(path,stage+'_seal')['utc'])
            start=datetime.fromisoformat(clock['utc'])
            assert prev<=start<end and abs((end-start).total_seconds()-clock['seconds'])<1
            prev=end
            raw[stage]=data=clock['outputs']
            assert set(data)==set(labels.values())
            assert data['panel']['start']>=max(data[m]['end'] for m in ('first','second'))
            assert all(data[a]['end']<=data[b]['start'] for a,b in zip(local,local[1:]))
            for slot,m in labels.items():
                info=data[m];claim=info['delivery']
                assert 0<=info['start']<=info['end']<=clock['seconds']<=360
                assert answers[slot][stage]==claim
                assert claim.keys()==truth[slot].keys()==other[slot].keys()
                for k,g in truth[slot].items():
                    assert g[stage]==other[slot][k][stage] and g['pass']==other[slot][k]['pass']
                    assert g['pass']==(g['initial'] and g['change'])
                row=rows.setdefault(m,{'passes':sorted(k for k,x in truth[slot].items() if x['pass'])})
                row[stage]={'started':info['start'],'finished':info['end'],'failures':sorted(k for k,x in truth[slot].items() if not x[stage])}
                if m in local:
                    for k,d in info['details'].items():
                        if claim[k] is None:assert d['status']=='capacity'
                        else:
                            p=d['plan']
                            assert p['peak']<=1600000 and p['stored']<=3200000 and p['cells']<=12000000
                            assert d['computed']+d['reused']==p['cells']
                            if m!='reuse' or stage=='initial':assert d['reused']==0
                    for k in ['computed','reused','evaluated_clauses','reused_tables']:
                        row[stage][k]=sum(q.get(k,0) for q in info['details'].values())
                else:
                    d=info['session']
                    assert d['status']=='returned'
                    assert d['model']==settings['models'][int(m=='second')]
                    assert d['role']==('panel' if m=='panel' else 'direct')
                    assert grade.decode(d['raw'])==d['response']==claim
                    row[stage]['model_requested']=d['model']
                    row[stage]['usage']=d['usage']
        assert prev<=datetime.fromisoformat(load(path,'seal')['utc'])
        out[s]=rows
    return out
