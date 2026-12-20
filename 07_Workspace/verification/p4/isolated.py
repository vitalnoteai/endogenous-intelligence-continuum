"""Ship the same constrained Python kernel without the workspace, answers or a mounted volume."""
import ast
from hashlib import sha256
from pathlib import Path
import json
import secrets
import subprocess
import time
import sys

WORK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WORK))
from verification.p1.sandbox import IMAGE, encode, require

KERNEL = WORK/"bridge"/"continuum"
FILES = [(KERNEL.parent/"kit"/"engine.py", {"js","digest","need"}),
         (KERNEL/"language"/"induction.py", {"LABELS","encode"}),
         (KERNEL/"investigation.py", {"design","investigate"})]
FILES.extend((KERNEL/(f+".py"), None) for f in ("representations","gaps","procedures","construction"))


def source():
    chunks = ["import json,hashlib,sys,resource,os", "from functools import lru_cache",
              "from math import isfinite", "from pathlib import Path"]
    for path, names in FILES:
        for node in ast.parse(path.read_text(encoding="utf8")).body:
            if isinstance(node, ast.ImportFrom) and node.level:
                continue
            key = node.targets[0].id if isinstance(node,ast.Assign) else getattr(node,"name",None)
            if names is None or key in names:
                chunks.append(ast.unparse(node))
    return "\n".join(chunks)


ENTRY = """
resource.setrlimit(resource.RLIMIT_CPU, (120,121))
payload = json.load(sys.stdin)
compute = {"prepare": prepare, "fit":fit_job, "apply":apply_job}[payload["step"]]
out = [compute(packet) for packet in payload["jobs"]]
cgroup = Path("/sys/fs/cgroup")
u = resource.getrusage(resource.RUSAGE_SELF)
meter = dict(cpu=round(1e6*(u.ru_utime+u.ru_stime)), peak_kib=u.ru_maxrss,
             uid=os.getuid(), net=os.listdir("/sys/class/net"),
             memory=int((cgroup/"memory.max").read_text()), cpu_limit=(cgroup/"cpu.max").read_text().strip())
json.dump(dict(out=out, meter=meter), sys.stdout, allow_nan=False, separators=(",",":"))
"""


def invoke(step, jobs, ledger):
    name = "eic-p4-"+secrets.token_hex(10)
    script = source()+ENTRY
    raw = encode(dict(step=step,jobs=jobs))
    require(len(raw) <= 32_000_000, "Excess input.")
    command = ["docker","run","--rm","-i","--pull=never","--name",name,"--read-only","--network=none",
               "--user=65534:65534","--cap-drop=ALL","--security-opt=no-new-privileges","--ipc=none",
               "--pids-limit=8","--cpus=1","--memory=384m","--memory-swap=384m","--log-driver=none",
               "--entrypoint=python",IMAGE,"-ISB","-c",script]
    start = time.monotonic()
    try:
        p = subprocess.run(command,input=raw,capture_output=True,timeout=150)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker","kill",name],capture_output=True,timeout=10)
        raise ValueError("Held after worker timeout.") from None
    require(p.returncode == 0 and len(p.stdout) <= 64_000_000,
            "Isolated process failed. "+p.stderr.decode(errors="replace")[-600:])
    report = json.loads(p.stdout)
    meta = report["meter"]
    require(meta["memory"] == 384*1024**2 and meta["net"] == ["lo"] and meta["uid"] == 65534
            and meta["cpu_limit"] == "100000 100000","Worker isolation failed.")
    ledger.append(dict(meta,stage=step,wall=round(1e6*(time.monotonic()-start)),
                       kernel=sha256(script.encode()).hexdigest(),request=sha256(raw).hexdigest(),
                       response=sha256(encode(report["out"])).hexdigest(),sent=len(raw),received=len(p.stdout)))
    return report["out"]
