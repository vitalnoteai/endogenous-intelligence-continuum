"""Construct original written assignments after freeze, using explicit adequacy criteria."""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations, product
from math import comb
from common import compact, need
from streams import stream


def b08(rng):
    objective = """Your bench has six photometry calibration pulses. Each row is [tick, pulse, readout]. Exactly one readout was mistyped. Pulse and tick values are correct. For tick t, the model is b + d*t + g*pulse + h*previous_pulse. Previous pulse at tick zero was zero. Coefficients are integers in the inclusive bounds supplied. Determine what can be inferred about carryover without treating one bad row as evidence of a new mechanism. Design one decisive follow-up.

Return a JSON object with worlds and probe. Each entry of worlds is [b,d,g,h,bad_tick,correct_readout], listing all and only compatible models once in lexicographic order. For the follow-up at tick 6, an auxiliary setter independently chooses previous pulse w and current pulse p, both in 0 through 4. A fresh reading is exact. Choose the pair yielding distinct readings for every compatible model that minimizes [2*p+w,p,w] lexicographically. Report probe as [p,w,[predicted readings in world order]]."""
    bounds = [[-3,3],[-1,1],[1,4],[0,2]]
    worlds = list(product(*(range(lo,hi+1) for lo,hi in bounds)))
    def read(params,t,p,q):
        b,d,g,h = params[:4]
        return b+d*t+g*p+h*q
    for draw in range(1,5000):
        x = [rng.randrange(5) for _ in range(6)]
        if len(set(x)) < 3:
            continue
        true = rng.choice(worlds)
        rows = [[i,j,read(true,i,j,x[i-1] if i else 0)] for i,j in enumerate(x)]
        rows[rng.randrange(6)][2] += rng.choice([-4,-3,-2,-1,1,2,3,4])
        plausible = []
        for params in worlds:
            wrong = [(i,v) for i,p,y in rows if (v:=read(params,i,p,x[i-1] if i else 0))!=y]
            if len(wrong)==1:
                plausible.append([*params,*wrong[0]])
        if not (2<=len(plausible)<=5 and min(v[3] for v in plausible)==0 and max(v[3] for v in plausible)>0
                and len(set(v[4] for v in plausible))>=2):
            continue
        choices = []
        for p,w in product(range(5),repeat=2):
            preds = [read(v,6,p,w) for v in plausible]
            if len(set(preds))==len(preds):
                choices.append((2*p+w,p,w,preds))
        if choices and min(choices)[0] > 0:
            _,p,w,preds=min(choices)
            return objective,dict(bounds_b_d_g_h=bounds,rows=rows),dict(draw=draw,answer=dict(worlds=plausible,probe=[p,w,preds]))
    raise ValueError('calibration ambiguity criterion')


