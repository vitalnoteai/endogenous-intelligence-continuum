"""Replay benign demand and hardware outages in the D29 service simulator."""
import argparse
import csv
import gzip
import hashlib
import io
import itertools
import json
import platform
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

import numpy as np

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())


def workload(seed, load, profile, nodes):
    hours = P["hours"]
    rng = np.random.default_rng(seed)
    traffic = np.clip(rng.normal(1, .10, hours), .45, 2.3) * load
    shape = hours, nodes
    outage = np.zeros(shape, dtype=bool)
    if profile == "hardware_outage":
        outage[112:138, 0] = True
        outage[120:143, 12] = True
    return dict(seed=seed, scenario="normal", traffic=traffic, outage=outage,
                attack=np.zeros(shape, dtype=np.int16), fpdraw=rng.random(shape),
                exposure=np.ones(shape), internal=np.ones(shape), detectdraw=np.ones(shape))


def write_rows(path, rows):
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    payload = buf.getvalue().encode()
    path.write_bytes(gzip.compress(payload, mtime=0) if path.suffix == ".gz" else payload)


def run(archive, output):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != P["archive_sha256"]:
        raise ValueError("D29 archive hash differs")
    prefix = "BCSO_UBSRL_Cybersecurity_C1_0_Revalidation_v2/"
    with tempfile.TemporaryDirectory() as folder, ZipFile(archive) as z:
        code = Path(folder) / "cyber_engine.py"
        code.write_bytes(z.read(prefix + "code/cyber_engine.py"))
        sys.path.insert(0, folder)
        import cyber_engine as model
        blueprints = json.loads(z.read(prefix + "docs/REDESIGNED_PHYSICAL_BLUEPRINTS.json"))
        reference = model.BASELINE3
        selected = next(d for d in blueprints if d["design"] == P["designs"][1])
        designs = [reference, model.Design(**selected["definition"])]
        if [d.name for d in designs] != P["designs"]:
            raise ValueError("D29 design identity differs")
        runs, intervals = [], []
        for seed, load, profile in itertools.product(P["seeds"], P["loads"], P["profiles"]):
            env = workload(seed, load, profile, model.N)
            for d in designs:
                metrics, trace = model.simulate(d, env, trace=True)
                if metrics["attempts"] or metrics["realized_breaches"] or len(trace) != P["hours"]:
                    raise ValueError("Benign workload integrity failed")
                common = dict(seed=seed, load=load, profile=profile, design=d.name)
                recovery = None
                if profile == "hardware_outage":
                    recovery = next((i + 6 for i in range(19)
                                     if min(h["service_availability"] for h in trace[143+i:149+i]) >= .99), None)
                availability = float(np.mean([r["service_availability"] for r in trace]))
                backlog = trace[-1]["queue"]
                passed = availability >= .99 and backlog <= 1 and (profile == "normal" or recovery is not None)
                runs.append(dict(common, availability=availability, terminal_queue=backlog, restore_evidence_h=recovery,
                                 energy_kwh=metrics["energy_kwh"], operating_cost_usd=metrics["operating_cost_usd"],
                                 compute_deficit_core_hours=metrics["compute_deficit_core_hours"],
                                 false_alerts=metrics["false_alerts"], all_gates=passed))
                intervals.extend(dict(common, hour=h["hour"], availability=h["service_availability"], queue=h["queue"])
                                 for h in trace)
    output.mkdir(parents=True, exist_ok=False)
    write_rows(output / "runs.csv", runs)
    write_rows(output / "hours.csv.gz", intervals)
    env_info = dict(python=platform.python_version(), numpy=np.__version__, platform=platform.platform(),
                    protocol_sha256=hashlib.sha256((HERE / "protocol.json").read_bytes()).hexdigest())
    (output / "environment.json").write_text(json.dumps(env_info, indent=2) + "\n", encoding="utf-8")
    print(f"{len(runs)} simulated operating periods; {len(intervals)} hourly observations")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    run(args.archive, args.output)
