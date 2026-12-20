"""Apply qualified operations to new data, without granting execution of user code."""
from contextlib import closing
import re

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import need
from ..decisions import ID
from ..journal import Journal
from ..sources import Project, number, parse_object
from ..streams import NAME
from . import runtime


class Inputs(Project):
    method: str = Field(pattern=ID, description="Run ID of the active language study in this project.")
    case: str = Field(max_length=160000, json_schema_extra={"accept": ".json"},
                      description="Supply query and events as [symbol, setting, size] rows. "
                                  "Or supply an operation name under call and one numeric array per argument under inputs.")


def apply_case(model, data):
    library = runtime.definitions(model["library"])
    if set(data) == {"call", "inputs"}:
        name, raw = data["call"], data["inputs"]
        need(type(name) is str and name in library and type(raw) is list
             and len(raw) == library[name]["arity"], "Unknown operation or wrong argument count.")
        need(all(isinstance(x, list) and 1 <= len(x) <= 4096 for x in raw)
             and len(set(map(len, raw))) == 1, "Use equal, nonempty input lengths up to 4,096.")
        code, root, slots = runtime.compile_steps([name, *runtime.FIELDS[:len(raw)]], library)
        memory, outputs = [0.] * slots, []
        memory[4] = 1.
        for values in zip(*raw):
            memory[:len(raw)] = [number(x) for x in values]
            for dst, fn, a, b in code:
                value = memory[a] if fn is None else fn(memory[a], memory[b])
                need(abs(value) <= runtime.LIMIT, "Operation exceeded the arithmetic limit. Rescale the inputs.")
                memory[dst] = value
            outputs.append(memory[root])
        return dict(state="applied", operation=name, output=outputs)
    query, symbols, rows = event_rows(data)
    code = runtime.compile_steps(model["selected"], library)
    answer, weights = runtime.predict(code, rows, query, len(symbols))
    return decision(symbols, answer, weights)


def event_rows(data):
    need(type(data) is dict and set(data) == {"events", "query"} and type(data["events"]) is list
         and 1 <= len(data["events"]) <= 4096, "Supply a query and 1–4,096 events.")
    query, symbols, rows = number(data["query"]), [], []
    for event in data["events"]:
        need(type(event) is list and len(event) == 3 and type(event[0]) is str and re.fullmatch(NAME, event[0]),
             "Supply a symbol, setting and size for each event.")
        if event[0] not in symbols:
            symbols.append(event[0])
        need(len(symbols) <= 32, "Use at most 32 different symbols.")
        rows.append([symbols.index(event[0]), number(event[1]), number(event[2])])
    return query, symbols, rows


def decision(symbols, answer, weights):
    tied = weights.count(max(weights)) > 1
    result = dict(weights=dict(zip(symbols, weights)), tied=tied)
    if len(symbols) == 1 or tied:
        reason = "Only one symbol observed." if len(symbols) == 1 else "Multiple symbols share the highest score."
        return dict(result, state="abstained", output=None, reason=reason)
    return dict(result, state="prediction", output=symbols[answer])


def apply(args):
    data = parse_object(args.case)
    with closing(Journal(args.project)) as s:
        meta, model = s.record(args.method)
        need(meta["kind"] == "evolution" and model["state"] == "trial" and model == s.active(model["scope"]),
             "Select the active, qualified language study.")
        result = apply_case(model, data)
        s.begin("operator", method=args.method)
        result.update(method=args.method, target="Learned operation", inputs=data)
        with s.commit(result, [args.method]):
            pass
    summary = (f"Applied {result['operation']} to {len(result['output'])} steps." if result["state"] == "applied"
               else "Abstained. " + result["reason"] if result["state"] == "abstained"
               else f"Predicted the next symbol as {result['output']}.")
    return Result(summary=summary, data=result, sources=[args.method],
                  limitations=["Weights are relative scores over observed symbols. Transfer to a different task "
                               "requires separate evidence."])


SKILLS = [
    Skill("eic.operator", "Apply a learned operation", "Run a qualified operation on fresh input sequences "
          "or use the selected program to predict a symbol.",
          ["Discover", "Analyze"], Inputs, apply, persistent=True),
]
