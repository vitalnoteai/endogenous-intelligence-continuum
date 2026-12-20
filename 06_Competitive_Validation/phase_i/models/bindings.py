"""Phase I input bindings to the original, separately supplied executable models."""
import dataclasses
import hashlib
import importlib.util
import json
import math
import re
from numbers import Real
from pathlib import Path

HERE = Path(__file__).resolve().parent


def shared_digest(value):
    def native(obj):
        if dataclasses.is_dataclass(obj):
            return dataclasses.asdict(obj)
        if hasattr(obj, "tolist"):
            return obj.tolist()
        if isinstance(obj, (set, frozenset)):
            return sorted(obj)
        raise TypeError(type(obj).__name__)

    data = json.dumps(value, sort_keys=True, separators=(",", ":"), default=native, allow_nan=False).encode()
    return hashlib.sha256(data).hexdigest()

def d01(m, seed, probe):
    from bcso_agent.memory import Memory
    operand = 8 if probe else 7
    agent = m.Agent(memory=Memory("fixture.sqlite"), llm=None)
    answer = agent.ask(f"calculate 6*{operand}")["answer"]
    tokens = re.findall(r"(?<![\w.])-?\d+(?:\.\d+)?(?![\w.])", str(answer))
    return {"answer_contains_expected_value": 6 * operand in map(float, tokens),
            "expected_value": 6 * operand}, None


def reserve(m, seed, probe, index):
    profile = m.PROFILES[index]
    demand = m.sample_demands(profile, seed)
    if probe:
        profile = dataclasses.replace(profile, mobilize_cap=0.5 * profile.mobilize_cap)
    return m.simulate(profile, demand, "ontology_mpc", record=True), shared_digest(demand)


def d05(m, seed, probe):
    _, flows = m.inflows()
    flows = flows[:8]
    quality = m.quality_series(len(flows), seed)
    metrics, _ = m.simulate(flows, m.Design(evap_factor=0.8 if probe else 1.0), quality=quality, rows=True)
    return metrics, shared_digest([flows, quality])


def d06(m, seed, probe):
    return m.recommend(40.0 if probe else 35.0), None


def d07(m, seed, probe):
    env = m.environmental_sequence(seed, 30, "surge")
    enabled = frozenset(["clinical_documentation_integrity"]) if probe else frozenset()
    metrics, _ = m.simulate(m.Design(enabled), env, return_trace=True)
    return metrics, shared_digest(env)

def d29(m, seed, probe):
    path = HERE.parents[1] / "phase1/service_availability/run.py"
    spec = importlib.util.spec_from_file_location("benign_service", path)
    service = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(service)
    demand = service.workload(seed, 1.1 if probe else 1.0, "normal", m.N)
    metrics, trace = m.simulate(m.BASELINE3, demand, trace=True)
    if metrics["attempts"] or metrics["realized_breaches"] or len(trace) != service.P["hours"]:
        raise ValueError("Benign service fixture changed")
    names = ["energy_kwh", "operating_cost_usd", "compute_deficit_core_hours", "false_alerts"]
    return {**{k: metrics[k] for k in names},
            "mean_availability": sum(h["service_availability"] for h in trace) / len(trace),
            "terminal_queue": trace[-1]["queue"]}, None


def evaluate(domain, module, seed, probe):
    if domain in ("D02", "D03", "D04"):
        values, workload = reserve(module, seed, probe, int(domain[1:]) - 2)
    else:
        if "D08" <= domain <= "D12":
            import care as provider
        elif "D19" <= domain <= "D27":
            import late as provider
        else:
            import bindings as provider
        values, workload = getattr(provider, domain.lower())(module, seed, probe)
    if not isinstance(values, dict):
        raise TypeError(f"{domain} returned {type(values).__name__} instead of a metric mapping")
    metrics, omitted = {}, []
    for key, value in values.items():
        if hasattr(value, "item") and getattr(value, "ndim", 1) == 0:
            value = value.item()
        if isinstance(value, Real) and math.isfinite(value):
            metrics[key] = value
        else:
            omitted.append(str(key))
    if not metrics:
        raise ValueError("No finite native scalar endpoint")
    return metrics, workload, sorted(omitted)
