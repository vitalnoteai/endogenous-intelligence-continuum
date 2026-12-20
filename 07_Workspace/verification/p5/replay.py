"""Recompute all mappings and all branch choices against the retired P5 evidence."""
from pathlib import Path
import ast
from functools import lru_cache
import subprocess
import sys
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import ARMS,library,policy,application,fitting,transfer_fit,transfer_apply,digest,require,read,sha,encode
from assess import assess
from verification.controlled import source,IMAGE


@lru_cache(None)
def registered_kernel():
    # Regenerate historical wire bytes, but execute today's binding checks below.
    path="530d74d576a3181dbbeaaa6957083b2b0dfd8307:07_Workspace/bridge/continuum/mapping.py"
    old=subprocess.check_output(["git","-C",str(HERE),"show",path])
    parts=[source()]+[ast.unparse(n) for n in ast.parse(old).body
                      if not isinstance(n,ast.ImportFrom) or not n.level]
    return "\n".join(parts)


def validate(stage,jobs,answers,meter):
    code=registered_kernel()
    require(meter["stage"]==stage and meter["wire"]==sha(encode(dict(code=code,entry=stage,jobs=jobs)))
            and meter["response"]==digest(answers) and meter["kernel"]==sha(code.encode())
            and meter["memory"]==384*1024**2 and meter["cores"]=="100000 100000" and meter["uid"]==65534
            and meter["network"]==["lo"] and meter["image"]==IMAGE and 0<meter["cpu_us"]<=120000000,
            "Worker record mismatch.")


def check(path=HERE):
    summaries={}
    records=library()
    for name in "ABC":
        raw=path/"author"/name
        out=path/"results"/name
        batch,keys=read(raw/"input.json"),read(raw/"key.json")
        ledger=read(out/"ledger.json")
        require(len(batch)==384 and sha((raw/"input.json").read_bytes())==ledger["input"]==
                read(HERE/"commitments.json")[name] and records==read(out/"library.json"),"Wrong release.")
        decisions=read(out/"decisions.json")
        require(ledger["decisions"]==sha((out/"decisions.json").read_bytes()),"Changed submission.")
        for arm in ARMS:
            spec=policy(arm,records)
            receipt=ledger["arms"][arm]
            jobs=fitting(batch,spec)
            fits=list(map(transfer_fit,jobs))
            require(read(out/(arm+".json.gz"))==fits and receipt["fit"]==sha(encode(fits)+b"\n"),
                    "Mapping changed before application.")
            validate("transfer_fit",jobs,fits,receipt["workers"][0])
            app=application(batch,spec,fits)
            selected=list(map(transfer_apply,app))
            validate("transfer_apply",app,selected,receipt["workers"][1])
            require(selected==[d["arms"][arm] for d in decisions],"Wrong choice.")
        report=assess(batch,keys,decisions)
        require(report["passed"],"Transfer criterion missed.")
        summaries[name]=report
        print(name,"passed. Largest contribution excluded:",report["excluded"],flush=True)
    return summaries


if __name__=="__main__":
    answer=check()
    if "--record" in sys.argv:
        with (HERE/"assessment.json").open("xb") as f:
            f.write((json.dumps(answer,sort_keys=True,indent=2)+"\n").encode())
    else:
        require(read(HERE/"assessment.json")==answer,"Changed P5 assessment.")
