"""Original post-freeze problem designs. Explicit contrasts precede seeded distribution draws."""
from itertools import product
from common import integer_program, need
from streams import stream


def designs():
    a,b,c,d,e = ('x'+str(j) for j in range(5))
    def meet(p,q,r,s,t):
        start = max(p,q)
        return (max(start, s+t) if start+r > s else start)+r
    def pages(i,w):
        row, col = divmod(i,w)
        return row*w + (w-1-col if row%2 else col)
    def rounded(n,d):
        mag, r = divmod(abs(n),d)
        return (-1 if n<0 else 1)*(mag + int(2*r>=d))
    def dial(a,b,c,d):
        return b if abs(a-b)<c else a + d*(1 if a<b else -1)
    def drift(a,b,c,d):
        return abs(a-sorted((b,c,d))[1])
    return [
       ("Recover the exact signed differential response of a bench photometer. In order the integer readings are channel A, channel B and the common dark reference. Inputs can be below the reference. Infer the bench convention.",
        ['-', ['*',['-',a,c],['-',a,c]], ['*',['-',b,c],['-',b,c]]],
        lambda x,y,z: (x-y)*(x+y-2*z),
        [(1,8,2),(8,1,2),(5,5,2),(3,7,5),(4,7,5),(6,7,5),(7,7,5),(8,7,5),(2,3,1),(3,4,2),(1,2,3),(3,4,5)],
        [(9,11,10),(13,13,2),(2,6,11)], [(0,10),(0,10),(0,8)], [(0,23),(0,23),(0,16)],
        [lambda x,y,z: x*x-y*y, lambda x,y,z: abs((x-z)**2-(y-z)**2), lambda x,y,z:x-y]),
       ("A mat designer lost the exact rule for the nonnegative count of complete aligned image cutouts. Inputs are available span, border allowance per side, cutout width and spacing requirement between neighbors, all in ticks. Infer the archived design rule.",
        ['max',0,['//',['+',['-',a,['*',2,b]],d],['+',c,d]]],
        lambda span,edge,w,gap: max([n for n in range(1,span+1) if 2*edge+w*n+gap*(n-1)<=span] or [0]),
        [(v,2,4,2) for v in (0,4,7,8,9,12,13,14,15,19,20,21)] + [(15,0,4,0),(15,0,4,1),(15,1,4,1),(15,2,4,1),(15,3,4,1),(1,5,1,0)],
        [(12,3,6,7),(3,6,2,0),(28,0,7,0)], [(0,40),(0,6),(1,8),(0,4)], [(0,76),(0,10),(1,14),(0,8)],
        [lambda s,t,w,g:max(0,(s-2*t)//(w+g)), lambda s,t,w,g:max(0,(s-2*t)//w),lambda s,t,w,g:(s-2*t+g)//(w+g)]),
       ("Recover the earliest finish tick recorded for a single uninterrupted studio session. Inputs are artist ready time, room ready time, positive session length, start of a room closure and positive closure length. Infer the time boundary conventions from the cases.",
        ['if',['<',d,['+',['max',a,b],c]],['+',['max',['max',a,b],['+',d,e]],c],['+',['max',a,b],c]],
        meet, [(r,1,3,8,4) for r in (0,4,5,6,7,8,10,11,12,13)] + [(1,r,2,5,2) for r in (2,3,4,5,7,8)] + [(3,3,5,1,1)],
        [(5,6,5,11,1),(1,1,1,0,6),(21,3,3,5,9)], [(0,13),(0,13),(1,7),(0,14),(1,6)], [(0,26),(0,26),(1,11),(0,22),(1,12)],
        [lambda p,q,r,s,t:max(p,q)+r, lambda p,q,r,s,t:max(p,q)+r+t*int(max(p,q)+r>s and max(p,q)<s+t), lambda p,q,r,s,t: (max(p,q,s+t) if max(p,q)+r>=s else max(p,q))+r]),
       ("Reconstruct an atlas writer's logical to physical index converter. The source is laid out in equal-width rows. Inputs are the zero-based logical pixel index and the positive row width. Output a zero-based flat destination index.",
        ['if',['%',['//',a,b],2],['-',['-',['*',['+',['//',a,b],1],b],1],['%',a,b]],a],
        pages, [(j,4) for j in range(0,17)]+[(i,3) for i in (2,3,4,5,6,9)]+[(4,1)],
        [(29,5),(17,1),(36,9)], [(0,35),(1,8)], [(0,145),(1,15)],
        [lambda i,w:i, lambda i,w: i//w*w+w-1-i%w, lambda i,w:i//w*w+w-1-i%w if i%2 else i]),
       ("Recover the signed whole-unit quantization used to publish a ratio. Inputs are a signed integer numerator and a positive integer denominator. Preserve the tie behavior even for negative ratios.",
        ['//',['+',a,['//',['-',b,['<',a,0]],2]],b],
        rounded, [(v,4) for v in (-10,-9,-7,-6,-5,-3,-2,-1,0,1,2,3,5,6,7,9,10)] + [(v,5) for v in (-8,-7,-3,-2,2,3,7,8)],
        [(-21,6),(45,10),(-1,1)], [(-32,32),(1,11)], [(-95,95),(1,24)],
        [lambda n,d:n//d, lambda n,d:round(n/d), lambda n,d:(n+d//2)//d]),
       ("A fictional mosaic panel advances one step per press. Learn the output position from its traces. Inputs in order are current position, lit position, band dial and stride dial. Both dials are positive. Stride never exceeds band.",
        ['if',['<',['abs',['-',a,b]],c],b,['+',a,['*',d,['-',['*',2,['<',a,b]],1]]]],
        dial, [(v,6,3,1) for v in range(1,12)] + [(2,6,q,2) for q in range(2,7)] + [(7,2,4,k) for k in range(1,5)],
        [(9,5,4,1),(5,3,5,4),(17,1,8,7)], [(0,14),(0,14),(1,6),(1,6)], [(0,27),(0,27),(1,10),(1,10)],
        [lambda a,b,c,d: b,lambda a,b,c,d:b if abs(a-b)<=c else a + (d if a<b else -d),lambda a,b,c,d:a + min(d,max(-d,b-a))]),
       ("Restore a research archive's nonnegative discrepancy statistic from four successive signed estimates. Input order is the original observation followed by three later replications on the same scale. The statistic was used to flag long-term drift for review.",
        ['abs',['-',a,['max',['min',b,c],['min',['max',b,c],d]]]],
        drift, [(2,0,4,t) for t in (-8,-1,0,1,2,3,4,5,9)] + [(v,1,1,8) for v in (-1,1,4)] + [(0,8,1,1),(0,1,8,1),(3,-2,-8,7),(3,7,-2,-8),(3,-8,7,-2)],
        [(-7,-7,-8,13),(0,-4,-2,-1),(9,4,4,4)], [(-8,8)]*4, [(-20,20)]*4,
        [lambda a,b,c,d:abs(a-d),lambda a,b,c,d:abs(a-(b+c+d)//3),lambda a,b,c,d:abs(a-max(b,c,d))])
    ]


def construct(base):
    tasks, key = [], {}
    for i, (goal, tree, fn, primary, edge, ranges, wide, rivals) in enumerate(designs(),1):
        tid = 'B%02d'%i
        known = set(primary+edge)
        need(len(known)==len(primary)+len(edge), 'duplicate at '+tid)
        def extend(initial, generator, size, bounds):
            rows = list(initial)
            for _ in range(10000):
                if len(rows)==size:
                    return rows
                row = tuple(generator.randint(a,b) for a,b in bounds)
                if row in known or (i == 6 and row[3] > row[2]):
                    continue
                known.add(row)
                rows.append(row)
            raise ValueError('exhausted range '+tid)
        rand = stream(base,'structured',tid)
        rows = extend(primary,rand,32,ranges)
        rand.shuffle(rows)
        pts = extend(edge,rand,9,wide)
        rand.shuffle(pts)
        hidden = extend([],stream(base,'challenge',tid),128,wide)
        runner = integer_program(tree,len(ranges))
        for x in rows+pts+hidden:
            need(fn(*x)==runner(list(x)), 'independent oracle disagrees for '+tid)
        counts = {section:[sum(rival(*x)!=fn(*x) for x in group) for rival in rivals]
                  for section,group in [('train',rows),('private',hidden)]}
        need(all(min(ns)>0 for ns in counts.values()), 'unidentified control '+tid+str(counts))
        tasks.append(dict(id=tid,area=i,kind='structured',goal=goal,
                          data=dict(train=[list(x)+[fn(*x)] for x in rows],test=[list(x) for x in pts])))
        key[tid]=dict(target=tree,outputs=[fn(*x) for x in pts],probes=[list(x)+[fn(*x)] for x in hidden],
                      contrasts=counts)
    return tasks,key
