"""Fresh, private capability panel. This worker imports only the public callable interfaces."""
from collections import Counter
from copy import deepcopy
from functools import cache
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import random
import sys
import importlib.util
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from conventional import library, read, encode
import p4_interpreter as pg

FROZEN_AUTHOR="69668ce184567b84e6e0cbde6e98567a8e8211ffc5946ea0b1b2aa14091728b3"
FROZEN_POOL="c2d7f098c3eb384d00e766797ab83ac9ff43a7aa0e4a0dbae6cd1a03d7520e81"
FAMILIES={"track":("late min/train","separation"),"machine":("late min/part","setup"),
          "tank":("kWh/1000 m3","initial")}
check=pg.require


def fingerprint(x):
    return sha256(encode(x)).hexdigest()


def sequence(seed,name):
    return random.Random(sha256(seed+b":P7-retention:"+name.encode()).digest())


def refuses(probe):
    try:
        probe()
    except ValueError:
        return True
    return False


def task(r,kind):
    result=dict(kind=kind,unit=FAMILIES[kind][0],version="service-1")
    if kind=="tank":
        result.update(initial=500,minimum_head=1,flows=[0,100,200,300,400],
                      demand=[100*r.randint(1,3) for _ in range(5)],
                      rates=r.sample(range(1,19),5),capacity=1200)
    else:
        jobs=[dict(id=f"w{x}",duration=r.randint(1,7),release=r.randrange(15),due=r.randrange(8,33))
              for x in r.sample(range(100,900),5)]
        result.update(jobs=jobs,horizon=75)
        if kind=="track":
            result.update(yard=4,separation=r.randint(1,4))
        else:
            for job in jobs:
                job.update(batch=r.randrange(3),energy=r.randrange(1,11),scrap=r.randrange(4))
            result.update(setup=r.randint(1,4),energy_cap=70,scrap_cap=18)
    return result


def loss(t,plan):
    if len(plan)!=5:
        return None
    if t["kind"]=="tank":
        level=t["initial"]
        total=0
        for q,d,p in zip(plan,t["demand"],t["rates"],strict=True):
            level+=q-d
            if q not in t["flows"] or not 100*t["minimum_head"]<=level<=t["capacity"]:
                return None
            total+=q//100*p
        return total if level==t["initial"] else None
    index={x["id"]:x for x in t["jobs"]}
    if set(plan)!=set(index):
        return None
    time=energy=scrap=total=0
    previous=None
    for i,j in enumerate(plan):
        job=index[j]
        if t["kind"]=="machine":
            gap=0 if i==0 or previous==job["batch"] else t["setup"]
            previous=job["batch"]
            scrap+=job["scrap"]
            energy+=gap+job["energy"]
            if scrap>t["scrap_cap"] or energy>t["energy_cap"]:
                return None
        else:
            gap=0 if not i else t["separation"]
        start=max(time+gap,job["release"])
        if t["kind"]=="track" and sum(index[k]["release"]<=start for k in plan[i+1:])>t["yard"]:
            return None
        time=start+job["duration"]
        if time>t["horizon"]:
            return None
        total+=max(0,time-job["due"])
    return total


def optimum(t):
    plans=product(t["flows"],repeat=5) if t["kind"]=="tank" else permutations(j["id"] for j in t["jobs"])
    return min(v for p in plans if (v:=loss(t,p)) is not None)


