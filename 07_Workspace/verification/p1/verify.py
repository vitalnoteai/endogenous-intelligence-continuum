"""Offline P1 replay, including measured search work, restart evidence and independent regrading."""
import argparse
from contextlib import contextmanager
import gzip
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import trial
from trial import HERE, contract, digest, encode, require, sha, box

worker = trial.load(box.CANDIDATE)
judge = trial.load(box.JUDGE)
RESULTS = HERE / "receipts"


@contextmanager
def counted():
    calls = []
    def profile(frame, event, value):
        if event == "call":
            if frame.f_code is worker.solve.__code__:
                calls.append(0)
            elif frame.f_code is worker.advance.__code__:
                calls[-1] += 1
    previous = sys.getprofile()
    sys.setprofile(profile)
    try:
        yield calls
    finally:
        sys.setprofile(previous)


def check_meter(meter, action, request):
    require(type(meter) is dict and meter.get("status") == "ok" and meter["action"] == action
            and meter["returncode"] == 0, "Faulted invocation.")
    frame = dict(action=action, request=request, contract=box.CONTRACT.read_text(encoding="utf-8"))
    if action == "grade":
        frame.update(judge=box.JUDGE.read_text(encoding="utf-8"))
    else:
        frame.update(worker=box.CANDIDATE.read_text(encoding="utf-8"))
    require(meter["wire"] == digest(frame) and meter["input_bytes"] == len(encode(frame)), "Wire mismatch.")
    for field in ("child_bytes", "response_bytes", "wall_us", "user_us", "system_us", "host_us",
                  "peak_rss_kib", "container_cpu_us", "container_peak_bytes"):
        contract.integer(meter[field], 0, 2**31)
    require(0 < meter["child_bytes"] <= 4_000_000 and meter["response_bytes"] >= meter["child_bytes"]
            and 0 < meter["wall_us"] <= 20_000_000 and meter["wall_us"] <= meter["host_us"] <= 45_000_000
            and 0 < meter["user_us"] + meter["system_us"] <= 10_000_000
            and 0 < meter["peak_rss_kib"] <= 96*1024
            and 0 < meter["container_peak_bytes"] <= meter["memory_limit"] == 128*1024**2
            and meter["container_cpu_us"] > 0 and meter["uid"] == 65534
            and meter["cpu_max"] == "100000 100000" and meter["pids_limit"] == 8,
            "Missing resource measurement or exceeded limit.")


class Replay:
    """Reconstruct each expected event from original inputs. No submissions sent back to the custodian."""
    def __init__(self, events, split):
        self.events = []
        self.log = events
        self.id = events[0]["trial"]
        require(type(self.id) is str and len(self.id) == 32, "Invalid identity.")
        self.write("open", split=split, frozen=trial.pin(), initial_memory="empty",
                   human_interventions=0, prior_fitted_models=0, allowed_external_calls=0)

    def write(self, kind, **facts):
        n = len(self.events)
        expected = dict(trial=self.id, n=n, kind=kind,
                        previous=digest(self.events[-1]) if n else None, **facts)
        require(n < len(self.log) and digest(self.log[n]) == digest(expected), f"Broken event {n} ({kind}).")
        self.events.append(expected)

    def call(self, action, phase, arm, request):
        self.write("start", phase=phase, arm=arm, action=action, inputs=digest(request))
        require(len(self.events) < len(self.log), "Interrupted attempt.")
        meter = self.log[len(self.events)]["meter"]
        check_meter(meter, action, request)
        if action == "grade":
            result = judge.check(request)
        else:
            with counted() as visits:
                if action == "train":
                    value = worker.main(request)
                else:
                    value = [worker.solve(t, request["policy"], request["budget"]) for t in request["tasks"]]
                    require([s["visits"] for s in value] == visits, "Declared search differs from observed work.")
            result = dict(value=value, visits=visits)
        require(meter["child_bytes"] == len(json.dumps(result, allow_nan=False).encode()), "Output size changed.")
        self.write("finish", phase=phase, arm=arm, action=action, meter=meter, output=digest(result))
        return result


