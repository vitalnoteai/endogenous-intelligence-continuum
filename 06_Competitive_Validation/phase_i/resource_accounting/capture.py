"""Collect scoped return-time resource meters during the original native probes."""
import argparse
import hashlib
import json
import math
import numbers
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile

from meters import METERS

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
sys.path.insert(0, str(PHASE / "models"))
sys.path.insert(0, str(PHASE / "native_models"))
import run_native
import normal_pair
from central import sample


def read(path):
    return json.loads(path.read_bytes())


def scalar(value):
    if hasattr(value, "item") and getattr(value, "ndim", None) == 0:
        value = value.item()
    if not isinstance(value, numbers.Real) or not math.isfinite(value):
        raise ValueError("The requested meter is not a finite scalar")
    return value


def value_at(path, frame, returned):
    operation, sep, name = path.partition(":")
    parts = (name if sep else path).split(".")
    parts = iter(parts)
    first = next(parts)
    if first == "out":
        value = returned[0] if isinstance(returned, tuple) else returned
    elif first == "global":
        value = frame.f_globals
    else:
        value = frame.f_locals[first] if first in frame.f_locals else frame.f_globals[first]
    for component in parts:
        value = value[component] if isinstance(value, dict) else getattr(value, component)
    if sep:
        value = {"sum": sum, "len": len}[operation](value)
    return scalar(value)


def observe(domain, module, invoke, snapshots):
    func, fields = METERS[domain]
    target = module
    for part in func.split("."):
        target = getattr(target, part)
    code = target.__code__
    if Path(code.co_filename).resolve() != Path(module.__file__).resolve():
        raise ValueError("Hook outside registered kernel")
    monitoring = sys.monitoring
    slot = 3
    monitoring.use_tool_id(slot, "resource-accounting")

    def capture(code, offset, returned):
        frame = sys._getframe(1)
        if frame.f_code is not code:
            raise ValueError("Unexpected observation frame")
        record = {}
        for name in fields:
            try:
                record[name] = value_at(name, frame, returned)
            except (TypeError, KeyError, AttributeError, ValueError) as error:
                raise ValueError(f"{domain} {func} {name}: {type(error).__name__}") from error
        snapshots.append(record)

    try:
        monitoring.register_callback(slot, monitoring.events.PY_RETURN, capture)
        monitoring.set_local_events(slot, code, monitoring.events.PY_RETURN)
        return invoke()
    finally:
        monitoring.set_local_events(slot, code, 0)
        monitoring.register_callback(slot, monitoring.events.PY_RETURN, None)
        monitoring.free_tool_id(slot)


def panel(bundle, domain, scratch, snapshots):
    row = run_native.DOMAINS[domain]
    inner = scratch / "native.zip"
    with ZipFile(bundle) as archive:
        names = [n for n in archive.namelist() if Path(n).name == row["archive"]]
        if len(names) != 1:
            raise ValueError("Ambiguous inner package")
        inner.write_bytes(archive.read(names[0]))
    baseline = read(PHASE / "models/observations" / (domain + ".json"))
    for expected in baseline["arms"]:
        # A fresh interpreter is necessary for every native arm, including modules
        # which cache relative imports or package-relative input locations.
        output = scratch / (expected["arm"] + ".json")
        cmd = [sys.executable, "-B", str(Path(__file__).resolve()), "arm", str(inner), domain,
               str(output), "--label", expected["arm"]]
        subprocess.run(cmd, check=True, timeout=600)
        actual = read(output)
        if actual["metrics"] != expected["metrics"] or actual["common"] != expected["common_workload_sha256"]:
            raise ValueError("Archived panel endpoint or input mismatch")
        snapshots.append(actual["snapshots"][0])
    return baseline["kernel_sha256"], baseline["protocol_sha256"]


def arm(inner, domain, label, output):
    original = run_native.bindings.evaluate
    seen = []

    def watched(d, module, seed, is_probe):
        return observe(d, module, lambda: original(d, module, seed, is_probe), seen)

    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / "native.json"
        args = SimpleNamespace(domain=domain, inner=inner, arm=label, output=raw, meter=True)
        with patch.object(run_native.bindings, "evaluate", watched):
            run_native.child(args)
        record = read(raw)
    if len(seen) != 1:
        raise ValueError(f"Expected one terminal frame, got {len(seen)}")
    output.write_bytes(json.dumps({"metrics": record["metrics"], "common": record["common_workload_sha256"],
                                   "snapshots": seen}, allow_nan=False).encode())


def capture_domain(bundle, domain):
    seen = []
    if domain in run_native.P["cases"]:
        with tempfile.TemporaryDirectory(prefix="eic-accounting-") as tmp:
            kernel, protocol = panel(bundle, domain, Path(tmp), seen)
    else:
        normal = domain in {"D28", "D30"}
        original = normal_pair.sample if normal else sample.sample
        definition = normal_pair.PROTOCOL if normal else sample.PROTOCOL
        frozen = PHASE / "native_models" / ("normal" if normal else "central/records") / (domain + ".json")
        baseline = read(frozen)
        def watched(d, module):
            return observe(d, module, lambda: original(d, module), seen)
        result = sample.execute(bundle, domain, sample_function=watched, protocol=definition, seed=baseline["seed"])
        if not all(result[k] == baseline[k] for k in ("reference", "contrast", "source_kernel_sha256", "protocol_sha256")):
            raise ValueError("Central execution identity or original endpoints differ")
        kernel, protocol = result["source_kernel_sha256"], result["protocol_sha256"]
    if len(seen) != 2:
        raise ValueError(f"{domain}: expected two terminal frames, got {len(seen)}")
    return {"domain": domain, "kernel_sha256": kernel, "original_protocol_sha256": protocol,
            "function": METERS[domain][0], "units": METERS[domain][1], "reference": seen[0], "probe": seen[1],
            "original_scalar_endpoints_reproduced": True}


def save_new(path, record):
    with path.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(record, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=("run", "domain", "arm"))
    ap.add_argument("source", type=Path)
    ap.add_argument("domains", help="Comma-separated IDs, or 'all'")
    ap.add_argument("output", type=Path)
    ap.add_argument("--label", choices=("reference", "probe"))
    args = ap.parse_args()
    source = args.source.resolve()
    output = args.output.resolve()
    if args.mode == "arm":
        arm(source, args.domains, args.label, output)
    elif args.mode == "domain":
        save_new(output, capture_domain(source, args.domains))
    else:
        with source.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != run_native.P["owner_archive_sha256"]:
                raise ValueError("Owner bundle mismatch")
        output.mkdir(exist_ok=True, parents=True)
        ids = list(METERS) if args.domains == "all" else args.domains.split(",")
        for domain in ids:
            if domain not in METERS or (output / (domain + ".json")).exists():
                raise ValueError("Unknown domain or output already exists: " + domain)
        failures = []
        for domain in ids:
            cmd = [sys.executable, "-B", str(Path(__file__).resolve()), "domain", str(source), domain,
                   str(output / (domain + ".json"))]
            env = dict(os.environ, PYTHONHASHSEED="0", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
            proc = subprocess.run(cmd, env=env, timeout=1350)
            print(domain, "verified" if not proc.returncode else "failed", flush=True)
            if proc.returncode:
                failures.append(domain)
        sys.exit(bool(failures))