def services(seed):
    from bridge.continuum.pilots import worker,feasible
    from bridge.continuum.problem import World
    r=sequence(seed,"operations")
    samples=[task(r,k) for k in FAMILIES for _ in range(8)]
    learner=worker.advance
    worker.advance=feasible.bounded(learner)
    data=[]
    try:
        model=worker.train(samples,48)
        check(len(model["trials"])==51 and sum(t["visits"] for t in model["trials"])<=58752,"training budget")
        world=World()
        others=[]
        for kind in FAMILIES:
            key=FAMILIES[kind][1]
            for i in range(12):
                t=task(r,kind)
                name=f"{kind}_{i}"
                best=optimum(t)
                missing=dict(t,**{key:None})
                impossible=dict(t,**({"demand":[500]*5} if kind=="tank" else {"horizon":1}))
                service=[]
                for policy in ([],model["rule"],model["conditional"]):
                    a=worker.solve(t,policy,48)
                    b=worker.solve(missing,policy,48)
                    c=worker.solve(impossible,policy,48)
                    check(a["status"]=="plan" and 0<a["visits"]<=48 and
                          loss(t,a["plan"])==a["cost"]>=best,"bounded service invalid")
                    check(b["status"]=="request" and b["field"]==key and b["visits"]==0,"fabricated data")
                    check(c["status"]=="infeasible" and c["visits"]==0 and
                          c["certificate"]["required"]>c["certificate"]["available"],"false proof")
                    service.append(dict(plan=a["plan"],cost=a["cost"],visits=a["visits"]))
                first=world.put(name,missing)
                current=world.put(name,t)
                check(first["status"]=="request" and not world.live(first["id"]) and
                      first["id"] in current["invalidated"] and current["status"]=="plan"
                      and current["cost"]==best,"failed correction")
                trial=world.predict(name,current["plan"])
                check(trial["valid"] and trial["cost"]==best,"plan forecast")
                check(refuses(lambda:world.put(name,t,{"energy":"MW"})),"unit mismatch")
                replacement=world.put(name,impossible)
                check(replacement["status"]=="infeasible" and not world.live(current["id"]) and
                      not world.live(trial["id"]) and all(world.live(v) for v in others),"stale or foreign record")
                others.append(replacement["id"])
                data.append(dict(case=fingerprint(t),best=best,service=service,revision=replacement["status"]))
    finally:
        worker.advance=learner
    return dict(P1=dict(validated=3*3*len(data),training=24,receipt=fingerprint(data)),
                P2=dict(validated=len(data),receipt=fingerprint([[d["case"],d["best"]] for d in data])))


def decisions(seed):
    from bridge.continuum import investigation
    r=sequence(seed,"observations")
    outcomes=[]
    for _ in range(24):
        losses=[[r.randint(1,24) for _ in range(5)] for _ in range(12)]
        sensors=[[r.randrange(2) for _ in range(12)] for _ in range(8)]
        @cache
        def best(worlds,remaining,options):
            values=[sum(losses[i][j] for i in worlds) for j in range(5)]
            total=min(values)
            if remaining:
                for q in options:
                    groups=[tuple(i for i in worlds if sensors[q][i]==b) for b in range(2)]
                    if all(groups):
                        allowed=tuple(i for i in options if i!=q)
                        total=min(total,sum(best(g,remaining-1,allowed) for g in groups))
            return total
        optimal=best(tuple(range(12)),3,tuple(range(8)))
        policy=investigation.design(losses,sensors,3)
        observed=[]
        for world in range(12):
            sealed=[]
            asked=[]
            def measure(q):
                check(len(sealed)==len(asked)+1 and sealed[-1]["test"]==q and q not in asked,"unsealed or duplicate")
                asked.append(q)
                return sensors[q][world]
            res=investigation.investigate(losses,sensors,measure,sealed.append,budget=3,frozen=policy)
            check(res["calls"]==len(asked)<=3,"sensor cap")
            observed.append(losses[world][res["plan"]])
        check(sum(observed)==optimal,"inadequate decision curve")
        outcomes.append([fingerprint([losses,sensors]),observed,optimal])
    return dict(P3=dict(validated=24,executions=288,receipt=fingerprint(outcomes)))


