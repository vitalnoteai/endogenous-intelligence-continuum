"""Run both dispatch implementations against authenticated profiles in separate workers."""
import argparse
from dataclasses import asdict, astuple
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from reference import exact

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[1]
PROTOCOL = HERE / "protocol.json"
P = json.loads(PROTOCOL.read_bytes())
sys.path[:0] = [str(PHASE / "causal_experiments"), str(PHASE / "protocols/reference_contract")]
from run import native
from worker import configure_resources


def evaluate(bundle, domain, seed, arm):
    mask, peak = configure_resources()
    with native(bundle, domain) as (m, reg):
        if (reg["registered_kernel_sha256"] != P["kernel_sha256"] or
                reg["registered_archive_sha256"] != P["archive_sha256"]):
            raise ValueError("Unregistered dispatch implementation")
        p = m.PROFILES[P["domains"].index(domain)]
        demands = m.sample_demands(p, seed)
        if len(demands) != P["time_steps"]:
            raise ValueError("Unexpected demand horizon")
        forecasts = [m.signal(p, i, noiseless=True) for i in range(len(demands) + P["lookahead"] - 1)]
        s = m.State(reserve=p.reserve_cap)
        trace = []
        wall, cpu = time.perf_counter(), time.process_time()
        for t, demand in enumerate(demands):
            search = None
            if arm == "native":
                action = m.decide(p, s, demand, t, "ontology_mpc")
            else:
                future = [demand] + forecasts[t+1:t+P["lookahead"]]
                best, value, visits, cuts = exact(p, astuple(s), list(map(astuple, future)), P["discount"])
                action = m.Action(*best)
                search = [value, visits, cuts]
            out = m.transition(p, s, demand, action)
            s = out.state
            trace.append({"action": astuple(action), "closing": astuple(s),
                          "service": [out.served_critical, out.served_routine, out.unserved_critical,
                                      out.unserved_routine, out.capacity],
                          "score": m.stage_score(p, out), "residual": out.conservation_residual,
                          "reference_search": search})
        measured = {"cpu_s": time.process_time() - cpu, "wall_s": time.perf_counter() - wall,
                    "peak_bytes": peak(), "affinity_mask": mask}
        return {"profile": asdict(p), "demands": list(map(astuple, demands)),
                "nominal": list(map(astuple, forecasts)), "trace": trace, "host": measured}


def run(bundle):
    expected = json.loads((PHASE / "source_inventory/inventory.json").read_bytes())
    with bundle.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected["bundle_sha256"]:
            raise ValueError("Unregistered owner bundle")
    rows = []
    with tempfile.TemporaryDirectory(prefix="reserve-reference-") as tmp:
        for d in P["domains"]:
            for seed in P["seeds"]:
                row = {"domain": d, "seed": seed}
                for arm in ("native", "exact"):
                    dest = Path(tmp) / f"{d}-{seed}-{arm}.json"
                    subprocess.run([sys.executable, "-B", __file__, str(bundle), "--worker", d,
                                    str(seed), arm, str(dest)], check=True, timeout=120)
                    result = json.loads(dest.read_bytes())
                    for key in ("profile", "demands", "nominal"):
                        item = result.pop(key)
                        if row.setdefault(key, item) != item:
                            raise ValueError("Unmatched information")
                    row[arm] = result
                rows.append(row)
                print(d, seed, "measured", flush=True)
    return {"protocol_sha256": hashlib.sha256(PROTOCOL.read_bytes()).hexdigest(),
            "solver_sha256": hashlib.sha256((HERE / "reference.py").read_bytes()).hexdigest(),
            "python": sys.version.split()[0], "cases": rows}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive", type=Path)
    ap.add_argument("--worker", nargs=4, help=argparse.SUPPRESS)
    ap.add_argument("--capture", type=Path, help="New destination for a first measurement")
    args = ap.parse_args()
    if args.worker:
        d, seed, arm, dest = args.worker
        result = evaluate(args.archive.resolve(), d, int(seed), arm)
        with Path(dest).open("x", encoding="utf-8") as f:
            json.dump(result, f, allow_nan=False)
    else:
        observed = run(args.archive.resolve())
        if args.capture:
            data = json.dumps(observed, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
            with args.capture.open("xb") as f:
                f.write(gzip.compress(data, mtime=0))
        else:
            previous = json.loads(gzip.decompress((HERE / "measurements.json.gz").read_bytes()))
            for panel in (observed, previous):
                for row in panel["cases"]:
                    for arm in ("native", "exact"):
                        del row[arm]["host"]
            if observed != previous:
                raise ValueError("Replayed numerical results differ")
