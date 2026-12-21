"""Verify the retired P9 chain. No candidate delivery or container is invoked."""
import argparse
import csv
import datetime
import gzip
import importlib.util
import io
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent if HERE.name == "custody" else HERE
sys.path.insert(0, str(HERE))
from custodian import FILES, P9, TRIAL, check, digest, encode, extract, filehash, hashes, inputs, load, sha, snapshot
from summary import assess


def import_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def integer(x, least, most):
    return type(x) is int and least <= x <= most


def request(job, answer):
    original = job.get("previous")
    revised = original is not None
    docs = {**job["files"], **job.get("added", {}), "@goal": job["goal"]}
    if revised:
        docs["@change"] = job["change"]
    keys = {"artifact", "checks", "limits", "previous", "reason", "request", "requirements", "sources", "status", "trace"}
    check(set(answer) == keys, "Answer schema")
    check(answer["request"] == digest(job) and answer["previous"] == (digest(original) if revised else None), "Wrong request")
    check(answer["sources"] == {k: sha(v.encode()) for k,v in docs.items()}, "Source claims")
    trace = answer["trace"]
    check(integer(trace["visited"], 0, 10**6) and integer(trace["feasible"], 0, 10**6), "State cap")
    check(bool(answer["limits"]) and all(str(line).strip() for line in answer["limits"]), "Missing scope")
    if answer["status"] == "held":
        check(answer["artifact"] is None and answer["reason"].strip(), "Invalid hold")
        return
    check(answer["status"] == "delivered" and answer["reason"] == "" and trace["feasible"] > 0, "Empty release")
    checks = answer["checks"]
    check({"constraints","measurements","readback","sources"} <= checks.keys() and all(v is True for v in checks.values()), "Unsupported release")
    if revised:
        lineage = trace["revision"]
        check(checks["lineage"] is True and lineage["prior_artifact"] == digest(original["artifact"]) and
              lineage["new_artifact"] == digest(answer["artifact"]), "Wrong revised output lineage")
    check(answer["requirements"] and isinstance(trace["discarded"], list), "No provenance")
    for item in answer["requirements"]:
        check(item["source"] in docs and item["text"].strip() and item["text"] in docs[item["source"]], "Excerpts")
    artifact = answer["artifact"]
    selected = [row["id"] for row in csv.DictReader(io.StringIO(artifact["content"]))]
    check(selected == trace["selected"] and len(selected) == len(set(selected)), "Artifact and trace disagree")


def wire(stage, folder, code, image, packets):
    kernel = sha(code.encode())
    answers = load(folder / "answers.json.gz")
    meters = load(folder / "meters.json")
    check(gzip.decompress((folder / "packets.json.gz").read_bytes()) == encode(packets), "Worker packets")
    check(gzip.decompress((folder / "answers.json.gz").read_bytes()) == encode(answers), "Worker answers")
    check((folder / "meters.json").read_bytes() == encode(meters) + b"\n", "Meter encoding")
    seal = dict(stage=stage, count=640, packets=digest(packets), answers=digest(answers),
                meters=digest(meters), kernel=kernel, image=image)
    check((folder / "seal.json").read_bytes() == encode(seal) + b"\n", "Stage seal")
    check(len(answers) == len(packets) == 640 and len(meters) == 40, "Batch cardinality")
    check(len({digest(t) for t in packets}) == 640, "Duplicate project")
    peak_cpu = peak_output = peak_visited = 0
    for index,m in enumerate(meters):
        start = index*16
        jobs, replies = packets[start:start+16], answers[start:start+16]
        frame = encode(dict(code=code, jobs=jobs))
        meter = {k:m[k] for k in ("items","cpu_us","rss_kib","uid","cores","memory","network")}
        raw = encode(dict(data=replies,meter=meter)) + b"\n"
        expected = dict(meter, stage=stage, start=start, count=16, kernel=kernel, image=image,
                        host_us=m["host_us"], sent=len(frame), received=len(raw),
                        wire=sha(frame), response=digest(replies))
        check(encode(expected) == encode(m), "Worker binding")
        check(m["uid"] == 65534 and m["cores"] == "100000 100000" and m["network"] == ["lo"] and
              m["memory"] == 384*1024**2 and integer(m["rss_kib"],1,384*1024) and
              integer(m["host_us"],1,151_000_000) and integer(m["cpu_us"],1,120_000_000), "Worker bounds")
        check(len(frame) < 32_000_000 and len(raw) < 8_000_000, "Frame bounds")
        for rec, job, answer in zip(m["items"], jobs, replies, strict=True):
            expected_rec = dict(cpu_us=rec["cpu_us"], bytes=len(encode(answer)), request=digest(job), answer=digest(answer))
            check(encode(rec)==encode(expected_rec) and integer(rec["cpu_us"],0,5_000_000) and
                  integer(rec["bytes"],1,65536), "Project bounds")
            request(job, answer)
            peak_cpu = max(peak_cpu,rec["cpu_us"])
            peak_output = max(peak_output,rec["bytes"])
            peak_visited = max(peak_visited,answer["trace"]["visited"])
        check(sum(item["cpu_us"] for item in m["items"]) <= m["cpu_us"]+17, "CPU accounting")
    report = dict(answers=digest(answers), packets=digest(packets), meters=digest(meters), kernel=kernel, image=image,
                  batches=len(meters), projects=len(answers), total_batch_cpu_us=sum(m["cpu_us"] for m in meters),
                  total_batch_host_us=sum(m["host_us"] for m in meters), peak_rss_kib=max(m["rss_kib"] for m in meters),
                  peak_project_cpu_us=peak_cpu, peak_output_bytes=peak_output, peak_visited=peak_visited)
    return answers, report


