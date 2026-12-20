"""Run the versioned upstream PySAM battery example twice in isolated processes."""
import argparse
import contextlib
import csv
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())
DIST = next(r for r in json.loads((HERE.parent / "public_artifacts.json").read_bytes())
            if r["domain"] == "D15")


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def series_digest(array):
    return sha(json.dumps(array, separators=(",", ":"), allow_nan=False).encode())


def acquire(url, size, digest, local):
    if local:
        data = local.read_bytes()
    else:
        with urlopen(Request(url, headers={"User-Agent": "ResearchBatteryReference/1.0"}), timeout=30) as res:
            data = res.read(size+1)
    if len(data) != size or sha(data) != digest:
        raise ValueError("upstream input identity mismatch")
    return data


def worker(stage, number):
    if sys.platform != "win32" or platform.python_version() != P["python"]:
        raise ValueError("frozen Windows CPython version required")
    sys.path.insert(0, str(stage / "lib"))
    def offline(event, args):
        if event in {"socket.connect", "socket.getaddrinfo"}:
            raise RuntimeError("battery reference runs offline")
    sys.addaudithook(offline)
    with contextlib.redirect_stdout(io.StringIO()):
        script = runpy.run_path(str(stage / "upstream.py"), run_name="__main__")
    import PySAM.Battery as module
    loaded = Path(module.__file__).resolve()
    if not loaded.is_relative_to(stage / "lib") or sha(loaded.read_bytes()) != DIST["module_sha256"]:
        raise ValueError("a different battery module was loaded")
    model, out = script["battery"], script["output"]["Outputs"]
    request, generation = script["lifetime_dispatch"], script["lifetime_generation"]
    ac, soc, charge = out["batt_power"], out["batt_SOC"], out["batt_q0"]
    if not all(len(s) == 8760 for s in (request, generation, ac, soc, charge)):
        raise ValueError("upstream series length differs")
    buf = io.StringIO(newline="")
    csvout = csv.writer(buf, lineterminator="\n")
    csvout.writerow(("hour", "generation_kw", "requested_discharge_kw", "actual_discharge_ac_kw",
                     "soc_pct_end_of_hour", "total_charge_ah_end_of_hour"))
    for i, row in enumerate(zip(generation, request, ac, soc, charge, strict=True)):
        if not all(math.isfinite(x) for x in row):
            raise ValueError("nonfinite native trace")
        csvout.writerow((i, *row))
    raw = buf.getvalue().encode()
    packed = gzip.compress(raw, mtime=0)
    (stage / f"trace{number}.csv.gz").write_bytes(packed)
    totals = {}
    for direction, sign in (("charge", -1), ("discharge", 1)):
        commands = [max(0, sign*x) for x in request]
        realized = [max(0, sign*x) for x in ac]
        missed = [max(0, r-a) for r, a in zip(commands, realized)]
        excess = [max(0, a-r) for r, a in zip(commands, realized)]
        totals[direction] = {"requested_ac_kwh": math.fsum(commands), "actual_ac_kwh": math.fsum(realized),
                             "unmet_command_kwh": math.fsum(missed), "excess_over_command_kwh": math.fsum(excess),
                             "max_hourly_deficit_kw": max(missed),
                             "hours_with_deficit_above_one_microwatt": sum(x > 1e-9 for x in missed)}
        a = totals[direction]
        if not math.isclose(a["requested_ac_kwh"] + a["excess_over_command_kwh"],
                            a["actual_ac_kwh"] + a["unmet_command_kwh"], abs_tol=1e-7, rel_tol=1e-12):
            raise ValueError("AC command balance failed")
    initial_soc = model.value("batt_initial_SOC")
    installed = out["batt_bank_installed_capacity"]
    result = {"trace_sha256": sha(raw), "gzip_sha256": sha(packed), "hours": len(ac),
              "module_sha256": DIST["module_sha256"], "annual_ac_energy": totals,
              "daily_generation_kw": script["daily_generation"], "daily_dispatch_kw": script["daily_dispatch"],
              "generation_kwh": math.fsum(generation), "full_generation_sha256": series_digest(generation),
              "full_command_sha256": series_digest(request),
              "full_temperature_sha256": series_digest(model.value("batt_room_temperature_celsius")),
              "installed_bank_kwh": installed, "initial_soc_pct": initial_soc, "terminal_soc_pct": soc[-1],
              "terminal_total_charge_ah": charge[-1], "minimum_soc_pct": min(soc), "maximum_soc_pct": max(soc),
              "terminal_minus_initial_soc_percentage_points": soc[-1]-initial_soc,
              "upstream_roundtrip_efficiency_pct": out["average_battery_roundtrip_efficiency"],
              "gross_ac_out_over_in_ratio": totals["discharge"]["actual_ac_kwh"] / totals["charge"]["actual_ac_kwh"],
              "native_max_lifetime_cycle_count": max(out["batt_cycles"])}
    print(json.dumps(result, allow_nan=False))


def run(args):
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    trace, receipt = output / "hourly.csv.gz", output / "result.json"
    if trace.exists() or receipt.exists():
        raise ValueError("use a fresh output destination")
    wheel = acquire(DIST["wheel_url"], DIST["wheel_bytes"], P["wheel_sha256"], args.wheel)
    example = acquire(DIST["example_url"], DIST["example_bytes"], P["fixture_sha256"], args.example)
    with TemporaryDirectory(prefix="eic-pysam-") as temp:
        stage = Path(temp).resolve()
        (stage / "upstream.py").write_bytes(example)
        with ZipFile(io.BytesIO(wheel)) as archive:
            for item in archive.infolist():
                name = PurePosixPath(item.filename)
                if name.is_absolute() or ".." in name.parts or "\\" in item.filename or ":" in item.filename:
                    raise ValueError("unsafe wheel member")
            archive.extractall(stage / "lib")
        env = dict(os.environ)
        env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
        results = []
        for i in (1, 2):
            result = subprocess.run([sys.executable, "-I", "-B", str(Path(__file__).resolve()),
                                     "--worker", str(stage), "--index", str(i)], capture_output=True,
                                    cwd=stage, env=env, timeout=180)
            if result.returncode:
                raise RuntimeError(result.stderr.decode(errors="replace")[-1200:])
            results.append(json.loads(result.stdout))
        if results[0] != results[1]:
            raise ValueError("independent processes produced different measurements")
        saved = (stage / "trace1.csv.gz").read_bytes()
    report = {"classification": "fresh measured execution of upstream physical simulation",
              "protocol_sha256": sha((HERE / "protocol.json").read_bytes()),
              "runner_sha256": sha(Path(__file__).read_bytes()), "wheel_sha256": P["wheel_sha256"],
              "example_sha256": P["fixture_sha256"], "fixture_commit": P["fixture_commit"],
              "python": platform.python_version(), "platform": platform.platform(),
              "replay": {"fresh_processes": 2, "identical_numeric_output_and_raw_trace": True},
              "output": results[0], "matched_native_comparison": False, "domain_superiority": False}
    trace.write_bytes(saved)
    receipt.write_text(json.dumps(report, indent=2, allow_nan=False)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps(report["output"]["annual_ac_energy"]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", type=Path)
    ap.add_argument("--wheel", type=Path)
    ap.add_argument("--example", type=Path)
    ap.add_argument("--worker", type=Path)
    ap.add_argument("--index", type=int)
    a = ap.parse_args()
    if a.worker: worker(a.worker, a.index)
    elif a.output: run(a)
    else: ap.error("--output is required")
