"""Execute an ordered list of registered local skills with explicit result bindings."""

import json
import math

from pydantic import Field

from .contracts import Inputs, Result, Skill


class Workflow(Inputs):
    steps: str = Field(
        min_length=2, max_length=100_000, json_schema_extra={"accept": ".json"},
        description='1–6 local steps, e.g. [{"skill":"eic.atlas","arguments":{"query":"water"}},'
                    '{"skill":"document.write","arguments":{"title":"Report","body":{"$from":0,"path":["summary"]}}}]. '
                    'Step and array indices start at 0.',
    )


def _unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key")
    return obj


def _scalar(value):
    return type(value) in (str, int, bool) or (type(value) is float and math.isfinite(value))


def _binding(value, index):
    if not isinstance(value, dict) or value.keys() != {"$from", "path"}:
        return False
    source, path = value["$from"], value["path"]
    if type(source) is not int or not 0 <= source < index:
        return False
    if not isinstance(path, list) or not 1 <= len(path) <= 8:
        return False
    return all((type(k) is str and 1 <= len(k) <= 120) or (type(k) is int and 0 <= k <= 5000) for k in path)


def _plan(raw, catalog):
    try:
        steps = json.loads(raw.removeprefix("\ufeff"), object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        raise ValueError("Supply JSON with unique keys.") from None
    if not isinstance(steps, list) or not 1 <= len(steps) <= 6:
        raise ValueError("Supply a JSON array of 1 to 6 steps.")
    # Check every destination and reference before running even the first skill.
    for i, step in enumerate(steps):
        if not isinstance(step, dict) or step.keys() != {"skill", "arguments"} or not isinstance(step["skill"], str):
            raise ValueError(f"Step {i} requires a skill name and arguments object.")
        skill = catalog.get(step["skill"])
        if not skill or skill.destination is not None or skill.persistent or skill.run is run:
            raise ValueError(f"Step {i} requires a stateless local skill. Call project memory skills directly.")
        fields = step["arguments"]
        if not isinstance(fields, dict) or len(fields) > 24 or fields.keys() - skill.inputs.model_fields.keys():
            raise ValueError(f"Step {i} has invalid argument fields.")
        if not all(_scalar(v) or _binding(v, i) for v in fields.values()):
            raise ValueError(f"Step {i} expects scalar inputs or a path to an earlier result.")
    return steps


def _resolve(value, previous, index):
    if not isinstance(value, dict):
        return value
    result = previous[value["$from"]]
    for key in value["path"]:
        if isinstance(result, dict) and key in result:
            result = result[key]
        elif isinstance(result, list) and type(key) is int and key < len(result):
            result = result[key]
        else:
            raise ValueError(f"Step {index} refers to a missing result path.")
    if not _scalar(result):
        raise ValueError(f"Step {index} must reference a scalar result value.")
    return result


def _size(value):
    return len(json.dumps(value, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8"))


def run(args: Workflow) -> Result:
    from .registry import SKILLS as catalog, execute

    steps = _plan(args.steps, catalog)
    previous, traces = [], []
    used_input = used_output = 0
    for i, step in enumerate(steps):
        fields = step["arguments"]
        resolved = {field: _resolve(value, previous, i) for field, value in fields.items()}
        try:
            used_input += _size(resolved)
        except ValueError:
            raise ValueError(f"Step {i} has invalid Unicode or numeric values.") from None
        if used_input > 240_000:
            raise ValueError(f"Step {i} exceeds the combined 240,000-byte resolved input budget.")
        try:
            receipt = execute(step["skill"], resolved, allow_public=False)
            used_output += _size(receipt)
        except Exception:
            # Provider exceptions can contain submitted text. Only report the public skill and step.
            raise ValueError(f"Step {i} failed in {step['skill']}. Check its inputs and constraints.") from None
        if used_output > 500_000:
            raise ValueError(f"Step {i} exceeds the combined 500,000-byte result budget.")
        result = receipt["result"]
        previous.append(result)
        trace = {k: receipt[k] for k in ("id", "skill", "input_sha256", "result_sha256", "completed_at", "duration_ms")}
        trace.update(index=i, summary=result["summary"], sources=result["sources"], limitations=result["limitations"],
                     bindings={k: v for k, v in fields.items() if isinstance(v, dict)})
        traces.append(trace)

    return Result(
        summary=f"Completed {len(steps)} local steps. {previous[-1]['summary'][:7900]}",
        data={**previous[-1]["data"], "steps": traces},
        sources=list(dict.fromkeys(s for result in previous for s in result["sources"])),
        limitations=list(dict.fromkeys(s for result in previous for s in result["limitations"])),
    )


SKILLS = [
    Skill("workflow.run", "Run local workflow", "Run up to six local skills and use earlier results in later steps.",
          ["Automate", "Code"], Workflow, run),
]
