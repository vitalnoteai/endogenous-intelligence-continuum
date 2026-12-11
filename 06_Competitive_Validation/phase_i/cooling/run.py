"""Execute the D14 causal diagnostic against the authenticated owner archive."""
import argparse
from dataclasses import asdict, replace
import gzip
import hashlib
import io
import json
from math import fsum
from pathlib import Path, PurePosixPath
import platform
import sys
import tempfile
from zipfile import ZipFile

import numba
import numpy as np

from dispatch import project


HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())


def need(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False,
                      default=lambda v: v.tolist()).encode()


def native(archive, tmp):
    hashes = P["hashes"]
    with archive.open("rb") as stream:
        need(hashlib.file_digest(stream, "sha256").hexdigest() == hashes["owner"], "Bundle")
    locations = json.loads((HERE.parent / "source_inventory/inventory.json").read_bytes())
    row = next(r for r in locations["domains"] if r["domain_id"] == "D14")
    with ZipFile(archive) as z:
        inner = z.read(row["archive_member"])
    need(digest(inner) == hashes["domain"], "Domain")
    with ZipFile(io.BytesIO(inner)) as z:
        for name, role in (("datacenter_engine.py", "wrapper"), ("fastcore.py", "physics")):
            code = z.read(str(PurePosixPath(row["kernel_member"]).with_name(name)))
            need(digest(code) == hashes[role], "Source " + role)
            (tmp / name).write_bytes(code)
    sys.path.insert(0, str(tmp))
    try:
        import fastcore
        import datacenter_engine
        for module in (fastcore, datacenter_engine):
            need(Path(module.__file__).parent.resolve() == tmp.resolve(), "Shadow module")
        return datacenter_engine, fastcore
    finally:
        sys.path.pop(0)


def intervene(fc, local, peak):
    q = local["q"]
    if local["in_event"]:
        return peak, "event"
    if local["backlog"] > 1e-7:
        return peak, "backlog"
    if abs(local["battery"] - local["UPS"]) > 1e-7:
        return peak, "not_full"
    if not all(local["enabled"]) or any(np.ptp(local[k]) > 1e-9 for k in ("q", "caps", "flow")):
        return peak, "heterogeneous"
    args = tuple(local[k] for k in ("enabled", "free_max", "chill_max", "buffer", "valve",
                                    "pump", "cop", "dry_cap", "aux"))

    def feasible(v):
        state = fc.plant(v, *args)
        return max(state[3], state[4], state[5] - local["grid_ceiling"]) <= 1e-9

    if not feasible(q):
        return peak, "support_needed"
    peak = max(peak, max(q))
    trial, reason = project(q, peak, local["step"])
    trial = np.asarray(trial)
    if np.any(trial > local["caps"] + 1e-9) or not feasible(trial):
        return peak, "fallback"
    q[:] = trial
    return peak, reason


def tapped(m, fc, a, s, candidate):
    target = fc.simulate.py_func.__code__
    peak = 0.
    diagnostics = []

    def observe(frame, event, arg):
        nonlocal peak
        if event == "line" and frame.f_lineno in (129, 173):
            local = frame.f_locals
            if frame.f_lineno == 129:
                need(local["step"] == len(diagnostics), "Unexpected source location")
                proposal = fsum(local["q"])
                peak, status = intervene(fc, local, peak) if candidate else (0., "native")
                diagnostics.append([proposal, peak, status])
            else:
                temp = local["T_cool"] + .88 * local["it"] / (np.maximum(.01, local["flow"]) * 4.186)
                diagnostics[-1].extend([float(max(temp)), local["q"].tolist()])
        return observe

    def trace(frame, event, arg):
        return observe if frame.f_code is target else None

    original = sys.gettrace()
    try:
        sys.settrace(trace)
        summary, traces = m.evaluate(a, s, collect=True)
    finally:
        sys.settrace(original)
    need(len(diagnostics) == len(traces) == len(s.demand) and all(len(x) == 5 for x in diagnostics),
         "Incomplete tap")
    return {"summary": summary, "trace_sha256": digest(encoded(traces)),
            "rows": [list(r.values()) + d for r, d in zip(traces, diagnostics)]}


