"""Reconstruct all P5 proposal checks, worker inputs, reported meters and source lineages.

Run using the original 530d74d workspace since amended source necessarily changes its kernel.
Uses the public P4 source receipts and syntax trees as data. No candidate or controller imports.
"""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import zlib

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import read, encode, predict, library
from p4_interpreter import require, programs
from paired import SUBMISSIONS

IMAGE = "python@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b"
PROFILE = dict(roles=[dict(name="route", kind="selector", unit="bank-index", order=0),
                      dict(name="reader", kind="reader", unit="world-index", order=1)],
               edge=["route", "reader"], scope="offline", version=1)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(tree):
    return encode(tree)[:-1]


def digest(tree):
    return sha(canonical(tree))


def kernel(root):
    path = root/"bridge"/"continuum"
    sequence = ["import json,hashlib,sys,resource,os", "from functools import lru_cache",
                "from math import isfinite", "from pathlib import Path"]
    for name, included in [
        ("../kit/engine", {"js", "digest", "need"}),
        ("language/induction", {"LABELS", "encode"}),
        ("investigation", {"design", "investigate"}),
        ("representations", None), ("gaps", None), ("procedures", None),
        ("construction", None), ("mapping", None)]:
        nodes = ast.parse((path/(name+".py")).read_bytes()).body
        for node in nodes:
            if isinstance(node, ast.ImportFrom) and node.level:
                continue
            key = node.targets[0].id if isinstance(node, ast.Assign) else getattr(node, "name", None)
            if included is None or key in included:
                sequence.append(ast.unparse(node))
    return "\n".join(sequence)


def sources(root):
    entries = []
    for letter in "ABC":
        path = root/"verification"/"p4"/"results"/letter/"full-fit.zlib"
        for i, row in enumerate(json.loads(zlib.decompress(path.read_bytes()))):
            entries.append((digest([letter,i]), [letter,i], row))
    assigned, selected = set(), []
    for _, lineage, row in sorted(entries):
        p = row["program"]
        triple = p["op"], p["reduce"], p["hop"]
        if triple in assigned:
            continue
        assigned.add(triple)
        selected.append(dict(body=p, lineage=lineage, proof=digest(row["evidence"]), id=digest(p),
                             input="paired transitions", output="preferred index", authority="offline"))
        if len(selected) == 12:
            break
    require([s["body"] for s in selected] == library(), "source body lineage mismatch")
    return selected


def specification(arm, official, novice):
    pools = {
        "prior": [[], []], "no_selector": [[], official], "no_reader": [official, []],
        "substitute": [[dict(p, hop=(p["hop"] % 4)+1) for p in official]]*2,
    }
    pool = novice if arm in ("fresh", "reset", "no_retrieval", "no_promotion") else official
    return dict(pools=pools.get(arm, [pool, pool]), adapt=arm != "direct", tentative=arm == "fresh")


def stage_receipt(rows, pool, adapt, memo, case_number, stage):
    evidence = digest(rows)
    attempts = []
    for body in pool:
        token = (case_number, stage, tuple(sorted(body.items())))
        if token not in memo:
            meter = Counter()
            memo[token] = [predict(body, r["graph"], meter, "audit") for r in rows]
        values = memo[token]
        for flip in range(1+int(adapt)):
            wrong = [k for k in range(16) if values[k] != (rows[k]["label"] ^ flip)]
            attempts.append(dict(body=body, flip=flip, checks=wrong, fit_errors=sum(i<12 for i in wrong)))
    successes = [entry for entry in attempts if not entry["checks"]]
    selected = successes[0] if len(successes) == 1 else None
    tentative = min(attempts, key=lambda x:(x["fit_errors"],len(x["checks"])), default=None)
    return dict(evidence=evidence, attempts=attempts, exact=len(successes), selected=selected,
                tentative=tentative, tests=len(pool)*16)


