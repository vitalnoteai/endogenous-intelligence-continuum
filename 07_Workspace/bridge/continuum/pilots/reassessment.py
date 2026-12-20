"""Find a counterexample to a learning edit, then retest from clean supports."""
from contextlib import closing
from pathlib import Path
import hashlib
import secrets

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import digest, need
from .. import control
from ..decisions import ID
from ..journal import Journal
from ..sources import Project
from . import successors as s


class Review(Project):
    method: str = Field(pattern=ID, description="Run ID of a completed three-round learning experiment.")


def counterexample(table, stats, expression):
    """For the same fully served workload, a lower cost may tie but must never receive higher loss."""
    for i, row in enumerate(stats):
        values = sorted((t["costs"][i], s.evaluate(expression, x), j)
                        for j, (t, x) in enumerate(zip(table["trials"], row, strict=True)) if x is not None)
        if not values:
            continue
        earlier = values[0]
        for current in values[1:]:
            if current[0] > earlier[0] and current[1] < earlier[1]:
                def point(value):
                    cost, loss, j = value
                    return dict(cost=cost, loss=loss, order=table["trials"][j]["rule"], statistics=row[j])
                return dict(workload=i, cheaper=point(earlier), dearer=point(current))
            earlier = current
    return None


def screen(proposal, table):
    stats = s.statistics(table)
    checked = []
    for attempt in proposal["attempts"]:
        expr = attempt["expression"]
        witness = counterexample(table, stats, expr)
        checked.append(dict(rule=expr, witness=witness, loss=attempt["loss"]))
    eligible = [r for r in checked if not r["witness"]]
    need(eligible, "No admissible edit.")
    return dict(checked=checked, selected=min(eligible, key=lambda r: r["loss"])["rule"],
                excluded=sum(bool(r["witness"]) for r in checked))


def review(j, source, seed):
    need(source.get("type") == "successors" and source["complete"], "Select a completed learning experiment.")
    need(source["version"] == hashlib.sha256(Path(s.__file__).read_bytes()).hexdigest(), "Changed learner.")
    j.begin("reassessment", method=source["run"], commitment=digest(seed))
    meter, checks, retests = [], [], []
    result = dict(type="reassessment", state="incomplete", complete=False, method=source["run"],
                  target="Check learning rules", source=source["seed"], seed=seed, checks=checks,
                  retests=retests, meter=meter, promote=False)
    try:
        seen = set()
        for n, trial in enumerate(source["rounds"]):
            key = f"{source['seed']}/learning/{n}"
            for role in ("fit", "selection", "reset"):
                seen.update(digest(t) for t in s.problems.training(key+"/"+role))
            seen.update(digest(r["task"]) for r in trial["records"])
        def fresh(tasks):
            for t in tasks:
                need(digest(t) not in seen, "Repeated workload.")
                seen.add(digest(t))
            return tasks
        for n, trial in enumerate(source["rounds"]):
            control.checkpoint(f"Checking round {n+1} for learning inversions")
            tasks = s.problems.training(f"{source['seed']}/learning/{n}/fit")
            fit = s.call(s.WORKER, dict(mode="train", tasks=tasks, budget=s.LIMIT), meter)
            need(digest(fit) == trial["curricula"][0], "Development history changed.")
            p = trial["proposal"]
            verdict = screen(p, fit)
            match = next(r for r in verdict["checked"] if r["rule"] == p["child"])
            checks.append(dict(round=n+1, submitted=p["child"], counterexample=match["witness"], **verdict))
        j.event("screen-frozen", decisions=digest(checks))
        for n, check in enumerate(checks):
            if check["selected"] == check["submitted"]:
                continue
            original = source["rounds"][n]["proposal"]["parent"]
            exprs = [original, check["submitted"], check["selected"]]
            for repetition in range(3):
                control.checkpoint(f"Retesting edit {n+1} on fresh support {repetition+1}")
                key = f"{seed}/{n}/{repetition}"
                training = fresh(s.problems.training(key))
                table = s.call(s.WORKER, dict(mode="train", tasks=training, budget=s.LIMIT), meter)
                stats = s.statistics(table)
                policies = [s.acquire(table, stats, expr) for expr in exprs]
                j.event("retest-frozen", training=digest(table), methods=policies)
                demos = [(d, g, v, t) for g in range(12)
                         for d, v, t, _ in s.problems.exam(key+f"/probe/{g}") if v in ("base", "tighter")]
                tasks = fresh([t for _, _, _, t in demos])
                def apply(last):
                    return s.call(s.WORKER, dict(mode="apply", tasks=tasks, budget=s.LIMIT,
                                                rule=policies[0], conditional=last), meter)
                before, after = apply(policies[1]), apply(policies[2])
                submissions = []
                for a, b in zip(before, after, strict=True):
                    need(a[:2] == b[:2], "Control changed.")
                    submissions.append([a[1], a[2], b[2]])
                seal = digest([tasks, submissions])
                j.event("retest-submissions", seal=seal)
                scores = s.call(s.JUDGE, dict(tasks=tasks, submissions=submissions, budget=s.LIMIT), meter)
                need(seal == digest([tasks, submissions]), "Changed retest.")
                records = [dict(domain=d, group=g, variant=v, task=t, submissions=sub, score=score)
                           for (d, g, v, t), sub, score in zip(demos, submissions, scores, strict=True)]
                counts = s.comparison(records)
                j.event("retest-scored", scores=counts)
                retests.append(dict(round=n+1, repetition=repetition+1, policies=policies,
                                    records=records, scores=counts))
        result.update(complete=True, state="measured")
    except (OSError, ValueError) as exc:
        result.update(error=str(exc), state="stopped" if isinstance(exc, control.Stopped) else "incomplete")
    with j.commit(result, [source["run"]]):
        j.claim("reassessment-"+s.problems.VERSION, [seed])
    return result


def run(args):
    with closing(Journal(args.project)) as j:
        _, source = j.record(args.method)
        data = review(j, source, secrets.token_hex(16))
    rejected = sum(bool(r["counterexample"]) for r in data["checks"])
    summary = data.get("error") or (f"Found cost inversions in {rejected} selected rules. "
                                    f"Completed {len(data['retests'])} fresh retests. No deployment.")
    return Result(summary=summary, data=data, sources=[args.method],
                  limitations=["The cost-order check uses development observations. Passing it cannot guarantee transfer."])


SKILLS = [Skill("eic.reassess", "Check learning rules", "Find edits that reward a costlier valid plan. "
                "Repeat the selection without those edits and compare on new workloads.",
                ["Invent", "Validate"], Review, run, persistent=True)]
