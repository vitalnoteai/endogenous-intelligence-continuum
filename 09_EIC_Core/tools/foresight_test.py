"""The fifth and sixth declared tests: python tools/foresight_test.py folder_with_the_files report.json [sixth]

Every table has the hour as its row, without a clock, a weekday or a holiday in it: rhythm is for EIC to find.
"""
import csv
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eic.hypertraining import foresight  # noqa: E402


def number(x):
    return float(x) if x not in ("", "NA", "?") else float("nan")


def hours(path, when, names):
    """One row for each hour from the first to the last; hours that the record lacks are gaps. Of two rows for an hour the first counts."""
    rows = {}
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.setdefault(when(r), [number(r[n]) for n in names])
    first, last = min(rows), max(rows)
    gap = [float("nan")] * len(names)
    return np.array([rows.get(first + timedelta(hours=k), gap) for k in range(int((last - first).total_seconds() // 3600) + 1)])


def power(path):
    x = np.genfromtxt(path, delimiter=";", skip_header=1, usecols=range(2, 9), missing_values="?", filling_values=np.nan)[36:]      # from 18:00 on
    x = x[:len(x) // 60 * 60].reshape(-1, 60, 7)
    with np.errstate(all="ignore"):
        return np.nanmean(x, 1)


def finer(path, when, names, delimiter=","):
    """Hours as the mean of what was measured in them."""
    sums = {}
    with open(path, encoding="utf-8-sig") as f:
        for r in csv.DictReader((x for x in f if not x.startswith("#")), delimiter=delimiter):
            try:
                t, v = when(r).replace(minute=0, second=0), [number(r[n].strip()) for n in names]
            except ValueError:                                 # a line that holds no measurement, such as widths of columns
                continue
            sums.setdefault(t, []).append(v)
    gap, first, last = np.full(len(names), np.nan), min(sums), max(sums)
    with np.errstate(all="ignore"):
        return np.array([np.nanmean(sums[t], 0) if t in sums else gap for k in range(int((last - first).total_seconds() // 3600) + 1) for t in [first + timedelta(hours=k)]])


def others(d):
    stamp = lambda name, form: lambda r: datetime.strptime(r[name].strip(), form)
    with open(next((d / "d849").glob("*.csv")), encoding="utf-8-sig") as f:
        names = next(csv.reader(f))
    yield "power of a city", finer(next((d / "d849").glob("*.csv")), stamp(names[0], "%m/%d/%Y %H:%M"), [names[6], *names[1:6], *names[7:]]), None
    with open(d / "d374/energydata_complete.csv", encoding="utf-8-sig") as f:
        names = next(csv.reader(f))
    yield "appliances of a house", finer(d / "d374/energydata_complete.csv", stamp(names[0], "%Y-%m-%d %H:%M:%S"), [n for n in names[1:] if not n.startswith("rv")]), None
    yield "tide at New York", finer(d / "tide/tide.csv", stamp("Date Time", "%Y-%m-%d %H:%M"), ["Water Level"]), None
    yield "flow of the Potomac", finer(d / "river/river.tsv", lambda r: datetime.strptime(r["datetime"], "%Y-%m-%d %H:%M"), ["flow"], "\t"), None


def worlds(d):
    yield "household power", power(d / "household_power_consumption.txt"), 17500
    yield "bike hire", hours(d / "d275/hour.csv", lambda r: datetime.fromisoformat(r["dteday"]) + timedelta(hours=int(r["hr"])),
                             ["cnt", "casual", "registered", "temp", "atemp", "hum", "windspeed"]), None
    yield "air in Beijing", hours(next((d / "d381").glob("*.csv")), lambda r: datetime(*(int(r[k]) for k in ("year", "month", "day", "hour"))),
                                  ["pm2.5", "DEWP", "TEMP", "PRES", "Iws", "Is", "Ir"]), None
    yield "road traffic", hours(d / "d492/Metro_Interstate_Traffic_Volume.csv", lambda r: datetime.fromisoformat(r["date_time"]),
                                ["traffic_volume", "temp", "rain_1h", "snow_1h", "clouds_all"]), None


if __name__ == "__main__":
    out = []
    for name, table, half in (others if sys.argv[3:] == ["sixth"] else worlds)(Path(sys.argv[1])):
        for ahead in (1, 24):
            off, told = foresight.study(table, 0, ahead, half)
            told = dict(world=name, hours=len(table), **told, built_against={k: foresight.better(off["built"], v) for k, v in off.items() if k != "built"})
            out.append(told)
            print(name, ahead, told["share_of_error"], told["within_its_95_percent"], flush=True)
    with open(sys.argv[2], "x", encoding="utf-8") as f:
        json.dump(dict(schema="eic-foresight-1", cases=out), f, indent=1)
