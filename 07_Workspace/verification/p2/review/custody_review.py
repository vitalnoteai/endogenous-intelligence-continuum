"""Regrade the retired P2 custody receipt using only the independent service-1 semantics."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("independent_p2", HERE / "p2_review.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


def read(root, path):
    data = (root / path).read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def evaluate(root):
    m, _ = p.fixtures()
    g = m.g
    check = g.require
    cases, source = read(root, "author/input.json")
    data, fingerprint = read(root, "evidence.json")
    check(source == data["input"] == "6bb2ee0582e259eb8b14fd1194414add93409c964f77044d8ab11f567811b2ed",
          "unexpected input digest")
    check(hashlib.sha256(g.canonical(data["forecasts"]).encode()).hexdigest() == data["seal"],
          "forecast seal mismatch")
    groups = {(d, i): {} for d in g.SERVICES for i in range(12)}
    for x in cases:
        d, idx, task, v = x["domain"], x["group"], x["task"], x["variant"]
        group = groups[d, idx]
        check(v in ("base", "tighter", "impossible", "missing") and v not in group, "unexpected variant")
        missing = g.validate_task(task, d)
        check((v == "missing") == bool(missing), "unexpected missing observation")
        group[v] = task
        if missing:
            measure = x["measurement"]
            check(measure["field"] == missing, "wrong supplied measurement")
            group["measured"] = task | {missing: measure["value"]}
            g.validate_task(group["measured"], d)
    check(len(data["forecasts"]) == len(data["observed"]) == len(groups), "missing forecast")
    totals = {d: dict(exact=0, n=0, unchanged=0) for d in g.SERVICES}
    counts = dict(plans=0, requests=0, proofs=0, retained=0, blocked=0, withdrawal_controls=0,
                  rollback_links=0, schedules=0)
    checked = []
    for row, observed in zip(data["forecasts"], data["observed"]):
        d, i = row["domain"], row["group"]
        block = groups.pop((d, i))
        g.check_group(d, block)
        ref = {key: g.enumerate_all(t) for key, t in block.items() if key != "missing"}
        counts["schedules"] += sum(result["tested"] for result in ref.values())
        for key, action, cost in (("base", "before", "initial_cost"), ("tighter", "after", "new_cost"),
                                  ("measured", "resolved", None)):
            outcome = m.probe(block[key], row[action])
            check(outcome["valid"] and ref[key]["feasible"] > 0, "invalid submitted plan")
            if cost:
                check(row[cost] == outcome["cost"], "plan cost mismatch")
            counts["plans"] += 1
        missing = g.SERVICES[d][2]
        check(row["requested"] == missing and block["missing"][missing] is None, "wrong request")
        counts["requests"] += 1
        g.reconstruct(block["impossible"], dict(status="infeasible", certificate=row["proof"], visits=0),
                      ref["impossible"], None)
        counts["proofs"] += 1
        withheld = row["withheld"]
        check(withheld["cost"] is None and withheld["valid"] is False and withheld["served"] == 0,
              "withheld work received credit")
        counts["withdrawal_controls"] += 1
        check(all(row[x]["id"] in row["rollback"] for x in ("previous", "withheld")) and
              row["expected"]["id"] not in row["rollback"], "incorrect recorded invalidation")
        counts["rollback_links"] += 1
        original = m.probe(block["base"], row["before"])
        changed = m.probe(block["tighter"], row["before"])
        for name, result in (("previous", original), ("expected", changed)):
            g.identical({k: row[name][k] for k in ("cost", "valid")}, result, name)
        g.identical(observed, changed, "observed")
        counts["retained" if changed["valid"] else "blocked"] += 1
        totals[d]["exact"] += 1
        totals[d]["n"] += 1
        totals[d]["unchanged"] += int(original == changed)
        checked.append(dict(domain=d, group=i, original=original, changed=changed))
    check(not groups, "ungraded group")
    g.identical(totals, data["totals"], "summary")
    return dict(input_sha256=source, evidence_sha256=fingerprint, seal=data["seal"], totals=totals,
                agreement=True, counts=counts, pairs=checked,
                scope="Static receipt regrade after retirement. The seal establishes consistency, not execution timing.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="retired P2 directory containing author/input.json and evidence.json")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = evaluate(args.directory)
    args.out.write_bytes((json.dumps(report, indent=2, sort_keys=True)+"\n").encode("ascii"))
    print(report["counts"], report["totals"])
