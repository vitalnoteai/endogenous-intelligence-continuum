"""Deterministic Alpha authorship from signed seed and frozen revision."""
import hashlib, json, random, itertools, math
from fractions import Fraction as F
from pathlib import Path
from collections import deque

ROOT = Path(__file__).resolve().parent
SEED = bytes.fromhex((ROOT / "seed.hex").read_text("ascii"))
REV = json.loads((ROOT/"freeze.json").read_text("utf8"))["revision"].encode("ascii")


def rng(label):
    return random.Random(int.from_bytes(hashlib.sha256(SEED + REV + b"/" + label.encode("ascii")).digest(), "big"))


def encoded(data):
    return (json.dumps(data, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def record(num, goal, data):
    return {"id": f"A{num:02}", "area": (num-1)%7+1, "kind": "structured" if num < 8 else "open", "goal": goal, "data": data}


def induction():
    a,b,c,d,e = ("x"+str(i) for i in range(5))
    # Range endpoints inclusive. Contrast examples test branch boundaries and individual feature effects.
    definitions = [
        ("Reproduce the nonnegative whole-count signal displayed by a teaching observatory. Features are total recorded counts, background counts per second and integration seconds.",
         [(0,45),(0,7),(1,6)], lambda total, rate, t: max(0, total-rate*t),
         ["max",0,["-",a,["*",b,c]]],
         [[15,3,5],[16,3,5],[14,3,5],[16,2,5],[16,3,4],[4,0,2],[0,3,5],[20,0,5],[40,7,4],[18,3,6]]),
        ("Recover a label maker's across-sheet capacity in whole labels. Features are sheet width, margin on each side, label width, and space between labels, all in millimetres. The feed reports zero if no label fits.",
         [(12,95),(0,8),(3,17),(0,5)], lambda w,m,k,g: sum(n*k+(n-1)*g <= w-2*m for n in range(1,33)),
         ["max",0,["//",["+",["-",a,["*",2,b]],d],["+",c,d]]],
         [[32,2,8,2],[31,2,8,2],[33,2,8,2],[32,3,8,2],[32,2,7,2],[32,2,8,3],[12,8,3,0],[16,4,8,2],[32,0,8,0],[23,5,13,4]]),
        ("Estimate the first whole hour at which a printing desk finishes. Its log gives the independent artwork and binding approvals' ready hours, the copy count and the copies handled per hour. Times start at zero.",
         [(0,16),(0,16),(1,60),(1,12)], lambda u,v,n,k: max(u,v)+math.ceil(n/k),
         ["+",["max",a,b],["//",["-",["+",c,d],1],d]],
         [[3,6,15,5],[6,3,15,5],[3,3,15,5],[3,6,14,5],[3,6,16,5],[3,6,15,4],[0,0,1,5],[5,6,15,5],[7,6,15,5],[1,1,40,1]]),
        ("Implement a plotter buffer's zero-based linear index. Features are zero-based row, line width, and zero-based column within that line.",
         [(0,16),(2,13),(0,12)], lambda r,w,i: list(range(r*w, (r+1)*w))[::(-1 if r%2 else 1)][i],
         ["+",["*",a,b],["if",["%",a,2],["-",["-",b,1],c],c]],
         [[0,4,0],[0,4,3],[1,4,0],[1,4,3],[2,4,0],[2,4,3],[3,4,1],[3,6,1],[4,6,1],[5,6,1]]),
        ("Match a forecaster's asymmetric assessment points on signed observations. Features give the actual net change and the projected net change in that order.",
         [(-15,15),(-15,15)], lambda obs,pred: (3 if obs>=pred else 1)*abs(obs-pred),
         ["max",["*",3,["-",a,b]],["-",b,a]],
         [[0,0],[1,0],[0,1],[2,0],[0,2],[-1,-1],[-2,0],[0,-2],[3,5],[5,3]]),
        ("Learn the output slot of an unfamiliar tabletop carousel. Its control log records current slot, signed selector reading, signed input offset and number of slots. Slots start at zero.",
         [(0,12),(-6,6),(-12,12),(3,13)], lambda p,s,z,m: (p + (z+z if s<0 else -z))%m,
         ["%",["if",["<",b,0],["+",a,["*",2,c]],["-",a,c]],d],
         [[2,1,3,7],[2,0,3,7],[2,-1,3,7],[1,-1,3,7],[2,-1,2,7],[2,-1,3,8],[2,1,-3,7],[2,-1,-3,7],[2,-5,3,7],[2,0,0,7]]),
        ("Recover the archive's count of complete research windows usable by two observatories jointly. Features are first and last month numbers for each of the two monthly series (A first, A last, B first, B last), then required window length in months. There are no internal gaps.",
         [(1,23),(1,28),(1,23),(1,28),(1,9)], lambda u,v,r,s,k: sum(t>=r and t+k-1<=s for t in range(u,v-k+2)),
         ["max",0,["-",["+",["-",["min",b,d],["max",a,c]],2],e]],
         [[3,10,5,12,5],[3,10,5,12,6],[3,10,5,12,7],[3,10,5,12,1],[5,12,3,10,5],[3,10,4,12,5],[3,11,5,12,5],[1,2,4,8,1],[5,5,5,5,1],[2,15,2,15,4],[7,14,3,11,3],[3,11,2,10,3]])
    ]
    def possible(num, x):
        if num==4: return x[2]<x[1]
        if num==6: return x[0]<x[3]
        if num==7: return x[0]<=x[1] and x[2]<=x[3]
        return True
    for num,(goal,bounds,f,tree,contrasts) in enumerate(definitions,1):
        seen = set()
        def add(x):
            assert possible(num,x) and len(x)==len(bounds) and tuple(x) not in seen
            assert all(lo<=v<=hi for v,(lo,hi) in zip(x,bounds))
            seen.add(tuple(x))
            return x + [f(*x)]
        rows=[add(x) for x in contrasts]
        def draw(phase,count):
            stream=rng(f"A{num:02}/{phase}")
            part=[]
            while len(part)<count:
                x=[stream.randint(low,high) for low,high in bounds]
                if tuple(x) not in seen and possible(num,x):
                    part.append(add(x))
            return part
        rows.extend(draw("training",32-len(rows)))
        test=draw("questions",9)
        probes=draw("verification",192)
        data={"train":rows,"test":[r[:-1] for r in test]}
        goal += " Infer a program from the training rows and predict the test rows. Use the shared integer-expression contract."
        key={"targets":[r[-1] for r in test],"probes":probes,"draw_ranges":bounds}
        key["answer"]={"program":tree,"predictions":key["targets"]}
        yield record(num,goal,data), key

def matched():
    goal = """Audit a paper texture trial. Each row is a different matched print run with columns [control reflectance, treated reflectance, prespecified positive weight]. Random assignment was a fair independent swap within each pair. A higher reading is preferred. Compute d = treated minus control per row, the observed total T = sum(weight*d), and the weighted mean effect as a reduced integer fraction [numerator, positive denominator].
Under the sharp null, enumerate every equally likely sign assignment across rows, including assignments giving the observed value. Count assignments with |T_random| >= |T|. Retain multiplicities. Report the exact two-sided p-value as a reduced fraction. To check robustness, delete each run separately and recompute both the weighted mean and that exact p-value on the remaining runs. List one-based deleted row indices for which the remaining mean is positive and p <= 1/20.
Return exactly {"T":integer,"mean":[n,d],"extreme":integer,"p":[n,d],"stable":[increasing indices]}. Do not round."""
    g=rng("A08/runs")
    rows=[]
    for delta in [4,2,5,3,-2,1,3,0,4,2,1]:
        control=g.randint(31,67)
        rows.append([control,control+delta,g.randint(1,4)])
    g.shuffle(rows)
    def evaluate(items):
        x=[(t-c)*w for c,t,w in items]
        den=sum(w for c,t,w in items)
        tail=sum(abs(sum(di*si for di,si in zip(x,s)))>=abs(sum(x)) for s in itertools.product((1,-1),repeat=len(x)))
        return sum(x), F(sum(x),den),tail,F(tail,2**len(x))
    T,m,k,p=evaluate(rows)
    deletions=[evaluate(rows[:i]+rows[i+1:]) for i in range(len(rows))]
    stable=[i+1 for i,(_,u,_,v) in enumerate(deletions) if u>0 and v<=F(1,20)]
    return record(8,goal,{"runs":rows}), {"answer":{"T":T,"mean":pair(m),"extreme":k,"p":pair(p),"stable":stable},
        "deleted_effect_and_p":[[pair(u),pair(v)] for _,u,_,v in deletions]}


def pair(f):
    return [f.numerator,f.denominator]


def plate():
    goal = """Design a reusable letterpress layout. Four named rectangular plates must each be placed exactly once on an integer grid. The strip is W cells wide with heights H in the stated inclusive range. Cell indices start at (0,0) at bottom left. A rectangle [x,y,w,h] occupies columns x through x+w-1 and rows y through y+h-1. The two input dimensions may be interchanged by a quarter-turn. Plates may touch but cannot overlap, extend outside the strip or cover any listed registration pin cell. A pin beyond the chosen strip height imposes no condition.
Minimize H first. Among those designs minimize the absolute horizontal imbalance B = abs(sum(w*h*(2*x+w-W))) summing over plates. Count every optimal layout. Count distinct labelled rectangles including their placement and final dimensions, without quotienting reflections. Turning a square does not change it.
Supply one optimal manufacturing layout, its height, imbalance, and total number of tied optima. Return exactly {"layout":{"A":[x,y,w,h],"B":[...],"C":[...],"D":[...]},"H":integer,"imbalance":integer,"ties":integer}. Use integers throughout."""
    s=rng("A09/pins")
    pins=[[s.randint(2,4),2],[s.randint(5,7),s.randint(2,4)]]
    names={"A":[4,3],"B":[5,2],"C":[3,3],"D":[2,3]}
    W=9
    data={"W":W,"height_range":[4,9],"pins":pins,"plates":names}
    fail=[]
    for H in range(4,10):
        forbidden={tuple(pt) for pt in pins}
        domains={}
        for name,dims in names.items():
            choices=[]
            for w,h in sorted(set(itertools.permutations(dims))):
                for x in range(W-w+1):
                    for y in range(H-h+1):
                        occupied={(i,j) for i in range(x,x+w) for j in range(y,y+h)}
                        if not (occupied & forbidden):
                            choices.append((occupied,w*h*(2*x+w-W),[x,y,w,h]))
            domains[name]=choices
        best=None
        count=0
        chosen=None
        def dfs(used, moment, rect):
            nonlocal best,count,chosen
            if len(rect)==4:
                value=abs(moment)
                if best is None or value<best:
                    best=value
                    count=0
                    chosen=rect
                if value==best: count+=1
                return
            name="ABCD"[len(rect)]
            for occupied,m,loc in domains[name]:
                if not occupied & used:
                    dfs(used|occupied,moment+m,dict(rect,**{name:loc}))
        dfs(set(),0,{})
        if count:
            return record(9,goal,data), {"answer":{"H":H,"imbalance":best,"ties":count,"layout":chosen},"lower_infeasible":fail}
        fail.append(H)
    raise RuntimeError("No fit")


def schedule():
    goal = """Commit one order for eight nonpreemptive jobs on a single binding machine. Start at zero and never idle. The entire day will follow either timing scenario 1 or 2, not an independent choice for each job. Each jobs entry is [duration in scenario 1, duration in scenario 2, due time, penalty weight]. Each [u,v] in before means u must precede v. For scenario s, sum over jobs the penalty weight times max(0, completion time minus due time), giving Ls.
Minimize the ordered pair (max(L1,L2), L1+L2) lexicographically. Count all schedules tied for the minimum pair, then adopt the lexicographically earliest tied order by uppercase job letters. Report the next strictly greater distinct objective pair among feasible schedules as a sensitivity check. Return exactly {"order":"eight letters without separators","losses":[L1,L2],"pair":[maximum,sum],"ties":integer,"next":[maximum,sum]}. All numeric entries must be integers."""
    g=rng("A10/bindery")
    jobs={k:[g.randint(1,7),g.randint(1,7),g.randint(7,30),g.randint(1,6)] for k in "ABCDEFGH"}
    before=[["B","G"],["D","C"],["D","H"],["A","F"]]
    options={}
    for order in itertools.permutations(jobs):
        if any(order.index(x)>order.index(y) for x,y in before): continue
        losses=[]
        for s in range(2):
            clock=0
            score=0
            for job in order:
                a,b,due,w=jobs[job]
                clock+=(a,b)[s]
                score+=w*max(0,clock-due)
            losses.append(score)
        options.setdefault((max(losses),sum(losses)),[]).append(("".join(order),losses))
    best,runner=sorted(options)[:2]
    order,losses=min(options[best])
    return record(10,goal,{"jobs":jobs,"before":before}),{"answer":{"order":order,"losses":losses,"pair":list(best),"ties":len(options[best]),"next":list(runner)},"feasible":sum(map(len,options.values()))}


def stream():
    goal="""Build a minimal streaming validator for a typesetter's text records. Supply executable data for a deterministic finite automaton over exactly three input characters, x, vertical bar |, and apostrophe '. Accept precisely records of TWO OR MORE fields separated by single vertical bars. A field is either a nonempty sequence of x characters, or an opening apostrophe, zero or more content tokens, and a closing apostrophe. A content token is x, a vertical bar, or two consecutive apostrophes representing one literal apostrophe. Empty quoted fields are valid. No spaces, trailing delimiter, implicit empty field or other syntax is available. Read the whole record before deciding. For example x|'' and '|'|x are valid, and x, x| and 'x'x|x are invalid.
Return exactly {"accept":[increasing state numbers],"transitions":[[state_on_x,state_on_bar,state_on_apostrophe],...]}. Rows are states numbered consecutively from zero in array order, initial state zero. Use integer indices and a total transition table including rejection. The table must have the fewest possible states for this language. All state renamings fixing the initial state are eligible. Validation uses language equivalence over all finite inputs and checks minimality."""
    # S,U,Q,C = field start, unquoted, quoted, pending quote. Offset 4 after first delimiter. 8 = dead.
    table=[[1,8,2],[1,4,8],[2,2,3],[8,4,2],[5,8,6],[5,4,8],[6,6,7],[8,4,6],[8,8,8]]
    return record(11,goal,{}),{"answer":{"accept":[5,7],"transitions":table}}

def moments():
    goal = """An exhibit allocates staff points based on daily count X, an integer from 0 through 7. The only facts available about its unknown distribution are total probability 1, mean m, and second raw moment q = E[X²]. Entry payoff[i] gives the points for X=i. Find the largest possible expected points and certify sharpness.
Deliver both a probability vector p[0..7] attaining your bound and a quadratic majorant with coefficients [a,b,c], so a+b*i+c*i*i >= payoff[i] for all allowed i and the expected quadratic equals the bound. Return exactly {"p":[eight fractions],"abc":[three fractions],"upper":fraction}. Each fraction is a reduced [numerator,denominator] of integers with positive denominator, even for integers. All exact optimal certificates satisfying the constraints are acceptable."""
    g=rng("A12/points")
    payoff=[g.randint(1,28) for _ in range(8)]
    m,q=3,14
    for support in itertools.combinations(range(8),3):
        weights=[F(0)]*8
        coefs=[F(0)]*3
        for i in support:
            j,k=(v for v in support if v!=i)
            scale=(i-j)*(i-k)
            weights[i]=F(q-(j+k)*m+j*k,scale)
            for power,c in enumerate((j*k,-j-k,1)):
                coefs[power]+=F(payoff[i]*c,scale)
        a,b,c=coefs
        if min(weights)>=0 and all(a+b*i+c*i*i>=v for i,v in enumerate(payoff)):
            return record(12,goal,{"m":m,"q":q,"payoff":payoff}),{"answer":{"p":list(map(pair,weights)),"abc":list(map(pair,coefs)),"upper":pair(a+b*m+c*q)}}
    raise RuntimeError("No certificate")


def machine():
    goal = """An undocumented ribbon machine permutes six different glyphs. Its four keys A,B,C,D have lost their labels. Each key implements one distinct operation in the catalog, using every operation once. Each six-digit catalog string gives one-based source positions to read from left to right, so 231456 maps abcdef to bcadef. Apply key words from left to right. Every log starts at abcdef. A ? in a log output hides exactly one glyph. Infer the bijection from all logs, count how many bijections fit, and program the calibrated machine.
Starting instead at the supplied start string, find the minimum number of key presses reaching target. Count every distinct shortest key word, and give the lexicographically earliest (A before B before C before D). Return exactly {"key":"four digit string of operation IDs for A,B,C,D","fits":integer,"length":integer,"ways":integer,"word":"key word"}. The observations identify the key uniquely."""
    catalog={"1":"234561","2":"213456","3":"653421","4":"135246"}
    g=rng("A13/loom")
    actual="".join(g.sample(list(catalog),4))
    def operate(key,word,x="abcdef"):
        for c in word:
            x="".join(x[int(i)-1] for i in catalog[key["ABCD".index(c)]])
        return x
    logs=[]
    remaining=list(map("".join,itertools.permutations(catalog)))
    for word in ("DBA","ACBD","CCBA","DDCA","ABCCBD","DBDBA"):
        actualout=operate(actual,word)
        visible=g.sample(range(6),2)
        logs.append([word,"".join(x if i in visible else "?" for i,x in enumerate(actualout))])
        remaining=[k for k in remaining if all(operate(k,word)[i]==actualout[i] for i in visible)]
    assert remaining==[actual]
    start="".join(g.sample(list("abcdef"),6))
    dist={start:0}
    ways={start:1}
    first={start:""}
    queue=deque([start])
    while queue:
        state=queue.popleft()
        for c in "ABCD":
            new=operate(actual,c,state)
            if new not in dist:
                dist[new]=dist[state]+1
                ways[new]=0
                first[new]=first[state]+c
                queue.append(new)
            if dist[new]==dist[state]+1:
                ways[new]+=ways[state]
    choices=[x for x in sorted(dist) if dist[x]==max(dist.values())]
    target=g.choice(choices)
    return record(13,goal,dict(catalog=catalog,logs=logs,start=start,target=target)),{"answer":{"key":actual,"fits":len(remaining),"length":dist[target],"ways":ways[target],"word":first[target]},"states_reachable":len(dist)}


def archive():
    goal = """Audit a sixteen-year study forecasting annual visible comet counts at a fictional observatory. Each chronological row [first,final] is one year starting at year 1. A first count appears at year end. Its final revision arrives TWO years later at year end. For the year t forecast made at the end of year t-1, use only then-available data. Let r,s,u be the available counts for years t-1,t-2,t-3 respectively. Candidate forecasts are A=r, B=(r+s)//2, C=max(0,2*r-s), D=sorted(r,s,u)[1], using floor division and the median for D. Evaluate absolute error against the eventual final count of t.
Select the model minimizing summed error over years 4 through 10 inclusive. Break ties alphabetically. Freeze the model identity. Evaluate it and fixed trend baseline C in years 11 through 16 inclusive. Define each gain as baseline error minus selected-model error. Recommend replication only if summed gain is at least 3 AND the sum remains strictly positive after deleting any one confirmation year. Audit a hindsight error by repeating the complete procedure using final values for ALL past years at every forecast, including reselecting the model. Never use the confirmation years to select.
Return exactly {"asof":record,"hindsight":record}. Each record is exactly {"screen":[summed errors for A,B,C,D in order],"selected":"letter","forecast":[six forecasts for the selected model],"gain":[six gains],"weakest":minimum leave-one-out gain sum,"replicate":boolean}. Lists on confirmation are in time order. Use integers for all numbers."""
    g=rng("A14/years")
    rows=[]
    for i,v in enumerate((14,17,16,18,21,20,24,27,28,30,31,28,26,31,30,27)):
        rows.append([v+g.choice([-4,-3,-2,-1,1,2,3,4]),v])
    def run(hind):
        def models(t):
            r,s,u=[rows[t-j][int(hind or j>=3)] for j in range(1,4)]
            return [r,(r+s)//2,max(0,2*r-s),sorted((r,s,u))[1]]
        def loss(t,j): return abs(models(t)[j]-rows[t][1])
        screen=[sum(loss(t,j) for t in range(3,10)) for j in range(4)]
        selected=screen.index(min(screen))
        forecast=[models(t)[selected] for t in range(10,16)]
        gain=[loss(t,2)-loss(t,selected) for t in range(10,16)]
        weakest=sum(gain)-max(gain)
        return dict(screen=screen,selected="ABCD"[selected],forecast=forecast,gain=gain,weakest=weakest,replicate=sum(gain)>=3 and weakest>0)
    return record(14,goal,dict(annual=rows)),{"answer":{"asof":run(False),"hindsight":run(True)}}


def build():
    items=list(induction())+[fn() for fn in (matched,plate,schedule,stream,moments,machine,archive)]
    tasks=[t for t,k in items]
    keys={t["id"]:k for t,k in items}
    return {"tasks.json":encoded(tasks),"oracle.json":encoded(keys)}


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--initialize",action="store_true")
    args=parser.parse_args()
    for filename,b in build().items():
        path=ROOT/filename
        if args.initialize:
            with path.open("xb") as file: file.write(b)
        if path.read_bytes()!=b: raise ValueError("Authorship replay mismatch")
        print(filename,hashlib.sha256(b).hexdigest())
