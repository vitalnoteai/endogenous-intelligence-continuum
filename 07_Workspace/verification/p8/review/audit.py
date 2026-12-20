"""Recreate a retired P8 campaign from a frozen author and the sealed artifacts."""
import argparse
import importlib.util
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import history
import laws
import score
import wires


def author_module(source):
    spec = importlib.util.spec_from_file_location("service_source",source/"author.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fixtures(dev, cases, source=None):
    current = {}
    seen = set()
    controls = {"D01":0,"D26":0}
    for i, task in enumerate(dev+cases):
        key = (task["family"],task["site"])
        ids = [tuple(b["pins"]) for b in task["blocks"]]
        laws.check(current.setdefault(key,ids) == ids,"changed site or block order")
        for b in task["blocks"]:
            laws.check(b["name"] not in seen,"reused service identity")
            seen.add(b["name"])
        if source is not None and task["family"] in controls and i >= len(dev):
            # Modify only private answers. Forecast input maps, service selection,
            # public simulations and submitted actions must remain unchanged.
            from copy import deepcopy
            changed = deepcopy(task)
            for blk in changed["blocks"]:
                if task["family"]=="D01":
                    blk["exam"][2] = 7
                    blk["exam"][3] += 123
                else:
                    blk["exam"][2] = [z+12 for z in blk["exam"][2]]
            data = laws.table(task)
            history.same(source.table(changed),data,"exam-dependent public response")
            setting = laws.optimum(data)
            history.same(source.artifact(changed,setting),laws.artifact(task,setting),
                         "outcome-dependent artifact")
            if task["family"]=="D26":
                laws.check(source.private_reading(changed,setting)!=source.private_reading(task,setting),
                           "inert future evaluation")
            controls[task["family"]] += 1
    return {"installation_digest":laws.sha([(f,s,current[f,s]) for f,s in sorted(current)]),
            "exam_perturbations":controls, "block_id_count":len(seen)}


def assess(workspace, source, folder, previous=None):
    seal = score.load(folder/"seal.json")
    g = seal["generation"]
    author = author_module(source)
    prior = score.load(previous/"seal.json") if previous else None
    if previous:
        history.same(score.load(previous/"decision.json"),dict(generation=g-1,seal=wires.stamp(previous/"seal.json"),
                     custody=True,review=True,streak=g-1),"missing approvals")
    dev = sorted(author.development(g),key=history.address)
    jobs = history.preparation(dev,seal,prior)
    tasks = sorted(author.held(g),key=history.address)
    records = score.load(folder/"records.json.gz")
    wr = wires.Wires(workspace,source,folder,previous,seal,dev,jobs,records,tasks)
    logger = fixtures(dev,tasks,author)
    result = score.grade(tasks,seal,records,wire=wr,prior=prior)
    result.update(seal=wires.stamp(folder/"seal.json"), meters=wr.report(), contracts=logger)
    score.brief(result)
    print("Service receipts independently reconstructed",g,result["seal"],flush=True)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ["workspace","source","results","output"]:
        ap.add_argument(key,type=Path)
    ap.add_argument("--previous",type=Path)
    a = ap.parse_args()
    outcome = assess(a.workspace.resolve(),a.source.resolve(),a.results.resolve(),a.previous)
    score.write(a.output,outcome)
    print("Receipt",wires.stamp(a.output))
    if outcome["passed"] is not True:
        raise SystemExit(1)

