"""Fingerprint realized native inputs, reporting each intervention separately."""
from dataclasses import asdict, is_dataclass
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
sys.path[:0] = [str(PHASE / "models"), str(PHASE / "native_models")]
import bindings
import normal_pair
from central import sample

PROJECTIONS = {
    "D06": ("recommend", {"historical_bank": "df"}),
    "D13": ("operating_point", {"bus_demand": "return.0", "supply_availability": "return.1", "ac_outages": "return.2", "dc_outages": "return.3"}),
    "D14": ("evaluate", {"server_demand": "s.demand", "wet_bulb": "s.wet", "events": "s.events", "dry_bulb": "s.ambient"}),
    "D16": ("simulate_fast", {"exogenous_scenario_panel": "z"}),
    "D17": ("workload", {"arrivals": "return.0", "stage_durations": "return.1", "intrinsic_quality": "return.2"}),
    "D18": ("conditions", {"hourly_crew_and_environment_conditions": "return"}),
    "D19": ("random_inputs", {"fleet_exogenous_panel": "return"}),
    "D20": ("run_scenario", {"passenger_offer_matrix": "passenger_rate", "offered_work_by_mode": "total_by_mode"}),
    "D21": ("generate_demands", {"offered_train_manifest": "return"}),
    "D24": ("synthetic_influent", {"hourly_influent_flow_quality_and_conditions": "return"}),
    "D27": ("scenario_profile", {"exogenous_profile": "return"}),
    "D28": ("evaluate", {"offered_tower_rates": "offered", "radio_capacities": "radio_caps"}),
    "D30": ("make_workload", {"offered_payment_instructions": "return"}),
}


def dump(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def encode(value):
    if is_dataclass(value):
        return ["dataclass", type(value).__name__, encode(asdict(value))]
    if hasattr(value, "to_dict") and hasattr(value, "columns"):
        return ["frame", encode(value.to_dict(orient="tight"))]
    if hasattr(value, "dtype") and hasattr(value, "tolist"):
        return ["array", str(value.dtype), list(value.shape), encode(value.tolist())]
    if isinstance(value, dict):
        return ["dict", sorted(([encode(k), encode(v)] for k, v in value.items()), key=lambda r: dump(r[0]))]
    if isinstance(value, (list, tuple)):
        return [type(value).__name__, [encode(v) for v in value]]
    if isinstance(value, (set, frozenset)):
        return [type(value).__name__, sorted(map(encode, value), key=dump)]
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    raise TypeError(type(value).__name__)


BOUNDARIES = {"D13": "dispatch", "D17": "Plant.__init__", "D18": "run", "D19": "simulate",
              "D21": "simulate", "D24": "simulate", "D27": "run", "D30": "simulate"}


def function_code(module, name):
    obj = module
    for part in name.split("."):
        obj = getattr(obj, part)
    return obj.__code__


def fingerprint(domain, module, invoke):
    function, projections = PROJECTIONS[domain]
    target = function_code(module, function)
    boundary = function_code(module, BOUNDARIES.get(domain, function))
    if any(Path(c.co_filename).resolve() != Path(module.__file__).resolve() for c in (target,boundary)):
        raise ValueError("Observer outside registered kernel")
    arms = []
    current = None
    monitor = sys.monitoring
    monitor.use_tool_id(3, "native-inputs")

    def start(code, offset):
        nonlocal current
        if code is boundary:
            if current is not None:
                raise ValueError("Nested case scope")
            current = {name: [] for name in projections}
            arms.append(current)

    def finish(code, offset, returned):
        nonlocal current
        frame = sys._getframe(1)
        if current is None or frame.f_code is not code:
            raise ValueError("Input outside native case")
        if code is target:
            for name, path in projections.items():
                root, *parts = path.split(".")
                value = returned if root == "return" else frame.f_locals[root]
                for part in parts:
                    value = value[int(part)] if part.isdigit() else getattr(value, part)
                current[name].append(hashlib.sha256(dump(encode(value))).hexdigest())
        if code is boundary:
            current = None
    try:
        monitor.register_callback(3, monitor.events.PY_START, start)
        monitor.register_callback(3, monitor.events.PY_RETURN, finish)
        monitor.set_local_events(3, target, monitor.events.PY_RETURN)
        monitor.set_local_events(3, boundary, monitor.events.PY_START | monitor.events.PY_RETURN)
        rows, factors = invoke()
    finally:
        for code in {target,boundary}:
            monitor.set_local_events(3, code, 0)
        for event in (monitor.events.PY_START, monitor.events.PY_RETURN):
            monitor.register_callback(3, event, None)
        monitor.free_tool_id(3)
    if len(arms) != 2 or current is not None:
        raise ValueError(domain + ": expected two complete native cases")
    evidence = {}
    for name in projections:
        left, right = [a[name] for a in arms]
        if not left or len(left) != len(right):
            raise ValueError(domain + ": incomplete input stream")
        evidence[name] = {"samples_per_arm": len(left), "positions_differing": sum(a!=b for a,b in zip(left,right)),
                          "reference_sha256": hashlib.sha256(dump(left)).hexdigest(),
                          "probe_sha256": hashlib.sha256(dump(right)).hexdigest()}
    return rows, factors, evidence


def collect(bundle, domain):
    case = next(r for r in json.loads((PHASE / "checkpoint.json").read_bytes())["domains"] if r["domain"] == domain)
    baseline = json.loads((PHASE / case["native_case_receipt"]).read_bytes())
    if "arms" in baseline:
        def native(d, module):
            return [bindings.evaluate(d, module, baseline["seed"], b)[0] for b in (False, True)], {}
        expected = [a["metrics"] for a in baseline["arms"]]
    else:
        native = normal_pair.sample if domain in ("D28", "D30") else sample.sample
        expected = [baseline["reference"], baseline["contrast"]]
    result = {}
    def fixture(d, mod):
        rows, factors, matches = fingerprint(d, mod, lambda: native(d, mod))
        result.update(matches)
        return rows, factors
    record = sample.execute(bundle, domain, sample_function=fixture, seed=baseline["seed"])
    if [record["reference"],record["contrast"]] != expected:
        raise ValueError("Original numeric endpoints differ")
    return {"domain": domain, "kernel_sha256": record["source_kernel_sha256"], "source_fixture": case["native_case_receipt"],
            "observation_function": PROJECTIONS[domain][0], "streams": result}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("bundle", type=Path)
    ap.add_argument("domain", choices=[*PROJECTIONS, "all"])
    ap.add_argument("directory", type=Path)
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    a.directory.mkdir(parents=True, exist_ok=True)
    if a.domain == "all":
        failures = []
        for d in PROJECTIONS:
            args = [sys.executable, "-B", __file__, str(a.bundle), d, str(a.directory)]
            if a.verify:
                args.append("--verify")
            if subprocess.run(args).returncode:
                failures.append(d)
        if failures:
            raise SystemExit("Failed input inspections: " + ", ".join(failures))
    else:
        rec = collect(a.bundle.resolve(), a.domain)
        path = a.directory / (a.domain + ".json")
        if a.verify:
            if rec != json.loads(path.read_bytes()):
                raise ValueError("Input commitments differ")
        else:
            with path.open("x", encoding="utf-8", newline="\n") as f:
                json.dump(rec, f, indent=2, allow_nan=False)
                f.write("\n")
        print(a.domain, {k:v["positions_differing"] for k,v in rec["streams"].items()})
