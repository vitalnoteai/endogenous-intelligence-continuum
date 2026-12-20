"""Learned forecast, constrained plan and subsequent evidence, all local."""
import re
from contextlib import closing
from typing import Literal

from pydantic import Field

from ..contracts import Result
from ..kit.engine import allsets, combine, digest, need, op
from .journal import Journal
from .learning import search
from .sources import NAME, Project, number, parse_object
from .synthesis import predict

ID = r"^[a-f0-9]{32}$"


class Forecast(Project):
    method: str = Field(pattern=ID, description="Active learning run from Project memory.")
    point: str = Field(max_length=2400, json_schema_extra={"accept": ".json"},
                       description="JSON containing exactly the named inputs and any lagged values.")
    actions: str = Field("{}", max_length=10000, json_schema_extra={"accept": ".json"},
                         description='Optional changes, e.g. {"option":{"dx":{"x":1},"cost":2,"harm":0}}. '
                                     "Maximize the predicted outcome within the observed ranges.")
    capacity: int = Field(0, ge=0, le=10**9)
    reserve: int = Field(0, ge=0, le=10**9)
    harm_limit: float = Field(0, ge=0, le=10**9)
    incumbent: str = Field("", max_length=500, description="Comma-separated actions in the current plan, if any.")


class Outcome(Project):
    forecast: str = Field(pattern=ID, description="Forecast run ID. Supply the observed result for its selected inputs.")
    observed: float = Field(ge=-1e9, le=1e9)
    sensor: str = Field("local", pattern=NAME, description="Measurement source. Repeated identical submissions are ignored.")


class Revision(Project):
    method: str = Field(pattern=ID, description="Learning run to withdraw or correct. History remains visible.")
    action: Literal["withdraw", "correct"] = "withdraw"
    row: int | None = Field(None, ge=0, le=255, description="For correction, the zero-based sample ID recorded in the evidence.")
    value: float | None = Field(None, ge=-1e9, le=1e9, description="Corrected measurement. Ignored for withdrawal.")


def actions(raw, features):
    items = parse_object(raw)
    need(len(items) <= 12, "At most twelve offered actions for exact subset enumeration.")
    for name, item in items.items():
        need(re.fullmatch(NAME, name) and type(item) is dict and set(item) == {"cost", "harm", "dx"},
             "Provide a name, cost, harm and dx for each action.")
        need(type(item["cost"]) is int and 0 <= item["cost"] <= 10**9 and number(item["harm"]) >= 0,
             "Costs must be nonnegative integers and harm must be nonnegative.")
        delta = item["dx"]
        need(type(delta) is dict and delta and not delta.keys() - set(features)
             and all(":lag" not in k for k in delta), "Only current inputs can be changed.")
        item["dx"] = [number(delta.get(f, 0)) for f in features]
    return items


def inside(x, box):
    return all(lo <= v <= hi for v, (lo, hi) in zip(x, box))


class Planner(Journal):
    @op(10)
    def alternatives(self, method, point, items):
        worlds = []
        for subset in allsets(items):
            x = combine(point, items, subset)
            if inside(x, method["envelope"]):
                worlds.append(dict(keys=list(subset), value=predict(method["program"], x), inputs=x))
        return worlds


def forecast(args):
    with closing(Planner(args.project)) as s:
        meta, model = s.record(args.method)
        need(meta["kind"] == "learn" and model["state"] == "trial" and s.active(model["scope"]) == model,
             "This method is held or superseded. Choose an active learning run.")
        features = model["schema"]["features"]
        point = parse_object(args.point)
        need(point.keys() == set(features), "Required inputs: " + ", ".join(features))
        x = [number(point[k]) for k in features]
        need(inside(x, model["envelope"]), "Point outside observed ranges. Gather additional evidence.")
        items = actions(args.actions, features)
        incumbent = [k.strip() for k in args.incumbent.split(",")] if args.incumbent else []
        need(len(set(incumbent)) == len(incumbent) and set(incumbent) <= items.keys(), "Invalid incumbent.")
        s.begin("forecast", request=args.model_dump())
        limit = s.regulate(args.capacity, args.reserve)
        worlds = s.alternatives(model, x, items)
        need(inside(combine(x, items, incumbent), model["envelope"]), "Incumbent outside observed ranges.")
        compared = s.counterfactual(worlds, incumbent)
        choices = s.value(compared, items, limit, args.harm_limit)
        plan = s.synthesize(choices)
        result = dict(method=args.method, state="forecast", selected=plan, capacity=limit, feasible=sum(w["feasible"] for w in choices),
                      outside_range=2**len(items) - len(worlds), no_action=worlds[0]["value"],
                      selected_inputs=dict(zip(features, plan["inputs"])), target=model["schema"]["target"],
                      tolerance=model["limits"]["tolerance"], max_validation_error=model["score"]["max_error"])
        s.event("forecast", selected=plan, compared=digest(choices))
        with s.commit(result, [args.method]):
            pass
    chosen = ", ".join(plan["keys"]) or "no action"
    return Result(summary=f"Predicted {result['target']} is {plan['value']:.8g} with {chosen}. "
                          f"Change from the current plan is {plan['change']:+.6g}. No action was executed.",
                  data=result, sources=[args.method, model["program_sha256"]],
                  limitations=["Simulated additive input changes. The learned relationship does not prove causality.",
                               "An input within marginal ranges can still be an unfamiliar combination."])


