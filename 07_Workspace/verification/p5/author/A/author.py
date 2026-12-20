"""Independent P5 set A. Standard library, public response grammar and fictional service costs."""
from pathlib import Path
import argparse,hashlib,json,operator,random,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import services as s
SOURCE=(HERE/'bodies.json').read_bytes()
s.check(hashlib.sha256(SOURCE).hexdigest()=='511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b','Source register changed')
LIB=json.loads(SOURCE)
s.check(len(LIB)==12,'Program register')
RED={'min':min,'max':max,'sum':sum}
BINARY={'abs':lambda x,y:abs(x-y),'mul':operator.mul,'sub':operator.sub,'eq':operator.eq,'lt':operator.lt}


def encode(x):
    return (json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()


def response(g,index):
    spec=LIB[index]
    terms=BINARY[spec['op']]
    fold=RED[spec['reduce']]
    values=g['values']
    first=[row[spec['a']] for row in values]
    results=[]
    for path in g['links']:
        node=range(len(values))
        for _ in range(spec['hop']):
            node=list(map(path.__getitem__,node))
        results.append(fold(map(terms,first,(values[k][spec['b']] for k in node))))
    return None if results[0]==results[1] else int(results[1]>results[0])


def graph(d,r,late):
    n=r.randint(11,14) if late else r.randint(7,10)
    order=r.sample(range(n),n)
    labels=r.sample([0,1,2]+[r.randrange(3) for _ in range(n-3)],n)
    a,b=r.sample(range(20),2)
    values=[[labels[i],1+(a+3*i+r.randrange(7))%20,1+(b+i*i+r.randrange(9))%20] for i in range(n)]
    values=r.sample(values,n)
    def links():
        out=[None]*n
        offset=r.choice((1,2,3))
        for j,k in enumerate(order):
            if r.random() < (.29 if late else .37):
                h=r.randrange(n)
            elif d=='D05':
                h=(j//2+offset+r.choice((-1,0,1)))%n
            elif d=='D14':
                h=(j^(1<<r.randint(0,2)))%n
            elif d=='D22':
                h=(2*j+offset+r.choice((0,1)))%n
            else:
                h=(j-r.randint(1,offset+1) if j%3 else j+offset)%n
            out[k]=order[h]
        return out
    return dict(values=values,links=[links(),links()])


def reverse(g):
    return dict(values=g['values'],links=g['links'][::-1])


def tagged(domain,r,index,flip,bit,late):
    for _ in range(1000):
        g=graph(domain,r,late)
        x=response(g,index)
        if x is not None:
            return g if x^flip==bit else reverse(g)
    raise ValueError('No strict contrast')


def calibration(d,r,program,flip):
    for _ in range(1000):
        labels=r.sample([0,1]*6,12)+r.sample([0,1]*2,4)
        rows=[dict(graph=tagged(d,r,program,flip,b,False),label=b) for b in labels]
        if len({encode(row['graph']) for row in rows})!=16:
            continue
        possible={(j,f) for j in range(12) for f in range(2)}
        for row in rows:
            possible={(j,f) for j,f in possible if response(row['graph'],j)==(row['label']^f)}
            if len(possible)==1:
                break
        if possible=={(program,flip)}:
            return rows
    raise ValueError('Ambiguous calibration')


def make(domain,group,streams):
    chooser,cal0,cal1,items,money=streams
    programs=chooser.sample(range(12),2)
    flips=[chooser.getrandbits(1) for _ in range(2)]
    calibration_rows=[calibration(domain,r,j,f) for r,j,f in zip((cal0,cal1),programs,flips,strict=True)]
    tests=[]
    for selection,first in ((0,0),(0,1),(1,0),(1,1)):
        selector=tagged(domain,items,programs[0],flips[0],selection,True)
        banks=[tagged(domain,items,programs[1],flips[1],first^i,True) for i in (0,1)]
        tests.append((dict(selector=selector,banks=banks),first^selection))
        tests.append((dict(selector=reverse(selector),banks=banks),first^selection^1))
    items.shuffle(tests)
    scenario,matrix=s.generate(domain,money)
    public=dict(domain=domain,group=group,losses=matrix,calibration=calibration_rows,tests=[g for g,y in tests])
    key=dict(domain=domain,group=group,source=programs,flip=flips,worlds=[y for g,y in tests])
    examiner=dict(domain=domain,group=group,unit=s.UNITS[domain],scenario=scenario)
    return public,key,examiner


def generate(entropy,count):
    r=random.Random(int(entropy,16))
    seeds=[r.getrandbits(192) for _ in range(5*count*4)]
    s.check(len(seeds)==len(set(seeds)),'Repeated random stream')
    stream=iter(seeds)
    rows=[]
    for domain in s.DOMAINS:
        for group in range(count):
            rows.append(make(domain,group,[random.Random(next(stream)) for _ in range(5)]))
    return [encode(items) for items in zip(*rows,strict=True)]


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--entropy',type=Path,required=True)
    p.add_argument('--groups',type=int,choices=(16,96),required=True)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    payload=generate(args.entropy.read_text(encoding='ascii').strip(),args.groups)
    args.out.mkdir(parents=True,exist_ok=True)
    for name,data in zip(('input.json','key.json','service.json'),payload,strict=True):
        with (args.out/name).open('xb') as f:f.write(data)
        print(name,hashlib.sha256(data).hexdigest())


if __name__=='__main__':
    main()
