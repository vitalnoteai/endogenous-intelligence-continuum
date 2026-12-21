"""Independent cross-grade of Beta's public specification, by Alpha."""
import itertools, json, math, statistics, sys
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE/"sealed"))
from contracts import Invalid, integer, require, fields, array, grade_transfer
from delivery import same, report, fraction
from grade import load

BETA = "cab6fc11f41b7d81ad4b4b0546ebfd0a255c3f9eef22ef9887ba0bb7a65ea85d"


def rule(number, row):
    if number==1:
        a,b,c=row
        return (a-c)**2-(b-c)**2
    if number==2:
        span,m,w,g=row
        return max(0,(span-2*m+g)//(w+g))
    if number==3:
        p,q,d,s,l=row
        u=max(p,q)
        return (u if u+d<=s else max(u,s+l))+d
    if number==4:
        pos,width=row
        r,x=divmod(pos,width)
        return r*width+(width-1-x if r%2 else x)
    if number==5:
        a,b=row
        return (1 if a>=0 else -1)*((abs(a)*2+b)//(2*b))
    if number==6:
        p,q,b,s=row
        return q if abs(p-q)<b else p+(s if q>p else -s)
    if number==7:
        return abs(row[0]-statistics.median(row[1:]))
    raise ValueError("index")


def exact(answer, reference):
    fields(answer,reference)
    return report({k:same(answer[k],r) for k,r in reference.items()})


def pulse(data):
    worlds=[]
    for b,d,g,h in itertools.product(*(range(low,high+1) for low,high in data["bounds_b_d_g_h"])):
        previous=0
        mismatches=[]
        for tick,signal,value in data["rows"]:
            expected=b+d*tick+g*signal+h*previous
            if expected!=value: mismatches.append((tick,expected))
            previous=signal
        if len(mismatches)==1:
            worlds.append([b,d,g,h,*mismatches[0]])
    candidates=[]
    for p,w in itertools.product(range(5),repeat=2):
        predicted=[b+d*6+g*p+h*w for b,d,g,h,*_ in worlds]
        if len(set(predicted))==len(worlds): candidates.append([2*p+w,p,w,predicted])
    return dict(worlds=sorted(worlds),probe=min(candidates)[1:])


def equipment(data):
    options={}
    for n in range(2,data["slots"]+1):
        for items in itertools.combinations_with_replacement(range(len(data["units"])),n):
            parts=[data["units"][i] for i in items]
            cost,watts,scan,render=map(sum,zip(*parts))
            if watts>data["watts"]: continue
            production=[min(min((scan-u)//s,(render-v)//r) for _,_,u,v in parts) for s,r in data["profiles"]]
            delta=min(o-t for o,t in zip(production,data["orders"]))
            options[tuple(items.count(i) for i in range(4))]=(cost,production,delta)
    best=min((price,-delta) for price,_,delta in options.values() if delta>=0)
    sacrifice=max(delta for price,_,delta in options.values() if price<best[0])
    return options,best,sacrifice


def rack(results, a):
    fields(a,("counts","price","worst","cheaper","cheaper_margin"))
    options,best,sacrifice=results
    for field in ("counts","cheaper"):
        require(array(a[field],4,integer) and tuple(a[field]) in options,"legal "+field)
    price,items,delta=options[tuple(a["counts"])]
    p2,_,d2=options[tuple(a["cheaper"])]
    return report(dict(optimum=(price,-delta)==best, price=same(a["price"],price),
                       worst=same(a["worst"],items), cheaper=p2<price and d2==sacrifice,
                       cheaper_margin=same(a["cheaper_margin"],sacrifice)))


def schedules(data):
    jobs=data["jobs"]
    def optimum(w,blocked,first):
        losses=[]
        for order in itertools.permutations([j for j in range(5) if j!=first]):
            clock,loss=blocked
            for j in order:
                d,due,weight,*release=jobs[j]
                clock=max(release[w],clock)+d
                loss+=weight*max(clock-due,0)
            losses.append(loss)
        return min(losses)
    foresight=[optimum(w,(0,0),None) for w in (0,1)]
    release=data["reveal"]
    require(all(job[0]>=release for job in jobs), "single prefix assumption")
    prefixes=[((release,0),None)]
    for j,(d,due,weight,r1,r2) in enumerate(jobs):
        prefixes.extend(((t+d,weight*max(t+d-due,0)),j) for t in range(max(r1,r2),release))
    penalties=[[optimum(w,p,j) for w in (0,1)] for p,j in prefixes]
    return min((max(row),sum(row)) for row in penalties),foresight


def printer(data, results, a):
    fields(a,("starts","penalties","foresight"))
    optimal,foresight=results
    require(array(a["starts"],2,lambda r:array(r,5,integer)), "schedule dimensions")
    before=[]
    loss=[]
    for w,row in enumerate(a["starts"]):
        penalty=0
        last=0
        for j in sorted(range(5),key=lambda j:row[j]):
            d,due,weight,*r=data["jobs"][j]
            require(row[j]>=max(last,r[w]), "timing")
            last=row[j]+d
            penalty+=weight*max(0,last-due)
        before.append({j:t for j,t in enumerate(row) if t<data["reveal"]})
        loss.append(penalty)
    return report(dict(shared=before[0]==before[1], penalty=same(a["penalties"],loss),
                       optimum=(max(loss),sum(loss))==optimal, foresight=same(a["foresight"],foresight)))


def press(data,a):
    fields(a,("rows","eof","prefixes"))
    table=a["rows"]
    labels=a["eof"]
    paths=a["prefixes"]
    alphabet=data["input_order"]
    initial=alphabet[:2]
    toggle,split=alphabet[2:]
    require(type(table) is list and len(table)==5,"five EOF-distinguishable configurations")
    require(array(labels,5,lambda x:type(x) is str) and labels[0]=="" and set(labels)=={"",*initial,*(x.upper() for x in initial)},"EOF")
    require(array(paths,5,lambda x:type(x) is str),"prefix syntax")
    require(all(array(r,4,lambda p:array(p,2) and integer(p[0]) and 0<=p[0]<5 and type(p[1]) is str) for r in table),"state table")
    for state,pending in enumerate(labels):
        for index,x in enumerate(alphabet):
            if x==split: nxt,out="",pending+x
            elif x==toggle: nxt,out=pending.swapcase(),""
            elif pending.lower()==x: nxt,out=x.upper(),""
            else: nxt,out=x,pending
            target,given=table[state][index]
            require((labels[target],given)==(nxt,out),"transition or output")
        cursor=0
        for x in paths[state]:
            require(x in alphabet,"prefix alphabet")
            cursor=table[cursor][alphabet.index(x)][0]
        require(cursor==state,"reachable prefix")
    return report({"total_reachable_minimal":True})


def pigments(data):
    deck,maxdraw=data["deck"],data["max_draws"]
    hands=[h for h in itertools.product(*(range(n+1) for n in deck)) if sum(h)<=maxdraw]
    policy={}
    def name(h): return "".join(map(str,h))
    def successor(h,j): return tuple(n+int(i==j) for i,n in enumerate(h))
    for hand in sorted(hands,key=sum, reverse=True):
        score=F(sum(a*b for a,b in zip(hand,data["points"]))+data["pair_bonus"]*min(hand[:2]))
        action="S"
        if sum(hand)<maxdraw:
            value=sum(F(u-v,sum(deck)-sum(hand))*policy[successor(hand,j)][0]
                      for j,(u,v) in enumerate(zip(deck,hand)) if u>v)
            if value>score: score,action=value,"D"
        policy[hand]=(score,action)
    cards=[j for j,n in enumerate(deck) for _ in range(n)]
    reach=0
    total=0
    for prefix in itertools.permutations(cards,maxdraw):
        total+=1
        h=(0,0,0)
        for j in prefix:
            if policy[h][1]=="S":break
            h=successor(h,j)
        else:
            reach+=1
    full=F(reach,total)
    rows=[[name(h),x.numerator,x.denominator,op] for h,(x,op) in policy.items()]
    return {"table":sorted(rows),"full":[full.numerator,full.denominator]}


def pigment_table(ref,a):
    fields(a,ref)
    require(type(a["table"]) is list and all(array(row,4) and type(row[0]) is str for row in a["table"]), "table fields")
    return exact(dict(a,table=sorted(a["table"],key=lambda row:row[0])),ref)

def evolve(triple, pos, char):
    a,b,c=triple
    if char=="A": return (pos+a)%7
    if char=="B": return abs(pos-b)
    return 0 if pos==c else pos


def play(model,pos,word):
    for c in word: pos=evolve(model,pos,c)
    return pos


def chime(data):
    models=[m for m in itertools.product(range(1,7),range(1,6),range(1,6))
            if all(play(m,x,w)==y for x,w,y in data["logs"])]
    goal=tuple((data["target"],) for _ in models)
    layer={tuple(tuple(range(7)) for _ in models)}
    widths=[1]
    while goal not in layer:
        layer={tuple(tuple(sorted({evolve(m,p,c) for p in subset})) for m,subset in zip(models,s))
               for s in layer for c in "ABC"}
        widths.append(len(layer))
        require(len(widths)<50,"frontier bound")
    return list(map(list,models)),widths


def melody(data,result,a):
    fields(a,("models","word","frontier"))
    models,widths=result
    word=a["word"]
    require(type(word) is str and len(word)==len(widths)-1 and set(word)<=set("ABC"), "minimal word format")
    return report(dict(models=same(models,a["models"]),frontier=same(widths,a["frontier"]),
                       reset=all(play(model,p,word)==data["target"] for model in models for p in range(7))))


def tails(success,total):
    return F(sum(math.comb(total,k) for k in range(success,total+1)),2**total)


def stage(k,n):
    prob=tails(k,n)
    worst=tails(max(0,k-1),n-1)
    return [k,n,prob.numerator,prob.denominator,worst.numerator,worst.denominator],int(max(prob,worst)<=F(1,20))


def archive(data):
    outcomes={k:v>=3 for k,v in data["registry"]}
    individual=stage(sum(outcomes.values()),len(outcomes))
    outcomes.update({k:(v>=3 and flag==1) for k,v,flag in data["correction"]})
    revised=stage(sum(outcomes.values()),len(outcomes))
    partitions=[{k} for k in outcomes]
    for a,b in data["shared"]:
        connected={a,b}
        connected.update(set().union(*(s for s in partitions if a in s or b in s)))
        partitions=[s for s in partitions if not connected & s] + [connected]
    failed=sorted(sorted(s) for s in partitions if not all(outcomes[p] for p in s))
    n=len(partitions)
    k=n-len(failed)
    combined=stage(k,n)
    rows,launch=zip(individual,revised,combined)
    extra=next(t for t in range(1,1000) if stage(k+t-1,n+t)[1])
    return dict(stages=list(rows),launch=list(launch),failed=failed,extra=extra)


def assemble(path):
    require(sha256(path.read_bytes()).hexdigest()==BETA,"changed Beta tasks")
    tasks=load(path)
    require([t["id"] for t in tasks]==[f"B{i:02}" for i in range(1,15)], "case roster")
    refs={}
    for i,t in enumerate(tasks,1):
        data=t["data"]
        require(t["area"]==(i-1)%7+1 and len(t["goal"].split())<=350,"case format")
        if i<=7:
            rows=data["train"]
            inputs=data["test"]
            require(12<=len(rows)<=40 and 6<=len(inputs)<=12,"row counts")
            require(len({tuple(r[:-1]) for r in rows}|set(map(tuple,inputs)))==len(rows)+len(inputs),"duplicate")
            require(all(rule(i,r[:-1])==r[-1] for r in rows),"mismatch "+t["id"])
            refs[t["id"]]=[rule(i,r) for r in inputs]
        else:
            refs[t["id"]]=[pulse,equipment,schedules,lambda d:None,pigments,chime,archive][i-8](data)
    return tasks,refs


def open_grade(t,ref,a):
    require(len(json.dumps(a,ensure_ascii=False,separators=(",",":")).split())<=350,"word limit")
    i=t["id"]
    if i=="B09": return rack(ref,a)
    if i=="B10": return printer(t["data"],ref,a)
    if i=="B11": return press(t["data"],a)
    if i=="B12": return pigment_table(ref,a)
    if i=="B13": return melody(t["data"],ref,a)
    return exact(a,ref)


def single(t,ref,probes,a):
    try:
        require(a is not None, "missing answer")
        if t["kind"]=="structured":
            return grade_transfer(t["data"],{"targets":ref,"probes":probes},a)
        return open_grade(t,ref,a)
    except Invalid as e:
        return {"pass":False,"failed":[str(e)],"checks":{"valid":False},"detail":{}}


def cross_grade(tasks,refs,heldout,entries):
    for i,t in enumerate(tasks[:7],1):
        samples=heldout[t["id"]]
        require(len(samples)>=20 and all(rule(i,r[:-1])==r[-1] for r in samples),"hidden rule")
        used=[tuple(r[:-1]) for r in t["data"]["train"]+samples]+list(map(tuple,t["data"]["test"]))
        require(len(set(used))==len(used),"hidden duplicates")
    return {s:{t["id"]:single(t,refs[t["id"]],heldout.get(t["id"]),attempt.get(t["id"])) for t in tasks}
            for s,attempt in entries.items()}


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("tasks",type=Path)
    parser.add_argument("--probes",type=Path)
    parser.add_argument("--answers",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    tasks,refs=assemble(args.tasks)
    for item,r in refs.items():
        print(item, r[1:] if item=="B09" else r)
    if args.answers:
        outcome=cross_grade(tasks,refs,load(args.probes),load(args.answers))
        args.output.write_bytes((json.dumps(outcome,indent=2,sort_keys=True)+"\n").encode("utf-8"))
