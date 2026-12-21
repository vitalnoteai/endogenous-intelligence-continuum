"""Check the Alpha key with a different enumeration order and exercise scoring."""
import copy
import json
from pathlib import Path
import examine

def check(initial,changes,truth):
    distinct=0
    for i,(a,b) in enumerate(zip(initial,changes),1):
        key=f'A{i:02d}'
        for stage,change in [('initial',None),('change',b)]:
            gold=truth[key][stage]
            assert examine.audit(a,change,gold,gold)[0]
            rev=copy.deepcopy(a)
            rev['domains']={x:xs[::-1] for x,xs in a['domains'].items()}
            second=examine.solve(rev,change)
            assert examine.audit(a,change,second,gold)[0]
            if gold['optimal']>1:
                assert second['choice']!=gold['choice']
                distinct+=1
            assert gold['feasible']>0
            fake=dict(gold)
            fake['choice']=dict(gold['choice'])
            x=next(iter(fake['choice']))
            fake['choice'][x]=False
            cases=[None,[],{},dict(gold,other=1),dict(gold,best=True),dict(gold,optimal=True),
                   dict(gold,choice=None),dict(gold,choice={}),dict(gold,best=str(gold['best'])),
                   dict(gold,feasible=float(gold['feasible'])),dict(gold,optimal=gold['optimal']+1),fake]
            assert not any(examine.audit(a,change,z,gold)[0] for z in cases)
        before,after=truth[key]['initial'],truth[key]['change']
        assert 0<after['feasible']<before['feasible']
        assert not examine.audit(a,b,dict(after,choice=before['choice']),after)[0]
    assert distinct>=1
    print('Verified alternative witnesses on',distinct,'tied stages and rejected all malformed submissions.')

if __name__=='__main__':
    here=Path(__file__).resolve().parent
    check(*(examine.read(here/name) for name in ['initial.json','change.json','reference.json']))
