"""Learn a monotone projection, then test reuse against full enumeration and reset controls."""
import argparse
from dataclasses import asdict
import gc
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
sys.path.insert(0,str(HERE.parents[1]/"causal_experiments"))
import search

P = json.loads((HERE/"protocol.json").read_bytes())
V = list(itertools.product(*search.P["operators"].values()))


def group(axes):
    groups = {}
    for v in V:
        groups.setdefault(tuple(x for i,x in enumerate(v) if i not in axes),[]).append(v)
    return groups.values()


def learn():
    raw = gzip.decompress((HERE.parent/"search.json.gz").read_bytes())
    examples = {tuple(x["vector"]):x["hi"] for x in json.loads(raw)["D02"]["designs"]}
    proposals = 0
    for count in range(5,-1,-1):
        for axes in itertools.combinations(range(5),count):
            proposals += 1
            if all(len({examples[v] for v in g})==1 for g in group(axes)):
                return dict(axes=list(axes),proposals=proposals,source="D02",training_designs=len(examples))
    raise ValueError("Incomplete training set")


def capture(bundle):
    from run import native
    learned = learn()
    with native(bundle,"D01") as (m,reg):
        agent = m.Agent(memory=m.Memory("experiment.sqlite"),llm=None)
        agent.memory.save("verified_projection",json.dumps(learned))
        agent = m.Agent(memory=m.Memory("experiment.sqlite"),llm=None)
        out = agent.ask("recall verified_projection")
        action, = out["trace"]["actions"]
        note, = action["result"]
        if not action["admissible"] or json.loads(note["value"])!=learned:
            raise ValueError("Agent recall differs")
        receipt = dict(kernel=reg["registered_kernel_sha256"],tool=action["tool"],
                       action_count=len(out["trace"]["actions"]),retained=json.loads(note["value"]),
                       temporary_sqlite_bytes=agent.memory.db_path.stat().st_size)
        del agent
        gc.collect()
    panels = {}
    with native(bundle,"D03") as (m,reg):
        for d in P["target"]:
            profile = m.PROFILES[int(d[1:])-2]
            panels[d] = [dict(profile=asdict(profile),seed=s,
                         inputs=[[a.critical,a.routine,a.source_factor] for a in m.sample_demands(profile,s)])
                         for s in P["seeds"]]
        return dict(d01=receipt,source=reg["registered_kernel_sha256"],panels=panels)


def solve(rows, axes, verify):
    cache = {}
    calls = rejected = 0
    def lookup(v):
        nonlocal calls
        if v not in cache:
            plants = [search.plant(row,v) for row in rows]
            def feasible(gain):
                nonlocal calls
                for system in plants:
                    calls += 1
                    if search.evaluate(system,gain):
                        return False
                return True
            lo,hi = 1,4
            if not feasible(hi):
                raise ValueError("Outside bracket")
            if feasible(lo):
                hi = lo
            while hi-lo>1e-7:
                mid = (lo+hi)/2
                if feasible(mid):
                    hi=mid
                else:
                    lo=mid
            cache[v]=hi
        return cache[v]
    result = {}
    for g in group(axes):
        common = lookup(g[0])
        if verify and lookup(g[-1])!=common:
            rejected += 1
            result.update({v:lookup(v) for v in g})
        else:
            result.update({v:common for v in g})
    return dict(plant_calls=calls,designs=len(cache),rejected=rejected,answers=[result[v] for v in V])


def study(data):
    reg = json.loads((HERE.parents[1]/"source_inventory/inventory.json").read_bytes())["domains"]
    kernels = {x["domain_id"]:x["kernel_sha256"] for x in reg}
    if (data["d01"]["kernel"]!=kernels["D01"] or data["d01"]["tool"]!="recall_notes"
        or data["d01"]["retained"]!=learn() or not all(kernels[d]==data["source"] for d in P["target"])):
        raise ValueError("Unverified source or recall")
    axes = data["d01"]["retained"]["axes"]
    results = {}
    for d,condition in itertools.product(P["target"],P["conditions"]):
        rows = json.loads(json.dumps(data["panels"][d]))
        if [r["seed"] for r in rows]!=P["seeds"] or any(len(r["inputs"])!=36 for r in rows):
            raise ValueError("Unexpected workload")
        if condition=="charge_limited":
            for row in rows:
                row["profile"]["recharge_cap"] *= .1
        cells = {}
        for name,mask,guard in [("reset",[],True),("generic",range(5),True),
                                 ("retained",axes,True),("unguarded",axes,False)]:
            cell = solve(rows,mask,guard)
            cells[name] = cell
            cell["wrong"] = sum(a!=b for a,b in zip(cell["answers"],cells["reset"]["answers"],strict=True))
            if guard and cell["wrong"]:
                raise ValueError("Unsafe inference")
        results[d+"_"+condition] = cells
    return dict(protocol=hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest(),
                inputs=hashlib.sha256((HERE/"inputs.json").read_bytes()).hexdigest(),
                memory=data["d01"],results=results)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive",type=Path)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    src = HERE/"inputs.json"
    if args.archive:
        captured = capture(args.archive.resolve())
        if not src.exists() and args.write:
            src.write_bytes((json.dumps(captured,indent=2)+"\n").encode())
        if captured!=json.loads(src.read_bytes()):
            raise ValueError("Native transfer inputs differ")
    record = study(json.loads(src.read_bytes()))
    dest = HERE/"results.json"
    if args.write:
        dest.write_bytes((json.dumps(record,indent=2)+"\n").encode())
    if json.loads(dest.read_bytes())!=record:
        raise ValueError("Stored results differ")
    for k,cells in record["results"].items():
        print(k,[(v["designs"],v["plant_calls"],v["wrong"]) for v in cells.values()])
