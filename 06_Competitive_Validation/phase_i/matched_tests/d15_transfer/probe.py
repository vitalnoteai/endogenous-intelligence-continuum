"""Meter the original battery kernel and curtail its native charge offer in two arms."""

import argparse
from dataclasses import replace
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "protocol.json").read_bytes())


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def payload(archive, filename, expected):
    (member,) = [p for p in archive.namelist() if p.rsplit("/", 1)[-1] == filename]
    raw = archive.read(member)
    need(sha(raw) == expected, "Source mismatch for " + filename)
    return raw


def load(bundle, work):
    s = SPEC["source"]
    with ZipFile(bundle) as outer:
        raw = payload(outer, s["name"], s["archive_sha256"])
    with ZipFile(io.BytesIO(raw)) as inner:
        code = payload(inner, "execute.py", s["engine_sha256"])
        config = json.loads(payload(inner, "SUMMARY.json", s["summary_sha256"]))["winner"]["configuration"]
        payload(inner, "ASSUMPTIONS.json", s["assumptions_sha256"])
    path = work / "execute.py"
    path.write_bytes(code)
    spec = importlib.util.spec_from_file_location("native_d15", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module, module.Architecture(**config)


def simulate(module, design, case, seed, arm):
    import numpy as np

    observed = module.simulate.__code__
    opening, terminal, steps = {}, {}, []
    debt = np.zeros(design.strings)
    allowance = np.zeros(design.strings)
    efficiency = module.ONE_WAY_PCS_EFF * design.boost_eff

    def observe(frame, event, arg):
        if frame.f_code is not observed:
            return None
        if event != "line" or frame.f_lineno not in (156, 223, 259):
            return observe
        v = frame.f_locals
        index = int(v["step"])
        if frame.f_lineno == 156:
            allowance.fill(0)
            if index == 0:
                opening.update({k: v[k].tolist() for k in ("soc", "cap", "temp")})
        elif frame.f_lineno == 223:
            # At this point the engine has computed the offer and has yet to book energy.
            command = v["charge_kw"]
            allowance[:] = command
            if arm != "native":
                remaining = (44 - index) if arm == "paced_debt" else 1
                amps = np.maximum(0, debt) / (remaining * v["dt_h"])
                resistance = v["available"].sum(axis=1) * module.MODULE_SIZE * module.CELL_RDC
                target = amps * (v["vstrings"] + amps * resistance) / (1000 * efficiency)
                command[:] = np.minimum(allowance, target)
        else:
            debt[:] += v["amps"] * v["dt_h"]
            steps.append({
                "index": index, "available_modules": v["available"].sum(axis=1).tolist(),
                "volts": v["vstrings"].tolist(), "amps": v["amps"].tolist(),
                "delivered_kw": v["allocation"].tolist(), "charge_offer_kw": allowance.tolist(),
                "charge_kw": v["charge_kw"].tolist(), "cooling_kw": v["cool_kw"],
                "electronics_kw": v["electronics_kw"], "max_temp_C": float(v["temp"].max()),
                "min_soc": float(v["soc"].min()), "max_soc": float(v["soc"].max()),
            })
            if index == 95:
                terminal.update({k: v[k].tolist() for k in ("soc", "temp")})
        return observe

    previous = sys.gettrace()
    try:
        sys.settrace(observe)
        result = module.simulate(design, scenario=case["scenario"], seed=seed,
                                 duration_h=24, dt_h=0.25, event_module=(0, 0))
    finally:
        sys.settrace(previous)
    need(len(steps) == 96 and terminal and opening, "Incomplete observation")
    return {"arm": arm, "terminal": terminal, "steps": steps,
            "native_metrics": {k: v for k, v in result.items() if k != "trace"}}, opening


def worker(args):
    resource_dir = HERE.parents[1] / "protocols/reference_contract"
    need(sha((resource_dir / "worker.py").read_bytes()) == "3d99ace1c7e486a614c5c6d8f5871456927a3298d5a871481084dfb7ff0e0909",
         "Resource meter changed")
    sys.path.insert(0, str(resource_dir))
    from worker import configure_resources
    mask, peak = configure_resources()
    import numpy as np

    need((platform.python_version(), np.__version__) == ("3.14.3", "2.5.4"), "Build differs")
    case = SPEC["cases"][args.index]
    results = []
    with TemporaryDirectory() as tmp:
        m, winner = load(args.archive, Path(tmp))
        design = replace(winner, reserve_frac=case["reserve"])
        opening = None
        start = time.perf_counter()
        for arm in SPEC["arms"]:
            run, initial = simulate(m, design, case, args.seed, arm)
            need(opening is None or opening == initial, "Different initial battery state")
            opening = initial
            results.append(run)
    return {"case": case["id"], "seed": args.seed, "opening": opening, "arms": results, "affinity": mask,
            "peak_process_bytes": peak(), "wall_seconds": time.perf_counter() - start}


def run(args):
    env = os.environ.copy()
    for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        env[var] = "1"
    receipt = {"id": SPEC["id"], "python": "3.14.3", "numpy": "2.5.4", "probe_sha256": sha(Path(__file__).read_bytes()),
               "protocol_sha256": sha((HERE / "protocol.json").read_bytes()), "records": []}
    for index, _ in enumerate(SPEC["cases"]):
        for seed in SPEC["seeds"]:
            cmd = [sys.executable, "-B", __file__, str(args.archive), "--index", str(index), "--seed", str(seed)]
            result = subprocess.run(cmd, env=env, check=True, timeout=60, stdout=subprocess.PIPE)
            receipt["records"].append(json.loads(result.stdout))
    args.output.write_bytes(gzip.compress(json.dumps(receipt, separators=(",", ":")).encode(), mtime=0))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("archive", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--index", type=int)
    cli.add_argument("--seed", type=int)
    args = cli.parse_args()
    if args.index is not None:
        print(json.dumps(worker(args), default=lambda x: x.item(), allow_nan=False))
    elif args.output is not None:
        run(args)
    else:
        cli.error("--output is required")
