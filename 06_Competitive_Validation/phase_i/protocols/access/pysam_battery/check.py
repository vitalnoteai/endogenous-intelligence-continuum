"""Reintegrate both preserved hourly AC traces and verify their receipts without PySAM."""
import csv
import gzip
import io
import json
import math
from pathlib import Path
from run import HERE, P, sha


def close(a, b):
    if not math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-7):
        raise ValueError(f"{a} versus {b}")


def validate(folder, runner):
    report = json.loads((HERE / folder / "result.json").read_bytes())
    data = report["output"]
    packed = (HERE / folder / "hourly.csv.gz").read_bytes()
    trace = gzip.decompress(packed)
    for got, expected in ((sha(packed), data["gzip_sha256"]), (sha(trace), data["trace_sha256"]),
                          (sha((HERE / runner).read_bytes()), report["runner_sha256"]),
                          (P["wheel_sha256"], report["wheel_sha256"])):
        if got != expected:
            raise ValueError("receipt identity differs")
    rows = list(csv.DictReader(io.StringIO(trace.decode())))
    if [int(r["hour"]) for r in rows] != list(range(8760)):
        raise ValueError("hourly coverage")
    for mode, sign in (("charge", -1), ("discharge", 1)):
        expected = data["annual_ac_energy"][mode]
        requested = [max(0, sign*float(r["requested_discharge_kw"])) for r in rows]
        actual = [max(0, sign*float(r["actual_discharge_ac_kw"])) for r in rows]
        close(math.fsum(requested), expected["requested_ac_kwh"])
        close(math.fsum(actual), expected["actual_ac_kwh"])
        close(math.fsum(max(0, r-a) for r, a in zip(requested, actual)), expected["unmet_command_kwh"])
        close(math.fsum(max(0, a-r) for r, a in zip(requested, actual)), expected["excess_over_command_kwh"])
    close(float(rows[-1]["soc_pct_end_of_hour"]), data["terminal_soc_pct"])
    close(float(rows[-1]["total_charge_ah_end_of_hour"]), data["terminal_total_charge_ah"])
    return report, rows


if __name__ == "__main__":
    original, a = validate("measured", "run.py")
    corrected, b = validate("input_power_measured", "input_power.py")
    if not all(corrected["waveform_and_boundary_checks"].values()):
        raise ValueError("shared conditions mismatch")
    if any(l[k] != r[k] for l, r in zip(a, b, strict=True)
           for k in ("generation_kw", "requested_discharge_kw", "hour")):
        raise ValueError("mismatched command or generation timeline")
    for r, file in ((original, "protocol.json"), (corrected, "input_power_protocol.json")):
        if r["protocol_sha256"] != sha((HERE / file).read_bytes()) or r["domain_superiority"]:
            raise ValueError("invalid protocol or claim")
    print("Verified 17,520 hourly records, separate directional deficits and terminal inventories.")
