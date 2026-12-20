"""P1 only. Run the two public controls or one commitment-bound custodian trial."""
import argparse
from collections import defaultdict
import gzip
import importlib.util
import json
import os
from pathlib import Path
from statistics import mean
import sys
from uuid import uuid4

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regrade
import sandbox as box
from sandbox import (CANDIDATE, JUDGE, WORK, HERE, PROBLEMS, contract, digest, encode, require, sha)


def load(path):
    spec = importlib.util.spec_from_file_location("p1_"+path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


problems = load(PROBLEMS)
ARMS = ("default", "global", "learned")
MARGINS = dict(D21=.20, D04=1., D17=.20)
SECRET = "9a90327fe936dc32cff92115fcaabc3998e9fcfb9705890e500bb6e9702b1190"
PUBLIC = HERE.parent / "continuum" / "pilot-study.json.gz"
BUDGET = contract.LIMIT
PIN = HERE / "freeze.json"
FILES = [Path(__file__).resolve(), HERE / "regrade.py", HERE / "P1_PROTOCOL.md",
         HERE / "REGISTRATION.md", CANDIDATE, JUDGE, PROBLEMS, box.CONTRACT, box.CHILD,
         box.SUPERVISOR, Path(box.__file__).resolve(), PUBLIC]


def identity():
    return dict(image=box.IMAGE, inputs=SECRET, files={f.relative_to(WORK).as_posix(): sha(f.read_bytes())
                                                       for f in FILES})


def pin():
    frozen = contract.loads(PIN.read_bytes())
    require(identity() == frozen, "Changed trial code, protocol or workload.")
    return digest(frozen)


def control_set():
    original = contract.loads(gzip.decompress(PUBLIC.read_bytes()))["evidence"]["result"]
    rows = []
    for i in range(12):
        for d, v, task, missing in problems.exam(f"{original['seed']}/{i}"):
            m = dict(field=missing[0], value=missing[1]) if missing else None
            rows.append(dict(domain=d, group=i, variant=v, task=task, measurement=m))
    return original, rows


def authorize(row):
    d, t, m = row["domain"], row["task"], row["measurement"]
    require(row["variant"] == "missing" and type(m) is dict and set(m) == {"value", "field"},
            "Unauthorized observation.")
    sensor = problems.PROFILES[d][2]
    require(m["field"] == sensor and t[sensor] is None and type(m["value"]) is int, "Unregistered measurement.")
    resolved = dict(t, **{sensor: m["value"]})
    contract.task(resolved)
    return resolved


def validate(rows, training, excluded=()):
    """A related pair may share a lineage only within its own base and tighter group."""
    require(type(rows) is list and len(rows) == 144, "Incomplete set.")
    seen = {contract.canonical(t, family=True): "prior" for t in training}
    require(len(seen) == len(training), "Repeated development family.")
    for r in excluded:
        seen[contract.canonical(r["task"], family=True)] = "prior"
    groups = defaultdict(dict)
    for r in rows:
        require(type(r) is dict and set(r) == {"domain", "group", "variant", "task", "measurement"},
                "Unknown exercise fields.")
        d, c, v, t = r["domain"], r["group"], r["variant"], r["task"]
        contract.integer(c, 0, 11)
        contract.task(t)
        require(d in problems.PROFILES and t["kind"] == problems.PROFILES[d][0]
                and v in ("base", "tighter", "impossible", "missing"), "Unexpected variant.")
        group = groups[d, c]
        require(v not in group, "Duplicate variant.")
        group[v] = t
        family = contract.canonical(t, family=True)
        ownership = (d, c, "pair" if v in ("base", "tighter") else v)
        require(seen.setdefault(family, ownership) == ownership, "Cross-family duplicate or training overlap.")
        if v == "missing":
            group["measured"] = authorize(r)
        else:
            require(r["measurement"] is None and None not in t.values(), "Unapproved measurement field.")
    require(len(groups) == 36, "Missing workload group.")
    for (d, _), group in groups.items():
        regrade.check_group(d, group)


def anonymous(task):
    if "jobs" not in task:
        return dict(task)
    return dict(task, jobs=[dict(j, id=f"slot{i}") for i, j in enumerate(task["jobs"])])


def restore(task, result):
    if "jobs" not in task or result["status"] != "plan":
        return result
    keys = {f"slot{i}": j["id"] for i, j in enumerate(task["jobs"])}
    return dict(result, plan=[keys[action] for action in result["plan"]])


class Log:
    """Only the custodian process owns the log. Restart never erases an exposed attempt."""
    def __init__(self, folder, split, freeze):
        folder = Path(folder)
        folder.mkdir(exist_ok=True, parents=True)
        self.path = folder / (split+".jsonl")
        self.id = uuid4().hex
        self.events = []
        with self.path.open("xb"):
            pass
        self.write("open", split=split, frozen=freeze, initial_memory="empty",
                   human_interventions=0, prior_fitted_models=0, allowed_external_calls=0)

    def write(self, kind, **facts):
        event = dict(trial=self.id, n=len(self.events), kind=kind,
                     previous=digest(self.events[-1]) if self.events else None, **facts)
        with self.path.open("ab") as stream:
            stream.write(encode(event)+b"\n")
            stream.flush()
            os.fsync(stream.fileno())
        self.events.append(event)

    def call(self, action, phase, arm, request):
        require(pin() == self.events[0]["frozen"], "Trial changed mid-run.")
        label = dict(phase=phase, arm=arm, action=action)
        self.write("start", **label, inputs=digest(request))
        r = box.invoke(action, request)
        self.write("finish", **label, output=digest(r.get("data")), meter=r["meter"])
        require(r["meter"]["status"] == "ok", "Failed invocation.")
        return r["data"]


def contrasts(records, full):
    output = {}
    for d, margin in MARGINS.items():
        rows = [r for r in records if r["domain"] == d and r["variant"] in ("base", "tighter", "measured")]
        output[d] = dict(margin=margin)
        for i, reference in enumerate(ARMS[:2]):
            diffs = []
            for c in range(12):
                local = [r["score"]["assessments"] for r in rows if r["cohort"] == c]
                values = [p[i]["value"]-p[2]["value"] for p in local
                          if p[i]["verdict"] == p[2]["verdict"] == "valid"]
                diffs.append(round(mean(values), 6) if len(values) == 3 else None)
            considered = [v for v in diffs if v is not None]
            output[d][reference] = dict(groups=diffs, low=min(considered, default=None),
                high=max(considered, default=None), mean=round(mean(considered), 6) if len(considered) == 12 else None)
    for i in ARMS[:2]:
        safe = full and all(x[i]["mean"] is not None and x[i]["mean"] >= 0 for x in output.values())
        for x in output.values():
            x[i]["meets_margin"] = safe and x[i]["mean"] >= x["margin"]
    return output


def public_inputs():
    original, rows = control_set()
    return [anonymous(t) for t in problems.training(original["seed"])], rows


def execute(log, private):
    training, public = public_inputs()
    policies = {"default": []}
    learned = {}
    for arm, field in (("global", "rule"), ("learned", "conditional")):
        result = log.call("train", "training", arm, dict(mode="train", tasks=training, budget=BUDGET))
        require(len(result["visits"]) == 1224 and sum(result["visits"]) <= 58752, "Training budget.")
        learned[arm] = result
        policies[arm] = result["value"][field]
    require(digest(learned["global"]) == digest(learned["learned"]), "Unequal acquisition data.")
    log.write("freeze", policies=policies, training=digest(training))
    if private:
        raw = Path(private).read_bytes()
        require(sha(raw) == SECRET, "Unregistered private data.")
        inputs = contract.loads(raw)
    else:
        inputs = public
    validate(inputs, training, public if private else ())
    log.write("tasks", commitment=digest(inputs), initial=len(inputs))
    records, stages = [], []
    current = inputs
    for phase in ("initial", "measured"):
        tasks = [r["task"] for r in current]
        allowed = [anonymous(t) for t in tasks]
        packages = []
        for arm, policy in policies.items():
            res = log.call("apply", phase, arm, dict(policy=policy, tasks=allowed, budget=BUDGET))
            require(len(res["visits"]) == len(tasks) == len(res["value"]) and
                    all(0 <= n <= 48 for n in res["visits"]), "Incomplete or over-budget answers.")
            packages.append(res)
        pairs = [[restore(task, result["value"][i]) for result in packages] for i, task in enumerate(tasks)]
        batch = dict(tasks=tasks, submissions=pairs, budget=BUDGET)
        log.write("sealed", phase=phase, predictions=digest(batch))
        scores = log.call("grade", phase, "examiner", batch)
        stages.append(packages)
        next_inputs = []
        for r, p, score in zip(current, pairs, scores, strict=True):
            record = dict(cohort=r["group"], domain=r["domain"], variant=r["variant"],
                          task=r["task"], pair=p, score=score)
            regrade.identical(score, regrade.score_record(record), "examiner disagreement")
            records.append(record)
            if r["variant"] == "missing":
                field = problems.PROFILES[r["domain"]][2]
                require(all(a == dict(verdict="request", field=field) for a in score["assessments"]),
                        "Measurement denied.")
                next_inputs.append(dict(r, task=authorize(r), variant="measured", measurement=None))
        log.write("adjudicated", phase=phase, result=digest(scores), permitted=len(next_inputs))
        current = next_inputs
    result = dict(complete=True, version="service-1", cohorts=12, limit=48, records=records,
                  summary={d: regrade.summarize(records, d) for d in MARGINS})
    independent = regrade.regrade(result, 12)
    require(all(v["declared_visits"] <= 5184 for v in independent["totals"].values()), "Arm budget.")
    body = dict(result=result, training=learned, evaluations=stages, independent=independent,
                effects=contrasts(records, independent["full_service"]))
    log.write("closed", evidence=digest(body), external_qualified=False)
    return dict(evidence=body, events=log.events)


def run(folder, split, private=None):
    require((split == "exam") == bool(private) and split in ("exam", "public1", "public2"), "Wrong split.")
    log = Log(folder, split, pin())
    try:
        receipt = execute(log, private)
        path = log.path.with_suffix(".json.gz")
        with path.open("xb") as file:
            file.write(gzip.compress(encode(receipt), mtime=0))
        print(split, log.id, sha(path.read_bytes()), "service floor:", receipt["evidence"]["independent"]["full_service"])
        return receipt
    except BaseException as exc:
        log.write("held", reason=type(exc).__name__, qualified=False)
        raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--exam", type=Path)
    args = parser.parse_args()
    if args.exam:
        run(args.out, "exam", args.exam)
    else:
        first = run(args.out, "public1")
        second = run(args.out, "public2")
        require(digest(first["evidence"]) == digest(second["evidence"]), "Public controls diverged.")