def scenario_data(s):
    return {k: getattr(s, k) for k in ("demand", "ambient", "wet", "events", "key")}


def climates(s):
    hot = s.ambient + 2
    return {"original": s, "dry_only": replace(s, ambient=hot),
            "wet_only": replace(s, wet=s.wet + 2),
            "linked_warming": replace(s, ambient=hot, wet=hot - (6 + .18*np.maximum(25-hot, 0)))}


def controls(m, fc, a):
    spec = P["historical_replication"]
    s = m.scenario(spec["seed"], steps=spec["steps"], faults=spec["faults"])
    ref = tapped(m, fc, a, s, False)
    summary, plain = m.evaluate(a, s, collect=True)
    jit = m.compiled_trace(a, s)
    compiled_summary = m.fast_evaluate(a, s)
    historical = json.loads((HERE.parent / "native_models/central/replay/D14.json").read_bytes())
    old_sha = historical["reference_and_contrast"][0]["trace_sha256"]
    need(digest(encoded(plain)) == ref["trace_sha256"] == old_sha and summary == ref["summary"],
         "Historical native trace or tap parity")
    err = max(abs(x[k] - y[k]) for x, y in zip(plain, jit, strict=True) for k in x)
    for k, v in summary.items():
        if isinstance(v, (float, int)):
            err = max(err, abs(v - compiled_summary[k]))
        else:
            need(v == compiled_summary[k], "Compiled summary")
    need(err <= 1e-7, "JIT parity")
    rows = {}
    for key, c in {**climates(s), **{f"fixed_wet_{w}": replace(s, wet=np.full_like(s.wet, w))
                                     for w in (22, 24)}}.items():
        z, t = m.evaluate(a, c, collect=True)
        rows[key] = {"trace_sha256": digest(encoded(t)), "summary": z,
                     "free_capacity_kW_range": [fn(r["free_capacity_kW"] for r in t) for fn in (min, max)]}
    return {"compiled_max_abs_error": err, "no_op_trace_sha256": ref["trace_sha256"], "inputs": rows}


def experiment(m, fc):
    equal = m.Architecture("native_default_reference")
    packed = replace(equal, control="coupled")
    raw = {"source": P["hashes"], "hardware": asdict(equal),
           "versions": {"python": platform.python_version(), "numpy": np.__version__, "numba": numba.__version__},
           "columns": list(m.TRACE_COLS) + ["proposal_node_equiv", "prefix_cap", "decision",
                                           "instant_max_return_C", "rack_node_equiv"],
           "controls": controls(m, fc, equal), "cases": []}
    for faults in (False, True):
        for seed in P["fresh_seeds"]:
            base = m.scenario(seed, steps=P["steps"], faults=faults)
            for weather, s in climates(base).items():
                inputs = scenario_data(s)
                sha = digest(encoded(inputs))
                case = {"seed": seed, "faults": faults, "weather": weather,
                        "inputs": inputs, "input_sha256": sha, "arms": {}}
                for name, arch in (("equal", equal), ("packed", packed), ("projected", equal)):
                    before = digest(encoded(scenario_data(s)))
                    out = tapped(m, fc, arch, s, name == "projected")
                    need(sha == before == digest(encoded(scenario_data(s))), "Inputs changed")
                    case["arms"][name] = dict(out, input_sha256=before)
                raw["cases"].append(case)
    return raw


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--archive", required=True, type=Path)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    with tempfile.TemporaryDirectory(prefix="D14-projection-") as tmp:
        payload = encoded(experiment(*native(args.archive, Path(tmp))))
    target = HERE / "native.json.gz"
    if args.write:
        target.write_bytes(gzip.compress(payload, compresslevel=6, mtime=0))
    need(gzip.decompress(target.read_bytes()) == payload, "Native replay mismatch")
    print("D14 complete panel SHA-256", digest(payload))


if __name__ == "__main__":
    main()
