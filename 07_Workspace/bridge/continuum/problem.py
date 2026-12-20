"""P2. Versioned, dependency-tracked operational evidence with canonical integer units."""
from contextlib import closing
from copy import deepcopy
from itertools import permutations, product
import json

from pydantic import Field

import pilot_contract as contract
from ..contracts import Result, Skill
from ..kit.engine import digest, need
from . import control
from .journal import Journal
from .pilots import worker, feasible, problems
from .sources import Project

UNITS = {"time": {"min": 1, "s": 60}, "volume": {"m3": 1, "L": 1000},
         "energy": {"kWh": 1, "Wh": 1000}}
DIMENSIONS = dict(release="time", duration="time", due="time", horizon="time",
                  separation="time", setup="time", initial="volume", capacity="volume",
                  demand="volume", flows="volume", energy="energy", energy_cap="energy", rates="energy")
STEP = feasible.bounded(worker.advance)


def normalize(task, units=None):
    units = {} if units is None else units
    need(type(units) is dict and all(k in UNITS and type(v) is str and v in UNITS[k]
                                      for k, v in units.items()), "Inconsistent measurement unit.")
    def convert(k, val):
        if type(val) is list:
            return [convert(k, v) for v in val]
        if type(val) is dict:
            return {name: convert(name, x) for name, x in val.items()}
        if k in DIMENSIONS and val is not None:
            dim = DIMENSIONS[k]
            factor = UNITS[dim][units[dim]] if dim in units else 1
            need(type(val) is int and not val % factor, "Observation is off the instrument grid.")
            return val // factor
        return val
    t = convert(None, task)
    contract.task(t)
    return t


def alternatives(t):
    """Finite action space. Order depends on the observations, never the spelling of an ID."""
    if t["kind"] == "tank":
        return product(t["flows"], repeat=len(t["demand"]))
    return permutations(j["id"] for j in t["jobs"])


def forecast(t, plan):
    if not plan:
        return dict(valid=False, cost=None, served=0, reason="No service.")
    if None in t.values():
        return dict(valid=False, cost=None, served=0, reason="Missing observation.")
    start = ([], t.get("initial", 0), 0, 0, 0, None)
    if len(plan) != 5:
        return dict(valid=False, cost=None, served=0, reason="Incomplete service.")
    trace = []
    for action in plan:
        if type(action) not in (str, int) or action not in worker.options(t, start[0]):
            return dict(valid=False, cost=None, served=len(trace), reason="Unregistered or repeated action.")
        step = worker.advance(t, start, action)
        if not step:
            return dict(valid=False, cost=None, served=len(trace), reason="Resource or timing violation.")
        start = step[0]
        trace.append(dict(action=action, clock_or_volume=start[1], cost=start[2], energy=start[3], scrap=start[4]))
    return dict(valid=True, cost=start[2], served=5, trace=trace)


def plan_for(t):
    """Generate only feasible prefixes and record a complete search or a lower-bound proof."""
    missing = [k for k, v in t.items() if v is None]
    if missing:
        return dict(status="request", field=missing[0], visits=0)
    proof = worker.obstruction(t)
    if proof:
        return dict(status="infeasible", certificate=proof, visits=0)
    best, tested, visits = None, 0, 0
    def search(state):
        nonlocal best, tested, visits
        if len(state[0]) == 5:
            tested += 1
            if best is None or state[2] < best["cost"]:
                best = dict(status="plan", plan=state[0], cost=state[2])
            return
        for action in worker.options(t, state[0]):
            visits += 1
            step = STEP(t, state, action)
            if step:
                search(step[0])
    search(([], t.get("initial", 0), 0, 0, 0, None))
    return dict(best or dict(status="infeasible", certificate=dict(exhausted=True)), feasible=tested, visits=visits)


def facts(t):
    for field, value in t.items():
        if field == "jobs":
            for i, job in enumerate(value):
                for attr, reading in job.items():
                    yield f"job/{i}/{attr}", reading
        elif type(value) is list:
            for i, reading in enumerate(value):
                yield f"{field}/{i}", reading
        else:
            yield field, value


