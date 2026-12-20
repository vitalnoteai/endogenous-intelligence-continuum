"""Rerun the original seven-design, 48-case D25 holdout against the authorized archive."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import math
import platform
import statistics
import sys
import tempfile
import time
import zipfile
from pathlib import Path

import numpy as np

ARCHIVE_SHA = "96c062d9a6b62d44fa2df03e424dd2471660609cd2d6f8664d679547d85b39bc"
ENGINE_SHA = "27c2d796b10035599449e65f7ef28662cf3e7c47323600849e7fd8920f22b1e7"
PREFIX = "BCSO_UBSRL_Agriculture_v1/"
SCENARIOS = ["normal", "drought", "repeated_drought", "heat", "wet_disease", "nutrient",
             "feeder_fault", "compound", "recovery", "boundary_low", "boundary_mid", "boundary_high"]
SEEDS = [7761, 7762, 7763, 7764]
SELECTED = "G4_staged_recovery_network"
CONTROLS = ["B0_center_pivot_VRI", "B1_smart_subsurface_drip", "B2_resilient_precision_drip"]
DESIGNS = CONTROLS + ["G1_capillary_exchange", "G2_microvascular_collateral", "G3_organ_specific", SELECTED]
METRICS = ["yield_t_ha", "lifecycle_annual_cost_usd", "nitrogen_leached_kg", "labour_hours",
           "seasonal_margin_usd", "water_m3", "energy_kwh", "inaccessible_service_days"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="new directory")
    args = parser.parse_args()
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError("Expected the pinned D25 release zip")
    args.output.mkdir(parents=True, exist_ok=False)
    started = time.perf_counter()
    differences = []
    rows = {}
    with zipfile.ZipFile(args.archive) as z, tempfile.TemporaryDirectory() as tmp:
        manifest = json.loads(z.read(PREFIX + "SHA256_RELEASE_MANIFEST.json"))["files"]
        def checked(path):
            data = z.read(PREFIX + path)
            if hashlib.sha256(data).hexdigest() != manifest[path]["sha256"]:
                raise ValueError(f"Archived member digest mismatch for {path}")
            return data
        src = checked("code/agriculture_engine.py")
        if hashlib.sha256(src).hexdigest() != ENGINE_SHA:
            raise ValueError("Unexpected simulator")
        engine_path = Path(tmp) / "agriculture_engine.py"
        engine_path.write_bytes(src)
        spec = importlib.util.spec_from_file_location("agriculture_engine", engine_path)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        designs = {a.name:a for a in module.ARCH}
        field_checks = 0
        max_water_residual = 0.
        with (args.output / "observations.csv").open("x", encoding="utf-8", newline="") as out:
            writer = None
            for name in DESIGNS:
                archived = csv.DictReader(io.StringIO(checked(f"output/HOLDOUT_{name}.csv").decode()))
                archived_rows = list(archived)
                reference = {(r["scenario"],int(r["seed"])):r for r in archived_rows}
                if len(archived_rows) != 48 or len(reference) != 48:
                    raise ValueError("Invalid archived key coverage")
                for scenario in SCENARIOS:
                    for seed in SEEDS:
                        r = module.run(designs[name], module.weather(seed, scenario))
                        r.pop("trajectory")
                        expected = reference[scenario, seed]
                        if set(r) != set(expected):
                            raise ValueError("Native and archived schemas differ")
                        for k, v in r.items():
                            if isinstance(v, str):
                                agree = v == expected[k]
                            else:
                                agree = math.isclose(float(v), float(expected[k]), rel_tol=1e-9, abs_tol=1e-6)
                            if not agree:
                                differences.append([name, scenario, seed, k, str(v), expected[k]])
                            field_checks += 1
                        max_water_residual = max(max_water_residual, abs(r["water_balance_residual_m3"]))
                        if writer is None:
                            writer = csv.DictWriter(out, fieldnames=list(expected))
                            writer.writeheader()
                        writer.writerow(r)
                        rows[name,scenario,seed] = r
                out.flush()
    contrasts = {}
    for control in CONTROLS:
        contrasts[control] = {}
        for metric in METRICS:
            pairs = [(rows[SELECTED,s,i][metric], rows[control,s,i][metric]) for s in SCENARIOS for i in SEEDS]
            mean_selected = statistics.mean(x for x,y in pairs)
            mean_control = statistics.mean(y for x,y in pairs)
            contrasts[control][metric] = dict(selected_mean=mean_selected, reference_mean=mean_control,
                mean_paired_difference=statistics.mean(x-y for x,y in pairs),
                percent_vs_reference=100*(mean_selected/mean_control-1) if mean_control else None)
    water_cap = module.SEASON_WELL_CAP_M3
    nitrogen_cap = module.N_CAP_KG
    summary = dict(archive_sha256=ARCHIVE_SHA, engine_sha256=ENGINE_SHA, run_sha256=hashlib.sha256(
        Path(__file__).read_bytes()).hexdigest(), python=sys.version, numpy=np.__version__, platform=platform.platform(),
        elapsed_seconds=time.perf_counter()-started, distinct_designs=len(DESIGNS), rows=len(rows),
        fields_compared=field_checks, field_mismatches=differences,
        max_water_balance_residual_m3=max_water_residual, seasonal_source_limit_m3=water_cap,
        seasonal_nitrogen_limit_kg=nitrogen_cap, source_limit_pass=all(r["water_m3"]<=water_cap+1e-6 for r in rows.values()),
        nitrogen_limit_pass=all(r["nitrogen_applied_kg"]<=nitrogen_cap+1e-6 for r in rows.values()),
        candidate_minus_authored_references=contrasts)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False)+"\n",encoding="utf-8")
    print(f"{len(rows)} holdout rows, {field_checks} field comparisons, {len(differences)} mismatches")
    return 0 if not differences and max_water_residual<1e-6 and summary["source_limit_pass"] and summary["nitrogen_limit_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
