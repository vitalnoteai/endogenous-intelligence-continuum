"""Admission of dimensionless observations and repository-backed instruments."""
import csv
import io
import json
import math
import random
import re
import secrets
from typing import Literal

from pydantic import Field

from .. import research
from ..contracts import Inputs, Result
from ..kit.engine import digest, need
from ..kit.logic import manifest, render

NAME = r"[A-Za-z][A-Za-z0-9_.-]{0,39}"


class Project(Inputs):
    project: str = Field("local", pattern=r"^[A-Za-z0-9_-]{1,48}$",
                         description="Local project name. Evidence and methods persist on this computer.")


class Limits(Project):
    tolerance: float = Field(1e-6, ge=1e-10, le=1e6,
                             description="Maximum absolute error permitted on every observed and withheld row.")
    budget: int = Field(1000, ge=1, le=5000, description="Feature visits per search, including failed attempts.")
    depth: int = Field(2, ge=0, le=4, description="Maximum binary operations per feature.")
    probes: int = Field(3, ge=0, le=8, description="Additional measurements chosen by the learner.")


class Evidence(Limits):
    csv_text: str = Field(min_length=5, max_length=100000, json_schema_extra={"accept": ".csv"},
                          title="Numeric observations",
                          description="CSV with a header, 1–6 normalized inputs and a final outcome. "
                                      "Supply 24–256 distinct examples after lagging. Use fresh rows each time.")
    lags: int = Field(0, ge=0, le=3,
                      description="For time series include this many preceding input rows. Rows must be equally spaced.")


class Experiment(Limits):
    domain: Literal["D02", "D03", "D04"] = Field("D02", description="Repository simulator for service, grid or water.")
    response: Literal["available", "release", "charge", "shortfall", "closing_stock", "closing_wear"] = "available"
    settings: str = Field('{"source":[0.1,1],"wear":[0,1]}', json_schema_extra={"accept": ".json"},
                          description="Each input is fixed or ranges from low to high. Defaults are critical 0, "
                                      "routine 0, stock 0, source 1 and wear 0.")
    samples: int = Field(48, ge=24, le=128, description="Possible measurements. A quarter are reserved for evaluation.")


def parse_object(raw):
    def unique(pairs):
        obj = dict(pairs)
        need(len(obj) == len(pairs), "Duplicate JSON key.")
        return obj

    try:
        obj = json.loads(raw, object_pairs_hook=unique)
    except (RecursionError, ValueError):
        raise ValueError("Supply valid JSON with unique keys.") from None
    need(type(obj) is dict, "A JSON object is required.")
    return obj


def number(v):
    need(type(v) in (int, float) and -1e9 <= v <= 1e9 and math.isfinite(v),
         "Expected a finite number within ±1 billion.")
    return float(v) or 0.0


def evidence(args):
    try:
        data = csv.reader(io.StringIO(args.csv_text.removeprefix("\ufeff")), strict=True)
        headers = [v.strip() for v in next(data)]
        need(2 <= len(headers) <= 7 and len(set(headers)) == len(headers) and
             all(re.fullmatch(NAME, v) for v in headers), "Use unique simple column names starting with a letter.")
        rows = []
        for row in data:
            need(len(row) == len(headers) and len(rows) < 256 + args.lags, "Invalid CSV width or length.")
            rows.append([number(float(v)) for v in row])
    except (csv.Error, StopIteration, ValueError):
        raise ValueError("Use complete numeric CSV rows, 1–6 inputs, one outcome and unique simple headers.") from None
    features = [name + (f":lag{k}" if k else "") for k in range(args.lags + 1) for name in headers[:-1]]
    need(len(features) <= 8, "At most eight features including past observations.")
    schema = dict(features=features, target=headers[-1], lags=args.lags, profile="dimensionless")
    points = [sum((rows[i - k][:-1] for k in range(args.lags + 1)), [])
              for i in range(args.lags, len(rows))]
    return schema, points, lambda index: rows[index + args.lags][-1], dict(kind="CSV", sha256=digest(rows))


def experiment(args):
    settings = parse_object(args.settings)
    defaults = dict(critical=0, routine=0, stock=0, source=1, wear=0)
    need(not settings.keys() - defaults.keys(), "Unknown simulator input.")
    ranges, fixed = {}, {}
    for name, v in (defaults | settings).items():
        if isinstance(v, list):
            need(len(v) == 2 and 0 <= number(v[0]) < number(v[1]), "Invalid simulator range.")
            ranges[name] = v
        else:
            fixed[name] = number(v)
    need(ranges, "Vary at least one simulator input.")
    instrument = research.dispatch_instrument(args.domain)
    _, op, profile = instrument
    for end in (0, 1):
        research.measure_dispatch(research.Dispatch(domain=args.domain, **fixed,
                                  **{k: v[end] for k, v in ranges.items()}), instrument)
    seed = secrets.randbits(52)
    rng = random.Random(seed)
    points = [[rng.uniform(*v) for v in ranges.values()] for _ in range(args.samples)]

    def measure(i):
        inputs = research.Dispatch(domain=args.domain, **fixed, **dict(zip(ranges, points[i])))
        return number(research.measure_dispatch(inputs, instrument).data[args.response])

    binding = dict(domain=args.domain, fixed=fixed, profile_hash=digest(vars(profile)),
                   operator=op["source_sha256"], unit=profile.unit)
    schema = dict(features=list(ranges), target=args.response, profile=binding, lags=0)
    source = dict(kind="eic.dispatch", seed=seed, ranges=ranges, samples=args.samples,
                  paths=[f"{research.RESERVE}/boundary.py", f"{research.RESERVE}/traces.json.gz"])
    return schema, points, measure, source


class Station(Inputs):
    loads: str = Field(min_length=20, max_length=6000, json_schema_extra={"accept": ".csv"},
                       description="24 complete hourly averages. Use hour,load_W or hour,load_kW with hours 0 to 23.")
    capacity: float = Field(ge=0, le=1e9, description="Usable nameplate capacity in kWh before reserve and losses.")
    reserve: float = Field(ge=0, le=1)
    efficiency: float = Field(gt=0, le=1)
    power: float = Field(ge=0, le=1e9, description="Hourly delivery limit in kW.")


def station(args):
    report = manifest(digest(args.loads)[:12], 1, args.loads, capacity=args.capacity,
                      reserve=args.reserve, eff=args.efficiency, limit=args.power)
    return Result(summary=render(report), data=report, limitations=report["limits"],
                  sources=[report["source_sha256"], "BCSO / UBSRL RC-3.0 subset"])
