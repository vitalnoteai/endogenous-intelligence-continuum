"""Adversarial regrading controls using only the planning stream."""
from copy import deepcopy
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit
import history
import independent
import laws
import score
import wires


def run(source, folder):
    author = audit.author_module(source)
    tasks = sorted(author.pilot(),key=history.address)
    dev = sorted(author.pilot_development(1),key=history.address)
    seal = score.load(folder/"1.seal.json")
    records = score.load(folder/"1.records.json.gz")
    passed = []
    def fails(name,fn):
        try:
            fn()
        except (ValueError, KeyError, TypeError, IndexError):
            passed.append(name)
            return
        raise ValueError("negative control accepted: "+name)
    def mutated(base, field, value):
        new = deepcopy(base)
        x = new
        for k in field[:-1]:
            x = x[k]
        x[field[-1]] = value
        return new
    def episode(t,r):
        plans,_,design = score.setup(t["family"],seal["domains"][t["family"]])
        site = t["site"]
        score.episode(t,r,plans[site],design["probes"][site],None,True)
    for f in laws.FAMILIES:
        idx = next(i for i,r in enumerate(tasks) if r["family"]==f)
        t,r = tasks[idx],records[idx]
        episode(t,r)
        data = laws.table(t)
        incomplete = next(i for i,y in enumerate(data) if any(z for _,z in y))
        for name, path, bad in (
             ("illegal plan",["setting"],incomplete),("omission",["setting"],None),
             ("missing service",["artifact"],"0"*64),("unit swap",["native","unit"],"wrong"),
             ("false action",["setting"],False),("paid data",["observed"],"0"*64),
             ("prediction",["forecast"],"0"*64),("charge",["queries"],80),
             ("missing cost",["native","numerator"],None),("empty output",["native"],{})):
            changed = mutated(r,["arms","child",*path],bad)
            fails(f+" "+name,lambda:episode(t,changed))
        s = independent.schedule()
        answers = [data[q] for q in s]
        fails(f+" incomplete reference",lambda:independent.solve(answers[:-1]))
        fails(f+" boolean reading",lambda:independent.solve(mutated(answers,[0,0,1],True)))
    fails("lost domain",lambda:score.grade(tasks[:-48],seal,records[:-48],pilot=True))
    fails("missing record",lambda:score.grade(tasks,seal,records[:-1],pilot=True))
    fails("duplicate identity",lambda:score.grade([tasks[1],*tasks[1:]],seal,records,pilot=True))
    for name, path, value in (
            ("unpaid setup",["prior"],0),("discarded proposals",["units"],0),
            ("no audit",["audit","passed"],False),("extra authority",["site"],False),
            ("lost active calibration",["child"],{}),("overwritten induction",["proposal","evidence"],[]),
            ("discarded trials",["proposal","trials"],[])):
        bad = mutated(seal,["domains","D01",*path],value)
        fails(name,lambda:history.preparation(dev,bad,None))
    bad = dict(seal, generation=True)
    fails("boolean generation",lambda:history.preparation(dev,bad,None))
    d1 = next(t for t in tasks if t["family"]=="D01")
    d26 = next(t for t in tasks if t["family"]=="D26")
    for x in [d1,d26]:
        reused = mutated(x,["blocks",0,"exam"],x["blocks"][0]["request"])
        fails(x["family"]+" reused hidden fixture",lambda:laws.table(reused,True))
    t = mutated(d26,["blocks",0,"exam",2],[10000]*8)
    fails("future leak or calibration shift",lambda:laws.table(t,True))
    baseline = laws.table(d26)
    best = laws.optimum(baseline)
    output = laws.verify_exam(d26,baseline,best)
    j = laws.local(d26["blocks"][0]["pins"],best)
    bad = mutated(d26,["blocks",0,"options",j,2],[0]*8)
    fails("D26 collapsed intervals",lambda:laws.table(bad,True))
    defects = audit.fixtures(dev,tasks,author)
    # Exact endpoints. A tie with a practical threshold does not count.
    for ref, threshold, boundary in [("parent",10,90),("original",10,90),("external",-5,105)]:
        for wins in (0,86,87,128):
            rows = [{ref:100,"child":boundary-int(i<wins)} for i in range(128)]
            got = score.contrast(rows,ref,False)
            laws.check(got["passed"] == (wins>=87) and got["wins"] == wins, "sign rule")
            passed.append(ref+" boundary "+str(wins))
    # A deliberately invalid worker resource receipt. Build the correct frame first.
    source_code = "worker"
    stage = "submit"
    jobs, answers = [{"program":None}], [{}]
    wire = laws.canonical(dict(code=source_code,entry=stage,jobs=jobs))
    m = dict(cpu_us=500000,rss_kib=1000,uid=65534,cores="100000 100000",
             memory=384*1024**2,network=["lo"])
    reply = laws.canonical(dict(data=answers,meter=m))+b"\n"
    receipt = dict(m,stage=stage,image=wires.IMAGE,kernel=wires.sha(source_code.encode()),
                   wire=wires.sha(wire),host_us=510000,sent=len(wire),received=len(reply),
                   response=laws.sha(answers))
    wires.worker(receipt,source_code,stage,jobs,answers)
    for field,bad in (("cpu_us",120000001),("rss_kib",500000),("host_us",150000001),
                      ("network",["lo","net"]),("wire",""),("received",0),("memory",0),("uid",0)):
        fails("meter "+field,lambda:wires.worker(dict(receipt,**{field:bad}),source_code,stage,jobs,answers))
    return dict(count=len(passed),checks=passed,perturbations=defects["exam_perturbations"],
                nonadaptive=independent.verify_design())


if __name__=="__main__":
    result = run(Path(sys.argv[1]),Path(sys.argv[2]))
    score.write(sys.argv[3],result)
    print(result["count"],"boundary and mutation checks",result["perturbations"])

