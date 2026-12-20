"""Cross-author integrity checks for the three P5 draws. No candidate dependency."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import operator
from pathlib import Path

SOURCE='511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b'
DOMAINS={'A':{'D05','D14','D22','D29'},'B':{'D06','D18','D20','D28'},'C':{'D09','D13','D23','D25'}}
FUNCTIONS={'lt':operator.lt,'eq':operator.eq,'sub':operator.sub,'mul':operator.mul,'abs':lambda x,y:abs(x-y)}


def need(ok,reason):
    if not ok:
        raise ValueError(reason)


def encode(x):
    return json.dumps(x,separators=(',',':'),sort_keys=True,allow_nan=False).encode()


def verify_graph(g):
    need(set(g)=={'values','links'},'Graph fields')
    n=len(g['values'])
    need(7<=n<=14 and len(g['links'])==2,'Graph size')
    for x in g['values']:
        need(len(x)==3 and all(type(v) is int for v in x)
             and 0<=x[0]<=2 and 1<=x[1]<=20 and 1<=x[2]<=20,'Node features')
    need(all(len(link)==n and all(type(i) is int and 0<=i<n for i in link) for link in g['links']),'Edges')


def run_body(body,g):
    agg={'max':max,'min':min,'sum':sum}[body['reduce']]
    fn=FUNCTIONS[body['op']]
    scores=[]
    for link in g['links']:
        terms=[]
        for i,x in enumerate(g['values']):
            target=i
            for _ in range(body['hop']):
                target=link[target]
            terms.append(fn(x[body['a']],g['values'][target][body['b']]))
        scores.append(agg(terms))
    return None if scores[0]==scores[1] else int(scores[1]>scores[0])


def verify_group(row,key,bodies):
    need(set(row)=={'domain','group','losses','calibration','tests'},'Input schema')
    need(set(key)=={'domain','group','source','flip','worlds'},'Key schema')
    need((row['domain'],row['group'])==(key['domain'],key['group']),'Key order')
    need(len(row['losses'])==2 and all(len(a)==2 and all(type(k) is int and k>=0 for k in a) for a in row['losses']),'Costs')
    diffs=[x-y for x,y in row['losses']]
    need(diffs[0]*diffs[1]<0,'Strict opposing winners')
    need(len(row['calibration'])==len(key['source'])==len(set(key['source']))==len(key['flip'])==2,'Stages')
    need(all(type(v) is int and v in (0,1) for v in key['flip']+key['worlds']),'Key bits')
    training=set()
    for stage,examples in enumerate(row['calibration']):
        need(len(examples)==16 and all(set(r)=={'graph','label'} and type(r['label']) is int for r in examples),'Fit labels')
        for part in (examples[:12],examples[12:]):
            need(Counter(x['label'] for x in part)=={0:len(part)//2,1:len(part)//2},'Fit/validation balance')
        for x in examples:
            verify_graph(x['graph'])
            training.add(encode(x['graph']))
        fits=[]
        for i,spec in enumerate(bodies):
            flip=None
            for example in examples:
                label=run_body(spec,example['graph'])
                if label is None:
                    break
                required=label^example['label']
                if flip is None:
                    flip=required
                if required!=flip:
                    break
            else:
                fits.append((i,flip))
        need(fits==[(key['source'][stage],key['flip'][stage])],'Not uniquely identified')
    def read(stage,g):
        verify_graph(g)
        need(encode(g) not in training,'Test object already present in calibration')
        label=run_body(bodies[key['source'][stage]],g)
        need(label is not None,'True program tie')
        return label^key['flip'][stage]
    need(len(row['tests'])==len(key['worlds'])==8 and sum(key['worlds'])==4,'Balanced presentations')
    for obj,expected in zip(row['tests'],key['worlds'],strict=True):
        need(set(obj)=={'selector','banks'} and len(obj['banks'])==2,'Composition shape')
        first=read(0,obj['selector'])
        second=[read(1,g) for g in obj['banks']]
        need(sum(second)==1 and second[first]==expected,'Composition or contrast')
    return sha256(encode(row['calibration'])).hexdigest()


def audit(path,expected,n):
    manifest=(path/'manifest.json').read_bytes()
    if expected:
        need(sha256(manifest).hexdigest()==expected,'Changed manifest')
    m=json.loads(manifest)
    for name,h in m['files'].items():
        need(Path(name).name==name and sha256((path/name).read_bytes()).hexdigest()==h,'Changed '+name)
    need(m['files']['bodies.json']==SOURCE and m['groups_per_domain']==n,'Source or sample size')
    kind=m['set']
    bodies=json.loads((path/'bodies.json').read_bytes())
    rows=json.loads((path/'input.json').read_bytes())
    keys=json.loads((path/'key.json').read_bytes())
    scenarios=json.loads((path/'service.json').read_bytes())
    need(len(rows)==len(keys)==len(scenarios)==4*n,'Missing groups')
    need({(r['domain'],r['group']) for r in rows}=={(d,i) for d in DOMAINS[kind] for i in range(n)},'Domain coverage')
    lineage={verify_group(row,key,bodies) for row,key in zip(rows,keys,strict=True)}
    need(len(lineage)==4*n,'Repeated calibration lineage')
    print(kind,'verified',len(rows),'groups,',len(rows)*2,'unique calibrations and',len(rows)*8,'two-stage decisions')
    return lineage


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--manifest')
    p.add_argument('--groups',type=int,required=True)
    args=p.parse_args()
    audit(args.folder,args.manifest,args.groups)
