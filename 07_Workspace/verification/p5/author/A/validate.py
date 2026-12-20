"""Recompute hypotheses and service outcomes without importing the author or any learner."""
from pathlib import Path
from collections import Counter,defaultdict
import argparse,hashlib,json,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from services import check,evaluate,DOMAINS,UNITS


def verdict(rule,g):
    scores=[]
    for edges in g['links']:
        terms=[]
        for i,v in enumerate(g['values']):
            successor=i
            for _ in range(rule['hop']):
                successor=edges[successor]
            x,y=v[rule['a']],g['values'][successor][rule['b']]
            terms.append({'abs':abs(x-y),'mul':x*y,'sub':x-y,'eq':int(x==y),'lt':int(x<y)}[rule['op']])
        scores.append({'max':max,'min':min,'sum':sum}[rule['reduce']](terms))
    if scores[0]==scores[1]:
        return None
    return int(scores[1]>scores[0])


def graph_check(g,late):
    check(set(g)=={'values','links'},'Unexpected graph field')
    n=len(g['values'])
    check(11<=n<=14 if late else 7<=n<=10,'Incorrect graph size')
    for row in g['values']:
        check(len(row)==3 and all(type(k) is int for k in row)
              and 0<=row[0]<=2 and 1<=row[1]<=20 and 1<=row[2]<=20,'Invalid node')
    check(len(g['links'])==2 and all(len(l)==n and all(type(j) is int and 0<=j<n for j in l)
                                    for l in g['links']),'Invalid successors')


def evaluate_group(data,key,support,library):
    check(set(data)=={'domain','group','losses','calibration','tests'},'Public fields')
    check(set(key)=={'domain','group','source','flip','worlds'},'Key fields')
    check(set(support)=={'domain','group','unit','scenario'},'Examiner fields')
    for field in ('domain','group'):
        check(data[field]==key[field]==support[field],'Order mismatch')
    d=data['domain']
    check(support['unit']==UNITS[d],'Units')
    m=evaluate(d,support['scenario'])
    check(m==data['losses'] and all(type(v) is int and v>=0 for row in data['losses'] for v in row),'Costs')
    check((m[0][1]-m[0][0])*(m[1][1]-m[1][0])<0,'No change in optimal action')
    check(len(set(key['source']))==len(key['source'])==2 and len(key['flip'])==2,'Distinct stages')
    check(len(data['calibration'])==2 and len(data['tests'])==8,'Observation counts')
    def answer(stage,g):
        graph_check(g,True)
        bit=verdict(library[key['source'][stage]],g)
        check(bit is not None,'Tie on true response')
        return bit^key['flip'][stage]
    for stage,rows in enumerate(data['calibration']):
        check(len(rows)==16 and all(set(r)=={'graph','label'} and type(r['label']) is int for r in rows),'Calibration')
        for subset in (rows[:12],rows[12:]):
            check(Counter(r['label'] for r in subset)=={0:len(subset)//2,1:len(subset)//2},'Balance')
        for r in rows:
            graph_check(r['graph'],False)
        fits=[(j,flip) for j,rule in enumerate(library) for flip in range(2)
              if all(verdict(rule,r['graph'])==r['label']^flip for r in rows)]
        check(fits==[(key['source'][stage],key['flip'][stage])],'Ambiguous or incorrect calibration')
    pairs=defaultdict(list)
    output=[]
    for item in data['tests']:
        check(set(item)=={'selector','banks'} and len(item['banks'])==2,'Test fields')
        bit=answer(0,item['selector'])
        x,y=[answer(1,g) for g in item['banks']]
        check(x!=y,'Indistinguishable banks')
        output.append((x,y)[bit])
        pairs[json.dumps(item['banks'],sort_keys=True)].append((item['selector'],bit,x))
    check(Counter(output)=={0:4,1:4} and output==key['worlds'],'Incorrect hidden labels')
    check(len(pairs)==4 and all(len(v)==2 for v in pairs.values()),'Presentation count')
    for (a,x,_),(b,y,_) in pairs.values():
        check(a['values']==b['values'] and a['links']==b['links'][::-1] and x!=y,'Selector reversal')
    check(Counter((i,j) for pair in pairs.values() for _,i,j in pair)=={(i,j):2 for i in range(2) for j in range(2)},'Contrast balance')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--groups',type=int,required=True)
    args=p.parse_args()
    raw=(HERE/'bodies.json').read_bytes()
    check(hashlib.sha256(raw).hexdigest()=='511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b','Frozen programs')
    library=json.loads(raw)
    inputs,keys,metadata=[json.loads((args.folder/f).read_bytes()) for f in ('input.json','key.json','service.json')]
    check([(g['domain'],g['group']) for g in inputs]==[(d,i) for d in DOMAINS for i in range(args.groups)],'Coverage')
    check(len({json.dumps(g['scenario'],sort_keys=True) for g in metadata})==len(inputs),'Repeated scenario')
    for row,key,meta in zip(inputs,keys,metadata,strict=True):
        evaluate_group(row,key,meta,library)
    print('A verified',len(inputs),'groups and',8*len(inputs),'presentations')


if __name__=='__main__':
    main()
