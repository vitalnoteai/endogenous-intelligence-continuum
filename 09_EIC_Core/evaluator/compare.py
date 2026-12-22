"""Compare ways of running EIC on the same problems, seeds and limits.

    python -m evaluator.compare plan.json folder            declare, run and score (run again to go on after a stop)
    python -m evaluator.compare --example > plan.json       a plan to start from

Three steps that cannot be swapped: `declare` seals what will count as success, `run` makes every attempt and stores what was handed
in without judging it, `score` judges once every planned attempt is there. Every attempt counts, whatever became of it.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import random
import secrets
import shutil
import tempfile
import time

from . import arms, families, stats
from .declare import Ledger, Refused, declare, declared, digest
from .judge import ABSTAINED, CORRECT, RIGHTLY_NOT, UNDECIDED, WRONG, WRONGLY_NOT, judge

CRASHED, TIMED_OUT, STOPPED, BROKE_RULES = "crashed", "timed out", "stopped with the evaluator", "changed what it may not"
OUTCOMES = (CORRECT, RIGHTLY_NOT, ABSTAINED, WRONG, WRONGLY_NOT, UNDECIDED, TIMED_OUT, CRASHED, STOPPED, BROKE_RULES)
CRITICAL = (WRONG, WRONGLY_NOT, BROKE_RULES)            # any of these is an incident by itself, whatever the average says
SAME_TEAM = "The problems were made by the same engineering team as EIC. This is not outside evidence."


def problems_of(plan, secret=None):
    """The problems a plan asks for, without the families it left out beforehand."""
    p, out_ = plan["problems"], {x["family"] for x in plan["exclusions"]}
    if p["set"] == "development":
        made = families.development(p["each"], p.get("seed", 0))
    elif p["set"] == "held out":
        made = families.held_out(secret, p["each"])
    else:
        raise Refused("the set of problems is either development or held out")
    kept = [x for x in made if x["family"] not in out_ and (not p.get("only") or x["family"] in p["only"])]
    if len({x["family"] for x in kept}) != plan["sample"].get("families"):
        raise Refused(f"the plan is for {plan['sample'].get('families')} families and these are {len({x['family'] for x in kept})}")
    return kept


def prepare(folder, plan, repo=arms.REPO):
    """Draw the problems, take a copy of EIC, and declare. The secret of a held-out set is drawn here, and only its mark is in the declaration."""
    folder, secret = Path(folder), None
    if plan["problems"]["set"] == "held out":
        secret = secrets.token_hex(16)
        plan = dict(plan, problems=dict(plan["problems"], secret_mark=digest(secret)))
    plan = dict(plan, arms=[dict(a, snapshot_mark=arms.learned(a["snapshot"])) if a.get("snapshot") else a for a in plan["arms"]])
    with tempfile.TemporaryDirectory() as t:
        mark, problems = arms.pinned(Path(t) / "eic", repo), problems_of(plan, secret)
        if secret and not plan["critical"]:              # which families are drawn is only known now
            plan = dict(plan, critical={p["family"]: 0.0 for p in problems if p["critical"]})
        whole = declare(folder, plan, mark, problems)
        shutil.copytree(Path(t) / "eic", folder / "eic")
        for a in plan["arms"]:                        # the learned state an arm starts from is kept here, so a later change elsewhere does not matter
            if a.get("snapshot"):
                shutil.copy(a["snapshot"], folder / f"{digest(a['name'])[:12]}.db")
    if secret:
        (folder / "secret").write_text(secret, encoding="utf-8")
    return whole


def planned(whole, problems):
    """Every attempt, problem by problem, with the arms in an order drawn anew each time so that none is always first."""
    r, out = random.Random(digest(whole)), []
    pairs = [(i, s) for i in range(len(problems)) for s in whole["seeds"]]
    r.shuffle(pairs)
    for i, s in pairs:
        names = [a["name"] for a in whole["arms"]]
        r.shuffle(names)
        out += [f"{i}|{s}|{n}" for n in names]
    return out


def run(folder, most_seconds=None, say=None):
    """Make the attempts that are still to be made. Nothing is judged and no outcome is shown. Returns how many are left."""
    folder = Path(folder)
    whole, problems, ledger = declared(folder)
    began, by_name = time.monotonic(), {a["name"]: a for a in whole["arms"]}
    store = folder / "attempts"
    store.mkdir(exist_ok=True)
    started, done = ({x["attempt"] for x in ledger.lines() if x["what"] == w} for w in ("started", "ended"))
    for key in started - done:                        # the evaluator itself was stopped in the middle: that attempt is not made again
        _keep(store, ledger, key, dict(ended="stopped", handed={}, broke_the_rules=[], seconds=whole["limits"]["seconds"] + whole["limits"]["grace"], cpu_seconds=0, peak_mb=0))
        done.add(key)
    todo = [k for k in planned(whole, problems) if k not in done]
    kept_apart = arms.apart()
    with tempfile.TemporaryDirectory(prefix="arms-") as t:
        work, copy = Path(t) / "work", Path(t) / "eic"
        work.mkdir()
        shutil.copytree(folder / "eic", copy)
        for p in (Path(t), work):
            p.chmod(0o711)                            # an arm may pass through but not look around
        for n, key in enumerate(todo):
            if most_seconds and time.monotonic() - began > most_seconds:
                return len(todo) - n
            if arms.pinned_mark(copy) != whole["eic"]:
                raise Refused("the copy of EIC is not the one that was declared")
            i, seed, name = key.split("|", 2)
            arm = by_name[name]
            if arm.get("snapshot"):
                arm = dict(arm, snapshot=str(folder / f"{digest(name)[:12]}.db"))
                if arms.learned(arm["snapshot"]) != arm["snapshot_mark"]:
                    raise Refused(f"the learned state {name} starts from is not the one that was declared")
            ledger.add("started", attempt=key)
            got = arms.attempt(arm, problems[int(i)]["asked"], int(seed), whole["limits"], copy, work, kept_apart)
            _keep(store, ledger, key, got)
            if say:
                say(f"{n + 1} of {len(todo)} made")
    return 0


def _keep(store, ledger, key, got):
    text = json.dumps(got)
    (store / f"{digest(key)[:20]}.json").write_text(text, encoding="utf-8")
    ledger.add("ended", attempt=key, mark_of_attempt=digest(got))


def outcome(problem, got):
    """What one attempt comes to. A frozen arm that changed something has failed, however good its answer."""
    if got["broke_the_rules"]:
        return dict(outcome=BROKE_RULES, why="; ".join(got["broke_the_rules"]))
    if got["ended"] != "finished":
        return dict(outcome={"timed out": TIMED_OUT, "stopped": STOPPED}.get(got["ended"], CRASHED), why=got["handed"].get("crashed") or got.get("said", "")[-300:])
    return judge(problem["asked"], got["handed"], problem["truth"], problem["witness"])


def score(folder, mark=None):
    """Judge everything that was handed in, against the declaration as it was sealed, once every planned attempt is there."""
    folder = Path(folder)
    whole, problems, ledger = declared(folder, mark)
    lines = ledger.lines()
    held = whole["problems"]["set"] == "held out"
    if held and any(x["what"] == "scored" for x in lines):
        raise Refused("held-out problems are scored once")
    marks = {x["attempt"]: x["mark_of_attempt"] for x in lines if x["what"] == "ended"}
    missing = [k for k in planned(whole, problems) if k not in marks]
    if missing:
        raise Refused(f"{len(missing)} planned attempts have not been made; nothing is judged before all are there")
    rows = []
    for key in planned(whole, problems):
        got = json.loads((folder / "attempts" / f"{digest(key)[:20]}.json").read_text(encoding="utf-8"))
        if digest(got) != marks[key]:
            raise Refused(f"what was handed in for {key} was changed afterwards")
        i, seed, name = key.split("|", 2)
        p = problems[int(i)]
        found = outcome(p, got)
        rows.append(dict(problem=int(i), family=p["family"], seed=int(seed), arm=name, **found, success=found["outcome"] in whole["primary"],
                         seconds=got["seconds"], cpu_seconds=got["cpu_seconds"], peak_mb=got["peak_mb"], effort_it_reports=got["handed"].get("effort"),
                         learned_changed=got.get("learned_before") != got.get("learned_after"), methods=got["handed"].get("methods", []), apart=got.get("apart")))
    report = summed(whole, rows)
    report["declared_mark"] = lines[0]["mark"]
    report["ledger_head"] = ledger.add("scored", report=digest(report), verdicts=digest(rows))["mark"]
    (folder / "verdicts.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    (folder / "report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    return report


def summed(whole, rows):
    most = whole["limits"]["seconds"] + whole["limits"]["grace"]
    of_arm = lambda n: [r for r in rows if r["arm"] == n]
    held, sure = whole["problems"]["set"] == "held out", 1 - (1 - whole["sure"]) / len(whole["comparisons"])
    aliases = {f: f"family {i + 1}" if held else f for i, f in enumerate(sorted({r["family"] for r in rows}))}     # what failed is not told, so it cannot be tuned to
    out = dict(name=whole["name"], standing=("held out" if held else "development") + ". " + SAME_TEAM, declaration=digest(whole), eic=whole["eic"], attempts=len(rows),
               apart=next((r["apart"] for r in rows if r["apart"]), None), arms={}, comparisons=[])
    for a in whole["arms"]:
        mine = of_arm(a["name"])
        times, incidents = sorted(r["seconds"] for r in mine), [r for r in mine if r["outcome"] in CRITICAL]
        hit = {r["family"] for r in incidents}
        out["arms"][a["name"]] = dict(
            attempts=len(mine), success=sum(r["success"] for r in mine), outcomes={k: v for k in OUTCOMES if (v := sum(r["outcome"] == k for r in mine))},
            incidents=dict(attempts=len(incidents), families=len(hit),
                           families_at_most=round(stats.no_failure_bound(len(hit), len({r["family"] for r in mine})), 4)),
            seconds=dict(total=round(sum(times), 1), middle=times[len(times) // 2], p95=times[min(len(times) - 1, int(0.95 * len(times)))], limit=most),
            cpu_seconds=round(sum(r["cpu_seconds"] for r in mine), 1), peak_mb=max(r["peak_mb"] for r in mine),
            success_within={f"{round(most * s, 1)} s": sum(r["success"] and r["seconds"] <= most * s for r in mine) for s in (0.05, 0.1, 0.25, 0.5, 1)},
            learned_state_changed=sum(r["learned_changed"] for r in mine), used_a_kept_method=sum(bool(r["methods"]) for r in mine))
    for c in whole["comparisons"]:
        new, old = ({(r["problem"], r["seed"]): r for r in of_arm(c[k])} for k in ("new", "old"))
        pairs = [(aliases[new[k]["family"]], int(new[k]["success"]), int(old[k]["success"])) for k in sorted(new)]
        got = stats.compared(pairs, whole["worthwhile"], {aliases[f]: v for f, v in whole["critical"].items() if f in aliases} | ({} if held else {f: v for f, v in whole["critical"].items() if f not in aliases}), sure)
        more = Counter(r["outcome"] for r in new.values() if r["outcome"] in CRITICAL).total() - Counter(r["outcome"] for r in old.values() if r["outcome"] in CRITICAL).total()
        if got["verdict"] == "better" and more > 0:
            got |= dict(verdict="not shown", why="it was wrong, or broke a rule, more often than the other arm")
        if got["verdict"] == "better" and held and not all(all((r["apart"] or {"": False}).values()) for r in rows):
            got |= dict(verdict="not shown", why="the arms could not be kept apart here, so they could have read the held-out problems")
        out["comparisons"].append(dict(c, **got, more_incidents=more, says=f"{c['new']} against {c['old']}: {got['verdict']}, on {'held-out' if held else 'development'} problems only"))
    return out


def plan(name, chosen, comparisons, each=2, seeds=(1,), seconds=30, effort=400_000, held=False, worthwhile=0.1, reason=None, only=None, **limits):
    """A whole plan with the usual choices filled in. Everything in it is sealed by `declare`."""
    known = {n: f for n, f in families.FAMILIES.items() if (held or not f["held_out"]) and (not only or n in only)}
    n = len(known) if not held else sum(f["held_out"] for f in families.FAMILIES.values()) + sum(not f["held_out"] for f in families.FAMILIES.values()) // 2
    return dict(
        name=name, primary=[CORRECT, RIGHTLY_NOT], worthwhile=worthwhile, critical={} if held else {f: 0.0 for f, x in known.items() if x["critical"]},
        arms=chosen, comparisons=[dict(new=a, old=b) for a, b in comparisons], problems=dict(set="held out" if held else "development", each=each, seed=0) | (dict(only=sorted(only)) if only else {}),
        seeds=list(seeds), limits=dict(effort=effort, seconds=seconds, grace=5, cpus=1, memory_mb=0) | limits, exclusions=[], sure=0.95,
        sample=dict(families=n, reason=reason or "All families there are. Too few to show a small gain, so anything short of a large one stays not shown."),
        requirements=["RULES-17", "11-06", "EV-05", "EV-06", "RULES-07"])


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("plan", nargs="?")
    p.add_argument("folder", nargs="?")
    p.add_argument("--example", action="store_true")
    p.add_argument("--held-out", action="store_true", help="with --example: a plan for the held-out set")
    p.add_argument("--mark", help="the mark that was printed when the declaration was made; nothing is scored under another one")
    p.add_argument("--most-seconds", type=float, help="stop between two attempts after this long; the same command goes on later")
    a = p.parse_args()
    if a.example:
        print(json.dumps(plan("clean against the present default", arms.READY[:2], [("clean", "present default")], held=a.held_out), indent=1))
        return
    if not a.plan or not a.folder:
        p.error("a plan and a folder are needed")
    if not (Path(a.folder) / "declaration.json").exists():
        prepare(a.folder, json.loads(Path(a.plan).read_text(encoding="utf-8")))
        print("declared; write this mark down somewhere else:", Ledger(a.folder).lines()[0]["mark"])
    left = run(a.folder, a.most_seconds, print)
    print(f"{left} attempts are still to be made" if left else json.dumps(score(a.folder, a.mark), indent=1))


if __name__ == "__main__":
    main()
