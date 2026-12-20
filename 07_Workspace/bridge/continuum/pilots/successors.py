"""Evolve a bounded language for how to learn an action ordering. Audit never selects the next edit."""
from contextlib import closing
import hashlib
from pathlib import Path
import secrets

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import digest, need
from .. import control
from ..decisions import ID
from ..journal import Journal
from ..sources import Project
from . import call, JUDGE, LIMIT, WORKER, problems, worker

ATOMS = ("rank", "distance", "miss", "ties")
ROLES = ("original", "parent", "child")
OPERATORS = {"mean": lambda a, b: (a+b)//2, "min": min, "max": max,
             "difference": lambda a, b: abs(a-b), "product": lambda a, b: a*b//51}


class Study(Project):
    method: str = Field(pattern=ID, description="Completed service pilot run from this project.")


def proposals(parent):
    yield parent
    for atom in ATOMS:
        if atom != parent:
            yield atom
            for op in OPERATORS:
                yield [op, parent, atom]


def evaluate(expr, stats, depth=0):
    need(depth <= 3, "Acquisition program too deep.")
    if type(expr) is str:
        need(expr in ATOMS, "Unknown learning statistic.")
        return stats[expr]
    need(type(expr) is list and len(expr) == 3 and type(expr[0]) is str and expr[0] in OPERATORS,
         "Only registered acquisition operators are editable.")
    return OPERATORS[expr[0]](evaluate(expr[1], stats, depth+1), evaluate(expr[2], stats, depth+1))


def statistics(table):
    """Normalize costs separately within each development task. Lower is better."""
    rows = []
    for costs in zip(*(r["costs"] for r in table["trials"]), strict=True):
        valid = [v for v in costs if v is not None]
        lo, hi = min(valid, default=0), max(valid, default=0)
        rows.append([None if v is None else dict(rank=sum(k < v for k in valid),
                     distance=51*(v-lo)//max(1, hi-lo), miss=51*int(v != lo), ties=valid.count(v)-1)
                     for v in costs])
    return rows


def acquire(table, stats, expr):
    rules = [t["rule"] for t in table["trials"]]
    failures = len(rules)*len(stats)
    costs = [[failures + sum(x is not None for x in row) if x is None else evaluate(expr, x)
              for x in row] for row in stats]
    sums = list(map(sum, zip(*costs, strict=True)))
    j = min(range(len(rules)), key=lambda k: (table["trials"][k]["failed"], sums[k], len(rules[k])))
    learned = worker.specialize(table["descriptions"], rules, costs, dict(rule=rules[j], rank_loss=sums[j]))
    if expr == "rank":
        need(learned == table["conditional"], "Original learner changed.")
    return learned


def assess(policy, table, scores):
    indices = {tuple(t["rule"]): i for i, t in enumerate(table["trials"])}
    total = 0
    for first, row in zip(table["descriptions"], scores, strict=True):
        rule = policy
        if type(rule) is dict:
            if not first:
                total += len(indices)*len(scores)
                continue
            rule = rule["left" if first[rule["field"]] <= rule["cut"] else "right"]
        value = row[indices[tuple(rule)]]
        total += value["rank"] if value is not None else len(indices)*len(scores)
    return total


def propose(parent, fit, tune):
    """Fork on development data. Tune by fixed ranks, even if the learner edits its own statistic."""
    stats, scores = statistics(fit), statistics(tune)
    trials = []
    for expr in proposals(parent):
        learned = acquire(fit, stats, expr)
        trials.append(dict(expression=expr, policy=learned, loss=assess(learned, tune, scores)))
    best = min(trials, key=lambda t: t["loss"])
    return dict(parent=parent, child=best["expression"], attempts=trials,
                previous=trials[0]["loss"], selected=best["loss"])


def comparison(records):
    result = {}
    for d in problems.PROFILES:
        rows = [r["score"]["assessments"] for r in records if r["domain"] == d]
        result[d] = {}
        for i, arm in enumerate(ROLES):
            valid = [r[i] for r in rows if r[i]["verdict"] == "valid"]
            result[d][arm] = dict(plans=len(valid), missed=len(rows)-len(valid),
                                  optimal=sum(a["optimal"] for a in valid),
                                  total=sum(a["value"] for a in valid))
            if i < 2:
                pairs = [(r[i]["cost"], r[2]["cost"]) for r in rows
                         if r[i]["verdict"] == r[2]["verdict"] == "valid"]
                result[d][arm].update(paired=len(pairs), wins=sum(c < b for b, c in pairs),
                                      losses=sum(c > b for b, c in pairs))
    return result


def experiment(journal, source, seed):
    need(source.get("type") == "pilots" and source["complete"], "Start with a completed pilot rehearsal.")
    for file in (WORKER, JUDGE, Path(problems.__file__)):
        need(hashlib.sha256(file.read_bytes()).hexdigest() == source["instrument"][file.name],
             "Changed service conditions.")
    version = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    journal.begin("successors", method=source["run"], commitment=digest(seed), version=version)
    meter, rounds = [], []
    report = dict(type="successors", method=source["run"], source=source["policy"],
                  target="Successive learning rules", seed=seed, version=version, rounds=rounds,
                  state="incomplete", complete=False, promote=False, meter=meter)
    parent = "rank"
    seen = {digest(r["task"]) for r in source["records"]}
    seen.update(digest(t) for t in problems.training(source["seed"]))

    def curriculum(key):
        tasks = problems.training(key)
        check_fresh(tasks)
        return call(WORKER, dict(mode="train", tasks=tasks, budget=LIMIT), meter)

    def check_fresh(tasks):
        for task in tasks:
            key = digest(task)
            need(key not in seen, "Repeated service task.")
            seen.add(key)

    try:
        for i in range(3):
            key = f"{seed}/learning/{i}"
            control.checkpoint(f"Proposing learning rule {i+1} of 3")
            fit, tune = curriculum(key+"/fit"), curriculum(key+"/selection")
            proposal = propose(parent, fit, tune)
            child = proposal["child"]
            journal.event("edit-frozen", proposal=digest(proposal), current=parent, candidate=child)
            # No prior action choices or workload costs are used for any of the three new fits.
            support = curriculum(key+"/reset")
            stats = statistics(support)
            rules = ["rank", parent, child]
            policies = [acquire(support, stats, rule) for rule in rules]
            journal.event("acquisitions", data=digest(support), policies=policies)
            control.checkpoint(f"Testing frozen methods {i+1} of 3")
            samples = [(d, g, variant, task) for g in range(12)
                       for d, variant, task, _ in problems.exam(key+f"/test/{g}") if variant in ("base", "tighter")]
            tasks = [r[-1] for r in samples]
            check_fresh(tasks)
            # Keep the frozen pilot executable intact. Repeated controls test deterministic replay.
            def batch(policy):
                return call(WORKER, dict(mode="apply", tasks=tasks, budget=LIMIT, rule=policies[0],
                                         conditional=policy), meter)
            first, second = batch(policies[1]), batch(policies[2])
            submissions = []
            for a, b in zip(first, second, strict=True):
                need(a[:2] == b[:2], "Original plan changed between paired runs.")
                need(policies[1] != policies[2] or a[2] == b[2], "Unchanged policy produced different results.")
                submissions.append([a[1], a[2], b[2]])
            seal = digest([tasks, policies, submissions])
            journal.event("service-submissions", seal=seal)
            scores = call(JUDGE, dict(tasks=tasks, submissions=submissions, budget=LIMIT), meter)
            need(digest([tasks, policies, submissions]) == seal, "Changed proposals.")
            records = [dict(domain=d, group=g, variant=v, task=t, submissions=sub, score=s)
                       for (d, g, v, t), sub, s in zip(samples, submissions, scores, strict=True)]
            counts = comparison(records)
            visits = sum(t["visits"] for dataset in (fit, tune, support) for t in dataset["trials"])
            rounds.append(dict(proposal=proposal, policies=policies, records=records, scores=counts,
                               curricula=list(map(digest, [fit, tune, support])), training_visits=visits,
                               evaluation_visits=sum(s["visits"] for pair in first+second for s in pair)))
            journal.event("research-comparison", scores=counts)
            # Research lineage only. Never select the next starting rule from the audit.
            parent = child
        report.update(complete=True, state="measured")
    except (ValueError, OSError, KeyError) as exc:
        report.update(error=str(exc), state="stopped" if isinstance(exc, control.Stopped) else "incomplete")
        journal.event("successor-failure", reason=report["error"])
    with journal.commit(report, [source["run"]]):
        journal.claim("public-successors-"+problems.VERSION, [seed])
    return report


def run(args):
    with closing(Journal(args.project)) as j:
        _, source = j.record(args.method)
        data = experiment(j, source, secrets.token_hex(16))
    edits = sum(t["proposal"]["child"] != t["proposal"]["parent"] for t in data["rounds"])
    summary = data.get("error") or f"Three fresh comparisons. EIC changed the learning rule {edits} times. No deployment."
    return Result(summary=summary, data=data, sources=[args.method],
                  limitations=["Public synthetic services. The tests reuse task families.",
                               "All attempted edits count. No evidence of lifetime cost savings or external qualification."])


SKILLS = [Skill("eic.successors", "Evolve learning rules", "Propose three successive changes to how EIC "
                "learns a planning method. Reset memory and test against both predecessors.",
                ["Invent", "Validate"], Study, run, persistent=True)]
