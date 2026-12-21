"""Replay Beta's blind decisions, before seeing labels. Inputs must already flag missed deadlines with missing/null answers."""
import sys, json
from pathlib import Path
import grade
import audit

def score(root,raw,prefix):
    initial=audit.load(root,'initial')
    change=audit.load(root,'change')
    assert len(initial)==len(change) and len(initial) in (7,8)
    answer=grade.decode(raw)
    assert type(answer) is dict and answer
    output={s:{} for s in answer}
    for i,(p,q) in enumerate(zip(initial,change),1):
        key=f'{prefix}{i:02d}'
        for stage,update in [('initial',None),('change',q)]:
            d=audit.read(p,update)
            t,_=audit.arrays(*d)
            terms=audit.independent(d[1])
            verify=lambda witness:audit.value(terms,witness)
            for slot,parts in answer.items():
                if type(parts) is not dict:parts={}
                rows=parts.get(stage,{})
                claim=rows.get(key) if type(rows) is dict else None
                valid,why=grade.judge(claim,t,d[0],verify)
                rec=output[slot].setdefault(key,{})
                rec.update({stage:valid,stage+'_detail':why})
                if stage=='change':rec['pass']=rec['initial'] and rec['change']
    return output

def check(root):
    truth=audit.load(root,'evidence/truth')
    slots={s:{t:{'D%02d'%(i+1):r[t][s] for i,r in enumerate(truth)} for t in ('initial','change')} for s in ['answer','second']}
    tabs=score(root,json.dumps(slots),'D')
    assert all(r['pass'] for a in tabs.values() for r in a.values())
    variations=0
    for i,r in enumerate(truth):
        for name,rows in r.items():
            if rows['answer']!=rows['second']:variations+=1
    assert variations, 'Need a genuinely different tied witness'
    assert not grade.judge(None,{},None,None)[0]
    for r in truth:
        for row in r.values():
            t=row['answer']
            for k in ('feasible','optimal','best'):
                for x in [t[k]+1,True,float(t[k]),str(t[k])]:
                    assert not grade.judge(t|{k:x},t,{},None)[0]
            assert not grade.judge(t|{'choice':None},t,{},None)[0]
            assert not grade.judge(t|{'other':0},t,{},None)[0]
    return {'agreements':2*len(truth),'additional_valid_witnesses':variations,'rejected_invalid_numeric_claims':2*len(truth)*3*4,'rejected_invalid_keys_or_choices':4*len(truth)}

if __name__=='__main__':
    root=Path(sys.argv[1])
    if len(sys.argv)==2:print(check(root))
    else:
        result=score(root,Path(sys.argv[2]).read_bytes(),sys.argv[3])
        Path(sys.argv[4]).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')
