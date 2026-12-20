"""Reconcile indexed commitments, selected public inputs and negative controls offline."""

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re


HERE=Path(__file__).resolve().parent
PHASE=HERE.parents[1]
ARMS=("reference","probe")
EXPECTED={
    "D01":{"arithmetic_request":(1,1)},
    "D15":{"reserve_fraction":(1,1),"scheduled_output_kw":(96,0),"planned_charge_window":(96,0)},
    "D23":{"requested_overload_multiplier":(1,1),"offered_demand_matrix":(18,0)},
    "D26":{"normal_wind":(96,0)},
    "D29":{"ordinary_service_offer":(336,336),"hardware_unavailability":(336,0),"administrative_background":(336,0)},
}
COLLECTION_SHA="2ca7598b426f931f03d1054f627122492908e82d5cc48de073039d6f89084c3b"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode_json(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()


def require(condition,description):
    if not condition:
        raise ValueError(description)


def check_stream(row,count,changed):
    require(type(row["samples_per_arm"]) is int and row["samples_per_arm"]==count,"Stream count differs")
    for arm in ARMS:
        samples=row[arm]["ordered_samples"]
        require(len(samples)==count and all(isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) for x in samples),
                "Malformed sample digest or incomplete stream")
        require(sha(encode_json(samples))==row[arm]["sha256"],"Stream hash differs")
    a,b=(row[key]["ordered_samples"] for key in ARMS)
    observed=[i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y]
    require(all(type(i) is int for i in row["changed_positions"]) and observed==row["changed_positions"]==list(range(changed)),
            "Changed input positions differ")


def known_samples(records):
    # Reconstruct elementary encodings without importing the capture implementation.
    for i,arm in enumerate(ARMS):
        known=[
            ("D01","arithmetic_request",["calculate 6*7" if i==0 else "calculate 6*8"]),
            ("D15","reserve_fraction",[[0,.1][i]]),
            ("D15","scheduled_output_kw",[200.0 if t<16 else 0.0 for t in range(96)]),
            ("D15","planned_charge_window",[24<=t<44 for t in range(96)]),
            ("D23","requested_overload_multiplier",[[1.0,1.2][i]]),
        ]
        for domain,stream,values in known:
            expected=[sha(encode_json(["list",[t,v]])) for t,v in enumerate(values)]
            require(records[domain]["streams"][stream][arm]["ordered_samples"]==expected,domain+" public input mismatch")


def verify(records):
    require(set(records)==set(EXPECTED),"Domain inventory differs")
    cases=json.loads((PHASE/"checkpoint.json").read_bytes())["domains"]
    checkpoints={c["domain"]:c["native_case_receipt"] for c in cases}
    source=json.loads((PHASE.parent/"phase1/source/source_map.json").read_bytes())["rows"]
    registry={r["domain_id"]:r for r in source}
    endpoints=positions=changed=0
    for domain,streams in EXPECTED.items():
        rec=records[domain]
        ref=registry[domain]
        require(rec["domain"]==domain and rec["source_fixture"]==checkpoints[domain],"Fixture identity differs")
        raw=(PHASE/rec["source_fixture"]).read_bytes()
        old=json.loads(raw)
        require(sha(raw)==rec["fixture_sha256"] and rec["seed"]==old["seed"],"Fixture digest or seed differs")
        require(rec["kernel_sha256"]==ref["registered_kernel_sha256"]==old.get("kernel_sha256",old.get("source_kernel_sha256")),
                "Native kernel differs")
        require(rec["archive_sha256"]==ref["registered_archive_sha256"]==old.get("inner_archive_sha256",old.get("source_archive_sha256")),
                "Native archive differs")
        original=[a["metrics"] for a in old["arms"]] if "arms" in old else [old["reference"],old["contrast"]]
        require(rec["original_endpoints_reproduced"] is True and rec["original_endpoint_counts"]==[len(o) for o in original]
                and len(original)==2 and original[0].keys()==original[1].keys(),"Endpoint identity receipt differs")
        endpoints+=len(original[0])
        require(set(rec["streams"])==set(streams),"Stream inventory differs")
        for name,(n,k) in streams.items():
            check_stream(rec["streams"][name],n,k)
            positions+=n
            changed+=k
    require((positions,changed,endpoints)==(1317,339,63),"Aggregate counts differ")
    known_samples(records)
    require(sha(encode_json(records))==COLLECTION_SHA,"Captured collection changed")


def negatives(records):
    original=records["D23"]["streams"]["offered_demand_matrix"]
    for kind in ("wrong_order","missing_sample","invented_position","rewritten_hash","contradictory_probe"):
        bad=deepcopy(original)
        samples=bad["probe"]["ordered_samples"]
        if kind=="wrong_order":
            samples.reverse()
        elif kind=="missing_sample":
            samples.pop()
        elif kind=="invented_position":
            bad["changed_positions"]=[0]
        elif kind=="rewritten_hash":
            bad["probe"]["sha256"]="0"*64
        else:
            samples[1]="f"*64
            bad["probe"]["sha256"]=sha(encode_json(samples))
        try:
            check_stream(bad,18,0)
        except ValueError:
            continue
        raise ValueError("Failed to reject "+kind)
    for kind in ("kernel","swapped_input"):
        bad=deepcopy(records)
        if kind=="kernel":
            bad["D01"]["kernel_sha256"]=bad["D23"]["kernel_sha256"]
        else:
            row=bad["D01"]["streams"]["arithmetic_request"]
            row["reference"],row["probe"]=row["probe"],row["reference"]
        try:
            verify(bad)
        except ValueError:
            continue
        raise ValueError("Failed to reject "+kind)


if __name__=="__main__":
    records={p.stem:json.loads(p.read_bytes()) for p in (HERE/"records").glob("*.json")}
    verify(records)
    negatives(records)
    print("Verified 5 domains, 10 streams, 1,317 positions per arm, 339 changed positions and 7 negative controls.")
