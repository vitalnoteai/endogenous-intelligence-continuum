"""Fresh anonymous instruments for the P6 study. No learner dependency."""
from pathlib import Path
import hashlib,json

ROOT=Path(__file__).resolve().parent
REGISTER=(ROOT/'bodies.json').read_bytes()
if hashlib.sha256(REGISTER).hexdigest()!='511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b':
    raise ValueError('Unexpected P5 library')
BODIES=json.loads(REGISTER)


def graph(r):
    n=r.randint(7,14)
    classes=r.sample([0,1,2]+[r.randrange(3) for _ in range(n-3)],n)
    values=[[k,r.randint(1,20),r.randint(1,20)] for k in classes]
    order=r.sample(range(n),n)
    bias=r.choice([.15,.35,.55])
    def successors():
        result=[None]*n
        stride=r.choice([2,3,4])
        for i,node in enumerate(order):
            if r.random()<bias:
                dest=(i*stride+r.choice([-1,0,1]))%n
                result[node]=order[dest]
            else:
                result[node]=r.randrange(n)
        return result
    return dict(values=values,links=[successors(),successors()])


def reference(g,p):
    values=g['values']
    scores=[]
    for link in g['links']:
        terms=[]
        for i,row in enumerate(values):
            j=i
            for _ in range(p['hop']):
                j=link[j]
            x,y=row[p['a']],values[j][p['b']]
            terms.append({'eq':int(x==y),'lt':int(x<y),'abs':abs(x-y),'sub':x-y,'mul':x*y}[p['op']])
        scores.append({'sum':sum,'min':min,'max':max}[p['reduce']](terms))
    return None if scores[0]==scores[1] else int(scores[1]>scores[0])
