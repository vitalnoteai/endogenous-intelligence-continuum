"""Post-freeze original structured mechanisms with hand-picked contrasts and fresh draws."""
from pathlib import Path
import argparse
from common import compact,encoded,integer_program,need,score_structure
from grade import stream


def designs():
    a,b,c,d,e=('x'+str(i) for i in range(5))
    def cycle(t,p,q,h):
        return next(s for s in range(t,t+p+1) if s%p==q)+h
    def splice(x,p,r,s):
        if x<=p:
            return x
        if x<=p+r:
            return p+s
        return x-r+s
    def panel(a,b,c,d,e):
        adjusted=(b-a)-(d-c)
        return adjusted-e if adjusted>e else 0
    return [
      ('A materials studio tracks surface waviness on a sample tile. Three adjacent heights are measured at equal spacing. Recover the unsigned local change in slope index used in its notes. The readings are signed ticks in left-to-right order.',
       ['abs',['-',['+',a,c],['*',2,b]]], lambda x,y,z: abs((z-y)-(y-x)),
       [(2,k,8) for k in range(1,10)]+[(8,5,2),(3,6,9),(-3,-2,-1),(0,0,0),(2,4,7),(7,4,2),(5,1,5),(5,9,5)],
       [(-9,12)]*3,[(-32,32)]*3,lambda x:True,
       [lambda x,y,z:abs(z-x),lambda x,y,z:x+z-2*y,lambda x,y,z:abs(x-y)+abs(y-z)]),
      ('Design the material takeoff for an open rectangular display tray with vertical sides. Inputs are the base length, base width and wall height in centimetres. Reproduce the ideal square centimetres of sheet used by the finished tray. Ignore seams and thickness.',
       ['+',['*',a,b],['*',['*',2,c],['+',a,b]]],lambda l,w,h: sum([l*w,l*h,l*h,w*h,w*h]),
       [(4,7,h) for h in (0,1,2,3,5)]+[(l,5,2) for l in (1,2,3,5,7)]+[(5,w,2) for w in (1,2,3,7)]+[(2,2,2),(7,4,1)],
       [(1,13),(1,12),(0,6)],[(1,27),(1,29),(0,14)],lambda x:True,
       [lambda l,w,h:2*(l*w+l*h+w*h),lambda l,w,h:l*w+h*(l+w),lambda l,w,h:(l+2*h)*(w+2*h)]),
      ('A gallery sends a graphics batch to a periodic projector. From the earliest ready tick, cycle period, within-cycle dispatch phase and transit duration, recover the earliest arrival tick. Phase is zero-based. Infer how readiness exactly at dispatch is treated.',
       ['+',['+',a,['%',['-',c,a],b]],d],cycle,
       [(k,5,2,3) for k in range(12)]+[(6,4,0,0),(6,4,1,0),(6,4,2,0),(6,4,3,0),(4,1,0,5),(0,1,0,0)],
       [(0,28),(1,10),(0,9),(0,8)],[(0,79),(1,19),(0,18),(0,16)],lambda x:x[2]<x[1],
       [lambda t,p,q,h:t+h,lambda t,p,q,h:t+(q-t-1)%p+1+h,lambda t,p,q,h:t+(-t)%p+q+h]),
      ('Implement cursor relocation in an editor after a single replacement. Inputs are the old cursor offset, replacement start offset, number of characters removed and number inserted. Offsets count characters from zero. Recover the exact attachment conventions, including insertions and deletion interiors.',
       ['if',['<',b,a],['+',['max',['-',a,c],b],d],a],splice,
       [(x,5,4,2) for x in range(12)]+[(x,4,0,3) for x in (3,4,5,6)]+[(x,1,5,0) for x in (0,1,2,6,8)],
       [(0,15),(0,15),(0,7),(0,7)],[(0,35),(0,32),(0,15),(0,15)],lambda x:True,
       [lambda x,p,r,s:x if x<p else max(p,x-r)+s,lambda x,p,r,s:x if x<=p else x-r+s,lambda x,p,r,s:x]),
      ('A design workshop totals signed alignment corrections over a sequence of samples. Inputs are the initial correction, the constant signed change per successive sample and the sample count. Reconstruct the exact accumulated correction with the archived indexing convention.',
       ['+',['*',a,c],['//',['*',['*',b,c],['-',c,1]],2]],
       lambda first,step,n:sum(first+step*i for i in range(n)),
       [(3,-2,n) for n in range(8)]+[(-2,s,4) for s in range(-3,4)]+[(2,1,0),(0,0,4),(-4,5,1),(0,1,2)],
       [(-8,8),(-6,6),(0,10)],[(-21,21),(-15,15),(0,28)],lambda x:True,
       [lambda a,b,n:n*a,lambda a,b,n:n*a+b*n*(n+1)//2,lambda a,b,n:a+b*(n-1)]),
      ('Infer the response of a fictional duet instrument. Each isolated strike starts from rest. The two nonnegative pad strengths and the integer detent of a mode wheel are the inputs in that order. Recover the integer display after a strike.',
       ['if',['%',c,2],['abs',['-',a,b]],['+',a,b]],
       lambda l,r,w:l+r if (w & 1)==0 else max(l,r)-min(l,r),
       [(3,7,k) for k in range(9)]+[(7,3,k) for k in (0,1,2,3)]+[(6,6,1),(6,6,2),(0,1,1),(0,1,2),(2,0,1)],
       [(0,14),(0,14),(0,11)],[(0,30),(0,30),(0,29)],lambda x:True,
       [lambda l,r,w:l+r,lambda l,r,w:abs(l-r),lambda l,r,w:abs(l-r) if w else l+r]),
      ('A longitudinal archive ranks results for replication. It stores the size of a positive excess after accounting for movement in a parallel comparison series and a required margin. Inputs are early and late scores for the study series, early and late scores for the comparison series, then the margin. Reproduce the archived nonnegative priority.',
       ['max',0,['-',['-',['-',b,a],['-',d,c]],e]],panel,
       [(3,t,5,7,2) for t in range(1,12)]+[(4,8,6,c,1) for c in range(3,10)]+[(1,8,1,4,e) for e in (0,3,4,5)],
       [(0,16)]*4+[(0,5)],[(0,35)]*4+[(0,12)],lambda x:True,
       [lambda a,b,c,d,e:max(0,b-a-e),lambda a,b,c,d,e:b-a-d+c-e,lambda a,b,c,d,e:max(0,b-a-d+c)])
    ]


def build():
    tasks=[]
    answers={}
    controls=0
    for i,(goal,tree,fn,fixed,narrow,wide,ok,mutants) in enumerate(designs(),1):
        uid='B%02d'%i
        seen=set(fixed)
        need(len(fixed)==len(seen),'explicit duplicate '+uid)
        def fill(tag,count,bounds,init=()):
            rng=stream(uid+'/'+tag)
            rows=list(init)
            while len(rows)<count:
                v=tuple(rng.randint(lo,hi) for lo,hi in bounds)
                if v in seen or not ok(v): continue
                seen.add(v)
                rows.append(v)
            rng.shuffle(rows)
            return rows
        train=fill('train',36,narrow,fixed)
        test=fill('query',10,wide)
        hidden=fill('hidden',160,wide)
        interpreter=integer_program(tree,len(narrow))
        need(len(seen)==206,'input duplicate')
        for v in train+test+hidden:
            need(fn(*v)==interpreter(list(v)),'independent oracle mismatch '+uid)
        counts={name:[sum(alt(*v)!=fn(*v) for v in rows) for alt in mutants] for name,rows in [('train',train),('hidden',hidden)]}
        need(all(min(l)>0 for l in counts.values()),'contrast failure '+uid)
        t=dict(id=uid,area=i,kind='structured',goal=goal,
               data=dict(train=[list(v)+[fn(*v)] for v in train],test=list(map(list,test))))
        k=dict(target=tree,outputs=[fn(*v) for v in test],probes=[list(v)+[fn(*v)] for v in hidden],
               contrasts=counts)
        correct={'program':tree,'predictions':k['outputs']}
        need(score_structure(t,k,correct)['pass'],'false negative')
        need(score_structure(t,k,{**correct,'program':['+',tree,0]})['pass'],'false rejection of equivalent')
        altered=[k['outputs'][0]+1]+k['outputs'][1:]
        wrong=[None, False, {}, {**correct,'program':False},{**correct,'program':['+',tree,1]},
               {**correct,'program':['if',1,tree,['//',1,0]]},{**correct,'predictions':altered},
               {**correct,'predictions':k['outputs'][:-1]},{**correct,'extra':0}]
        for obj in wrong:
            need(not score_structure(t,k,obj)['pass'],'false acceptance')
            controls+=1
        tasks.append(t)
        answers[uid]=k
    return tasks,answers,dict(correct=7,equivalent=7,rejected=controls,controls_per_task=3)


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--initialize',action='store_true')
    args=ap.parse_args()
    for name,obj in zip(('tasks.json','key.json','controls.json'),build()):
        path=Path(__file__).with_name(name)
        if args.initialize:
            with path.open('xb') as f:f.write(encoded(obj))
        need(path.read_bytes()==encoded(obj),'generation changed')
    print('Rebuilt follow-up cases, probes, targets and controls.')