def verify(receipt, split, private=None):
    require(type(receipt) is dict and set(receipt) == {"events", "evidence"}, "Invalid envelope.")
    log = Replay(receipt["events"], split)
    rebuilt = trial.execute(log, private)
    require(digest(receipt) == digest(rebuilt), "Evidence does not match replay.")
    return log.id


def read(folder, split):
    raw = (folder / (split+".json.gz")).read_bytes()
    receipt = contract.loads(gzip.decompress(raw))
    lines = (folder / (split+".jsonl")).read_bytes().splitlines()
    require(lines == [encode(e) for e in receipt["events"]], "Detached journal disagrees.")
    return receipt, sha(raw)


def resources(events):
    totals = {}
    for event in events:
        if event["kind"] != "finish":
            continue
        m = event["meter"]
        arm = event["arm"]
        t = totals.setdefault(arm, dict(invocations=0, process_cpu_us=0, container_cpu_us=0, wall_us=0,
                                        host_us=0, peak_rss_kib=0, container_peak_bytes=0))
        t["invocations"] += 1
        t["process_cpu_us"] += m["user_us"]+m["system_us"]
        for k in ("container_cpu_us", "wall_us", "host_us"):
            t[k] += m[k]
        for k in ("container_peak_bytes", "peak_rss_kib"):
            t[k] = max(t[k], m[k])
    return totals


def confirm_controls():
    tests = contract.loads((HERE / "after.json").read_bytes())
    base = contract.loads((HERE / "baseline.json").read_bytes())
    require(tests["probe_sha256"] == base["probe_sha256"] == sha((HERE / "pilot_boundary_probes.py").read_bytes()),
            "Probe set changed.")
    require(all(sha((box.WORK/k).read_bytes()) == v for k, v in tests["sources"].items()),
            "Reliability test subjects changed.")
    keys = lambda t: [(x["program"], x["case"]) for x in t["tests"]]
    require(keys(tests) == keys(base) and len(set(keys(tests))) == 76
            and all(x["passed"] is True for x in tests["tests"]), "Reliability test missing or failed.")
    c = contract.loads((HERE / "containment.json").read_bytes())
    require([(x["action"], x["status"]) for x in c] ==
            [("positive", "ok"), ("isolation", "ok"), ("crash", "crash"),
             ("timeout", "timeout"), ("oversize", "oversize")] and c[0]["referee_read"]
            and c[-1]["child_bytes"] > 4_000_000 and len(c[1]["controls"]) == 8
            and all(c[1]["controls"].values()), "Containment evidence incomplete.")


def validate_all(folder):
    confirm_controls()
    seen, public, report = set(), None, {}
    for split in ("public1", "public2", "exam"):
        receipt, fingerprint = read(folder, split)
        taskfile = folder / "retired.json" if split == "exam" else None
        trial_id = verify(receipt, split, taskfile)
        require(trial_id not in seen, "Trial identity reused.")
        seen.add(trial_id)
        body = receipt["evidence"]
        if split == "public1":
            public = digest(body)
        if split == "public2":
            require(public == digest(body), "Public replay diverged.")
        report[split] = dict(trial=trial_id, receipt=fingerprint, records=body["independent"]["records_sha256"],
                             service=body["independent"]["full_service"], totals=body["independent"]["totals"],
                             comparisons=body["effects"], resources=resources(receipt["events"]))
    return dict(scope="Internal AI examination", external_qualified=False, trials=report)


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--folder", type=Path, default=RESULTS)
    args.add_argument("--write-summary", action="store_true")
    args.add_argument("--require-qualification", action="store_true")
    a = args.parse_args()
    evidence = validate_all(a.folder)
    summary = a.folder / "summary.json"
    if a.write_summary:
        with summary.open("xb") as f:
            f.write(json.dumps(evidence, sort_keys=True, indent=2, allow_nan=False).encode()+b"\n")
    require(digest(evidence) == digest(contract.loads(summary.read_bytes())), "Changed summary.")
    print("Internal verification passed. Rebuilt three trials and 1,620 submissions.")
    print("P1 remains on hold for external review. No phase advance.")
    if a.require_qualification:
        sys.exit(2)
