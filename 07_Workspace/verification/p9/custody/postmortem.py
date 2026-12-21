"""Retired parser audit only. Never deliver or rerun a worker."""
import collections
import gzip
import json
import re
import sys
from pathlib import Path

import argparse
cli=argparse.ArgumentParser(description=__doc__)
cli.add_argument("--generation", type=int, choices=(1,2), required=True)
cli.add_argument("--workspace",type=Path, required=True)
args=cli.parse_args()
where=Path(__file__).resolve().parent
home=where.parent if where.name=="custody" else where
g=str(args.generation)
if not (home/f'custody/{g}/RETIRED.json').is_file():
    raise RuntimeError('Do not access active tasks')
import hashlib
ready=json.loads((home/f"custody/{g}/READY.json").read_bytes())
for path,original_hash in ready["snapshot"].items():
    if hashlib.sha256((args.workspace.parent/path).read_bytes()).hexdigest() != original_hash:
        raise ValueError("Mismatched frozen capsule")
sys.path.insert(0, str(args.workspace.resolve()))
from verification.p9 import trial
scope={}
exec(trial.source(), scope)
counts=collections.Counter()
laws=collections.defaultdict(collections.Counter)
issues={}
original=scope['ensure']
def capture(valid,reason):
    if not valid:
        counts[reason.partition(" — ")[0]]+=1
        if 'Unresolved' in reason:
            tag = re.sub(r'\b\w+\.(?:dot|spec|txt|csv|md)\b','filename',reason.partition(' — ')[2])
            counts[re.sub(r'\d+','n',tag)]+=1
            return
    return original(valid,reason)

scope['ensure']=capture
rows=trial.read(home/f'custody/{g}/projects.json.gz')
if trial.digest(rows)!=ready["draw"]["projects"]:
    raise ValueError("Mismatched projects")
for stage in ('first','later'):
    packets=trial.read(home/f'results/{g}/{stage}/packets.json.gz')
    prior=json.loads((home/f"custody/{g}/{stage.upper()}.json").read_bytes())
    if trial.digest(packets)!=prior["packets"]:
        raise ValueError("Mismatched retired request")
    for i,(t,packet) in enumerate(zip(rows,packets,strict=True)):
        f=t['family']
        key=t['rule'][int(stage=='later')]
        try:
            trace={'discarded':[]}
            files,messages=scope['intake'](packet,{'trace':trace})
            rows2,fields=scope['tables'](files)
            edges=scope['arrows'](files,rows2)
            specs=scope['specifications'](files,fields)
            obj=scope['Brief'](fields,rows2,edges,trace,files)
            rules=obj.interpret(messages)
            if rules.get('columns')!=key['columns']:
                counts['columns']+=1
            if rules.get('filename')!=key['name']:
                counts['filename']+=1
            if f=='A':
                tests={'row:'+key['quality']+':low':['ge',key['min_quality']],
                       'row:'+key['measure']+':low':['ge',key['min_measure']],
                       'row:'+key['status']+':eq':['eq',key['accepted']],
                       'sort':[key['sort'],1],'size':'all'}
            elif f=='B':
                tests={'separate':True,'groups':3,'per:group':3,'objectives':[['peak',key['measure'],1]]}
            elif f=='C':
                tests={'row:'+key['status']+':eq':['eq',key['accepted'].lower()],
                        'learn':key['target'],'unknown':True,'sort':['source',1]}
            elif f=='D':
                tests={'objectives':[['delta',key['measure'],1]],'precedence':True,'sequence':True,'size':'all'}
            else:
                tests={'per:'+key['category']:1,'incompatible':True,'total:'+key['cost']+':high':['le',key['budget']],
                       'objectives':[['sum',key['measure'],-1],['sum',key['cost'],1]]}
            unexpected={k:v for k,v in rules.items() if k not in ('columns','filename') and tests.get(k)!=v}
            missing={k:v for k,v in tests.items() if rules.get(k)!=v}
            laws[(f,stage)][(tuple(sorted(unexpected)),tuple(sorted(missing)))]+=1
            if unexpected or missing:
                issues.setdefault((f,stage),dict(unexpected=unexpected,missing=missing))
        except Exception as err:
            counts[str(err)]+=1
print(counts.most_common(72))
for k,v in laws.items():
    print(k,v.most_common(6))
print(issues)
