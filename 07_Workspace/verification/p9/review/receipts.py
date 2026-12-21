"""P9 packet, stage, meter and prior answer binding checks."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from judge import check,same,encode,digest,sha,read,evaluate,MAX_OUTPUT

STAGES = ("first","later")
BATCH = 16
COUNT = 640


def stdout_size(m,answers):
    fields = {k:m[k] for k in ("items","cpu_us","rss_kib","uid","cores","memory","network")}
    return len(encode(dict(data=answers,meter=fields)))+1


def measurement(m,stage,offset,jobs,answers,kernel,image):
    check(type(m) is dict and m["stage"]==stage and m["image"]==image and
          m["kernel"]==sha(kernel.encode("utf-8")),"worker-id")
    for k in ("start","count","sent","received","uid","memory","cpu_us","rss_kib","host_us"):
        check(type(m[k]) is int,"meter-type")
    check(m["start"]==offset and m["count"]==BATCH==len(jobs)==len(answers)==len(m["items"]),
          "batch-size")
    check(m["network"]==["lo"] and m["uid"]==65534 and m["cores"]=="100000 100000"
          and m["memory"]==384*1024**2,"worker-configuration")
    check(0<m["cpu_us"]<=120000000 and 0<m["rss_kib"]<=384*1024 and m["host_us"]>0,"worker-resource")
    payload = encode(dict(code=kernel,jobs=jobs))
    check(m["wire"]==sha(payload) and m["sent"]==len(payload),"worker-input")
    check(m["response"]==digest(answers) and m["received"]>=len(encode(answers)),"worker-replies")
    check(m["received"]==stdout_size(m,answers),"worker-output-size")
    for entry,packet,answer in zip(m["items"],jobs,answers,strict=True):
        check(type(entry) is dict and type(entry["cpu_us"]) is int and 0<=entry["cpu_us"]<=5000000,
              "project-CPU")
        check(type(entry["bytes"]) is int and entry["bytes"]==len(encode(answer))<=MAX_OUTPUT,
              "project-output")
        check(entry["request"]==digest(packet) and entry["answer"]==digest(answer),"project-integrity")
    check(sum(x["cpu_us"] for x in m["items"])<=m["cpu_us"]+BATCH,"CPU-consistency")


def audit(cases,root,kernel,image):
    results = []
    summaries = {}
    for step in STAGES:
        folder = Path(root)/step
        packets,answers = [read(folder/(part+".json.gz")) for part in ("packets","answers")]
        seal,meters = [read(folder/(part+".json")) for part in ("seal","meters")]
        inputs = [c["first"] for c in cases] if step=="first" else [
            dict(c["first"],**c["later"],previous=v) for c,v in zip(cases,results[0],strict=True)]
        same(packets,inputs,"unregistered-packet-or-predecessor")
        check(type(answers) is list and len(answers)==len(packets)==COUNT,"unaccounted-submission")
        check(type(meters) is list and len(meters)==COUNT//BATCH,"missing-batch")
        same(seal,dict(stage=step,count=COUNT,packets=digest(packets),answers=digest(answers),
                       meters=digest(meters),kernel=sha(kernel.encode("utf-8")),image=image),"stage-seal")
        for j,m in enumerate(meters):
            ids = slice(j*BATCH,(j+1)*BATCH)
            measurement(m,step,j*BATCH,packets[ids],answers[ids],kernel,image)
        items = [item for m in meters for item in m["items"]]
        summaries[step] = dict(seal=seal,frames=len(meters),max_item_cpu=max(e["cpu_us"] for e in items),
                               max_item_bytes=max(e["bytes"] for e in items),
                               sum_item_cpu=sum(e["cpu_us"] for e in items),
                               sum_cpu=sum(m["cpu_us"] for m in meters),
                               sum_wall=sum(m["host_us"] for m in meters),
                               max_rss=max(m["rss_kib"] for m in meters),
                               bytes_returned=sum(m["received"] for m in meters),
                               bytes_sent=sum(m["sent"] for m in meters))
        results.append(answers)
    report = evaluate(cases,*results)
    report["measurements"]=summaries
    return report

