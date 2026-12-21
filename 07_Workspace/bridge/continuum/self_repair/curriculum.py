"""Synthesize search priorities from EIC's own lost partial programs."""
import numpy as np
from .language import OPS,run
from .practice import stream,digest
from .search import FEATURES
from .subgoals import Population,signals,order,select,WIDTH

BASE=FEATURES+("balance","parallel","distance","relative","nonzero","scaled")


def examples(rng):
    """Embed a small calculation in a longer one. Only training vectors label the intermediate."""
    while True:
        n=rng.randint(2,5)
        def leaf():
            return "x"+str(rng.randrange(n)) if rng.randrange(4) else rng.randrange(-4,5)
        def grow(e):
            op=rng.choice(OPS)
            if op=="abs":
                return [op,e]
            parts=[e,leaf()]
            if op=="if":
                parts.append(leaf())
            rng.shuffle(parts)
            return [op,*parts]
        small=grow(leaf())
        whole=small
        for _ in range(rng.randint(1,4)):
            whole=grow(whole)
        xs=[[rng.randint(-12,12) for _ in range(n)] for _ in range(24)]
        try:
            ys=[run(whole,x) for x in xs]
            middle=[run(small,x) for x in xs]
        except (ArithmeticError,ValueError):
            continue
        if len(set(ys))<5 or middle==ys or len(set(middle))<2:
            continue
        rows=[x+[y] for x,y in zip(xs,ys)]
        pop=Population(rows,n)
        leaves=list(range(len(pop.expr)))
        start=pop.expand(leaves,leaves)
        vs=pop.mat[start:]
        good=np.flatnonzero((vs==middle).all(axis=1))
        if not len(good) or pop.y.tobytes() in pop.seen:
            continue
        cost=pop.cost[start:]
        return signals(vs,pop.y,cost),cost,int(good[0]),digest([rows,middle])


def retained(rules,cases):
    return [i for i,(f,c,goal,_) in enumerate(cases) if goal in select(rules,f,c,WIDTH)]


def learn(seed,incumbent,count=384,slots=7):
    rng=stream(seed,"unassisted subgoals")
    tasks=[examples(rng) for _ in range(count)]
    seen=set()
    pool=[]
    history=[]
    def propose(rule):
        if digest(rule) not in seen:
            seen.add(digest(rule))
            ranks=[]
            for f,c,goal,_ in tasks:
                rank=order(rule,f,c,WIDTH).tolist()
                ranks.append(rank.index(goal) if goal in rank else WIDTH)
            pool.append((rule,np.array(ranks)))
    propose(incumbent)
    for f in BASE:
        propose(f)
    start=retained([incumbent],tasks)
    lost=set(range(count))-set(start)
    focus=np.array([1+int(i in lost) for i in range(count)])
    # Mutate and recombine expressions that keep useful subgoals early in the queue.
    def rank(item):
        return -np.sum((WIDTH-item[1])*focus)
    for generation in range(3):
        leaders=[r for r,_ in sorted(pool,key=rank)[:6]]
        end=len(pool)+16
        while len(pool)<end:
            propose([rng.choice(["min","max","+","-","*"]),rng.choice(leaders),rng.choice(BASE)])
        best=min(pool,key=rank)
        history.append(dict(rule=best[0],retained=int(np.sum(best[1]<WIDTH))))
    # Allocate each slice of search breadth where it recovers the most missed subgoals.
    active=[]
    allocation=np.zeros(len(pool),dtype=int)
    covered=np.zeros(count,dtype=bool)
    step=WIDTH//slots
    for _ in range(slots):
        def gain(i):
            ranks=pool[i][1]
            limit=(allocation[i]+1)*step
            benefit=np.sum((ranks<limit)*~covered*focus)
            return benefit,np.sum(np.maximum(0,limit-ranks)*~covered*focus),-i
        winner=max(range(len(pool)),key=gain)
        rule,ranks=pool[winner]
        allocation[winner]+=1
        covered|=ranks<allocation[winner]*step
        active.append(rule)
    after=retained(active,tasks)
    return dict(seed=seed,count=count,corpus=digest([r[-1] for r in tasks]),incumbent=incumbent,
                alternatives=[dict(rule=r,hits=int(np.sum(a<WIDTH))) for r,a in pool],
                generations=history,previous=len(start),proposed=active,kept=len(after),
                gained=sorted(set(after)-set(start)),lost=sorted(set(start)-set(after)),
                active=active if len(after)>len(start) else [incumbent])
