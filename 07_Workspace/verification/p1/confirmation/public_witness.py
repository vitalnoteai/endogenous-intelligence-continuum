"""AI grading review for the two 8ea8243 P1 public receipts. Requires local Git and stdlib only."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import statistics
import gzip
import subprocess

REVISION = "8ea824340ad26cb218ca88fdcdf3cee9f4931d8c"
FRESH = "14ba6ccc69ebba44fc1809e1090f81dd85e49fd5390387858f1d300903ceb1eb"
PUBLIC = "8e08afcc0c2aeea99558861180f54d9b78b06616636187307716c7525e963147"
GRADER = "4e54eb84afde80edefe4d75c141200b9ef34dd18518120d914fa144d4d57bd91"
ARMS = ("default", "global", "learned")
MARGINS = {"D21": 0.20, "D04": 1.0, "D17": 0.20}
ALLOWED = {
    "container_cpu_us": 10_000_000,
    "wall_us": 20_000_000,
    "host_us": 20_000_000,
    "container_peak_bytes": 128 * 1024 * 1024,
    "response_bytes": 4_000_000,
    "child_bytes": 4_000_000,
}


def check(value, msg):
    if not value:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def load_grader(path):
    check(sha(path.read_bytes()) == GRADER, "wrong independent grader")
    spec = importlib.util.spec_from_file_location("p1_frozen_grader", path)
    grader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(grader)
    return grader


def effects(evidence):
    out = {}
    for d, margin in MARGINS.items():
        block = {"margin": margin}
        rows = [r for r in evidence["result"]["records"] if r["domain"] == d
                and r["variant"] in ("base", "tighter", "measured")]
        for i, arm in enumerate(ARMS[:2]):
            groups = []
            for group in range(12):
                grades = [r["score"]["assessments"] for r in rows if r["cohort"] == group]
                check(len(grades) == 3, "incomplete group")
                changes = [g[i]["value"] - g[2]["value"] for g in grades]
                groups.append(round(statistics.mean(changes), 6))
            block[arm] = dict(groups=groups, low=min(groups), high=max(groups),
                              mean=round(statistics.mean(groups), 6))
        out[d] = block
    for arm in ARMS[:2]:
        no_losses = all(v[arm]["mean"] >= 0 for v in out.values())
        for v in out.values():
            v[arm]["meets_margin"] = no_losses and v[arm]["mean"] >= v["margin"]
    check(digest(out) == digest(evidence["effects"]), "effects do not reproduce")
    return out


def audit(evidence, j):
    phases = ("initial", "measured")
    check(len(j) == 28, "unexpected journal length")
    check(j[0]["kind"] == "open" and j[-1]["kind"] == "closed", "incomplete receipt")
    check(j[0]["allowed_external_calls"] == j[0]["human_interventions"] == j[0]["prior_fitted_models"] == 0
          and j[0]["initial_memory"] == "empty", "invalid starting declarations")
    for index, entry in enumerate(j):
        prev = digest(j[index - 1]) if index else None
        check(entry["previous"] == prev and entry["n"] == index and entry["trial"] == j[0]["trial"],
              f"broken event chain at {index}")
    check(j[-1]["evidence"] == digest(evidence) and j[-1]["external_qualified"] is False,
          "incorrect closing receipt")
    check(j[5]["kind"] == "freeze" and j[6]["kind"] == "tasks" and j[6]["initial"] == 144,
          "policy freeze or release sequence")
    training = evidence["training"]
    check(set(training) == {"global", "learned"} and training["global"] == training["learned"],
          "different training records")
    check(j[5]["policies"] == {"default": [], "global": training["global"]["value"]["rule"],
                             "learned": training["learned"]["value"]["conditional"]},
          "learned method differs from freeze")
    invocations = []
    visits = {arm: {"training": 0, "evaluation": 0} for arm in ARMS}

    def pair(start, phase, arm, action, output):
        a, b = j[start:start + 2]
        for event, kind in ((a, "start"), (b, "finish")):
            check((event["kind"], event["phase"], event["arm"], event["action"]) ==
                  (kind, phase, arm, action), "invocation order")
        check(b["output"] == digest(output), "output digest mismatch")
        m = b["meter"]
        check(m["action"] == action and m["returncode"] == 0 and m["status"] == "ok", "failed child")
        check(m["memory_limit"] == 128 * 1024 * 1024 and m["pids_limit"] == 8 and
              m["cpu_max"] == "100000 100000" and m["uid"] == 65534, "inconsistent limits")
        for k in ALLOWED:
            check(type(m[k]) is int and 0 < m[k] <= ALLOWED[k], "bad meter " + k)
        for k in ("system_us", "user_us", "peak_rss_kib", "input_bytes"):
            check(type(m[k]) is int and m[k] >= 0, "bad meter " + k)
        check(m["user_us"] + m["system_us"] <= m["container_cpu_us"], "CPU totals inconsistent")
        check(m["wall_us"] <= m["host_us"], "elapsed totals inconsistent")
        check(m["child_bytes"] == len(json.dumps(output).encode()) <= m["response_bytes"],
              "output count inconsistent")
        check(m["peak_rss_kib"] * 1024 <= m["container_peak_bytes"], "RSS greater than container peak")
        invocations.append((phase, arm, m))

    for start, arm in ((1, "global"), (3, "learned")):
        train = training[arm]
        pair(start, "training", arm, "train", train)
        vs, trials = train["visits"], train["value"]["trials"]
        check(len(vs) == 24 * 51 and all(type(v) is int and 0 <= v <= 48 for v in vs), "training budget")
        check(len(trials) == 51 and len({digest(t["rule"]) for t in trials}) == 51,
              "training orderings")
        for index, trial in enumerate(trials):
            check(len(trial["costs"]) == 24 and trial["visits"] == sum(vs[24*index:24*(index+1)]),
                  "training record mismatch")
        visits[arm]["training"] = sum(vs)
    check(j[1]["inputs"] == j[3]["inputs"], "different training input")
    records = evidence["result"]["records"]
    for k, phase in enumerate(phases):
        phase_rows = records[144:] if k else records[:144]
        check(all((r["variant"] == "measured") == bool(k) for r in phase_rows), "wrong task phase")
        check(len(evidence["evaluations"][k]) == 3, "wrong number of method receipts")
        for i, arm in enumerate(ARMS):
            answers = evidence["evaluations"][k][i]
            pair(7 + 10*k + 2*i, phase, arm, "apply", answers)
            check(len(answers["value"]) == len(phase_rows), "partial answer")
            check(answers["visits"] == [a["visits"] for a in answers["value"]], "visits mismatch")
            visits[arm]["evaluation"] += sum(answers["visits"])
            for r, a in zip(phase_rows, answers["value"]):
                decoded = a.copy()
                if "jobs" in r["task"] and "plan" in decoded:
                    names = {"slot" + str(n): job["id"] for n, job in enumerate(r["task"]["jobs"])}
                    decoded["plan"] = [names[slot] for slot in decoded["plan"]]
                check(decoded == r["pair"][i], "submitted answer differs from grade input")
        seal = 13 + k*10
        check(j[seal]["kind"] == "sealed" and j[seal]["phase"] == phase and
              j[seal]["predictions"] == j[seal+1]["inputs"], "submission seal differs from grade input digest")
        pair(seal+1, phase, "examiner", "grade", [r["score"] for r in phase_rows])
        adjudicated = j[seal+3]
        check(adjudicated["kind"] == "adjudicated" and adjudicated["phase"] == phase and
              adjudicated["result"] == j[seal+2]["output"] and adjudicated["permitted"] == (0 if k else 36),
              "adjudication mismatch")
    for arm, account in visits.items():
        check(account["training"] <= 58_752 and account["evaluation"] <= 5_184, "over budget " + arm)
    sums = {}
    for arm in (*ARMS, "examiner"):
        ms = [m for _, who, m in invocations if who == arm]
        total = {key: sum(m[key] for m in ms) for key in
                 ("container_cpu_us", "wall_us", "host_us", "input_bytes", "child_bytes", "response_bytes")}
        total["calls"] = len(ms)
        total["max_container_peak_bytes"] = max(m["container_peak_bytes"] for m in ms)
        total["max_child_rss_kib"] = max(m["peak_rss_kib"] for m in ms)
        sums[arm] = total
    peaks = {k: max(m[k] for _, _, m in invocations) for k in ALLOWED}
    return {"visits_by_method": visits, "observed_totals": sums, "largest_single_invocation": peaks}


def source(repo, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", REVISION + ":07_Workspace/" + path])


def check_freeze(repo):
    blob = source(repo, "verification/p1/second-freeze.json")
    doc = json.loads(blob)
    check(len(doc["files"]) == 16, "freeze is incomplete")
    for name, expected in doc["files"].items():
        check(sha(source(repo, name)) == expected, "unexpected file at freeze " + name)
    commitment = json.loads(source(repo, "verification/p1/second-commitment.json"))
    check(doc["inputs"] == FRESH == commitment["files"]["input.json"], "draw mismatch")
    check(doc["files"]["verification/p1/regrade.py"] == GRADER, "wrong grading code")
    return {"manifest_sha256": sha(blob), "canonical_sha256": digest(doc), "files_verified": len(doc["files"]),
            "private_input_sha256": FRESH, "image": doc["image"]}


def workloads(records):
    return [{k: r[k] for k in ("domain", "cohort", "variant", "task")} for r in records]


def compare(public_dir, grader, repo):
    verified = check_freeze(repo)
    pilot = json.loads(gzip.decompress(source(repo, "verification/continuum/pilot-study.json.gz")))
    historical = workloads(pilot["evidence"]["result"]["records"])
    runs = []
    first, first_journal = None, None
    variation = set()
    for split in ("public1", "public2"):
        data, blob = grader.read(public_dir / (split + ".json.gz"))
        evidence = data["evidence"]
        journal = (public_dir / (split + ".jsonl")).read_bytes()
        j = [json.loads(row, object_pairs_hook=grader.unique) for row in journal.splitlines()]
        check(j[0]["split"] == split and j == data["events"], "embedded journal mismatch")
        check(j[0]["frozen"] == verified["canonical_sha256"], "journal and source freeze disagree")
        check(digest(evidence) == PUBLIC, "unexpected public rehearsal")
        check(historical == workloads(evidence["result"]["records"]), "public tasks were changed")
        independent = grader.regrade(evidence, expected_groups=12)
        check(independent["full_service"] and independent == evidence["independent"],
              "independent disagreement or incomplete service")
        effects(evidence)
        account = audit(evidence, j)
        if first is None:
            first, first_journal = evidence, j
        else:
            check(first == evidence and j[0]["trial"] != first_journal[0]["trial"], "repeat mismatch")
            for before, after in zip(first_journal, j):
                a, b = before.get("meter", {}), after.get("meter", {})
                check({k:v for k,v in before.items() if k not in {"meter","split","trial","previous"}} ==
                      {k:v for k,v in after.items() if k not in {"meter","split","trial","previous"}},
                      "nondeterministic event")
                check(a.keys() == b.keys(), "meter schema changed")
                variation.update(k for k in a if a[k] != b[k])
            check(variation <= {"user_us","system_us","wall_us","host_us","container_cpu_us",
                                "container_peak_bytes","peak_rss_kib","response_bytes"},
                  "deterministic meter changed")
        runs.append(dict(split=split, trial=j[0]["trial"], file_sha256=blob,
                         journal_sha256=sha(journal), events=len(j), **account))
    return {
        "scope": "Owner-designated AI review of P1 public controls on a shared host. No human certification.",
        "public_controls": "PASS",
        "revision": REVISION,
        "source_freeze": verified,
        "grader_sha256": GRADER,
        "receipt_freeze_sha256": first_journal[0]["frozen"],
        "evidence_sha256": digest(first),
        "agreement": True,
        "external_qualified": False,
        "independently_regraded_per_run": first["independent"],
        "group_contrasts": first["effects"],
        "runs": runs,
        "recorded_variation": sorted(variation),
        "findings": [
            "Both journals reproduce the embedded events and hash chains. Frozen policies, records, visit counts and every reported grade, effect and native-unit summary agree.",
            "The same public groups were replayed. Count the 36 groups once. Each run contained 540 submissions.",
            "No reported invocation exceeded a measured limit. Child payloads and lengths agree. Full response envelopes varied slightly while CPU, timing and resident memory varied.",
            "Conditional ordering cleared all descriptive margins against original order. Against the single rule it lost ground on rail and missed the manufacturing margin."
        ],
        "limits": [
            "The receipt freeze matches all listed Git files. The receipts cannot prove independent host custody or runtime isolation.",
            "Container peak memory and child RSS do not attest the 96 MiB child address-space limit. Container identity, launcher settings and distinct isolation boundaries require separate evidence.",
            "Visit receipts agree with every submission and training trial. They cannot detect unreported work. Raw training inputs and all serialized input envelopes were not supplied for separate reconstruction.",
            "Only the registered public controls were reviewed. This receipt review alone cannot qualify the testing system."
        ]
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--repo", type=Path, required=True, help="local Git repository with the frozen revision")
    p.add_argument("--grader", type=Path, default=Path(__file__).with_name("regrade.py"))
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    report = compare(args.directory, load_grader(args.grader), args.repo)
    result = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        args.out.write_bytes(result.encode("ascii"))
    else:
        print(result, end="")


if __name__ == "__main__":
    main()