def rackcatalogue(data):
    catalog=data['units']
    for counts in product(range(data['slots']+1), repeat=4):
        if not 2<=sum(counts)<=data['slots']:
            continue
        total = [sum(u[j]*n for n,u in zip(counts,catalog)) for j in range(4)]
        if total[1]>data['watts']:
            continue
        damaged = [(total[2]-a,total[3]-b) for n,(_,_,a,b) in zip(counts,catalog) if n]
        worst=[min(min(x//s,y//r) for x,y in damaged) for s,r in data['profiles']]
        floor=min(v-goal for v,goal in zip(worst,data['orders']))
        yield (total[0],floor,list(counts),worst)


def b09(rng):
    objective = """Design a small museum digitization rack. A unit is [price, watts, scan capacity, render capacity]. Install 2 to slots units inclusive in any mixture, one unit per slot, duplicates allowed. Total installed watts must not exceed the cap. During a shift any one installed unit will be offline. Remaining capacities add. Each of two alternative shifts produces just one kind of item. The matching profile gives the scan and render capacity each complete item consumes. No fractional output. For each shift determine the guaranteed item count under the worst possible single outage.

Meet both orders. Minimize purchase price. Among equally cheap designs maximize the smaller of the two signed surpluses (guaranteed count minus order). Quantify the consequence of insisting on a lower price, under the same installation rules even when orders cannot be met.

Submit an object with counts (four integers in catalog order), price, worst (two guaranteed item counts in profile order), cheaper (a legal set of four counts costing strictly less and maximizing the smaller signed surplus among all such cheaper racks), and cheaper_margin (that signed surplus). Any tied witnesses are accepted."""
    for draw in range(1,300):
        units=[[rng.randint(5,17),rng.randint(5,13),rng.randint(1,12),rng.randint(1,12)] for _ in range(4)]
        data=dict(slots=6,watts=51,units=units,profiles=[[2,1],[1,2]],orders=[rng.randint(8,14),rng.randint(8,14)])
        plans=list(rackcatalogue(data))
        feasible=[p for p in plans if p[1]>=0]
        if not feasible: continue
        best=min((p,-s) for p,s,_,_ in feasible)
        options=[v for v in plans if (v[0],-v[1])==best]
        if min(sum(n>0 for n in v[2]) for v in options)<3: continue
        alt=[v for v in plans if v[0]<best[0]]
        if not alt: continue
        margin=max(v[1] for v in alt)
        cheaper=[v for v in alt if v[1]==margin]
        p,s,counts,worst = options[0]
        return objective,data,dict(draw=draw,answer=dict(counts=counts,price=p,worst=worst,cheaper=cheaper[0][2],cheaper_margin=margin),
                                   optimal=options, lower=cheaper, legal=len(plans))
    raise ValueError('mixed optimal design criterion')


def planners(data):
    reveal=data['reveal']
    jobs=data['jobs']
    n=len(jobs)
    worlds=[]
    for w in (0,1):
        frontier={}
        for order in permutations(range(n)):
            for split in range(n+1):
                t=0
                starts=[None]*n
                obj=0
                for k,i in enumerate(order):
                    duration,due,weight,r0,r1=jobs[i]
                    t=max(t,(r0,r1)[w],reveal if k>=split else 0)
                    if k<split and t>=reveal:
                        break
                    starts[i]=t
                    t+=duration
                    obj+=weight*max(0,t-due)
                else:
                    prefix=tuple((i,t) for i,t in enumerate(starts) if t<reveal)
                    frontier[prefix]=min(frontier.get(prefix,(10**6,None)),(obj,starts))
        worlds.append(frontier)
    a,b=worlds
    clair=[min(f.values())[0] for f in worlds]
    joined=[(max(a[k][0],b[k][0]),a[k][0]+b[k][0],a[k],b[k]) for k in a.keys() & b.keys()]
    return clair,min(joined),len(joined)


def b10(rng):
    objective = """Plan five print jobs on one printer. For each job the row gives [duration, due tick, tardiness weight, release in scenario 0, release in scenario 1]. A release is the first permitted start. Jobs run without interruption on half-open intervals at nonnegative integer times. Idling is allowed. Each job must run exactly once in each scenario. The two release scenarios become distinguishable at the specified reveal tick before new starts at that tick. All job starts strictly before the reveal must agree in both schedules, including a job that continues past it.

Within each scenario the penalty is the sum of weight times max(0, finish minus due) over all jobs. Minimize the larger scenario penalty, then minimize their sum. Also calculate the separate minimum penalties achievable with perfect foresight from tick zero.

Return an object with starts (two lists of five start times in original job order, scenario 0 first), penalties (the two schedule penalties), and foresight (the two standalone minima). Any optimal pair is accepted."""
    for draw in range(1,600):
        jobs=[[rng.randint(1,4),rng.randint(3,12),rng.randint(1,6),rw,rw] for rw in (0,0,1)]
        jobs.extend([[rng.randint(1,4),rng.randint(4,10),rng.randint(2,8),a,b] for a,b in ((3,8),(9,3))])
        rng.shuffle(jobs)
        data=dict(reveal=3,jobs=jobs)
        clair,(largest,total,(a,sa),(b,sb)),joined=planners(data)
        if largest>max(clair) and sa!=sb and min(sa)<3 and min(clair)>0:
            return objective,data,dict(draw=draw,answer=dict(starts=[sa,sb],penalties=[a,b],foresight=clair),
                                       optimum=[largest,total],prefixes=joined)
    raise ValueError('nonanticipation cost criterion')


def standard_transducer(inputs):
    a,b,flip,separator=inputs
    states=['',a,a.upper(),b,b.upper()]
    rows=[]
    for pending in states:
        moves=[]
        for token in inputs:
            if token==separator:
                nxt,out='',pending+separator
            elif token==flip:
                nxt,out=pending.swapcase(),''
            elif pending.lower()==token:
                nxt,out=token.upper(),''
            else:
                nxt,out=token,pending
            moves.append([states.index(nxt),out])
        rows.append(moves)
    return dict(rows=rows,eof=states,prefixes=['',a,a+a,b,b+b])


def b11(rng):
    objective = """Ship a deterministic streaming transducer for a typesetting plug-in. Input order in data is two ink tokens, a toggle and a divider. Maintain one pending ink or none, initially none. A new ink with no pending ink is stored in lowercase. Repeating the same pending ink sets it to uppercase, irrespective of its current case. A different ink emits the pending letter and replaces it with the new lowercase letter. A toggle switches case on a pending ink, doing nothing if empty. A divider emits the pending letter if any followed by that divider, then clears the pending ink. End of file emits the pending letter if any. Emit nothing else. Output timing per token matters and chunk boundaries must be invisible.

Supply executable data, with no host code. Return an object with rows, eof and prefixes. State numbers are consecutive from initial 0 and there are at most eight states. rows[s] is a list, in the supplied input order, of [next state integer, immediately emitted string] pairs. eof[s] is the string to emit if the stream ends there. For a minimality certificate give prefixes[s], a string of input tokens taking state 0 to s. All states must have distinct EOF outputs, so these prefixes force different residual behaviors. Every finite input, including empty input, is in scope."""
    a,b=rng.sample(list('cdfghjkmnpqtvwxz'),2)
    tokens=[a,b,'~','|']
    return objective,dict(input_order=tokens),dict(draw=1,answer=standard_transducer(tokens))


def stopping(data):
    deck=data['deck']
    def score(v):
        a,b,c=v
        x,y,z=data['points']
        return x*a+y*b+z*c+data['pair_bonus']*min(a,b)
    @lru_cache(None)
    def rec(v):
        payoff=F(score(v))
        if sum(v)==data['max_draws']:
            return payoff,'S',F(1)
        value=prob=F(0)
        for i,(n,t) in enumerate(zip(deck,v)):
            if n==t: continue
            nxt=list(v)
            nxt[i]+=1
            r,_,p=rec(tuple(nxt))
            weight=F(n-t,sum(deck)-sum(v))
            value+=r*weight
            prob+=p*weight
        return (payoff,'S',F(0)) if payoff>=value else (value,'D',prob)
    states=[v for v in product(*(range(t+1) for t in deck)) if sum(v)<=data['max_draws']]
    table=[]
    for v in states:
        value,act,pr=rec(v)
        table.append([''.join(str(x) for x in v),value.numerator,value.denominator,act])
    p=rec((0,0,0))[2]
    return dict(table=table,full=[p.numerator,p.denominator])


def b12(rng):
    objective = """Audit a drawing game's exact optimal stopping policy. Start with the deck counts of three pigments in order. Each draw takes one uniformly random remaining card without replacement. At any time including before the first draw, choose to stop and take the score of the cards drawn so far or to draw again. Stop is compulsory at max_draws. Score is the dot product of counts drawn with points, plus pair_bonus for each disjoint pair formed from the first and second pigments (use as many such pairs as possible). Maximize expected final score. Choose stop on equality.

Submit an object with table and full. Give a Bellman certificate as table, one row for each possible count triple at depths zero through max_draws, including hands that an optimal player would never reach. A row is [three-digit count string, numerator, denominator, action] for the optimal expected final score from that hand, with S for stop and D for draw. Any row order is accepted. Give full as [numerator, denominator] for the probability of actually reaching max_draws under the optimal policy from the empty hand. Use reduced integer fractions with positive denominators."""
    for draw in range(1,100):
        data=dict(deck=[2,2,2], points=[rng.randint(2,5),rng.randint(1,4),-rng.randint(4,8)],
                  pair_bonus=rng.randint(2,6),max_draws=4)
        obj=stopping(data)
        choices={act for code,_,_,act in obj['table'] if 0<sum(int(x) for x in code)<4}
        if len(choices)==2 and 0<obj['full'][0]<obj['full'][1]:
            return objective,data,dict(draw=draw,answer=obj)
    raise ValueError('decision contrast criterion')


def step(model,x,letter):
    a,b,c=model
    return (x+a)%7 if letter=='A' else abs(x-b) if letter=='B' else 0 if x==c else x


def runword(model,x,word):
    for letter in word:
        x=step(model,x,letter)
    return x


def search(models,target):
    current={tuple((tuple(range(7))) for _ in models):''}
    counts=[]
    final=tuple((target,) for _ in models)
    for depth in range(10):
        counts.append(len(current))
        if final in current:
            return current[final],counts
        if depth==9 or len(current)>12000: break
        later={}
        for states,word in current.items():
            for cmd in 'ABC':
                outcome=tuple(tuple(sorted({step(model,x,cmd) for x in group}))
                              for model,group in zip(models,states))
                later.setdefault(outcome,word+cmd)
        current=later
    return None,counts


def b13(rng):
    objective = """Learn a seven-position chime sequencer from exact demonstrations. A model has fixed unknown integers a in 1..6 and b,c each in 1..5. A advances x to (x+a) modulo 7, B maps x to the absolute difference of x and b, and C sends x to 0 exactly when x equals c, leaving it unchanged otherwise. Each demonstration [start,word,finish] uses the same model. Read a word left to right.

Find every compatible model. Now a different operator has left the sequencer in any position 0..6. Provide a shortest single word that guarantees the specified target position for all possible starts and all compatible models, with no observations along the way.

Return an object with models (all compatible [a,b,c] triples in lexicographic order), word (any shortest solution) and frontier (a minimality certificate). For each depth d from zero through the length of word inclusive count the distinct outcome tuples obtainable by all words of length exactly d. Each tuple has one set of possible positions per model, starting from all seven positions per model. Count a tuple even if previously reachable at a shorter depth. List these counts in depth order."""
    all_models=list(product(range(1,7), range(1,6), range(1,6)))
    for draw in range(1,5000):
        model=rng.choice(all_models)
        logs=[]
        for j in range(3):
            start=rng.randrange(7)
            word=''.join(rng.choices('ABC',k=rng.randint(3,6)))
            logs.append([start,word,runword(model,start,word)])
        models=[v for v in all_models if all(runword(v,x,w)==y for x,w,y in logs)]
        if not 2<=len(models)<=5 or sum(len({v[i] for v in models})>1 for i in range(3))<2: continue
        target=rng.randint(0,6)
        word,counts=search(models,target)
        if word and len(word)>=5 and len(set(word))==3:
            ans=dict(models=[list(v) for v in models],word=word,frontier=counts)
            return objective,dict(logs=logs,target=target),dict(draw=draw,answer=ans)
    raise ValueError('uncertain synchronization criterion')


def tail(n,k):
    return F(sum(comb(n,j) for j in range(k,n+1)),2**n)


def research(data):
    records={r:[v,True] for r,v in data['registry']}
    stages=[]
    def record(groups):
        n=len(groups)
        k=sum(all(records[r][0]>=3 and records[r][1] for r in group) for group in groups)
        p=tail(n,k)
        q=tail(n-1,k-1)
        stages.append([k,n,p.numerator,p.denominator,q.numerator,q.denominator])
    groups=[[r] for r in records]
    record(groups)
    for r,v,valid in data['correction']:
        records[r]=[v,bool(valid)]
    record(groups)
    for i,j in data['shared']:
        x=next(g for g in groups if i in g)
        y=next(g for g in groups if j in g)
        if x!=y: x.extend(y);groups.remove(y)
    record(groups)
    k,n=stages[-1][:2]
    failed=sorted(sorted(g) for g in groups if not all(records[r][0]>=3 and records[r][1] for r in g))
    extra=next(m for m in range(1,50) if max(tail(n+m,k+m-1),tail(n+m-1,k+m-2))<=F(1,20))
    return dict(stages=stages,failed=failed,launch=[int(max(F(*row[2:4]),F(*row[4:6]))<=F(1,20)) for row in stages],extra=extra)


def b14(rng):
    objective = """Audit a multi-season project comparing two caption indexing methods across archive collections. Reconstruct three successive research decisions under a fixed protocol. At registration each record [ID,gain] is independent and audit-valid. In the next season apply all corrections [ID,replacement gain,validity flag], with 0 invalid and 1 valid. In the last season connect IDs in each shared pair. Collapse each connected component to one independent lineage. Never discard failed or invalid evidence. A lineage succeeds only when every member has gain at least 3 and a valid audit.

For each stage with k successes among n lineages use the exact upper binomial tail Pr[X>=k] under X distributed Binomial(n,1/2). Also compute the largest such tail after deleting any single lineage. Launch requires both probabilities at most 1/20. Plan the smallest positive number of additional independent lineages for which launch would hold in the last stage even if one of the new lineages fails and all the others succeed, still applying the deletion rule.

Return an object with stages (three ordered [k,n,tail numerator,tail denominator,worst deletion numerator,worst deletion denominator] rows using reduced fractions), launch (three integers 0 or 1 for reject or launch), failed (the final failing groups as lists of IDs, each list and the outer list lexicographically sorted), and extra (minimum planned number, including the one possible failure)."""
    names=list('ABCDEFGHJKLMNP')
    rng.shuffle(names)
    registry=[[name,rng.randint(0,2) if j<2 else rng.randint(3,8)] for j,name in enumerate(names)]
    correction=[[names[2],rng.randint(-1,2),1],[names[3],rng.randint(3,7),0],[names[4],rng.randint(3,7),1]]
    shared=[[names[0],names[5]],[names[5],names[1]]]
    rng.shuffle(correction)
    rng.shuffle(shared)
    data=dict(registry=sorted(registry),correction=correction,shared=shared)
    return objective,data,dict(draw=1,answer=research(data))


def construct(base):
    tasks=[]
    secret={}
    for i,fn in enumerate([b08,b09,b10,b11,b12,b13,b14],1):
        tid='B%02d'%(i+7)
        goal,data,key=fn(stream(base,'open',tid))
        task=dict(id=tid,area=i,kind='open',goal=goal,data=data)
        need(len(compact(task).split())<=350 and len(compact(key['answer']).split())<=350,'length exceedance')
        tasks.append(task)
        secret[tid]=key
    return tasks,secret
