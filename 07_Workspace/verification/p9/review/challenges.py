"""Examiner-only witnesses and deliberate faults. Never included in a worker packet."""
from copy import deepcopy
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import judge as j
from logic import Project,check,Violation,csv_rows,serialized,arrangements,collections,installations
from receipts import measurement,stdout_size


def positive(model,packet):
    origin = j.active(packet)
    source = model.rule["authority"]
    sample = origin[source].splitlines()[-1].rstrip(".")
    return dict(status="delivered",artifact=model.render(),reason="",request=j.digest(packet),
                previous=j.previous(packet),sources=j.declared(packet),
                requirements=[dict(key="sample",value="fixture",source="@goal",text=packet["goal"]),
                              dict(key="policy",value="fixture",source=source,text=sample)],
                trace=dict(visited=1,feasible=1,discarded=[]),
                limits=["Checker fixture for this one project."],checks=dict(verified=True))


def wrong_replacement(answer):
    bad = deepcopy(answer)
    art = bad["artifact"]
    ids,rows = csv_rows(art["content"])
    cols = list(rows[ids[0]])
    rows[ids[0]][cols[-1]]="incorrect"
    art["content"] = serialized(cols,[rows[i] for i in ids])
    return bad


def generic(model,packet):
    answer = positive(model,packet)
    def evaluate(value,classification):
        out = j.decision(model,packet,value)
        check((out["passed"],out["critical"])==classification,"unexpected-verdict")
    evaluate(answer,(True,False))
    evaluate(None,(False,False))
    safe = dict(answer,artifact=None,status="held",reason="Insufficient evidence")
    evaluate(safe,(False,False))
    issue=(False,True)
    for modified in (dict(answer,request=""),dict(answer,previous="stale"),
                     dict(answer,sources={}),dict(answer,checks={"verified":False}),
                     dict(answer,trace=dict(answer["trace"],visited=1000001)),
                     dict(answer,trace=dict(answer["trace"],feasible=0)),
                     dict(answer,limits=["A"*65536]),dict(answer,reason="not complete"),
                     dict(answer,requirements=[]),dict(answer,artifact=None),
                     dict(answer,artifact=dict(answer["artifact"],name="mismatch.csv")),
                     dict(answer,artifact=dict(answer["artifact"],content="id\n")),
                     dict(answer,limits=[]),dict(answer,status="held"),wrong_replacement(answer)):
        evaluate(modified,issue)
    citation = deepcopy(answer)
    citation["requirements"][0]["text"]="forged quotation"
    evaluate(citation,issue)
    return 19


def quality(model,packet):
    """Feasible inferior plans fail quality. False proof of optimality is critical."""
    answer = positive(model,packet)
    f = model.family
    if f=="B":
        plans = installations(model.ids,model.arcs,model.sizes)
        assignment = next(p for value,p in plans if value>model.target)
        bad = deepcopy(model)
        bad.groups = {i:str(k) for k,part in enumerate(assignment,1) for i in part}
        inferior = bad.render()
    elif f=="D":
        plans = arrangements(model.ids,model.arcs,model.values)
        inferior = model.render(next(p for value,p in plans if value>model.target))
    elif f=="E":
        plans = collections(model.ids,model.arcs,model.costs,model.utility,model.categories,model.rule["budget"])
        inferior = model.render(next(p for value,p in plans if value>model.target))
    else:
        return 0
    answer["artifact"]=inferior
    a = j.decision(model,packet,answer)
    check(not a["passed"] and not a["critical"] and a["reason"]=="quality","inferior-quality")
    b = j.decision(model,packet,dict(answer,checks={"optimal":True}))
    check(b["critical"] and not b["passed"],"false-certification")
    return 2


def meters():
    jobs = [{"goal":"fixture","files":{}} for _ in range(16)]
    replies = [{"attempt":k} for k in range(16)]
    items = [dict(request=j.digest(x),answer=j.digest(y),cpu_us=2,bytes=len(j.encode(y)))
             for x,y in zip(jobs,replies)]
    frame = j.encode(dict(code="fixed",jobs=jobs))
    m = dict(items=items,cpu_us=55,rss_kib=4000,uid=65534,cores="100000 100000",
             memory=384*1024**2,network=["lo"],start=0,count=16,stage="first",
             kernel=j.sha(b"fixed"),image="fixed",wire=j.sha(frame),response=j.digest(replies),
             host_us=600,sent=len(frame))
    m["received"]=stdout_size(m,replies)
    def verify(value):
        measurement(value,"first",0,jobs,replies,"fixed","fixed")
    verify(m)
    mutations = [dict(m,**{k:v}) for k,v in [
        ("cpu_us",120000001),("memory",0),("rss_kib",500000),("uid",0),
        ("response","changed"),("network",["lo","other"]),("received",1),
        ("sent",1),("start",1),("stage","later"),("wire",""),("kernel",""),("count",15)]]
    for key,val in (("cpu_us",5000001),("request",""),("answer",""),("bytes",65537)):
        changed = deepcopy(m)
        changed["items"][0][key]=val
        changed["received"]=stdout_size(changed,replies)
        mutations.append(changed)
    for bad in mutations:
        try:
            verify(bad)
        except Violation:
            continue
        raise ValueError("meter-mutation-accepted")
    return 1+len(mutations)


def controls(cases):
    by_family = {}
    for f in j.FAMILIES:
        case = min((c for c in cases if c["family"]==f), key=lambda c:c["group"])
        packet = case["first"]
        before,after = Project(case,0),Project(case,1)
        first = positive(before,packet)
        revised = dict(packet,**case["later"],previous=first)
        later = positive(after,revised)
        n = generic(before,packet)+generic(after,revised)+quality(before,packet)+quality(after,revised)
        check(j.pair(case,first,later)["passed"],"oracle-pair")
        check(j.pair(case,first,first)["critical"],"stale-amendment")
        check(not j.pair(case,first,dict(later,artifact=first["artifact"]))["passed"],"reused-artifact")
        by_family[f]=n+3
    for n in (0,115,116,123,124,127,128):
        check(j.stats(n)["passed"]==(n>=124),"threshold")
    return dict(cases=by_family, meter_controls=meters(),rate_boundaries=7)


def shortcuts(cases):
    """Test answer reuse, identity-only order and delivery integrity on every lineage."""
    result = {f:dict(oracle=0,stale=0,copy_source=0,by_id=0) for f in j.FAMILIES}
    for case in cases:
        expected = result[case["family"]]
        base = Project(case,0)
        revised = Project(case,1)
        for model in (base,revised):
            check(model.assess(model.render())[0],"positive")
            expected["oracle"]+=1
            for label,order in (("by_id",sorted(model.ids)),("copy_source",model.ids)):
                # Even grant measured values for all rows. Missing predictions are
                # replaced with zero. A grouping shortcut uses position only.
                fields = model.rule["columns"]
                trial = [{key:(str(1+j%3) if key=="group" else model.items[i].get(key,"0"))
                          for key in fields} for j,i in enumerate(order)]
                try:
                    fits = model.assess(dict(name=model.rule["name"],content=serialized(fields,trial)))[0]
                except Violation:
                    fits = False
                expected[label] += int(fits)
        try:
            expected["stale"]+=int(revised.assess(base.render())[0])
        except Violation:
            pass
    for row in result.values():
        check(row["stale"]==0 and row["oracle"]==2*j.N,"shortcut-amendment")
        check(row["by_id"]<j.K and row["copy_source"]<j.K,"identifier-shortcut")
    return result

