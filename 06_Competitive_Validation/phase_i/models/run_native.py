"""Run independent native Phase I fixture arms from the hash-pinned original archive."""
import argparse
import concurrent.futures
import contextlib
import csv
import gc
import hashlib
import importlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tempfile
from zipfile import ZipFile

import bindings
from path_coverage import measure
import meter

HERE = Path(__file__).resolve().parent
REGISTRY = HERE.parents[1] / "provenance/domain_smoke/execution_registry.csv"
P = json.loads((HERE / "probes.json").read_bytes())
with REGISTRY.open(encoding="utf-8-sig", newline="") as file:
    DOMAINS = {r["domain_id"]: r for r in csv.DictReader(file)}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, obj):
    path.write_bytes((json.dumps(obj, indent=2, allow_nan=False, sort_keys=True) + "\n").encode())


def load_kernel(directory, domain):
    member = Path(DOMAINS[domain]["kernel"])
    staged = directory / member
    root = directory / member.parts[0]
    os.chdir(root)
    sys.path.insert(0, str(root))
    sys.path.insert(0, str(staged.parent))
    if (staged.parent / "__init__.py").exists():
        name = ".".join(member.relative_to(member.parts[0]).with_suffix("").parts)
    else:
        name = member.stem
    module = importlib.import_module(name)
    if Path(module.__file__).resolve() != staged.resolve():
        raise ValueError("Imported a different module")
    return module


def child(args):
    row = DOMAINS[args.domain]
    kernel = row["kernel"]
    if digest(args.inner.read_bytes()) != row["archive_sha256"]:
        raise ValueError("Inner archive mismatch")
    destination = args.output.resolve()
    temp_root = tempfile.gettempdir()
    if os.name == "nt" and args.domain == "D23" and not temp_root.startswith("\\\\?\\"):
        # The archive contains provenance paths beyond the legacy Win32 path limit.
        temp_root = "\\\\?\\" + temp_root
    with tempfile.TemporaryDirectory(prefix="eic-native-", dir=temp_root) as tmp:
        previous = Path.cwd()
        try:
            directory = Path(tmp)
            with ZipFile(args.inner) as z:
                if digest(z.read(kernel)) != row["kernel_sha256"]:
                    raise ValueError("Registered kernel mismatch")
                for entry in z.infolist():
                    name = PurePosixPath(entry.filename)
                    if (name.is_absolute() or ".." in name.parts or "\\" in entry.filename
                            or any(":" in part for part in name.parts)):
                        raise ValueError("Invalid archive member path")
                    if entry.is_dir() or name.parts[0] != PurePosixPath(kernel).parts[0]:
                        continue
                    if "__pycache__" in name.parts or name.suffix.lower() in {".pyc", ".pyo", ".dll", ".exe", ".pyd"}:
                        continue
                    z.extract(entry, directory)
            def offline(event, args):
                if event in ("socket.connect", "socket.getaddrinfo"):
                    raise RuntimeError("Native fixture is offline")
            sys.addaudithook(offline)
            with contextlib.redirect_stdout(io.StringIO()):
                module = load_kernel(directory, args.domain)
                context = contextlib.nullcontext(None) if args.meter else measure(directory / kernel)
                with context as coverage:
                    before = meter.start()
                    metrics, common, omitted = bindings.evaluate(args.domain, module, P["seed"], args.arm == "probe")
                    host = meter.finish(before) if args.meter else None
        finally:
            os.chdir(previous)
            gc.collect()
    record = {"arm": args.arm, "metrics": metrics, "common_workload_sha256": common,
              "nonscalar_or_nonfinite_fields": omitted}
    if args.meter:
        record["host"] = host
    else:
        record["primary_kernel_scope"] = coverage
    write(destination, record)


def case(archive, domain, output, metered):
    row = DOMAINS[domain]
    with ZipFile(archive) as outer:
        names = [n for n in outer.namelist() if PurePosixPath(n).name == row["archive"]]
        if len(names) != 1:
            raise ValueError("Expected exactly one archive")
        inner = outer.read(names[0])
    if digest(inner) != row["archive_sha256"]:
        raise ValueError("Source bytes differ")
    arms, failures = [], []
    with tempfile.TemporaryDirectory(prefix="eic-pair-") as tmp:
        directory = Path(tmp)
        src = directory / "source.zip"
        src.write_bytes(inner)
        for arm in P["arms"]:
            target = directory / (arm + ".json")
            cmd = [sys.executable, "-B", str(Path(__file__).resolve()), "--inner", str(src), "--domain",
                   domain, "--arm", arm, "--output", str(target)]
            if metered:
                cmd.append("--meter")
            env = {k: v for k, v in os.environ.items() if k.upper() in {
                "PATH", "SYSTEMROOT", "WINDIR", "TEMP", "TMP", "USERPROFILE", "LOCALAPPDATA",
                "APPDATA", "PYTHONPATH", "LD_LIBRARY_PATH", "HOME", "SYSTEMDRIVE"}}
            env.update(PYTHONHASHSEED="0", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
            try:
                result = subprocess.run(cmd, env=env, capture_output=True, timeout=600)
                if result.returncode:
                    error = result.stderr.decode(errors="replace").strip().splitlines()
                    failures.append({"arm": arm, "error": error[-1] if error else str(result.returncode)})
                else:
                    arms.append(json.loads(target.read_bytes()))
            except subprocess.TimeoutExpired:
                failures.append({"arm": arm, "error": "600-second process timeout"})
    delta = {}
    if len(arms) == 2:
        first, second = arms
        if first["common_workload_sha256"] != second["common_workload_sha256"]:
            raise ValueError("Paired exogenous input mismatch")
        for k in sorted(first["metrics"].keys() & second["metrics"].keys()):
            delta[k] = second["metrics"][k] - first["metrics"][k]
    receipt = {"domain": domain, "seed": P["seed"], "definition": P["cases"][domain],
               "inner_archive_sha256": row["archive_sha256"], "kernel_sha256": row["kernel_sha256"],
               "protocol_sha256": digest((HERE / "probes.json").read_bytes()), "arms": arms,
               "probe_minus_reference": delta, "failures": failures}
    write(output / (domain + ".json"), receipt)
    print(domain, len(arms), "completed arms", failures, flush=True)
    return not failures


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--inner", type=Path)
    parser.add_argument("--domain")
    parser.add_argument("--arm", choices=P["arms"])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=3)
    parser.add_argument("--meter", action="store_true", help="Record CPU, wall time and peak process memory without line tracing")
    ns = parser.parse_args()
    if ns.inner:
        child(ns)
    else:
        with ns.archive.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != P["owner_archive_sha256"]:
                parser.error("Owner bundle identity differs")
        selected = ns.domain.split(",") if ns.domain else list(P["cases"])
        if not set(selected) <= P["cases"].keys():
            parser.error("Unknown case")
        ns.output.mkdir(parents=True, exist_ok=True)
        if any((ns.output / (d + ".json")).exists() for d in selected):
            parser.error("Choose a fresh destination for these cases")
        if ns.meter and ns.workers != 1:
            parser.error("Run host meters serially using --workers 1")
        if ns.meter:
            write(ns.output / "environment.json", meter.environment())
        with concurrent.futures.ThreadPoolExecutor(max_workers=ns.workers) as pool:
            futures = [pool.submit(case, ns.archive, d, ns.output, ns.meter) for d in selected]
            passed = [f.result() for f in futures]
        sys.exit(0 if all(passed) else 1)
