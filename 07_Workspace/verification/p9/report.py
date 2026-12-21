"""Check the retired submissions, compute project-level decisions and export transparent examples."""
import argparse
import csv
import io
import json
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from trial import read, digest, sha, require


def tail(n, k, p):
    return sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(k,n+1))


def lower_bound(n, k):
    if not k:
        return 0.0
    lo, hi = 0.0, 1.0
    for _ in range(60):
        p = (lo+hi)/2
        if tail(n,k,p) > .05/15:
            hi = p
        else:
            lo = p
    return lo


def as_csv(rows):
    stream = io.StringIO()
    out = csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    return stream.getvalue()


def stage(g, key):
    folder = HERE/"results"/str(g)/key
    packets = read(folder/"packets.json.gz")
    answers = read(folder/"answers.json.gz")
    meters = read(folder/"meters.json")
    stamp = read(folder/"seal.json")
    for label,obj in (("packets",packets), ("answers",answers), ("meters",meters)):
        require(digest(obj) == stamp[label],"Changed "+label)
    items = [item for batch in meters for item in batch["items"]]
    require(len(packets) == len(answers) == len(items) == stamp["count"] == 640, "Missing submission.")
    costs = dict(campaign=g, stage=key, batches=len(meters), cpu_us=sum(m["cpu_us"] for m in meters),
                 host_us=sum(m["host_us"] for m in meters), peak_kib=max(m["rss_kib"] for m in meters),
                 max_batch_us=max(m["cpu_us"] for m in meters), max_item_us=max(i["cpu_us"] for i in items),
                 unmeasured_ticks=sum(i["cpu_us"] == 0 for i in items), max_bytes=max(i["bytes"] for i in items),
                 max_states=max(a["trace"]["visited"] for a in answers))
    return packets,answers,items,costs


def extract(files,family,project,first,later,position):
    """Take the first committed pair for this family, with no selection by cost or quality."""
    folder = "examples/"+family+"/"
    for prefix,part,answer in (("initial","first",first),("revision","later",later)):
        files[folder+prefix+".json"] = json.dumps(project[part],indent=2,ensure_ascii=False,sort_keys=True)+"\n"
        files[folder+prefix+".csv"] = answer["artifact"]["content"]
    files[folder+"receipts.json"] = json.dumps(dict(index=position,first=first,later=later),
                                                indent=2,ensure_ascii=False,sort_keys=True)+"\n"