def rebuild(s, method, *, replacement=None, new=None):
    """Build a shadow replacement from exploration data. Never recycle the scored rows."""
    events = s.explain(method["run"])["events"]
    rows = {}
    for e in events:
        if e["kind"] == "observations":
            rows.update({r["id"]: (r["x"], r["y"]) for r in e["rows"]})
        if e["kind"] == "partition":
            points = e["inputs"]
        if e["kind"] == "probe-response":
            rows[e["index"]] = (points[e["index"]], e["value"])
    if replacement:
        index, value = replacement
        need(index < len(points), "Unknown sample ID.")
        rows[index] = points[index], value
    if new:
        rows[len(points)] = new
    try:
        fit = search(list(rows.values()), method["limits"])
    except (ValueError, OSError):
        # Failure to find a replacement cannot justify keeping a contradicted method.
        return dict(state="search failed")
    return dict(program=fit["program"], train_error=fit["train_error"], visits=fit["visits"],
                state="shadow", scope=method["scope"], limits=method["limits"])


def outcome(args):
    with closing(Journal(args.project)) as s:
        previous = s.db.db.execute("SELECT run FROM outcomes WHERE forecast=?", (args.forecast,)).fetchone()
        reading = digest([args.forecast, args.sensor, args.observed])
        duplicate = s.db.db.execute("SELECT run FROM readings_index WHERE reading=?", (reading,)).fetchone()
        if duplicate:
            _, stored = s.record(duplicate[0], history=True)
            return Result(summary="Duplicate reading. The original assessment was preserved.", data=stored)
        meta, decision = s.record(args.forecast, history=True)
        need(meta["kind"] == "forecast", "Expected a forecast ID.")
        _, model = s.record(decision["method"], history=True)
        s.begin("outcome", forecast=args.forecast, sensor=args.sensor)
        residual = args.observed - decision["selected"]["value"]
        result = dict(forecast=args.forecast, method=decision["method"], observed=args.observed,
                      sensor=args.sensor, residual=residual, state="within tolerance")
        if previous and abs(s.record(previous[0], history=True)[1]["observed"] - args.observed) > decision["tolerance"]:
            result.update(state="disputed", previous=previous[0])
        elif not meta["valid"]:
            result["state"] = "historical"
        elif abs(residual) > decision["tolerance"]:
            result["state"] = "reassess"
            result["replacement"] = rebuild(s, model, new=(decision["selected"]["inputs"], args.observed))
        with s.commit(result) as q:
            q("INSERT OR IGNORE INTO outcomes VALUES(?,?)", (args.forecast, s.run))
            q("INSERT INTO readings_index VALUES(?,?)", (reading, s.run))
            if result["state"] in ("reassess", "disputed"):
                result["withdrawn"] = s.invalidate(decision["method"])
            if result["state"] == "disputed":
                result["withdrawn"].extend(s.invalidate(previous[0]))
    return Result(summary=f"Outcome assessment is {result['state']}. Forecast error {residual:+.6g}. "
                          + ("A replacement awaits fresh evidence." if result.get("replacement", {}).get("program") else ""),
                  data=result, sources=[args.forecast],
                  limitations=["A later observation measures forecast error. It cannot establish counterfactual benefit."])


def revise(args):
    with closing(Journal(args.project)) as s:
        meta, method = s.record(args.method)
        need(meta["kind"] == "learn" or (meta["kind"] in ("reason", "stream", "native", "evolution",
             "invention", "transfer", "pilots", "successors", "reassessment") and args.action == "withdraw"),
             "Expected a learning run. Reasoning studies support withdrawal only.")
        s.begin("revision", request=args.model_dump())
        result = dict(method=args.method, action=args.action, state="withdrawn")
        if args.action == "correct":
            need(args.row is not None and args.value is not None, "Correction requires both a sample ID and a value.")
            result["replacement"] = rebuild(s, method, replacement=(args.row, args.value))
        with s.commit(result):
            result["withdrawn"] = s.invalidate(args.method)
    return Result(summary=f"Withdrew {len(result['withdrawn'])} linked records from use. "
                          "Earlier exports and audit events remain historical.",
                  data=result, sources=[args.method],
                  limitations=["Replacements require a new disjoint test before use."])
