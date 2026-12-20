"""Evaluate unchanged water accounting with a single prospective dispatch intervention."""
import argparse
import gzip
import hashlib
import inspect
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent / "causal_experiments"))
from run import native
from common import fingerprint, plain
P = json.loads((HERE / "protocol.json").read_bytes())


def simulate(m, design, weather, arm):
    weights = [1.6 if 55 <= day <= 117 else .52 for day in range(150)]
    if arm == "uniform":
        weights = [1.] * 150
    if arm == "reversed":
        weights.reverse()
    records = []

    def dispatch(day, installed, stock):
        if arm == "native":
            rate = installed
        elif arm == "fixed_75":
            rate = .75 * installed
        else:
            rate = stock * weights[day] / sum(weights[day:])
        available = min(installed, stock, rate)
        records.append((day, stock, available))
        return available

    text = inspect.getsource(m.run)
    original = "supply_well=min(arch.pump_m3_d,well_remaining)"
    if text.count(original) != 1:
        raise ValueError("Water supply intervention site differs")
    instrumented = text.replace(original, "supply_well=dispatch(d,arch.pump_m3_d,well_remaining)")
    scope = dict(vars(m), dispatch=dispatch)
    exec(compile(instrumented, "<water supply intervention>", "exec"), scope)
    result = scope["run"](design,weather,log=True)
    if arm == "native" and fingerprint(result) != fingerprint(m.run(design,weather,log=True)):
        raise ValueError("Intervention changed the reference")
    rows = result.pop("trajectory")
    series = [[*info, x["source_withdrawal_m3"], x["pond_used_m3"], x["water_delivered_m3"],
               x["water_request_m3"], x["well_remaining_m3"]] for info,x in zip(records,rows,strict=True)]
    return {"summary":plain(result), "daily":plain(series)}


def measure(archive):
    cases = []
    with native(archive,"D25") as (m, reg):
        design = m.ARCH[-1]
        if (design.name != P["architecture"] or m.SEASON_WELL_CAP_M3 != P["initial_water_m3"]
                or design.pump_m3_d != P["capacity_m3_d"] or m.DAYS != P["days"]):
            raise ValueError("Changed physical resources")
        for seed in P["seeds"]:
            weather = m.weather(seed, P["scenario"])
            digest = fingerprint(weather)
            arms = {arm:simulate(m,design,weather,arm) for arm in P["arms"]}
            if fingerprint(weather) != digest:
                raise ValueError("Weather mutated")
            cases.append({"seed":seed, "weather_sha256":digest, "arms":arms})
    return {"protocol_sha256":hashlib.sha256((HERE/"protocol.json").read_bytes()).hexdigest(),
            "kernel_sha256":reg["registered_kernel_sha256"],"equipment":plain(design),"cases":cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("--capture",type=Path)
    args = parser.parse_args()
    data = json.dumps(measure(args.archive.resolve()),sort_keys=True,allow_nan=False,separators=(",",":")).encode()
    if args.capture:
        with args.capture.open("xb") as f:
            f.write(gzip.compress(data,mtime=0))
    elif gzip.decompress((HERE/"observations.json.gz").read_bytes()) != data:
        raise ValueError("Source replay differs")
    print(hashlib.sha256(data).hexdigest())
