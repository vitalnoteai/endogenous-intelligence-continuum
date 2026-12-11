"""Run a prospective two-by-two mechanism experiment inside the original transition."""
import argparse
from dataclasses import asdict, astuple, replace
import gzip
import hashlib
import json
from pathlib import Path
import sys
from unittest.mock import patch

from boundary import P, bracket, continuous, priority

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "causal_experiments"))
from run import native


def experiment(m, p, demands, scale, augmented, envelope):
    scaled = replace(p, base_critical=p.base_critical*scale, base_routine=p.base_routine*scale)
    state = m.State(reserve=p.reserve_cap)
    original = m.available_actions

    def choices(profile, s, d):
        legal = original(profile, s, d)
        if augmented:
            extra = m.Action(*continuous(profile, (s.q_critical, s.q_routine, s.reserve, s.burden),
                                         (d.critical, d.routine, d.source_factor)))
            if extra not in legal:
                legal.append(extra)
                legal.sort(key=lambda a: (a.mobilize, a.recharge))
        return legal

    trace = []
    with patch.object(m, "available_actions", choices):
        for t, demand in enumerate(demands):
            d = replace(demand, critical=demand.critical*scale, routine=demand.routine*scale)
            if envelope:
                outcomes = [m.transition(scaled, state, d, a) for a in choices(scaled, state, d)]
                best = min(outcomes, key=lambda o: priority(o.unserved_critical, o.unserved_routine,
                           o.state.reserve, o.state.burden, astuple(o.action)))
                action = best.action
            else:
                action = m.decide(scaled, state, d, t, "ontology_mpc")
            out = m.transition(scaled, state, d, action)
            state = out.state
            trace.append([action.mobilize, action.recharge, out.capacity, out.served_critical, out.served_routine,
                          out.unserved_critical, out.unserved_routine, state.reserve, state.burden,
                          out.conservation_residual])
    return trace


def measure(archive):
    prior = json.loads(gzip.decompress((HERE.parent / "measurements.json.gz").read_bytes()))
    reg_protocol = json.loads((HERE.parent / "protocol.json").read_bytes())
    cases = []
    with native(archive, "D02") as (m, reg):
        if reg["registered_kernel_sha256"] != reg_protocol["kernel_sha256"]:
            raise ValueError("Unexpected reserve kernel")
        for domain, p in zip(P["domains"], m.PROFILES, strict=True):
            for seed in reg_protocol["seeds"] + P["fresh_seeds"]:
                demands = m.sample_demands(p, seed)
                inputs = [list(astuple(d)) for d in demands]
                if seed in reg_protocol["seeds"]:
                    previous = next(r for r in prior["cases"] if r["domain"] == domain and r["seed"] == seed)
                    if inputs != previous["demands"] or asdict(p) != previous["profile"]:
                        raise ValueError("Original demand or equipment mismatch")
                limit = bracket(asdict(p), inputs)
                scale = limit["lower"] * P["diagnostic_fraction"]
                trials = {}
                for grid in ("original", "augmented"):
                    for selector in ("beam", "envelope"):
                        trials[grid+"_"+selector] = experiment(m, p, demands, scale, grid == "augmented",
                                                             selector == "envelope")
                cases.append({"domain": domain, "seed": seed, "profile": asdict(p), "inputs": inputs,
                              "limit": limit, "scale": scale, "trials": trials})
            print(domain, "completed", flush=True)
    return {"protocol_sha256": hashlib.sha256((HERE / "protocol.json").read_bytes()).hexdigest(),
            "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    data = json.dumps(measure(args.archive.resolve()), sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    if args.capture:
        with args.capture.open("xb") as f:
            f.write(gzip.compress(data, mtime=0))
    elif gzip.decompress((HERE / "traces.json.gz").read_bytes()) != data:
        raise ValueError("Source replay differs")
    print(hashlib.sha256(data).hexdigest())