def audit(g, archive, review_dir, check_vote=True):
    manifest = BASE / "custody" / "manifest.json"
    if manifest.exists():
        expected_files = load(manifest)["files"]
        for rel, code in expected_files.items():
            path = BASE / rel
            check(path.resolve().is_relative_to(BASE) and filehash(path) == code, "Capsule digest " + rel)
    location = BASE / "custody" / str(g)
    output = BASE / "results" / str(g)
    authors = BASE / "author" if (BASE / "author").is_dir() else BASE
    ready = load(location / "READY.json")
    start = load(location / "STARTED.json")
    end = load(location / "RETIRED.json")
    pre = filehash(location / "READY.json")
    check(filehash(HERE / "custodian.py") == ready["controller"], "Controller changed")
    check(ready["generation"] == g == start["generation"] == end["generation"] and
          start["ready"] == end["ready"] == pre and end["started"] == filehash(location / "STARTED.json") and
          ready["commit"] == start["commit"] == end["commit"], "Lifecycle")
    source = hashes(archive)
    check(ready["source"] == end["source"] == digest(source) and len(source)==ready["files"] and
          ready["snapshot"] == snapshot(archive), "Frozen source")
    rows, draw, expected = inputs(authors, g, location)
    check(draw == ready["draw"] and expected == ready["author"], "Registration")
    check(filehash(location / "projects.json.gz") == ready["projects_gz"] == end["projects_gz"], "Author file")
    p9 = archive / P9
    check(filehash(p9 / "planning" / f"draw-{g}.json") == ready["draw_hash"] ==
          filehash(location / f"draw-{g}.json"), "Draw hash")
    check(filehash(p9 / "seed-lock.json") == expected["seed-lock.json"] and
          filehash(p9 / "planning" / "author-lock.json") == expected["author-lock.json"], "Commitments")
    for name in ["seed-lock.json", "planning/author-lock.json", f"planning/draw-{g}.json"]:
        if (BASE / name).exists():
            check(filehash(BASE / name) == filehash(p9 / name), "Published registration")
    author = import_module(authors / "author.py", "p9_author")
    check(encode(author.projects(g)) == encode(rows), "Seed replay")
    current = {digest(t["first"]["files"]) for t in rows}
    for prior in range(1,g):
        past = load(location.parent / str(prior) / "projects.json.gz")
        check(current.isdisjoint(digest(t["first"]["files"]) for t in past), "Source reuse")
    trial = import_module(archive / TRIAL, "p9_trial")
    runner_text = (archive / TRIAL).read_text(encoding="utf-8")
    for flag in ("--network=none","--read-only","--cap-drop=ALL","--user=65534:65534",
                 "--security-opt=no-new-privileges","--pull=never","--pids-limit=8","--cpus=1"):
        check(flag in runner_text, "Missing worker restriction")
    kernel = trial.source()
    prior = filehash(location / "STARTED.json")
    captures = {}
    performance = {}
    timeline = [ready["utc"], start["utc"]]
    for stage in ("first","later"):
        jobs = [t["first"] for t in rows] if stage=="first" else [
            dict(t["first"], **t["later"], previous=a) for t,a in zip(rows,captures["first"],strict=True)]
        claim_path = location / (stage.upper()+"-CLAIM.json")
        return_path = location / (stage.upper()+"-RETURN.json")
        receipt_path = location / (stage.upper()+".json")
        claim, returned, receipt = map(load,(claim_path,return_path,receipt_path))
        check(claim["prior"] == prior and claim["packets"] == digest(jobs) == receipt["packets"] and
              claim["stage"] == receipt["stage"] == stage and receipt["generation"] == g and
              receipt["code"] == 0 and receipt["ready"] == pre and receipt["claim"] == filehash(claim_path) and
              receipt["returned"] == filehash(return_path) and receipt["log"] == filehash(location / (stage+".log")),
              "Invalid stage receipts")
        check(receipt == dict(returned, returned=filehash(return_path), answers=receipt["answers"],
                              sealed_utc=receipt["sealed_utc"]), "Invalid handoff")
        check(set(receipt["output"]) == FILES and hashes(output / stage)==receipt["output"], "Retained stage")
        answers, report = wire(stage, output / stage, kernel, trial.IMAGE, jobs)
        check(receipt["answers"] == report["answers"], "Answer digest")
        prior = filehash(receipt_path)
        check(prior == end["stages"][stage], "Retired stage digest")
        timeline.extend([claim["utc"],returned["utc"],receipt["sealed_utc"]])
        captures[stage], performance[stage] = answers, report
    timeline.append(end["utc"])
    times = [datetime.datetime.fromisoformat(t) for t in timeline]
    check(times == sorted(times) and times[4] < times[5], "Revision chronology")
    check(hashes(output) == end["output"], "Retained files")
    quality = assess(rows, captures["first"], captures["later"])
    review_path = review_dir / f"{g}.review.json.gz"
    review = load(review_path)
    check(review["projects"]==draw["projects"] and all(review[s]==performance[s]["answers"] for s in ("first","later")),
          "Grader evaluated different work")
    custody_pass = all(v.get("passed",0)>=124 for v in quality["projects"].values())
    audit_report = dict(generation=g, commit=ready["commit"], projects=draw["projects"], ready=pre,
                        retired=filehash(location / "RETIRED.json"), performance=performance, quality=quality,
                        stage_files=8, frames=80, changed=640, custody=custody_pass, review=review["passed"],
                        report=filehash(review_path))
    if check_vote:
        check(encode(load(location / "AUDIT.json")) == encode(audit_report), "Audited data drift")
        vote = load(location / "VOTES.json")
        check(vote["custody"] is custody_pass and vote["review"] is review["passed"] and
              vote["retired"] == audit_report["retired"] and vote["report"] == audit_report["report"] and
              vote["audit"] == filehash(location / "AUDIT.json"), "Vote mismatch")
    return audit_report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--generation", type=int, choices=(1,2,3), required=True)
    cli.add_argument("--workspace",type=Path, help="Exact 07_Workspace within a full frozen git archive")
    cli.add_argument("--repo",type=Path,default=BASE.parents[2])
    cli.add_argument("--reviews",type=Path,default=BASE/"review/evidence")
    args = cli.parse_args()
    g = args.generation
    if args.workspace:
        result = audit(g, args.workspace.resolve().parent, args.reviews)
    else:
        ready = load(BASE / "custody" / str(g) / "READY.json")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            extract(args.repo, ready["commit"], root)
            result = audit(g, root/"archive", args.reviews)
    print(json.dumps({k:result[k] for k in ("generation","commit","frames","custody","review","retired")}, sort_keys=True))
