"""Seal every conditional policy before delivering the first observation. Enumerate all truths."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from bridge.continuum.investigation import costs, design, investigate, references, contract, need

RAW = "2396e6222189b47b5ba6fdd182af49b63d8be9b7bbd42172b6a733faf9bc7f9f"
SERVICES = ("D21", "D04", "D17")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()+b"\n"


def trial(blob, emit):
    need(sha256(blob).hexdigest() == RAW, "Unexpected trial.")
    batch = contract.loads(blob)
    need(len(batch) == len({(g["domain"], g["group"]) for g in batch}) == 96 and
         Counter(g["domain"] for g in batch) == {d:32 for d in SERVICES}, "Unexpected group count.")
    sealed = []
    for g in batch:
        losses = costs(g["worlds"], g["plans"])
        need(len(losses) == len(losses[0]) == 12 and len(g["sensors"]) == 8, "Bad study shape.")
        sealed.append((losses, design(losses, g["sensors"], 3)))
    registered = canonical(sealed)
    emit("policies.zlib", zlib.compress(registered, 9))
    emit("policies.seal", sha256(registered).hexdigest().encode())
    submissions, rows = [], []
    for g, (losses, policy) in zip(batch, sealed):
        readings, runs, used, stops, value = g["sensors"], [], [], Counter(), 0
        for i in range(len(losses)):
            events = []
            def disclose(q):
                need(events and events[-1]["test"] == q, "Question was not registered.")
                return readings[q][i]
            report = investigate(losses, readings, disclose, events.append, frozen=policy)
            qs = [event["test"] for event in events]
            need(len(set(qs)) == len(qs) == report["calls"] <= 3, "Invalid path.")
            used.append(len(qs))
            stops[report["reason"]] += 1
            runs.append(dict(tests=qs, plan=report["plan"]))
            value += losses[i][report["plan"]]
        need(value == policy["policy"]["total"], "Realized and expected cost disagree.")
        identity = dict(domain=g["domain"], group=g["group"])
        submissions.append(dict(**identity, decisions=runs))
        rows.append(dict(**identity, cost=value, calls=used, stops=stops, states=policy["states_considered"],
                         references=references(losses, readings)))
    emit("decisions.json", canonical(submissions))
    summary = {}
    for d in SERVICES:
        groups = [r for r in rows if r["domain"] == d]
        comparisons = {}
        for arm in groups[0]["references"]:
            differences = [r["references"][arm]-r["cost"] for r in groups]
            comparisons[arm] = dict(gain=sum(differences), better=sum(v > 0 for v in differences),
                                    ties=differences.count(0), worse=sum(v < 0 for v in differences))
        summary[d] = dict(cost=sum(r["cost"] for r in groups), calls=sum(sum(r["calls"]) for r in groups),
                          max_calls=3*12*len(groups), comparisons=comparisons)
    emit("scores.json", canonical(dict(source=RAW, summary=summary, groups=rows)))
    for d, result in summary.items():
        print(d, result)
        need(all(v["gain"] > 0 for k,v in result["comparisons"].items() if k != "perfect"),
             "No advantage over a practical comparator.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, default=HERE/"author"/"input.json")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    if args.out:
        args.out.mkdir(exist_ok=True)
    def write(name, data):
        if args.out:
            with (args.out/name).open("xb") as f:
                f.write(data)
        else:
            expected = (HERE/"results"/name).read_bytes()
            if name.endswith(".zlib"):
                data, expected = map(zlib.decompress, [data, expected])
            need(expected == data, "Replay mismatch in "+name)
    trial(args.input.read_bytes(), write)