class World:
    def __init__(self):
        self.scopes, self.nodes, self.reverse, self.retired, self.history = {}, {}, {}, set(), []

    def live(self, key):
        return key in self.nodes and key not in self.retired

    def _record(self, scope, kind, content, parents=()):
        need(all(self.live(p) for p in parents), "A supporting claim is unavailable.")
        row = dict(scope=scope, kind=kind, value=content, parents=list(parents), sequence=len(self.nodes))
        key = digest(row)
        self.nodes[key] = row
        for p in parents:
            self.reverse.setdefault(p, set()).add(key)
        return key

    def _retract(self, key):
        if not self.live(key):
            return
        self.retired.add(key)
        for child in self.reverse.get(key, ()):
            self._retract(child)

    def put(self, name, task, units=None, *, source="instrument", at=None, correction=True):
        need(type(name) is str and 0 < len(name) <= 64 and type(source) is str and source, "Missing provenance.")
        normalized = normalize(task, units)
        old = self.scopes.get(name)
        timestamp = len(self.history)+1 if at is None else at
        need(type(timestamp) is int and timestamp >= 0, "Invalid timestamp.")
        if old:
            need(old["task"]["kind"] == normalized["kind"], "Changed service identity.")
            if old["task"] == normalized:
                return dict(deepcopy(old["result"]), invalidated=[])
            need(correction and timestamp > old["at"], "Conflicting or stale observation. Resolve before use.")
        proposed = plan_for(normalized)
        removed = set(self.retired)
        values = dict(facts(normalized))
        prior = old["facts"] if old else {}
        current = {}
        for field, key in prior.items():
            if field in values and self.nodes[key]["value"]["observation"] == values[field]:
                current[field] = key
            else:
                self._retract(key)
        for field, value in values.items():
            if field not in current:
                leaf = field.split("/")[-1] if field.startswith("job/") else field.split("/")[0]
                current[field] = self._record(name, "observation", dict(field=field, observation=value,
                    dimension=DIMENSIONS.get(leaf, "discrete"), source=source, time=timestamp,
                    certainty="unknown" if value is None else "observed"))
        basis = [current[field] for field in sorted(current)]
        value = self._record(name, "service-model", dict(version=normalized["version"], unit=normalized["unit"],
                             assumption="One ordered service with discrete actions and full delivery."), basis)
        proposal = self._record(name, "plan", deepcopy(proposed), [value])
        out = dict(proposed, id=proposal, state=value, invalidated=sorted(self.retired-removed),
                   unit=normalized["unit"], dependencies=current)
        self.history.append(dict(at=timestamp, scope=name, source=source, id=proposal,
                                 invalidated=out["invalidated"]))
        self.scopes[name] = dict(task=normalized, facts=current, result=out, at=timestamp, model=value)
        return deepcopy(out)

    def predict(self, name, plan):
        need(name in self.scopes and isinstance(plan, (tuple, list)), "Unknown model or invalid plan.")
        context = self.scopes[name]
        prediction = forecast(context["task"], plan)
        key = self._record(name, "prediction", dict(plan=list(plan), outcome=deepcopy(prediction)), [context["model"]])
        return dict(prediction, id=key)


class Planning(Project):
    observations: str = Field("", max_length=120000, description="JSON array of scope, task and optional units. Blank runs three demonstrations.")


def run(args):
    if args.observations:
        items = contract.loads(args.observations)
    else:
        items = []
        for d in problems.PROFILES:
            t = problems.workload(d, "service-demo/"+d)
            items.extend(dict(scope=d, task=problems.variant(t, v)) for v in ("base", "tighter"))
    need(type(items) is list and 1 <= len(items) <= 32, "Use 1 to 32 observation sets.")
    world, rows = World(), []
    with closing(Journal(args.project)) as j:
        j.begin("problem", observations=digest(items))
        for item in items:
            control.checkpoint("Reconciling service evidence")
            need(type(item) is dict and {"scope", "task"} <= set(item) <=
                 {"scope", "task", "units", "source", "at", "correction"}, "Unregistered observation.")
            result = world.put(item["scope"], **{k: v for k, v in item.items() if k != "scope"})
            action = result.get("plan", [])
            row = dict(scope=item["scope"], result=result, do_nothing=world.predict(item["scope"], []),
                       chosen=world.predict(item["scope"], action))
            j.event("model-revised", model=result["state"], proposal=result["id"],
                    withdrawn=result["invalidated"], predictions=digest(row))
            rows.append(row)
        report = dict(type="problem", target="Check service evidence", state="measured",
                      rows_checked=rows, history=world.history, graph=world.nodes, retired=sorted(world.retired))
        with j.commit(report):
            pass
    return Result(summary=f"Checked {len(rows)} revisions in {len(world.scopes)} services. "
                  f"Retracted {len(world.retired)} dependent records.", data=report,
                  sources=[digest(items)], limitations=["Discrete service-1 models. Costs are in canonical units."])


SKILLS = [Skill("eic.problem", "Check service evidence", "Reconcile measurements and replan after a correction.",
                ["Analyze", "Invent"], Planning, run, persistent=True)]
