"""Re-execute the original meter with the single 8.0.0 input-power selector correction."""
import argparse
import io
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from run import DIST, HERE, P, acquire, sha


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--wheel", type=Path)
    ap.add_argument("--example", type=Path)
    args = ap.parse_args()
    target = args.output.resolve()
    target.mkdir(parents=True, exist_ok=True)
    if any((target / name).exists() for name in ("result.json", "hourly.csv.gz")):
        raise ValueError("use a fresh output directory")
    baseline = json.loads((HERE / "measured/result.json").read_bytes())
    if sha((HERE / "run.py").read_bytes()) != baseline["runner_sha256"]:
        raise ValueError("original worker changed")
    wheel = acquire(DIST["wheel_url"], DIST["wheel_bytes"], P["wheel_sha256"], args.wheel)
    original = acquire(DIST["example_url"], DIST["example_bytes"], P["fixture_sha256"], args.example)
    assignment = b"battery.BatteryDispatch.batt_dispatch_choice = 3"
    if original.count(assignment) != 1:
        raise ValueError("expected unique publisher assignment")
    corrected = original.replace(assignment, assignment[:-1] + b"2")
    results = []
    with TemporaryDirectory(prefix="eic-battery-control-") as name:
        stage = Path(name)
        with ZipFile(io.BytesIO(wheel)) as archive:
            # Only the verified native Battery extension, sibling support libraries,
            # small Python helpers and the selected battery default data are needed.
            members = [i for i in archive.infolist() if
                       i.filename == DIST["module_member"] or
                       i.filename.startswith("PySAM/") and i.filename.count("/") == 1
                       and i.filename.lower().endswith((".dll", ".py")) or
                       i.filename.lower() == "pysam/defaults/battery_customgenerationbatterysingleowner.df"]
            for entry in members:
                archive.extract(entry, stage / "lib")
            staged_bytes = sum(i.file_size for i in members)
        (stage / "upstream.py").write_bytes(corrected)
        env = dict(os.environ, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
        for i in (1, 2):
            cp = subprocess.run([sys.executable, "-I", "-B", str(HERE / "run.py"), "--worker", str(stage),
                                 "--index", str(i)], capture_output=True, env=env, timeout=180, cwd=stage)
            if cp.returncode != 0:
                raise RuntimeError(cp.stderr.decode(errors="replace")[-1400:])
            results.append(json.loads(cp.stdout))
        if results[0] != results[1]:
            raise ValueError("replay differed")
        packed = (stage / "trace1.csv.gz").read_bytes()
    compared = ["full_generation_sha256", "full_command_sha256", "full_temperature_sha256",
                "initial_soc_pct", "installed_bank_kwh", "hours", "module_sha256"]
    unchanged = {k: baseline["output"][k] == results[0][k] for k in compared}
    if not all(unchanged.values()):
        raise ValueError("registered common conditions differ")
    result = {"classification": "fresh measured upstream physical simulation with documented input-power setting",
              "setting": {"batt_dispatch_choice": 2}, "protocol_sha256": sha((HERE / "input_power_protocol.json").read_bytes()),
              "source_before_edit_sha256": sha(original), "source_after_edit_sha256": sha(corrected),
              "runner_sha256": sha(Path(__file__).read_bytes()), "meter_sha256": baseline["runner_sha256"],
              "wheel_sha256": P["wheel_sha256"], "runtime_extracted_bytes": staged_bytes, "python": platform.python_version(),
              "waveform_and_boundary_checks": unchanged, "replay": {"fresh_processes": 2, "identical": True},
              "output": results[0], "matched_native_comparison": False, "domain_superiority": False}
    (target / "hourly.csv.gz").write_bytes(packed)
    (target / "result.json").write_text(json.dumps(result, indent=2, allow_nan=False)+"\n",
                                        encoding="utf-8", newline="\n")
    print(json.dumps({k: results[0][k] for k in ("annual_ac_energy", "initial_soc_pct", "terminal_soc_pct",
                                                 "terminal_total_charge_ah", "upstream_roundtrip_efficiency_pct")}))


if __name__ == "__main__":
    main()
