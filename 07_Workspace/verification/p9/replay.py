"""Verify stage linkage and reproduce every submitted answer from the corresponding Git release."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import zipfile


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def check(test, message):
    if not test:
        raise ValueError(message)


def replay(workspace, generation):
    sys.path.insert(0,str(workspace/"verification"/"p9"))
    from trial import BATCH, COUNT, IMAGE, STAGES, digest, encode, read, sha, source
    code = source()
    candidate = sha(code.encode())
    kernel = compile(code, "registered", "exec")
    root = HERE/"results"/str(generation)
    commitment = read(workspace/"verification"/"p9"/"planning"/f"draw-{generation}.json")
    check(commitment == read(HERE/"planning"/f"draw-{generation}.json"), "Changed draw commitment.")
    initial, prior = None, None
    for stage in STAGES:
        path = root/stage
        packets = read(path/"packets.json.gz")
        answers = read(path/"answers.json.gz")
        meters = read(path/"meters.json")
        check(len(packets) == len(answers) == COUNT == commitment["count"] == len(meters)*BATCH,
              "Missing work.")
        check(len(set(map(digest,packets))) == COUNT,"Duplicate request.")
        check(read(path/"seal.json") == dict(stage=stage,count=COUNT,packets=digest(packets),
              answers=digest(answers),meters=digest(meters),kernel=candidate,image=IMAGE),"Stage receipt changed.")
        if stage == "first":
            initial, prior = packets, answers
            check(digest(packets) == commitment["first"], "Initial packet mismatch.")
        else:
            changes = []
            for job,original,first in zip(packets,initial,prior,strict=True):
                changes.append(dict(change=job["change"],added=job["added"]))
                check(job == dict(original,**changes[-1],previous=first), "Revised evidence disconnected.")
            check(digest(changes) == commitment["later"], "Unregistered amendment.")
        for index,meter in enumerate(meters):
            start = index*BATCH
            batch = packets[start:start+BATCH]
            outputs = answers[start:start+BATCH]
            wire = encode(dict(code=code,jobs=batch))
            body = {k:meter[k] for k in ("cpu_us","rss_kib","uid","cores","memory","network","items")}
            check(meter["start"] == start and meter["count"] == BATCH == len(meter["items"])
                  and meter["stage"] == stage and meter["image"] == IMAGE and meter["kernel"] == candidate
                  and meter["wire"] == sha(wire) and meter["sent"] == len(wire)
                  and meter["received"] == len(encode(dict(data=outputs,meter=body)))+1
                  and meter["response"] == digest(outputs),"Incorrect worker transcript.")
            check(meter["cores"] == "100000 100000" and meter["network"] == ["lo"] and meter["uid"] == 65534
                  and meter["memory"] == 384*1024**2 and meter["cpu_us"] <= 120_000_000
                  and meter["rss_kib"] <= 384*1024 and meter["host_us"] > 0,"Worker limits do not match.")
            for job,answer,record in zip(batch,outputs,meter["items"],strict=True):
                check(record["request"] == answer["request"] == digest(job) and record["answer"] == digest(answer)
                      and record["bytes"] == len(encode(answer)) and record["cpu_us"] >= 0,"Item receipt changed.")
                # Execute the registered code only. Inputs and answers stay plain data.
                scope = {}
                exec(kernel,scope)
                reproduced = scope["deliver"](job)
                check(encode(reproduced) == encode(answer),"Answer changed at "+record["request"])
        print(generation,stage,len(answers),"reproduced,",
              sum(a["status"] == "delivered" for a in answers),"delivered",flush=True)


def series():
    releases = json.loads((HERE/"releases.json").read_bytes())
    check(1 <= len(releases) <= 3, "Invalid attempt count.")
    check({p for p in (HERE/"results").iterdir() if p.is_dir()} ==
          {HERE/"results"/str(g) for g in range(1,len(releases)+1)},
          "A campaign is absent from the history.")
    for index,release in enumerate(releases,1):
        commit = release["commit"]
        check(re.fullmatch("[a-f0-9]{40}",commit) and release["generation"] == index,"Invalid release.")
        with TemporaryDirectory() as temp:
            archive = Path(temp)/"candidate.zip"
            subprocess.run(["git","-C",str(REPO),"archive","--format=zip","-o",str(archive),commit,
                            "07_Workspace/bridge/continuum","07_Workspace/verification/p9",
                            "07_Workspace/verification/p1/sandbox.py","07_Workspace/pilot_contract.py"],check=True)
            with zipfile.ZipFile(archive) as frozen:
                frozen.extractall(temp)
            subprocess.run([sys.executable,"-IB",str(Path(__file__).resolve()),"--workspace",
                            str(Path(temp)/"07_Workspace"),"--generation",str(index)],check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace",type=Path)
    parser.add_argument("--generation",type=int,choices=(1,2,3))
    args = parser.parse_args()
    if args.workspace and args.generation:
        replay(args.workspace,args.generation)
    elif args.workspace or args.generation:
        parser.error("Use both --workspace and --generation for a single archived replay.")
    else:
        series()
