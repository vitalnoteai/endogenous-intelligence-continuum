"""Independent, no-volume Linux workers for the learning experiments. Only frozen modules travel."""
import ast
import gzip
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
import time

WORK = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK))
from verification.p4.isolated import source, encode, IMAGE, KERNEL, require

BOOT = """
import sys, json, resource, os, hashlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(120,121))
frame = json.load(sys.stdin)
assert hashlib.sha256(frame['code'].encode()).hexdigest()==sys.argv[1]
module = {}
exec(compile(frame['code'],'frozen','exec'),module)
run = module[frame['entry']]
data = [run(packet) for packet in frame['jobs']]
stat=resource.getrusage(resource.RUSAGE_SELF)
cg=Path('/sys/fs/cgroup')
print(json.dumps(dict(data=data,meter=dict(cpu_us=round(1e6*(stat.ru_utime+stat.ru_stime)),
    rss_kib=stat.ru_maxrss,uid=os.getuid(),cores=(cg/'cpu.max').read_text().strip(),
    memory=int((cg/'memory.max').read_text()),network=os.listdir('/sys/class/net'))),
    allow_nan=False,sort_keys=True,separators=(',',':')))
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def kernel(files):
    parts = [source()]
    for name in files:
        tree = ast.parse((KERNEL/(name+".py")).read_text(encoding="utf-8"))
        parts.extend(ast.unparse(n) for n in tree.body if not isinstance(n,ast.ImportFrom) or not n.level)
    return "\n".join(parts)


def write(where, data):
    raw = encode(data)+b"\n"
    with where.open("xb") as f:
        f.write(gzip.compress(raw,compresslevel=6,mtime=0) if where.suffix==".gz" else raw)
    return sha(raw)


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix==".gz" else raw)


def invoke(files, entry, jobs, ledger):
    code = kernel(files)
    key = sha(code.encode())
    frame = encode(dict(code=code,entry=entry,jobs=jobs))
    require(len(frame)<=32_000_000,"Oversize worker input.")
    name = "eic-trial-"+secrets.token_hex(9)
    command = ["docker","run","--rm","-i","--name",name,"--pull=never","--read-only","--network=none",
               "--user=65534:65534","--cap-drop=ALL","--security-opt=no-new-privileges","--ipc=none",
               "--pids-limit=8","--cpus=1","--memory=384m","--memory-swap=384m","--log-driver=none",
               "--entrypoint=python",IMAGE,"-ISB","-c",BOOT,key]
    start=time.monotonic()
    try:
        p=subprocess.run(command,input=frame,capture_output=True,timeout=150)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker","kill",name],capture_output=True,timeout=10)
        raise ValueError("Held after timeout.") from None
    require(p.returncode==0 and len(p.stdout)<=64_000_000,"Worker failure. "+p.stderr.decode(errors="replace")[-540:])
    report = json.loads(p.stdout)
    m = report["meter"]
    require(m["network"]==["lo"] and m["uid"]==65534 and m["cores"]=="100000 100000"
            and m["memory"]==384*1024**2 and len(report["data"])==len(jobs),"Unregistered worker.")
    ledger.append(dict(m,stage=entry,image=IMAGE,kernel=key,wire=sha(frame),sent=len(frame),received=len(p.stdout),
                       host_us=round(1e6*(time.monotonic()-start)),response=sha(encode(report["data"]))))
    return report["data"]