def check_attempt(g, commit, files, final):
    roots = HERE/"custody"/str(g)
    data = read(roots/"projects.json.gz")
    vote = read(roots/"VOTES.json")
    audit = read(roots/"AUDIT.json")
    retired = read(roots/"RETIRED.json")
    review_path = HERE/"review"/"evidence"/f"{g}.review.json.gz"
    review = read(review_path)
    require(vote["report"] == sha(review_path.read_bytes()) and
            vote["audit"] == sha((roots/"AUDIT.json").read_bytes()) and
            vote["retired"] == sha((roots/"RETIRED.json").read_bytes()), "Vote binding mismatch.")
    require(vote["generation"] == g == retired["generation"] == audit["generation"] and
            audit["commit"] == retired["commit"] == commit and audit["frames"] == 80, "Wrong candidate.")
    require(review["projects"] == digest(data) == read(HERE/"planning"/f"draw-{g}.json")["projects"],
            "Wrong draw.")
    first, starts, fi, m = stage(g,"first")
    later, ends, li, n = stage(g,"later")
    require(review["first"] == digest(starts) and review["later"] == digest(ends), "Different answers graded.")
    seen = set()
    records = []
    for i,(p,r) in enumerate(zip(data,review["pairs"],strict=True)):
        f = p["family"]
        require(f in tuple("ABCDE") and (r["family"],r["group"]) == (f,p["group"]), "Wrong project.")
        require(first[i] == p["first"] and later[i] == dict(p["first"],**p["later"],previous=starts[i]),
                "Wrong brief or amendment.")
        item = dict(campaign=g, family=f, project=p["group"], index=i, commit=commit)
        for step,requests,answers,charges in [("first",first,starts,fi),("later",later,ends,li)]:
            job,a,c = requests[i],answers[i],charges[i]
            verdict = r[step]
            require(digest(job) == c["request"] == verdict["request"] and
                    digest(a) == c["answer"] == verdict["answer"],"Independent decision misrouted.")
            require(not verdict["passed"] or (a["status"] == "delivered" and all(a["checks"].values())
                    and c["bytes"] <= 65536 and c["cpu_us"] <= 5_000_000 and a["trace"]["visited"] <= 1_000_000),
                    "Invalid accepted project.")
            item.update({step+"_"+k:v for k,v in dict(request=a["request"],answer=c["answer"],
                        status=verdict["reason"],passed=verdict["passed"],states=a["trace"]["visited"],
                        cpu_us=c["cpu_us"],output_bytes=c["bytes"]).items()})
        both_files = starts[i]["artifact"] is not None and ends[i]["artifact"] is not None
        item.update(critical=r["critical"],passed=r["passed"],
                    artifact_changed=(starts[i]["artifact"] != ends[i]["artifact"]) if both_files else "")
        require(item["passed"] == (item["first_passed"] and item["later_passed"] and not item["critical"]),
                "Pair incorrectly counted.")
        if final and f not in seen:
            require(item["passed"], "The first registered example was unsuccessful.")
            extract(files,f,p,starts[i],ends[i],i)
        seen.add(f)
        records.append(item)
    require(len(records) == len({(r["family"],r["project"]) for r in records}) == 640, "Missing project.")
    stats = []
    for f in "ABCDE":
        group = [r for r in records if r["family"] == f]
        k = sum(r["passed"] for r in group)
        critical = sum(r["critical"] for r in group)
        lower = lower_bound(len(group), k)
        approved = lower > .9 and k >= 124 and critical == 0
        decision = review["families"][f]
        require(len(group) == 128 == decision["n"] and decision["successes"] == k
                and decision["passed"] == approved and decision["critical"] == critical and
                abs(decision["lower"]-lower) < 1e-12 and abs(decision["tail"]-tail(128,k,.9)) < 1e-12,
                "Grading decision does not reproduce.")
        stats.append(dict(campaign=g,family=f,attempted=len(group),first=sum(r["first_passed"] for r in group),
                          later=sum(r["later_passed"] for r in group),passed_both=k,critical=critical,
                          lower=lower,tail=decision["tail"],qualified=approved))
    approved = all(s["qualified"] for s in stats)
    require(approved == review["passed"] == vote["review"] == vote["custody"] == audit["custody"],
            "Decision discrepancy.")
    require(final == approved, "The series must stop at the first double approval.")
    return records,stats,[m,n]


def build():
    files, records, stats, meters = {}, [], [], []
    releases = read(HERE/"releases.json")
    for i,r in enumerate(releases,1):
        require(i == r["generation"],"Skipped or repeated attempt.")
        work, tests, consumed = check_attempt(i,r["commit"],files,i == len(releases))
        records.extend(work)
        stats.extend(tests)
        meters.extend(consumed)
    require(len(records) == len({r["first_request"] for r in records}),"Duplicate first request.")
    files["projects.csv"] = as_csv(records)
    files["decisions.csv"] = as_csv(stats)
    files["resources.csv"] = as_csv(meters)
    for g in range(1,len(releases)+1):
        rows = [r for r in records if r["campaign"] == g]
        print("Attempt",g,"complete",sum(r["passed"] for r in rows),"critical",sum(r["critical"] for r in rows),
              "changed",sum(r["artifact_changed"] is True for r in rows),"of",len(rows))
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    for file, expected in build().items():
        path = HERE/file
        if args.write:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(expected.encode())
        require(path.read_bytes() == expected.encode(), "Mismatch in "+file)
