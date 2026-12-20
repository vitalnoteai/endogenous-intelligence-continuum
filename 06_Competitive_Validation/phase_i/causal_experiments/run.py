"""Run one preregistered native mechanism experiment in a fresh process."""

import argparse
from contextlib import contextmanager
import gzip
import hashlib
import importlib
import io
from itertools import product
import json
import os
from pathlib import Path
import platform
import sys
import tempfile
from zipfile import ZipFile

from common import encoded
from operations import farm,overhaul
from power import battery,grid_dispatch
from reserves import administrative,reserves


HERE=Path(__file__).resolve().parent
PHASE=HERE.parent
P=json.loads((HERE/"protocol.json").read_bytes())
ROWS=json.loads((PHASE.parents[0]/"phase1/source/source_map.json").read_bytes())["rows"]
FUNCTIONS={"D03":reserves,"D04":reserves,"D07":administrative,"D13":grid_dispatch,
           "D15":battery,"D19":overhaul,"D25":farm}
PROBES={"D03":[.5,1],"D04":[.5,1],"D07":[True,1],"D13":[1.05,1],
        "D15":[.1,1],"D19":[4],"D25":[.75,1]}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def definition(domain):
    return P["D03_D04" if domain in ("D03","D04") else domain]


def reference(domain):
    v=definition(domain)["reference"]
    return v if isinstance(v,list) else [v]


@contextmanager
def native(bundle,domain):
    reg=next(r for r in ROWS if r["domain_id"]==domain)
    with ZipFile(bundle) as outer:
        matches=[n for n in outer.namelist() if Path(n).name==reg["registered_archive"]]
        if len(matches)!=1:
            raise ValueError("Missing unique archive")
        raw=outer.read(matches[0])
    if sha(raw)!=reg["registered_archive_sha256"]:
        raise ValueError("Native archive differs")
    cwd=Path.cwd()
    with ZipFile(io.BytesIO(raw)) as z,tempfile.TemporaryDirectory(prefix="eicfx-") as tmp:
        member=Path(reg["registered_kernel"])
        if sha(z.read(member.as_posix()))!=reg["registered_kernel_sha256"]:
            raise ValueError("Native source differs")
        z.extractall(tmp)
        file=Path(tmp)/member
        top=file.parent
        parts=[file.stem]
        while (top/"__init__.py").exists():
            parts.insert(0,top.name)
            top=top.parent
        sys.path.insert(0,str(top))
        try:
            os.chdir(top)
            mod=importlib.import_module(".".join(parts))
            if Path(mod.__file__).resolve()!=file.resolve():
                raise ValueError("Wrong kernel loaded")
            yield mod,reg
        finally:
            os.chdir(cwd)
            sys.path.pop(0)


def history(domain):
    if domain in ("D13","D15"):
        path=PHASE/"native_models/central/records"/(domain+".json")
        obj=json.loads(path.read_bytes())
        return path,[obj["reference"],obj["contrast"]]
    path=PHASE/"models/observations"/(domain+".json")
    obj=json.loads(path.read_bytes())
    return path,[arm["metrics"] for arm in obj["arms"]]


def indexed(trace):
    index={(t.get("unit","step"),t["index"]):t for t in trace}
    if len(index)!=len(trace):
        raise ValueError("Repeated native trace identity")
    return index


def generate(bundle,domain):
    grid=definition(domain)["grid"]
    expected=set(product(*list(grid.values())[:1 if domain=="D19" else len(grid)]))
    record=[]
    traces=[]
    path,old=history(domain)
    matches=[]
    with native(bundle,domain) as (module,registry):
        for seed in P["seeds"]:
            block=list(FUNCTIONS[domain](module,seed,grid,domain))
            by_factor={tuple(c["factors"]):c for c in block}
            if set(by_factor)!=expected or len(by_factor)!=len(block):
                raise ValueError("Registered factorial cell missing or duplicated")
            base=by_factor[tuple(reference(domain))]
            native_steps=indexed(base["trace"])
            for c in block:
                steps=indexed(c.pop("trace"))
                if steps.keys()!=native_steps.keys() and c["metrics"].get("feasible",True):
                    raise ValueError("Trace identities differ in feasible matched runs")
                traced=[]
                for key,v in steps.items():
                    baseline=native_steps[key]
                    diff={n:x-baseline[n] for n,x in v.items() if n not in ("unit","index")
                          and type(x) in (int,float) and type(baseline[n]) in (int,float)}
                    traced.append(dict(observed=v,delta_from_reference=diff))
                c["trace_rows"]=len(steps)
                traces.append(dict(seed=seed,factors=c["factors"],rows=traced))
                record.append(dict(seed=seed,**c))
            # D25 explicitly varies initial authorized stock, D15 explicitly varies the power schedule.
            for c in block:
                matched=[v for v in block if (domain!="D25" or c["factors"][0]==v["factors"][0])
                         and (domain!="D15" or c["factors"][1]==v["factors"][1])]
                if any(v["workload_sha256"]!=c["workload_sha256"] or
                       v["initial_state_or_fixture_sha256"]!=c["initial_state_or_fixture_sha256"] for v in matched):
                    raise ValueError("Unregistered initial state or workload changed")
            if seed==P["seeds"][0]:
                for factors,original in zip([reference(domain),PROBES[domain]],old,strict=True):
                    metrics=by_factor[tuple(factors)]["metrics"]
                    common=sorted(set(original)&set(metrics))
                    if not common or any(original[k]!=metrics[k] for k in common):
                        raise ValueError(f"Anchor mismatch at {domain}/{factors}: {[k for k in common if original[k]!=metrics[k]]}")
                    matches.append(dict(factors=factors,exact_numeric_fields=common))
    trace=encoded(traces)
    return trace,dict(domain=domain,seeds=P["seeds"],protocol_sha256=sha((HERE/"protocol.json").read_bytes()),
                      source_kernel_sha256=registry["registered_kernel_sha256"],
                      source_archive_sha256=registry["registered_archive_sha256"],python=platform.python_version(),
                      reference_factors=reference(domain),historical_anchor_sha256=sha(path.read_bytes()),
                      anchor_checks=matches,trace_payload_sha256=sha(trace),cases=record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("bundle",type=Path)
    p.add_argument("domain",choices=FUNCTIONS)
    p.add_argument("directory",type=Path)
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    sys.dont_write_bytecode=True
    trace,summary=generate(a.bundle.resolve(),a.domain)
    report=(json.dumps(summary,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    files=[a.directory/(a.domain+".json"),a.directory/(a.domain+"_traces.json.gz")]
    if a.verify:
        if files[0].read_bytes()!=report or gzip.decompress(files[1].read_bytes())!=trace:
            raise ValueError("Native replay differs from published data")
    else:
        a.directory.mkdir(parents=True,exist_ok=True)
        if any(f.exists() for f in files):
            raise ValueError("Refusing to replace previous evidence")
        files[0].write_bytes(report)
        files[1].write_bytes(gzip.compress(trace,mtime=0))
    print(a.domain,len(summary["cases"]),"native cells,",sum(c["trace_rows"] for c in summary["cases"]),"trace rows")
