"""Run the upstream BSM1 feedback and open-loop controls on the packaged dry-weather influent."""

import argparse
import csv
import hashlib
import importlib.metadata
import json
import platform
import tempfile
import time
from pathlib import Path

import bsm2_python
import numpy as np
from bsm2_python.bsm1_cl import BSM1CL
from bsm2_python.bsm1_ol import BSM1OL


MINUTES_PER_DAY = 1440
DAYS = 14
STEP = 1 / MINUTES_PER_DAY
REFERENCE_RELEASE = "0.0.16"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_package_sources(package):
    # Compare executable source to the separately downloaded, SHA-256-pinned PyPI wheel.
    inventory = {p.relative_to(package.parent).as_posix(): sha(p) for p in package.rglob("*.py")
                 if "tests" not in p.relative_to(package).parts}
    encoded = json.dumps(inventory, separators=(",", ":"), sort_keys=True).encode()
    expected = "1ad429f8742ea8eeb91034b7769b0ec1fb48bc951bd080e28ca14208888a90b1"
    if len(inventory) != 67 or hashlib.sha256(encoded).hexdigest() != expected:
        raise ValueError("BSM2-Python sources differ from the verified release")


def trim_noise(source, target, stabilized):
    # Preserve the exact official samples covering this run. The controller examines prior samples only.
    with source.open("rb") as src, target.open("wb") as dst:
        if stabilized:
            dst.write(b"0,0\n")
        repetitions = 2 if stabilized else 1
        for repeat in range(repetitions):
            src.seek(0)
            for line in src:
                timestamp, value = line.split(b",", 1)
                t = float(timestamp)
                if repeat < repetitions - 1 and t >= DAYS:
                    break
                if stabilized:
                    dst.write(f"{100 + repeat * DAYS + t:.12f},".encode() + value)
                else:
                    dst.write(line)
                if t >= DAYS + STEP:
                    return
    raise ValueError("The upstream sensor signal does not cover the workload")


