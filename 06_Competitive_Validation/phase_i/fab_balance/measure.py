"""Compare count vectors inside the registered 72-stage production model."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

from sizing import optimize

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"causal_experiments"))
from run import native
from common import fingerprint
from operations import array_id

P = json.loads((HERE/"protocol.json").read_bytes())


def panel(m, design, seed, days, score_start, normal):
    workload = m.scenarios(seed,days)
    return {"workload_sha256":fingerprint(array_id(workload)),
            "starts":[1300.*max(.78,min(1.2,float(v))) for v in workload["demand"]],
            "output":m.simulate(design,seed,days=days,score_start=score_start,normal_only=normal),
            "from_opening":m.simulate(design,seed,days=days,score_start=0,normal_only=normal)}


def measure(archive):
    historical = json.loads((HERE.parent/"native_models/central/records/D16.json").read_bytes())
    with native(archive,"D16") as (m,reg):
        tools = dict(m.TOOLS)
        design = m.design("fixed_genes",{k:P["genes"] for k in m.SOURCE_OPERATORS})
        proof = {k:optimize(tools,m.VISITS,k=="uniform") for k in ("balanced","uniform")}
        allocations = {k:v["optimum"]["tools"] for k,v in proof.items()}
        allocations["original"] = {k:t[0] for k,t in tools.items()}
        trials = []
        for key,delta in (("reference",0),("contrast",-1)):
            n,*other = tools["EUV"]
            with patch.dict(m.TOOLS, {"EUV":(n+delta,*other)}):
                anchor = panel(m,design,314159,120,45,True)
                if any(anchor["output"][k]!=v for k,v in historical[key].items()):
                    raise ValueError("Original case differs")
                trials.append(anchor)
        rows = []
        for condition in P["conditions"]:
            for seed in P["seeds"]:
                cells = {}
                for arm,counts in allocations.items():
                    modified = {k:(n,*tools[k][1:]) for k,n in counts.items()}
                    with patch.dict(m.TOOLS,modified):
                        plan = m.design("fixed_genes",{k:P["genes"] for k in m.SOURCE_OPERATORS})
                        if plan["network"] != design["network"]:
                            raise ValueError("Layout changed")
                        cells[arm] = panel(m,plan,seed,P["days"],P["score_start"],condition=="normal")
                rows.append({"seed":seed,"condition":condition,"cells":cells})
        return {"protocol_sha256":hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest(),
                "kernel_sha256":reg["registered_kernel_sha256"],
                "simulation_kernel_sha256":hashlib.sha256(Path(sys.modules["fast_kernel"].__file__).read_bytes()).hexdigest(),
                "tools":tools,"visits":m.VISITS,"proof":proof,"allocations":allocations,
                "anchors":trials,"pairs":rows}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    ap.add_argument("--capture",type=Path)
    args=ap.parse_args()
    data=json.dumps(measure(args.archive.resolve()),sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if args.capture:
        with args.capture.open("xb") as f:
            f.write(gzip.compress(data,mtime=0))
    elif data != gzip.decompress((HERE/"observations.json.gz").read_bytes()):
        raise ValueError("Fresh simulation differs")
    print(hashlib.sha256(data).hexdigest())
