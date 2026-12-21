"""One-shot sealed stage runner. The controller sees the public requests only."""
import argparse
import ast
import gzip
import hashlib
import json
from pathlib import Path
import secrets
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
sys.path.insert(0,str(WORK))
from verification.p1.sandbox import IMAGE, encode, require

BATCH = 16
COUNT = 640
STAGES = ("first", "later")
FILES = ("materials", "english", "inference", "search", "worker")
BOOT = """
import sys, os, json, resource, hashlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU, (120,121))
def data(obj):
    return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def digest(obj):
    return hashlib.sha256(data(obj)).hexdigest()
def cpu_us():
    usage = resource.getrusage(resource.RUSAGE_SELF)
    return round(1e6*(usage.ru_utime+usage.ru_stime))
packet = json.load(sys.stdin)
assert hashlib.sha256(packet["code"].encode()).hexdigest() == sys.argv[1]
code = compile(packet["code"], "registered", "exec")
outputs, measures = [], []
for job in packet['jobs']:
    scope = {}
    start = cpu_us()
    exec(code,scope)
    result = scope["deliver"](job)
    elapsed = cpu_us()-start
    measures.append(dict(cpu_us=elapsed,bytes=len(data(result)),request=digest(job),answer=digest(result)))
    outputs.append(result)
    del scope
stat = resource.getrusage(resource.RUSAGE_SELF)
cg = Path("/sys/fs/cgroup")
meter = dict(items=measures, cpu_us=round(1e6*(stat.ru_utime+stat.ru_stime)),rss_kib=stat.ru_maxrss,
             uid=os.getuid(),cores=(cg/"cpu.max").read_text().strip(), memory=int((cg/"memory.max").read_text()),
             network=os.listdir("/sys/class/net"))
sys.stdout.buffer.write(data(dict(data=outputs,meter=meter))+b"\\n")
"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(encode(value))


def source():
    """Include only trusted library code. A user's data is never a Python source file."""
    root = WORK/"bridge"/"continuum"
    chunks = ["import operator, itertools"]
    for n in ast.parse((root/"synthesis.py").read_text(encoding="utf-8")).body:
        if (isinstance(n,ast.FunctionDef) and n.name == "programs" or
                isinstance(n,ast.Assign) and getattr(n.targets[0],"id",None) == "OPS"):
            chunks.append(ast.unparse(n))
    for name in FILES:
        body = ast.parse((root/"briefs"/(name+".py")).read_text(encoding="utf-8")).body
        chunks.extend(ast.unparse(n) for n in body if not isinstance(n,ast.ImportFrom) or not n.level)
    return "\n".join(chunks)


def read(path):
    path = Path(path)
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == ".gz" else raw)


def save(path, value):
    raw = encode(value)
    with path.open("xb") as file:
        file.write(gzip.compress(raw, compresslevel=6, mtime=0) if path.suffix == ".gz" else raw+b"\n")


def launch(frame, kernel):
    name = "eic-project-"+secrets.token_hex(9)
    command = ["docker","run","--rm","-i","--name",name,"--pull=never","--read-only","--network=none",
               "--user=65534:65534","--cap-drop=ALL","--security-opt=no-new-privileges","--ipc=none",
               "--pids-limit=8","--cpus=1","--memory=384m","--memory-swap=384m","--log-driver=none",
               "--entrypoint=python",IMAGE,"-ISB","-c",BOOT,kernel]
    start = time.monotonic_ns()
    try:
        result = subprocess.run(command,input=frame,capture_output=True,timeout=150)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker","kill",name],capture_output=True,timeout=10)
        raise RuntimeError("Stage stopped after a worker timeout.") from None
    duration = (time.monotonic_ns()-start)//1000
    require(result.returncode == 0 and len(result.stdout) < 8_000_000,
            "Worker failure. "+result.stderr.decode(errors="replace")[-600:])
    return result.stdout,duration


def batch(stage, start, jobs, code):
    frame = encode(dict(code=code, jobs=jobs))
    kernel = sha(code.encode())
    require(len(frame) < 32_000_000,"Worker input is too large.")
    raw, elapsed = launch(frame,kernel)
    report = json.loads(raw)
    outputs, meter = report["data"],report["meter"]
    require(meter["uid"] == 65534 and meter["cores"] == "100000 100000" and meter["network"] == ["lo"]
            and meter["memory"] == 384*1024**2 and len(jobs) == len(outputs) == len(meter["items"]),
            "Worker policy mismatch.")
    for job,answer,record in zip(jobs,outputs,meter["items"],strict=True):
        require(digest(job) == record["request"] == answer["request"] and digest(answer) == record["answer"]
                and len(encode(answer)) == record["bytes"],"Receipt mismatch.")
    return outputs,dict(meter,stage=stage,start=start,count=len(jobs),kernel=kernel,image=IMAGE,
                        host_us=elapsed,sent=len(frame),received=len(raw),wire=sha(frame),response=digest(outputs))


def execute(packets, stage, folder):
    require(len(packets) == COUNT and len({digest(job) for job in packets}) == COUNT,"Incomplete or duplicate stage.")
    fields = {"goal","files"} if stage == "first" else {"goal","files","change","added","previous"}
    require(all(job.keys() == fields for job in packets),"Examination metadata is forbidden.")
    code = source()
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/"packets.json.gz",packets)
    answers, meters = [], []
    for offset in range(0,COUNT,BATCH):
        part, meter = batch(stage,offset,packets[offset:offset+BATCH],code)
        answers.extend(part)
        meters.append(meter)
        # Keep evidence even if a later batch is interrupted. No silent resubmission.
        save(folder/f"partial-{offset}.json.gz",dict(data=part,meter=meter))
        print(stage,len(answers),"receipts",flush=True)
    save(folder/"answers.json.gz",answers)
    save(folder/"meters.json",meters)
    seal = dict(stage=stage,count=COUNT,packets=digest(packets),answers=digest(answers),
                meters=digest(meters),kernel=sha(code.encode()),image=IMAGE)
    save(folder/"seal.json",seal)
    for offset in range(0,COUNT,BATCH):
        path = folder/f"partial-{offset}.json.gz"
        require(read(path) == dict(data=answers[offset:offset+BATCH],meter=meters[offset//BATCH]),
                "Checkpoint mismatch.")
        path.unlink()
    return seal


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage",choices=STAGES,required=True)
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    args = parser.parse_args()
    print(execute(read(args.input),args.stage,args.out))
