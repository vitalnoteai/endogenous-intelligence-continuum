"""Freeze the historical panel and design without evaluating any policy or balance."""

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def member(archive, suffix, expected):
    (name,) = [path for path in archive.namelist() if path.rsplit("/", 1)[-1] == suffix]
    raw = archive.read(name)
    require(sha(raw) == expected, "Unexpected bytes for " + suffix)
    return raw


def sources(bundle):
    spec = SPEC["source"]
    with ZipFile(bundle) as outer:
        raw = member(outer, spec["archive"], spec["archive_sha256"])
    with ZipFile(io.BytesIO(raw)) as archive:
        code = member(archive, "aquatic_engine.py", spec["engine_sha256"])
        data = member(archive, "nile_1871_1970.csv", spec["flows_sha256"])
        report = member(archive, "executed_results.json", spec["design_record_sha256"])
    return code, data, json.loads(report)


def prepare(bundle):
    import numpy as np

    require(np.__version__ == SPEC["environment"]["numpy"], "NumPy version differs")
    _, data, report = sources(bundle)
    rows = list(csv.DictReader(io.StringIO(data.decode())))
    years = [int(row["year"]) for row in rows]
    flows = [float(row["discharge_1e8_m3"]) for row in rows]
    require(years == list(range(1871, 1971)) and all(x.is_integer() for x in flows), "Annual series mismatch")
    flows = [int(x) for x in flows]
    require(math.gcd(*flows) == 1, "Unexpected supply grid")
    selected = report["selected_design"]
    require(selected["cost"] == 6.4 and report["control_reserve"] == 0, "Unexpected design or reserve")
    return {"protocol": SPEC["id"], "design": selected, "first_year": years[0], "inflow": flows,
            "quality": np.random.default_rng(20261105).uniform(0, 1, len(years)).tolist()}


def quality(data, condition):
    outage = condition["unavailable_years"]
    return [1.0 if outage and outage[0] <= year <= outage[1] else q
            for year, q in enumerate(data["quality"], start=data["first_year"])]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_bytes((json.dumps(prepare(args.bundle), indent=2) + "\n").encode())