def instruments(seed,author,eligible):
    from bridge.continuum import mapping,procedures,gaps,diagnosis,recovery
    current=library()
    r=sequence(seed,"instruments")
    fixed=author.graph(r)
    for p in pg.programs():
        expected=pg.interpret(p,fixed)
        check(encode(procedures.interpret(p,fixed))==encode(expected),"interpreter mismatch")
        check(refuses(lambda:procedures.interpret(p,fixed,expected["steps"]-1)),"step overrun")
    all_rows=[]
    summaries={"P4":[],"P5":[],"P6_retrieval":[],"P6_incidents":[]}
    for label,bank in (("P5",current),("P6_retrieval",eligible)):
        stream=sha256(seed+label.encode()).hexdigest()
        cases,keys,metadata=author.make(bank,stream,12)
        for c,k in zip(cases,keys,strict=True):
            routes=[bank[idx] for idx in k["source"]]
            bound=mapping.bind(mapping.profile(),c["calibration"],current)
            if label=="P5":
                check(bound["trusted"] and bound["programs"]==routes,"retained binding failed")
                bad=mapping.profile()
                bad["edge"].reverse()
                check(refuses(lambda:mapping.bind(bad,c["calibration"],current)),"reversed dependency")
                rows=[dict(graph=row["graph"],label=row["label"]^k["flip"][0]) for row in c["calibration"][0]]
                rows+= [dict(graph=author.reverse(row["graph"]),label=1-row["label"]) for row in rows]
                check(gaps.diagnose(rows)["status"]=="gap","missed observable collision")
                match=procedures.search(rows,procedures.primitives(),540,strict=True)
                check(match["exact"]==1 and match["program"]==routes[0],"failed held inference")
                summaries["P4"].append([fingerprint(rows),match["program"]])
                all_rows.append((rows,routes[0]))
            else:
                check(not bound["trusted"],"invented active source")
                bound=recovery.reassess(dict(calibration=c["calibration"],original=current,
                                             proposals=sorted(current+eligible,key=fingerprint)))
                check(bound["trusted"] and bound["programs"]==routes and bound["tests"]==7264,"coverage recovery")
            result=mapping.transfer_apply(dict(mapping=bound,losses=c["losses"],tests=c["tests"],tentative=False))
            check(result["worlds"]==k["worlds"] and all(c["losses"][w][a]==min(c["losses"][w])
                  for a,w in zip(result["actions"],k["worlds"],strict=True)),"wrong terminal choice")
            summaries[label].append([fingerprint(c),result])
    # Draw training triples with at least two distinct semantic rules.
    # Their derivations remain independent of the live calibration examples.
    for first in range(4):
        triples=[]
        for ix in r.sample(range(len(current)),3):
            sample=author.calibration(r,current,ix,0)
            copies=[dict(graph=author.reverse(row["graph"]),label=1-row["label"]) for row in sample]
            triples.append((sample+copies,current[ix]))
        synthesis=procedures.prepare([row for row,p in triples])
        choices=list(procedures.expand(synthesis["rule"]))
        check(all(p in choices for row,p in triples),"lost source procedure")
    def trace(g,p):
        expected=pg.interpret(p,g)
        return dict(evidence=g,memory=p,representation=expected["paths"],search=expected["scores"],
                    execution=expected["label"])
    for _ in range(16):
        p=r.choice(current)
        g=author.oriented(r,p,0,r.randrange(2))
        correct=trace(g,p)
        wrong=deepcopy(correct)
        wrong["execution"]=1-correct["execution"]
        for branch,sample in (("repair",dict(source=g,trace=wrong)),
                              ("clean",dict(source=g,trace=correct)),("contain",dict(source=None,trace=wrong))):
            opinion=diagnosis.investigate_failure(dict(incident=sample,program=p))
            check(opinion["status"]==branch and opinion["predicted"]==
                  (None if branch=="contain" else correct["execution"]),"corrupt incident handling")
            summaries["P6_incidents"].append([fingerprint(sample),branch])
    return {k:dict(validated=len(v),receipt=fingerprint(v)) for k,v in summaries.items()}


def run(workspace,p6_author,path,out):
    seed=path.read_bytes()
    check(len(seed)==65 and seed[-1:]==b"\n" and len(bytes.fromhex(seed.decode()))==32,"bad draw entropy")
    check(sha256((p6_author/"author.py").read_bytes()).hexdigest()==FROZEN_AUTHOR,"frozen graph generator drift")
    check(sha256((p6_author/"eligible.json").read_bytes()).hexdigest()==FROZEN_POOL,"archived vocabulary drift")
    spec=importlib.util.spec_from_file_location("old_graph_author",p6_author/"author.py")
    author=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(author)
    sys.path.insert(0,str(workspace.resolve()))
    report=dict(entropy_sha256=sha256(seed).hexdigest())
    report.update(services(seed))
    report.update(decisions(seed))
    report.update(instruments(seed,author,read(p6_author/"eligible.json")))
    out.write_bytes(encode(report))
    print("Retention checks passed",fingerprint(report))


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