def run(arm, data, noise, stabilized):
    options = {"data_in": data, "timestep": STEP}
    if arm.startswith("feedback"):
        model = BSM1CL(**options, use_noise=1, noise_file=str(noise))
        if arm == "feedback_iwa_aeration":
            model.kla3_a = 240.0
            model.kla4_a = 240.0
    else:
        model = BSM1OL(**options)
    days = (100 + 2 * DAYS) if stabilized else DAYS
    steps = days * MINUTES_PER_DAY
    if not np.allclose(model.simtime[:steps], np.arange(steps) * STEP):
        raise ValueError("Unexpected upstream time grid")
    records = []
    for day in range(days):
        start = day * MINUTES_PER_DAY
        end = start + MINUTES_PER_DAY
        for i in range(start, end):
            model.step(i)
        interval = 15 if stabilized else 1
        sample = slice(start, end, interval)
        eff = model.ys_eff_all[sample]
        flow = eff[:, 14]
        qsum = float(np.sum(flow))
        row = {
            "policy": arm, "day_start": day, "n_minutes": len(flow) * interval,
            "influent_m3": float(np.sum(model.y_in_all[sample, 14]) * STEP * interval),
            "effluent_m3": qsum * STEP * interval, "effluent_quality_index_kg_pollution_units_per_day":
                float(np.mean(model.eqi_all[sample])),
            "effluent_tss_g_m3_flow_weighted": float(np.average(eff[:, 13], weights=flow)),
            "effluent_ammonia_n_g_m3_flow_weighted": float(np.average(eff[:, 9], weights=flow)),
            "ammonia_n_above_4_g_m3_minutes": int(np.count_nonzero(eff[:, 9] > 4)) * interval,
        }
        energies = np.sum(model.perf_factors_all[sample], axis=0) * STEP * interval
        row.update(zip(("pumping_kwh", "aeration_kwh", "mixing_kwh"), map(float, energies)))
        if not np.isfinite(list(row.values())[1:]).all() or qsum <= 0:
            raise ValueError("Unexpected nonfinite or zero-flow result")
        records.append(row)
        if stabilized and day in {24, 49, 74, 99, 113, 127}:
            print(f"{arm}: completed day {day + 1}", flush=True)
    return records


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    p.add_argument("--stabilized", action="store_true", help="Add the IWA constant-load and dry-weather conditioning periods")
    p.add_argument("--iwa-aeration", action="store_true", help="Run stabilized feedback at the IWA reactor 3/4 setpoint")
    args = p.parse_args()
    if args.iwa_aeration:
        args.stabilized = True
    arms = ["feedback_iwa_aeration"] if args.iwa_aeration else ["feedback", "open_loop"]
    if importlib.metadata.version("bsm2-python") != REFERENCE_RELEASE:
        raise ValueError("This panel uses bsm2-python 0.0.16")
    package = Path(bsm2_python.__file__).resolve().parent
    check_package_sources(package)
    dry = package / "data/dryinfluent.csv"
    sensor = package / "data/sensornoise.csv"
    expected = {"dryinfluent.csv": "1d6c85865f7e2a030c91a546c79458aec7c7e8bb06d9c28cccd8ead329cf26e2",
                "sensornoise.csv": "6968e057bbc2e6f71e1fe50d930f574050a234c239cba25a7b48aa4dba9de99b"}
    if {f.name: sha(f) for f in (dry, sensor)} != expected:
        raise ValueError("Official input data digest mismatch")
    data = np.loadtxt(dry, delimiter=",")
    # The file has one row per 15-minute interval, the final interval starts at 13.98958333.
    # End padding supplies an integration endpoint and a spare timestep for the open-loop API.
    if args.stabilized:
        # Table 5 of IWA Benchmarking Task Group Report 1, followed by two complete weather files.
        # The last state components are TSS, flow, temperature and the five inactive dummy states.
        solids = .75 * (51.20 + 202.32 + 28.17)
        constant = np.array([0, 30, 69.50, 51.20, 202.32, 28.17, 0, 0, 0, 0, 31.56,
                             6.95, 10.59, 7, solids, 18446, 15, 0, 0, 0, 0, 0])
        first = data.copy()
        first[:, 0] += 100
        second = data.copy()
        second[:, 0] += 100 + DAYS
        data = np.vstack([constant, first, second])
    endpoint = data[-1].copy()
    endpoint[0] = (100 + 2 * DAYS if args.stabilized else DAYS) + STEP
    data = np.vstack([data, endpoint])
    with tempfile.TemporaryDirectory(prefix="eic-bsm1-") as temp:
        noise = Path(temp) / "sensor.csv"
        trim_noise(sensor, noise, args.stabilized)
        started = time.monotonic()
        rows = [row for arm in arms for row in run(arm, data, noise, args.stabilized)]
        elapsed = time.monotonic() - started
    args.output.mkdir(parents=True, exist_ok=True)
    stem = "D24_bsm1_stabilized" if args.stabilized else "D24_bsm1"
    if args.iwa_aeration:
        stem += "_iwa_aeration"
    path = args.output / (stem + "_daily.csv")
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    summaries = {}
    for arm in arms:
        tail_start = 121 if args.stabilized else 7
        tail = [r for r in rows if r["policy"] == arm and r["day_start"] >= tail_start]
        summaries[arm] = {
            "mean_eqi_kg_pollution_units_per_day": float(np.mean(
                [r["effluent_quality_index_kg_pollution_units_per_day"] for r in tail])),
            "total_ammonia_violation_minutes": sum(r["ammonia_n_above_4_g_m3_minutes"] for r in tail),
            "pumping_aeration_mixing_kwh_per_m3_effluent":
                sum(sum(r[k] for k in ("pumping_kwh", "aeration_kwh", "mixing_kwh")) for r in tail)
                / sum(r["effluent_m3"] for r in tail),
        }
    receipt = {
        "domain_id": "D24", "scope": "External BSM1 reference execution in its own plant and influent.",
        "source": "https://pypi.org/project/bsm2-python/0.0.16/",
        "wheel_sha256": "7e1900798caf0d3aed4acfdf81f2d5ea5e696179525e3adc460a82fa5d24f393",
        "input_hashes": expected, "initial_conditions": "Packaged ASM1 and settler initializer defaults",
        "evaluation_window_days": [7, 14], "warmup_days": 7, "data_rows_before_padding": len(data)-1,
        "time_step_minutes": 1, "independent_influent_traces": 1, "scope_peak_sustainable_capacity": False,
        "workload_matched_to_native_D24": False, "day_7_to_14": summaries,
        "csv_sha256": sha(path), "python": platform.python_version(), "platform": platform.platform(),
        "packages": {k: importlib.metadata.version(k) for k in
                     ["bsm2-python", "numba", "llvmlite", "numpy", "scipy", "control", "matplotlib", "tqdm"]},
    }
    if args.stabilized:
        receipt.update(
            initial_conditions="Packaged defaults, 100 constant-load days without sensor noise, 14 dry-weather days with noise, then 14 dry-weather test days with noise. Continuous plant/controller states.",
            evaluation_window_days=[121, 128], warmup_days=114, sample_interval_minutes=15,
            repeated_dry_weather_trace_rows=1344, total_simulated_minutes_per_arm=128*MINUTES_PER_DAY,
            elapsed_wall_seconds=round(elapsed, 3),
            iwa_report="https://iwa-mia.org/wp-content/uploads/2018/01/BSM_TG_Tech_Report_no_1_BSM1_General_Description.pdf",
            deviations=["Upstream BSM1CL uses one noise column for both sensors. The IWA reference uses distinct columns.",
                        "The upstream sensor and actuator models stay active during noiseless stabilization. The published MATLAB example uses ideal devices and 150 days.",
                        "Daily metrics use upstream post-step outputs on the 15-minute grid."],
        )
        receipt["test_days_7_to_14"] = receipt.pop("day_7_to_14")
        receipt["reactor_3_and_4_feedback_kla_per_day"] = 240 if args.iwa_aeration else 201.3015557168598
    (args.output / (stem + ".json")).write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n",
                                               encoding="utf-8")


if __name__ == "__main__":
    main()
