"""Check the retired P4 decision files, recorded production evidence and resource receipts."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import zlib

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p4_grade", HERE/"p4_grade.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
check = v.check
PROGRAMS = sorted(v.p.programs(), key=lambda program: program["hop"])
SEALS = {
    "A":"76fc1f5f6e48dd9c2052f0f3a32ca28c35fc89606654c05cdc50437e3373593d",
    "B":"58accc4e6a643ef0a787e6ce64f26c82b95376f62d1e46974c2110cfbebaeba3",
    "C":"2d5391279c516816a2ecba7038e265825d3225bcdbf436254254391086dbdf01",
}


def h(obj):
    return v.digest(v.s.canonical(obj).encode("ascii"))


def unwrap(path, file_digest, meter):
    raw = zlib.decompress(path.read_bytes())
    check(v.digest(raw) == file_digest, "file seal changed " + path.name)
    data = json.loads(raw, object_pairs_hook=v.s.unique)
    check(h(data) == meter["response"], "output meter mismatch " + path.name)
    check(len(data)==192, "missing group")
    return data


def monitor(data, kernel):
    check(set(data)==set(v.ARMS)|{"shared"}, "resource ledger keys")
    all_calls = [r for block in data.values() for r in block]
    for name, block in data.items():
        expected = ["prepare"] if name=="shared" else ["fit","apply"]
        check([r["stage"] for r in block]==expected, "unexpected stage count")
    for r in all_calls:
        check(r["kernel"]==kernel and r["net"]==["lo"] and r["uid"]==65534, "runtime identity")
        check(r["memory"]==384*1024*1024 and r["cpu_limit"]=="100000 100000","runtime settings")
        check(0<r["cpu"]<=120_000_000 and r["wall"]>0, "CPU allowance")
        check(0<r["peak_kib"]<=384*1024, "memory allowance")
        check(0<r["sent"]<=32_000_000 and 0<r["received"]<=64_000_000, "I/O allowance")
    totals = {}
    for name in v.ARMS:
        charged = data["shared"] + data[name]
        totals[name] = {field:sum(r[field] for r in charged) for field in ("cpu","wall","sent","received")}
        totals[name]["max_peak_kib"] = max(r["peak_kib"] for r in charged)
    return dict(recorded_calls=len(all_calls), physical_cpu_us=sum(r["cpu"] for r in all_calls),
                highest_peak_kib=max(r["peak_kib"] for r in all_calls),
                charged_including_shared_per_arm=totals)


def witness(report, rows):
    check(report["status"]=="gap" and h(rows)==report["evidence"], "unbound contrast")
    i,j = report["witness"]["rows"]
    x,y = rows[i], rows[j]
    a,b = x["graph"],y["graph"]
    check(x["label"]!=y["label"] and a["values"]==b["values"] and a["links"]!=b["links"],
          "unverified contrast")


def fast_labels(rows):
    # Cache reached columns for all 32 training observations and all four path lengths.
    prepared = []
    for row in rows:
        graph = row["graph"]
        cols = list(zip(*graph["values"]))
        layers = []
        paths = graph["links"]
        for _ in range(4):
            layers.append([[tuple(col[i] for i in path) for col in cols] for path in paths])
            paths = [[arc[i] for i in path] for arc,path in zip(graph["links"],paths)]
        prepared.append((cols,layers))
    return prepared


def proposals(record,rows,prepared,source):
    trace = record["trace"]
    check(len(trace)==record["proposals"]==(540 if source else 18), "proposal budget")
    check(sum(len(row[1]) for row in trace)==record["checks"], "reported checks")
    check(h(trace)==record["tested"], "unbound trials")
    wanted = "".join(str(r["label"]) for r in rows)
    exact = 0
    for i,(code,prefix,duplicate) in enumerate(trace):
        if source:
            check(code==PROGRAMS[i], "source search differs from full grammar")
        else:
            v.p.validate_program(code)
        check(0<len(prefix)<=32 and (source or len(prefix)==32), "wrong trace length")
        op = v.p.OPS_IMPL[code["op"]]
        combine = v.p.REDUCE[code["reduce"]]
        a,b,hop=code["a"],code["b"],code["hop"]-1
        for j,symbol in enumerate(prefix):
            cols, layers = prepared[j]
            left, right = layers[hop]
            u = combine(map(op, cols[a], left[b]))
            w = combine(map(op, cols[a], right[b]))
            check(symbol==("-" if u==w else "0" if u>w else "1"), "wrong recorded prediction")
        if source:
            check(prefix[:-1]==wanted[:len(prefix)-1] and (len(prefix)==32 or prefix[-1]!=wanted[len(prefix)-1]),
                  "unexplained source rejection")
        if duplicate is not None:
            check(type(duplicate) is int and 0<=duplicate<i and trace[duplicate][1]==prefix,
                  "broken earlier-outcome link")
        if prefix==wanted:
            exact+=1
    check(exact==record["exact"], "exact-fit count mismatch")
    check(any(t[0]==record["program"] for t in trace),"unproposed program")
    return record["checks"]


def part(name, author, results):
    folder = results/name
    inputs = author/name/"input.json"
    if not inputs.exists():
        inputs = inputs.with_suffix(".json.gz")
    data = inputs.read_bytes()
    if data.startswith(b"\x1f\x8b"):
        import gzip
        data = gzip.decompress(data)
    tasks = json.loads(data)
    def read(filename):
        return json.loads((folder/filename).read_bytes())
    start, seals, ledger = [read(f+".json") for f in ("start","seal","ledger")]
    check(v.digest(data)==start["draw"] and start["arms"]==list(v.ARMS), "wrong start")
    check(seals["decisions"] == v.digest((folder/"decisions.json").read_bytes()) == SEALS[name],
          "decision digest differs")
    decisions = read("decisions.json")
    parents = read("parents.json")
    notes = dict(meters=monitor(ledger,start["kernel"]), decisions_sha256=SEALS[name], source_checks=0,
                 target_checks=0, novel_column_pairs=0, relaxed=0, target_traces=0, source_proposals=0,
                 target_proposals=0, controls_identical=True, public_contrasts_verified=0)
    train = unwrap(folder/"training.zlib",seals["training"],ledger["shared"][0])
    for i,(record,task) in enumerate(zip(train,tasks,strict=True)):
        row = parents[i]
        check(row["domain"]==task["domain"] and row["group"]==task["group"],"source identity")
        check(len(record["support"])==len(row["programs"])==3, "parent count")
        rule = record["rule"]
        check(rule["parents"]==[h(a) for a in row["programs"]], "parent program hashes")
        check(rule["limit"] in (3,9) and rule["effects"]==[], "production range")
        for group,code,example in zip(record["support"],row["programs"],task["sources"],strict=True):
            check(group["program"]==code and group["exact"]>=1, "parent record")
            witness(group["contrast"],example)
            notes["public_contrasts_verified"]+=1
            notes["source_checks"]+=proposals(group,example,fast_labels(example),True)
            notes["source_proposals"]+=group["proposals"]
            local={}
            for key,term in rule["pattern"].items():
                if isinstance(term,dict):
                    var = term["var"]
                    check(rule["variables"][var]=="column" and local.setdefault(var,code[key])==code[key],
                          "binding inconsistent with parent")
                else:
                    check(term==code[key], "parent constant changed")
    cached = {}
    targets = [fast_labels(t["target"]) for t in tasks]
    for arm in v.ARMS:
        fit = unwrap(folder/(arm+"-fit.zlib"),seals["arms"][arm]["fit"],ledger[arm][0])
        apps = unwrap(folder/(arm+"-apply.zlib"),seals["arms"][arm]["application"],ledger[arm][1])
        for i,(f,a,task) in enumerate(zip(fit,apps,tasks,strict=True)):
            decision = decisions[i]["arms"][arm]
            check(decisions[i]["domain"]==task["domain"] and decisions[i]["group"]==task["group"],
                  "decision row identity")
            check(a["decision"]==decision and f["program"]==decision["program"], "switched method")
            code=f["program"]
            if code is not None:
                record=f["evidence"]["fit"]
                check(record["program"]==code, "training record mismatch")
                sig=(i,record["tested"])
                if sig not in cached:
                    cached[sig]=proposals(record,task["target"],targets[i],False)
                else:
                    check(h(record["trace"])==sig[1] and record["checks"]==cached[sig],"reused trace mismatch")
                notes["target_checks"]+=cached[sig]
                notes["target_proposals"]+=record["proposals"]
                test_graphs=[task["probe"]]+v.orientations(task["tests"])
                computed=[v.p.interpret(code,graph) for graph in test_graphs]
                check(h(computed)==h(a["traces"]) and a["predictions"]==[x["label"] for x in computed],
                      "target execution changed")
                notes["target_traces"]+=len(computed)
            if arm=="full":
                rule,method = train[i]["rule"],f["evidence"]["method"]
                witness(f["evidence"]["contrast"],task["target"])
                notes["public_contrasts_verified"]+=1
                check(method["program"]==code and method["origin"]==h(rule) and method["effects"]==[]
                      and method["bound"]==225, "unbound method")
                check(all(code[x]==rule["pattern"][x] for x in ("op","hop","reduce")),
                      "method does not follow learned constants")
                check((code["a"],code["b"]) not in {(x["a"],x["b"]) for x in parents[i]["programs"]},
                      "reused ordered column pair")
                notes["novel_column_pairs"]+=1
                notes["relaxed"]+=int(method["relaxed"])
                for k in ("a","b"):
                    slot = rule["pattern"][k]
                    if isinstance(slot,dict) and not method["relaxed"]:
                        check(method["bindings"][slot["var"]]==code[k], "wrong target binding")
                check(f["evidence"]["fit"]["exact"]>=1, "unfitted full procedure")
            check(len(a["branches"])==2,"missing measurement branch")
            for reading,branch in enumerate(a["branches"]):
                check(branch["calls"]==decision["calls"][reading],"call mismatch")
                if branch["calls"]:
                    check(len(branch["history"])==1 and branch["history"][0]["observed"]==reading
                          and branch["history"][0]["question"]["authorized_by"]==branch["seal"],
                          "unbound observation")
    for pair in (("restored","full"),("procedure","disabled")):
        check(seals["arms"][pair[0]]==seals["arms"][pair[1]], "control replay diverged")
    return notes


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("author",type=Path)
    ap.add_argument("results",type=Path)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    reports={}
    for name in v.PARTS:
        reports[name]=part(name,args.author,args.results)
        print(name, "receipts verified", flush=True)
    args.out.write_bytes((json.dumps(reports,sort_keys=True,indent=2)+"\n").encode("ascii"))


if __name__=="__main__":
    main()