def fit_check(record, submitted, rows, spec, memo, case_number, count):
    require(record["profile"] == PROFILE and record["scope"] == "offline" and record["causal"] is False
            and record["roles"] == PROFILE["edge"] and record["loss"], "scope or profile")
    choices = []
    for k, (sample, pool, stage) in enumerate(zip(rows, spec["pools"], record["stages"], strict=True)):
        expected = stage_receipt(sample, pool, spec["adapt"], memo, case_number, k)
        require(encode(stage) == encode(expected), "incorrect fit attempts or evidence")
        choices.append(expected["selected"])
        count.update(calls=stage["tests"], proposals=len(pool), polarities=len(stage["attempts"]))
    require(sum(s["tests"] for s in record["stages"]) <= 384, "calibration cap")
    trusted = bool(all(choices) and choices[0]["body"] != choices[1]["body"])
    require(record["trusted"] is trusted and record["maturity"] == ("TM2" if trusted else "TM1")
            and record["P012"] == ("supported" if trusted else "unknown")
            and (record["counterexample"] is None) == trusted, "inappropriate trust")
    count["trusted"] += int(trusted)
    if spec["tentative"] and not trusted:
        choices = [s["tentative"] for s in record["stages"]]
    expected_programs = [c["body"] if c else None for c in choices]
    expected_flips = [c["flip"] if c else None for c in choices]
    require(record["programs"] == expected_programs and record["flip"] == expected_flips, "fit selection")
    if all(choices) and not (trusted or spec["tentative"]):
        expected_programs, expected_flips = [None]*2, [None]*2
    require(submitted["programs"] == expected_programs and submitted["flip"] == expected_flips,
            "applied a different proposal")
    count.update(invocations=8*int(all(expected_programs))+sum(v is not None for v in submitted["banks"]))


def worker(m, code, entry, batch, answers):
    require(m["stage"] == entry and m["image"] == IMAGE and m["kernel"] == sha(code.encode()), "runtime")
    require(m["network"] == ["lo"] and m["uid"] == 65534 and m["cores"] == "100000 100000"
            and m["memory"] == 384*1024**2, "worker isolation declarations")
    require(0 < m["rss_kib"] <= 384*1024 and 0 < m["cpu_us"] <= 120_000_000
            and 0 < m["host_us"] <= 150_000_000, "meter limit")
    frame = canonical(dict(entry=entry, code=code, jobs=batch))
    require(len(frame) == m["sent"] <= 32_000_000 and sha(frame) == m["wire"], "input wire mismatch")
    metered = {k:m[k] for k in ("cpu_us","rss_kib","uid","cores","memory","network")}
    response = encode(dict(data=answers, meter=metered))
    require(len(response) == m["received"] <= 64_000_000 and m["response"] == digest(answers),
            "worker response mismatch")


def inspect(base, letter, code, selected):
    where = base/"results"/letter
    raw = base/"author"/letter/"input.json"
    cases, receipts = read(raw), read(where/"decisions.json")
    ledger = read(where/"ledger.json")
    require(ledger["input"] == sha(raw.read_bytes()) and ledger["decisions"] == sha(encode(receipts))
            and ledger["source"] == digest(selected) and read(where/"library.json") == selected,
            "receipt, source or input mismatch")
    require(set(ledger["arms"]) == set(SUBMISSIONS), "missing worker")
    result = dict(arms={}, source_elapsed_us=ledger["source_us"], source_sha256=ledger["source"],
                  source_cpu_measured=False)
    novice = sorted(programs(), key=digest)[:12]
    official = library()
    memo = {}
    for arm in SUBMISSIONS:
        config = specification(arm, official, novice)
        m = ledger["arms"][arm]
        mappings = read(where/(arm+".json.gz"))
        require(m["configuration"] == digest(config) and m["fit"] == sha(encode(mappings)), "fit seal")
        observed = [r["arms"][arm] for r in receipts]
        fit_jobs, apply_jobs = [], []
        count = Counter()
        for number, (case, submitted, mapping) in enumerate(zip(cases, observed, mappings, strict=True)):
            sample = case["calibration"]
            fit_check(mapping, submitted, sample, config, memo, number, count)
            fit_jobs.append(dict(spec=config, profile=PROFILE, calibration=sample))
            forecast = {k:mapping[k] for k in ("trusted","programs","flip")}
            apply_jobs.append(dict(tests=case["tests"], losses=case["losses"],
                                   mapping=forecast, tentative=config["tentative"]))
        require(m["tests"] == count["calls"], "fit charge")
        first, second = m["workers"]
        worker(first, code, "transfer_fit", fit_jobs, mappings)
        worker(second, code, "transfer_apply", apply_jobs, observed)
        count.update(fit_cpu_us=first["cpu_us"], apply_cpu_us=second["cpu_us"],
                     peak_kib=max(first["rss_kib"],second["rss_kib"]))
        result["arms"][arm] = count
    return result


def run(workspace, path, output):
    code, selected = kernel(workspace), sources(workspace)
    report = dict(kernel=sha(code.encode()), source_proposals_per_arm_per_set=12*(3*540+18), sets={})
    for letter in "ABC":
        report["sets"][letter] = inspect(path, letter, code, selected)
        print(letter, "verified", flush=True)
    output.write_bytes(encode(report))
    print("SHA-256", sha(encode(report)))


if __name__ == "__main__":
    run(*(Path(a) for a in sys.argv[1:]))
