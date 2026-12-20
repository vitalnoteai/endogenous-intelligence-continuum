"""Capture the registered 60-day pair without editing either native arm."""

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile


HERE=Path(__file__).resolve().parent
PHASE=HERE.parents[2]
sys.path.insert(0,str(PHASE/"models"))
import bindings
import run_native


PROTOCOL=HERE/"protocol.json"
P=json.loads(PROTOCOL.read_bytes())
ROW=run_native.DOMAINS["D23"]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False,
                      default=lambda x:x.item()).encode()


def observe(module,arm):
    config=module.build_config("repair",P["seed"])
    target=module.run.__code__
    if Path(target.co_filename).resolve()!=Path(module.__file__).resolve():
        raise ValueError("Monitor outside the authenticated source")
    rows=[]
    def sample_line(code,line):
        if line not in (152,158):
            return
        frame=sys._getframe(1)
        if code is not target or frame.f_code is not target:
            raise ValueError("Unexpected observation frame")
        v=frame.f_locals
        i=int(v["t"])
        if line==152:
            if len(rows)!=i:
                raise ValueError("Daily matrix order differs")
            x=v["dd"]
            rows.append(dict(day=i,effective_multiplier=float(v["shocks"]),dtype=str(x.dtype),
                             shape=list(x.shape),matrix=x.tolist(),opening_backlog=float(v["back"].sum())))
        else:
            if len(rows)!=i+1 or "served" in rows[-1]:
                raise ValueError("Unpaired daily service measurement")
            rows[-1].update(served=float(v["served"].sum()),closing_backlog=float(v["back"].sum()))
    monitor=sys.monitoring
    monitor.use_tool_id(3,"D23 ordinary demand and service accounting")
    try:
        monitor.register_callback(3,monitor.events.LINE,sample_line)
        monitor.set_local_events(3,target,monitor.events.LINE)
        summary,daily=module.run(config,"routine",P["seed"],days=P["days"],warmup=P["warmup"],
                                 record=True,overload=P["overload"][arm])
    finally:
        monitor.set_local_events(3,target,0)
        monitor.register_callback(3,monitor.events.LINE,None)
        monitor.free_tool_id(3)
    if len(rows)!=P["days"] or len(daily)!=P["days"]-P["warmup"]:
        raise ValueError("Incomplete long-horizon observations")
    fields=("day demand served ontime backlog cash_cost shortage_cost waste generalized_cost energy_kwh").split()
    return dict(observed=rows,daily=[{f:r[f] for f in fields} for r in daily],
                summary={k:v for k,v in summary.items() if k not in ("scenario","family")})


def child(inner,arm,output):
    result={}
    def capture(d,module,seed,is_probe):
        if d!="D23" or seed!=P["seed"] or is_probe!=(arm=="probe"):
            raise ValueError("Registered domain, arm or seed changed")
        result.update(observe(module,arm))
        return result["summary"],None,[]
    with tempfile.TemporaryDirectory() as stage:
        args=SimpleNamespace(domain="D23",inner=inner,arm=arm,output=Path(stage)/"native.json",meter=True)
        with patch.object(bindings,"evaluate",capture):
            run_native.child(args)
    output.write_bytes(encoded(result))


def generate(bundle):
    if ROW["archive_sha256"]!=P["archive_sha256"] or ROW["kernel_sha256"]!=P["kernel_sha256"]:
        raise ValueError("Source identities differ from the registered protocol")
    with ZipFile(bundle) as outer:
        members=[n for n in outer.namelist() if Path(n).name==ROW["archive"]]
        if len(members)!=1:
            raise ValueError("Expected one original D23 archive")
        original=outer.read(members[0])
    if sha(original)!=P["archive_sha256"]:
        raise ValueError("D23 source archive changed")
    arms={}
    with tempfile.TemporaryDirectory() as tmp:
        inner=Path(tmp)/"native.zip"
        inner.write_bytes(original)
        for arm in P["overload"]:
            out=Path(tmp)/(arm+".json")
            subprocess.run([sys.executable,"-B",str(Path(__file__).resolve()),str(inner),
                            "--arm",arm,"--output",str(out)],check=True)
            arms[arm]=json.loads(out.read_bytes())
    return encoded(dict(protocol_sha256=sha(PROTOCOL.read_bytes()),archive_sha256=P["archive_sha256"],
                        kernel_sha256=P["kernel_sha256"],arms=arms))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    ap.add_argument("--arm",choices=P["overload"],help=argparse.SUPPRESS)
    ap.add_argument("--output",type=Path,help=argparse.SUPPRESS)
    ap.add_argument("--write-new",action="store_true")
    a=ap.parse_args()
    if a.arm:
        child(a.archive.resolve(),a.arm,a.output.resolve())
    else:
        payload=generate(a.archive.resolve())
        receipt=HERE/"native.json.gz"
        if a.write_new:
            with receipt.open("xb") as stream:
                stream.write(gzip.compress(payload,mtime=0))
        elif payload!=gzip.decompress(receipt.read_bytes()):
            raise ValueError("Replay differs from recorded outcomes")
        print("D23 60-day native pair, uncompressed SHA-256",sha(payload))
