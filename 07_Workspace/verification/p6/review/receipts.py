"""Independent P6 worker wire, calibration and actual intervention response audit."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import sys
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from worker_checks import sha,digest,read,encode,worker,kernel,sources,predict,require
from mechanical import ENGINE, local, same
from natural import remedies, ARMS


def archived(workspace, official, eligible):
    programs = {}
    for part in "ABC":
        items = json.loads(zlib.decompress((workspace/"verification"/"p4"/"results"/part/"full-fit.zlib").read_bytes()))
        for item in items:
            p = item["program"]
            require(p == item["evidence"]["method"]["program"],"P4 archival disagreement")
            programs[digest(p)] = p
    require(len(programs)==227 and sorted([p for p in programs.values() if p not in official],key=encode)==eligible,
            "P4 source coverage mismatch")
    return [programs[k] for k in sorted(programs)]


def attempted(rows,pool):
    outcomes = []
    for p in pool:
        predicted = [predict(p,s["graph"],Counter(),"audit") for s in rows]
        for flip in (0,1):
            failed = [i for i,o in enumerate(rows) if predicted[i]!=(flip^o["label"])]
            outcomes.append(dict(body=p,flip=flip,fit_errors=sum(i<12 for i in failed),checks=failed))
    return dict(eligible=[r for r in outcomes if not r["checks"]],tests=len(pool)*16,
                rejected=[r["checks"][0] if r["checks"] else None for r in outcomes],attempts=digest(outcomes))


def mechanical(base, official, cases, workercheck):
    laws = base/"author"/"mechanical"
    require(sha((laws/"interventions.py").read_bytes())==ENGINE,"mutator drift")
    sys.path.insert(0,str(laws.resolve()))
    import interventions
    keys = read(laws/"mech-key.json")
    proposals = read(base/"results"/"proposals.json.gz")
    submitted = read(base/"results"/"mechanical-decisions.json")
    inputs, trials, results = [],[],[]
    tiers = {k:Counter() for k in ("single","clean","pair","ambiguous")}
    disagreements = []
    for case,key,r,s in zip(cases,keys,proposals,submitted,strict=True):
        i = case["slot"]
        p = official[i]
        incident = case["samples"][0]
        inputs.append(dict(incident=incident,program=p))
        trials.append(dict(program=p,samples=case["samples"],proposal=r,seal=digest(r)))
        results.append({k:v for k,v in s.items() if k!="id"})
        require(digest(incident)==r["evidence"] and digest(p)==r["method"],"wrong incident or program")
        require(all(same(s[k],r[k]) for k in ("status","findings","predicted")),"proposal changed")
        detected = local(incident,i)
        require(same(detected,r["findings"]) and r["edits"]==[f["stage"] for f in detected],"wrong proposal")
        category = key["kind"]
        counts = tiers[category]
        counts.update(groups=1)
        if category=="ambiguous":
            require(not r["attempts"] and r["status"]=="contain","ambiguous guess")
            continue
        require(r["restore"]==digest(incident["trace"]) and r["bound"]==5, "missing pre-edit trace")
        subsets = [list(sub) for size in range(len(detected)+1) for sub in combinations(r["edits"],size)]
        require([a["edit"] for a in r["attempts"]]==subsets,"missing counterfactual")
        failed = False
        for attempt in r["attempts"]:
            subset = attempt["edit"]
            actual = interventions.replay(case,key,bypass=subset)[0]
            prediction = attempt["prediction"]
            if category=="pair" and len(subset)==1:
                counts.update(partial_attempts=1,partial_correct=int(same(prediction,actual["execution"])))
                if not same(prediction,actual["execution"]):
                    failed=True
                    disagreements.append(dict(id=case["id"],bypass=subset,predicted=prediction,
                                              observed=actual["execution"]))
            else:
                require(same(prediction,actual["execution"]),"wrong primary response prediction")
                counts.update(required_correct=1)
        counts["all_branch_predictions_correct"] += int(not failed)
    workercheck("investigate_failure",inputs,proposals)
    workercheck("check_repair",trials,results)
    return dict(tiers=tiers,partial_prediction_errors=disagreements)


def check_natural(base, cases, official, prior, trial, workercheck):
    receipts = read(base/"results"/"decisions.json")
    counters = {}
    for arm in ARMS:
        chosen = dict(baseline=official,sham=official[::-1],reversed=official,retry=trial,repair=prior)[arm]
        entries = read(base/"results"/(arm+"-proposals.json.gz"))
        requests, jobs, delivered = [], [], []
        calls = Counter()
        for c,f,d in zip(cases,entries,receipts,strict=True):
            expected = [attempted(rows,chosen) for rows in c["calibration"]]
            require(same(expected,f["findings"]) and f["previous"]==[0,0],"incorrect proposal or old binder")
            require(f["tests"]==32*len(chosen)<=7264 and f["evidence"]==digest(c["calibration"]) and
                    f["policy"]==digest(chosen) and f["restores"]==digest(official),"identity or budget")
            require(f["scope"]=="this calibration only","scope expansion")
            value = d["arms"][arm]
            require(f["trusted"] is all(value["programs"]) and f["change"] is f["trusted"] and
                    all(f[k]==value[k] for k in ("programs","flip")),"unverified activation")
            calls.update(original=384,additional=f["tests"],accepted=int(f["trusted"]),
                         test=8*int(f["trusted"])+sum(b is not None for b in value["banks"]))
            requests.append(dict(original=official,proposals=chosen,calibration=c["calibration"]))
            jobs.append(dict(tests=c["tests"],losses=c["losses"],mapping=f,seal=digest(f)))
            delivered.append(value)
        workercheck("reassess",requests,entries)
        workercheck("deploy",jobs,delivered)
        counters[arm] = calls
    return counters


def run(workspace, base, output):
    ledger = read(base/"results"/"ledger.json")
    code = kernel(workspace)
    workers = ledger["workers"]
    require(len(workers)==12,"unexpected process count")
    checked = []
    def audit(stage,batch,answers):
        entry = workers[len(checked)]
        worker(entry,code,stage,batch,answers)
        checked.append(stage)
    for name,seal in ledger["seals"].items():
        require(sha(encode(read(base/"results"/name)))==seal,"receipt drift")
    official,retry,_,eligible = remedies()
    require(official==[e["body"] for e in sources(workspace)],"P5 lineage mismatch")
    prior = archived(workspace,official,eligible)
    require(digest([official,prior])==ledger["source"],"archive disagreement")
    mech = base/"author"/"mechanical"/"mech.json"
    nat = base/"author"/"natural"/"input.json"
    require(sha(mech.read_bytes())==ledger["mechanical"] and sha(nat.read_bytes())==ledger["natural"],
            "input seal mismatch")
    fault_report = mechanical(base,official,read(mech),audit)
    print(fault_report["tiers"],flush=True)
    counter = check_natural(base,read(nat),official,prior,retry,audit)
    maximum = {k:max(m[k] for m in workers) for k in ("cpu_us","host_us","rss_kib","sent","received")}
    report = dict(workers=checked,maxima=maximum,source_cpu_us=ledger["source_cpu_us"],
                  source_elapsed_us=ledger["source_us"],mechanical=fault_report,natural=counter,
                  kernel=sha(code.encode()))
    output.write_bytes(encode(report))
    print(len(checked),"worker digests verified",counter)


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
