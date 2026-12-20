"""Run one predeclared matched contrast on an authenticated native source bundle."""

import argparse
import dataclasses
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import platform
import sys
import tempfile
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
REGISTRY = HERE.parents[2] / "phase1/source/source_map.json"
PROTOCOL = HERE / "protocol.json"
SEED = json.loads(PROTOCOL.read_bytes())["seed"]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def measures(result):
    if isinstance(result,tuple):
        result = result[0]
    selected = {}
    for key,value in result.items():
        if hasattr(value,"item") and getattr(value,"ndim",None)==0:
            value = value.item()
        if isinstance(value,(bool,int)) or (isinstance(value,float) and math.isfinite(value)):
            selected[key] = value
    if not selected:
        raise ValueError("Expected native numeric output")
    return selected


def trace_identity(raw):
    summary = raw[0] if isinstance(raw,tuple) else raw
    trace = raw[1] if isinstance(raw,tuple) else summary.get("trace")
    omitted = {}
    for key,value in summary.items():
        if value is None or (isinstance(value,float) and not math.isfinite(value)):
            omitted[key] = str(value)
    receipt = {"nonfinite_or_null_summary_values":omitted}
    if trace is not None:
        encoded = json.dumps(trace,sort_keys=True,separators=(",",":"),default=lambda x:x.tolist())
        receipt.update(trace_length=len(trace),trace_sha256=digest(encoded.encode()))
    return receipt


def sample(domain, m):
    if domain == "D13":
        g = m.build_grid(m.node_data(),"homeostatic",seed=SEED)
        arms = [m.dispatch(g,dict(type="routine",load_multiplier=x),time_h=0,seed=SEED)
                for x in (1,1.05)]
        return arms, {"load_multiplier":[1.0,1.05]}
    if domain == "D14":
        a = m.Architecture("native_default_reference")
        s = m.scenario(SEED,steps=24,faults=False)
        warmer = dataclasses.replace(s,ambient=s.ambient+2.0)
        return [m.evaluate(a,v,collect=True) for v in (s,warmer)], {"ambient_increment_C":[0,2]}
    if domain == "D15":
        a = m.BASE
        if a.reserve_frac != 0:
            raise ValueError("Reference charge reserve differs")
        return [m.simulate(arch,scenario="normal",seed=SEED,duration_h=24,dt_h=.25)
                for arch in [a,dataclasses.replace(a,reserve_frac=.10)]], {"reserve_fraction":[0,.10]}
    if domain == "D16":
        original = m.TOOLS["EUV"]
        arms = []
        for n in [original[0],original[0]-1]:
            m.TOOLS["EUV"] = (n,*original[1:])
            d = m.design("fixed_genes",{k:.5 for k in m.SOURCE_OPERATORS})
            arms.append(m.simulate(d,SEED,days=120,score_start=45,normal_only=True))
        return arms, {"installed_EUV_tools":[original[0],original[0]-1]}
    if domain == "D17":
        a = m.designs()[0]
        fleet = m.AMR_COUNT
        if fleet != 3:
            raise ValueError("Unexpected reference fleet")
        arms = []
        for count in [fleet,fleet-1]:
            m.AMR_COUNT = count
            arms.append(m.Plant(a,SEED,"normal").run())
        return arms, {"mobile_carriers":[fleet,fleet-1]}
    a = m.ARCHITECTURES[-1]
    return [m.run(a,"NOMINAL",days=2,seed=SEED,save_trace=True,initial_water_kg=x)
            for x in (350,315)], {"starting_water_kg":[350,315]}


def execute(bundle, domain, observations=None, sample_function=sample, protocol=PROTOCOL, seed=SEED):
    spec_row = next(r for r in json.loads(REGISTRY.read_bytes())["rows"] if r["domain_id"]==domain)
    with ZipFile(bundle) as outer:
        matching = [n for n in outer.namelist() if Path(n).name==spec_row["registered_archive"]]
        if len(matching)!=1:
            raise ValueError("Expected one native archive")
        data = outer.read(matching[0])
    if digest(data) != spec_row["registered_archive_sha256"]:
        raise ValueError("Archive SHA-256 mismatch")
    with tempfile.TemporaryDirectory(prefix="native-domain-") as stage, ZipFile(io.BytesIO(data)) as z:
        member = spec_row["registered_kernel"]
        if digest(z.read(member)) != spec_row["registered_kernel_sha256"]:
            raise ValueError("Kernel SHA-256 mismatch")
        # Known source bytes only, with all relative reads/writes confined to scratch.
        z.extractall(stage)
        path = Path(stage)/member
        sys.path.insert(0,str(path.parent))
        spec = importlib.util.spec_from_file_location(path.stem,path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        cwd = Path.cwd()
        try:
            os.chdir(path.parent)
            spec.loader.exec_module(module)
            raw, factor = sample_function(domain,module)
            rows = [measures(v) for v in raw]
            if observations is not None:
                observations.extend(trace_identity(v) for v in raw)
        finally:
            os.chdir(cwd)
            sys.path.pop(0)
    if set(rows[0]) != set(rows[1]):
        raise ValueError("Reference and altered native metric schemas differ")
    return dict(domain=domain,seed=seed,factor=factor,reference=rows[0],contrast=rows[1],
                delta={k:rows[1][k]-v for k,v in rows[0].items() if type(v) is not bool},
                source_archive_sha256=spec_row["registered_archive_sha256"],
                source_kernel_sha256=spec_row["registered_kernel_sha256"],protocol_sha256=digest(protocol.read_bytes()),
                python=platform.python_version(),system=platform.system(),
                packages={k:importlib.metadata.version(k) for k in ("numpy","scipy","networkx","numba","pandas")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle",type=Path)
    parser.add_argument("domain",choices=["D13","D14","D15","D16","D17","D18"])
    parser.add_argument("output",type=Path)
    parser.add_argument("--verify",action="store_true")
    parser.add_argument("--trace-receipt",type=Path)
    args = parser.parse_args()
    traces = [] if args.trace_receipt else None
    result = execute(args.bundle,args.domain,traces)
    if args.verify:
        if result != json.loads(args.output.read_bytes()):
            raise ValueError("Domain replay differs")
    else:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_bytes((json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
    if args.trace_receipt:
        args.trace_receipt.parent.mkdir(parents=True,exist_ok=True)
        receipt = dict(reference_and_contrast=traces,scalar_record_sha256=digest(args.output.read_bytes()),
                       comparison="exact" if args.verify else "first_observation")
        args.trace_receipt.write_bytes((json.dumps(receipt,indent=2,sort_keys=True)+"\n").encode())
    print(args.domain,"matched scalar endpoints",len(result["reference"]))
