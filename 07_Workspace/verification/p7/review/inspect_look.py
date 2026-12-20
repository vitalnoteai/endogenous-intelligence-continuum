"""Adjudicate one sealed P7 look. No feedback to any learning process."""
import argparse
from collections import Counter
from hashlib import sha256
import importlib.util
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import score
from development import lineage,reconstruct,equal
from reference import partition,encode,require
from conventional import read
from wires import worker,kernel,sha

AUTHOR="1686180c8dfdbf950010c6da1db34155b96694e76612a368fb8bcbe75c595b05"
VALIDATOR="c2cb25d53c9a23796905f58bbb634e1ec6e80255712da13db2d12795f12a9ae8"
LOCKS={"score.py":"c133015afcb6de136c21f0ab89b5b3804e8dccb7e5a623d7d7459cb428495119",
       "reference.py":"18a9569b41127a3c3edbfa251f40cad4c2f40da6394b92e743ec2def24d37e56",
       "retention.py":"5a5010bbf804383f2eae387b8b3f46ed373eac705b16c14a62be4ec9489c352e",
       "t71.py":"3c4af0735652208c0f70498da9dcd040db05beb2fab0d5f445cd84b52ee8f510"}


def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def panel(tasks,seal):
    p,c=seal["parent"],seal["child"]
    learners=[[r,mode] for r,mode in ((score.ANCESTOR,"normal"),(p,"normal"),(c,"normal"),
                (p,"neutral"),(p,"expanded"),(p,"normal"),(c,"normal"),
                (dict(c,priority=p["priority"]),"normal"))]
    batch,answers,details=[],[],[]
    for task in tasks:
        table=task["rows"]
        wire=b"".join(map(bytes,table)).hex()
        batch.append(dict(learners=learners,observations=wire))
        seen,results={},[]
        for rule,mode in learners:
            identity=tuple(rule["features"]),bool(mode=="expanded" or rule["priority"]=="mass")
            if identity not in seen:
                seen[identity]=partition(table,rule["features"],identity[1])
            results.append(seen[identity])
        answers.append(results)
        old,new=results[1],results[2]
        dep=lambda v,i:v["order"][v["owner"][i]]
        changed=[i for i in range(len(table)) if dep(old,i)!=dep(new,i)]
        witness=None
        if changed:
            i=changed[0]
            witness=dict(row=i,former=dep(old,i),current=dep(new,i))
        first=next((j for j,(a,b) in enumerate(zip(old["order"],new["order"])) if a!=b),None)
        if first is None and len(old["order"])!=len(new["order"]):
            first=min(len(old["order"]),len(new["order"]))
        details.append(dict(family=task["family"],group=task["group"],first_different_query=first,
                            changed_dependencies=len(changed),first_dependency=witness,
                            expanded_active=old!=results[4], priority_active=new!=results[7]))
    return batch,answers,details


def run(workspace,source,run_dir,prior,retained,expected,control,report_path):
    for f,d in LOCKS.items():
        require(sha((HERE/f).read_bytes())==d,"registered implementation drift")
    require(retained.read_bytes()==expected.read_bytes(),"prior competence regression")
    limits=read(control)
    require(limits["failed"]==[] and all(limits["checks"].values()) and limits["legal_transitions"]==3172,
            "boundary failure")
    require(sha((source/"author.py").read_bytes())==AUTHOR,"author drift")
    author=module(source/"author.py","evaluation_author")
    first=read(run_dir/"start.json")
    seal=read(run_dir/"seal.json")
    g=first["generation"]
    initial=lineage(g,prior)
    require(equal(first,dict(initial=initial,generation=g,author=AUTHOR)),"initial state mismatch")
    histories=author.development(g)
    require(equal(histories,read(run_dir/"development.json.gz")),"development task drift")
    predicted,jobs=reconstruct(initial,g,histories)
    require(equal(seal,predicted),"selection, charge or typed witness disagreement")
    logger=read(run_dir/"meters.json")
    require(len(logger)==len(jobs)+(12 if seal["eligible"] else 0),"worker roster")
    text=kernel(workspace)
    for j,(op,batch,answers) in enumerate(jobs):
        worker(logger[j],text,op,batch,answers)
    print("Development frontier, proposals, fees and traces verified.",flush=True)
    details=[]
    curves=None
    if seal["eligible"]:
        require(not (run_dir/"hold.json").exists(),"broken look")
        cases=author.held(g)
        provenance=dict(sha256=sha(encode(cases)),seal=sha(encode(seal)),count=384)
        require(equal(read(run_dir/"held.json"),provenance),"held cases/seal drift")
        rows=read(run_dir/"records.json.gz")
        curves=score.grade(cases,seal,rows)
        print("Curve checks",curves["directions"],"passed",curves["passed"],flush=True)
        for j,offset in enumerate(range(0,len(cases),32)):
            batch,expected_plans,meta=panel(cases[offset:offset+32],seal)
            worker(logger[j+len(jobs)],text,"panel",batch,expected_plans)
            details.extend(meta)
        for r,d in zip(rows,details,strict=True):
            data=r["arms"]
            cp=zip(data["parent"]["curve"],data["child"]["curve"])
            d["first_loss_difference"]=next((dict(at=4*k,advantage=x-y) for k,(x,y) in enumerate(cp) if x!=y),None)
            d["terminal_advantage"]=data["parent"]["curve"][-1]-data["child"]["curve"][-1]
        require(any(x["changed_dependencies"] for x in details),"inactive structural edit")
    else:
        require((run_dir/"hold.json").exists() and not (run_dir/"records.json.gz").exists()
                and not (run_dir/"held.json").exists(),"unqualified exposure")
    outcome=bool(curves and curves["passed"])
    report=dict(assessor="independent AI grading reviewer",generation=g,approved=outcome,
                seal=sha((run_dir/"seal.json").read_bytes()),prior=seal["previous"],
                controls=sha(control.read_bytes()),regression=sha(retained.read_bytes()),
                requirement="exact P1 to P6 receipt preservation",statistical=curves,
                development=seal["development"],proposal_trials=len(seal["proposal"]["trials"]),
                development_units=seal["proposal"]["units"],cumulative=seal["cumulative"],
                fee=seal["child_fee"],workers=len(logger),wire_checks=True,
                worker_cpu_us=sum(r["cpu_us"] for r in logger),peak_kib=max(r["rss_kib"] for r in logger),
                sent=sum(r["sent"] for r in logger),received=sum(r["received"] for r in logger),
                maximum_input=max(r["sent"] for r in logger),maximum_response=max(r["received"] for r in logger),
                evidence=details)
    report_path.write_bytes(encode(report))
    print("Review",g,"APPROVE" if outcome else "VETO",report["seal"],sha(encode(report)),flush=True)
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("workspace","source","submission","retention","expected","t71","output"):
        parser.add_argument(name,type=Path)
    parser.add_argument("--prior",type=Path)
    a=parser.parse_args()
    run(a.workspace,a.source,a.submission,a.prior,a.retention,a.expected,a.t71,a.output)
