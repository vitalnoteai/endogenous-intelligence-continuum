"""Reconcile process-package counters and native accounting against the original 30 cases."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from balances import check, equations
from boundaries import BOUNDARIES
from meters import METERS

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def need(condition, message):
    if not condition:
        raise ValueError(message)


def energy_interval(a, b, frequency):
    need(a["stopwatch_before"] <= a["stopwatch_after"] < b["stopwatch_before"] <= b["stopwatch_after"]
         and a["meter_ms_before"] <= a["meter_ms_after"] <= b["meter_ms_before"] <= b["meter_ms_after"],
         "Incomplete or overlapping counter observations")
    energy = b["energy_pwh"] - a["energy_pwh"]
    need(energy > 0, "Counter failed to advance or reset")
    wall = (b["stopwatch_after"] - a["stopwatch_before"]) / frequency
    meter = (b["meter_ms_after"] - a["meter_ms_before"]) / 1000
    need(meter > 0, "Invalid meter time")
    return {"energy_Wh": energy / 1e12, "bracket_wall_seconds": wall, "bracket_meter_seconds": meter,
            "average_package_W_using_wall_time": energy * 3.6e-9 / wall}


def validate_snapshots(record, domain, original):
    function, units = METERS[domain]
    need(record["domain"] == domain and record["kernel_sha256"] == original["kernel_sha256"]
         and record["units"] == units and record["function"] == function
         and record["original_scalar_endpoints_reproduced"] is True, "Terminal meter provenance differs")
    for arm in ("reference", "probe"):
        need(record[arm].keys() == units.keys() and all(isinstance(v, (int, float)) and math.isfinite(v)
             for v in record[arm].values()), domain + " missing resource meter")


def build():
    original = read(PHASE / "checkpoint.json")
    er = read(HERE / "package_energy.json")
    need(er["instance"] == "RAPL_Package0_PKG" and "picowatt-hours" in er["energy_description"]
         and "milliseconds" in er["time_description"] and er["bundle_sha256"] == original["bundle_sha256"],
         "Changed channel, physical unit or package")
    for name, prop in (("capture.py", "source_runner_sha256"), ("meters.py", "source_meters_sha256"),
                       ("measure_energy.ps1", "sampling_script_sha256")):
        need(digest(HERE / name) == er[prop], "Energy run instrument identity differs")
    erows = {r["domain"]: r for r in er["readings"]}
    rows = []
    ids = [r["domain"] for r in original["domains"]]
    need([r["domain"] for r in er["readings"]] == ids and len(set(ids)) == 30
         and set(ids) == set(METERS) == set(BOUNDARIES), "Unreconciled cases")
    for d in original["domains"]:
        key = d["domain"]
        path = HERE / "readings" / (key + ".json")
        record, native, e = read(path), read(PHASE / d["native_case_receipt"]), erows[key]
        need(digest(path) == e["reading_sha256"] and record["original_protocol_sha256"] == native["protocol_sha256"],
             "Rerun or native protocol identity differs")
        validate_snapshots(record, key, d)
        checks = {}
        for i, arm in enumerate(("reference", "probe")):
            metrics = native["arms"][i]["metrics"] if "arms" in native else native[("reference", "contrast")[i]]
            checks[arm] = list(equations(key, metrics, record[arm]))
        need(checks["reference"] and [v["quantity"] for v in checks["reference"]] ==
             [v["quantity"] for v in checks["probe"]], "Unmatched account coverage")
        # Failures remain measurements in the ledger and never establish closure.
        boundary, accounts, missing = BOUNDARIES[key]
        rows.append({"domain": key, "native_case": d["native_case_receipt"], "reading": "readings/" + path.name,
                     "reading_sha256": digest(path), "meter_count": len(record["units"]), "operating_boundary": boundary,
                     "native_accounts": accounts, "needs_field_evidence": missing, "account_equations": checks,
                     "complete_lifecycle_resource_total": None,
                     "host_package_during_run": energy_interval(e["start"], e["end"], er["stopwatch_ticks_per_second"]),
                     "preceding_background": energy_interval(e["preceding_background"], e["start"], er["stopwatch_ticks_per_second"])})
    checks = [c for r in rows for arm in r["account_equations"].values() for c in arm]
    return {"bundle_sha256": er["bundle_sha256"], "domains": rows, "domain_count": len(rows),
            "domain_meter_bindings": sum(r["meter_count"] for r in rows), "native_accounting_checks": len(checks),
            "failed_native_accounting_checks": sum(not c["consistent"] for c in checks),
            "total_package_Wh_in_measured_run_windows": sum(r["host_package_during_run"]["energy_Wh"] for r in rows),
            "unit_scope": "Model-world amounts and accounting prices are reported in their own units. The physical energy readings include the CPU package and co-resident activity over separate, serial execution windows. The two accounts describe different systems."}


def controls():
    need(not check("protected", "USD", 100, 99, .005)["consistent"], "Material misbalance accepted")
    for invalid in (math.inf, math.nan):
        try:
            check("bad", "USD", 0, invalid)
        except ValueError:
            continue
        raise ValueError("Nonfinite meter accepted")
    a = {"energy_pwh": 12, "meter_ms_before": 0, "meter_ms_after": 1, "stopwatch_before": 0, "stopwatch_after": 1}
    b = {"energy_pwh": 11, "meter_ms_before": 4, "meter_ms_after": 5, "stopwatch_before": 4, "stopwatch_after": 5}
    try:
        energy_interval(a, b, 1000)
    except ValueError:
        return
    raise ValueError("Reset counter accepted")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    controls()
    result = build()
    dest = HERE / "ledger.json"
    if args.write:
        staged = dest.with_suffix(".tmp")
        staged.write_bytes((json.dumps(result, indent=2, allow_nan=False) + "\n").encode())
        staged.replace(dest)
    need(read(dest) == result, "Stored resource account differs")
    print(result["domain_count"], "domains,", result["domain_meter_bindings"], "native meter bindings,",
          result["native_accounting_checks"], "equations checked,", result["failed_native_accounting_checks"], "failed")
