"""Reproduce the grading review of the retired second P1 draw. No candidate execution."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("p1_public_review", HERE / "public_witness.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
check = v.check
EXAM = "76cc70f14864e46b9074646a1225ba9ac746cb57077c3ba17705af55656f57dd"


def binding(rows, journal, grader):
    """Recover the precommitted sequence, including the permitted measurements."""
    follow = {(r["domain"], r["cohort"]): r["task"] for r in rows if r["variant"] == "measured"}
    payload = []
    for r in rows[:144]:
        d, c, task, variant = r["domain"], r["cohort"], r["task"], r["variant"]
        field = grader.SERVICES[d][2]
        measurement = None
        if variant == "missing":
            measurement = {"field": field, "value": follow[d, c][field]}
        payload.append(dict(domain=d, group=c, task=task, variant=variant, measurement=measurement))
    canonical = v.digest(payload)
    raw = v.sha((grader.canonical(payload) + "\n").encode("ascii"))
    check(canonical == journal[6]["commitment"], "journal commitment mismatch")
    check(raw == v.FRESH, "registered draw mismatch")
    return {"reconstructed_sha256": raw, "task_commitment": canonical,
            "measurement_count": len(follow), "initial_count": len(payload)}


def task_checks(rows, controls, previous, grader):
    normalized = {grader.workload(r["task"]) for r in rows}
    for trial in (controls, previous):
        seen = {grader.workload(r["task"]) for r in trial["evidence"]["result"]["records"]}
        check(normalized.isdisjoint(seen), "duplicate observations across draws")
    refs = {(r["domain"], r["cohort"], r["variant"]): r["score"]["reference"] for r in rows}
    changed, minima = {}, {}
    for d in grader.SERVICES:
        changed[d] = 0
        for group in range(12):
            a, b = refs[d, group, "base"], refs[d, group, "tighter"]
            if b["feasible"] < a["feasible"] or b["optimum"] > a["optimum"]:
                changed[d] += 1
        minima[d] = min(ref["feasible"] for (domain, _, variant), ref in refs.items()
                        if domain == d and variant in grader.PLANNED)
        check(changed[d] == 12 and minima[d] >= 4, "insufficient registered variation or feasibility")
    return {"materially_tighter_groups": changed, "minimum_feasible_orders": minima,
            "normalized_public_overlaps": 0, "normalized_prior_exam_overlaps": 0}


def supporting_checks(repo):
    """Check the separate examiner's existing receipts without rerunning fault probes."""
    records = json.loads(v.source(repo, "verification/p1/after.json"))
    for path, checksum in records["sources"].items():
        check(v.sha(v.source(repo, path)) == checksum, "control version mismatch")
    check(v.sha(v.source(repo, "verification/p1/pilot_boundary_probes.py")) == records["probe_sha256"],
          "probe file differs")
    tests = records["tests"]
    check(len(tests) == 76 and all(t["passed"] is True for t in tests), "reported fault-test failure")
    containment = json.loads(v.source(repo, "verification/p1/containment.json"))
    results = {m["action"]: m["status"] for m in containment}
    check(results == dict(positive="ok", isolation="ok", crash="crash", timeout="timeout", oversize="oversize"),
          "containment control failure")
    limits = next(m for m in containment if m["action"] == "isolation")["controls"]
    check(len(limits) == 8 and all(flag is True for flag in limits.values()), "isolation control failed")
    return {"reviewed_separate_fault_checks": len(tests), "recorded_containment": results,
            "recorded_isolation": limits, "rerun_by_grading_reviewer": False}


def review(folder, public_dir, repo, grader):
    public = v.compare(public_dir, grader, repo)
    ref, _ = grader.read(public_dir / "public1.json.gz")
    data, blob = grader.read(folder / "exam.json.gz")
    check(blob == EXAM, "expected the specific retired receipt")
    journal = (folder / "exam.jsonl").read_bytes()
    j = [json.loads(line, object_pairs_hook=grader.unique) for line in journal.splitlines()]
    check(j == data["events"] and j[0]["split"] == "exam", "exam journal mismatch")
    check(j[0]["trial"] not in [r["trial"] for r in public["runs"]], "trial ID reused")
    check(j[0]["frozen"] == public["receipt_freeze_sha256"], "different source freeze")
    evidence = data["evidence"]
    check(evidence["training"] == ref["evidence"]["training"] and j[5]["policies"] == ref["events"][5]["policies"]
          and j[5]["training"] == ref["events"][5]["training"], "different learning record")
    grades = grader.regrade(evidence, expected_groups=12)
    check(grades == evidence["independent"] and grades["full_service"], "grade mismatch or incomplete service")
    accounting = v.audit(evidence, j)
    effects = v.effects(evidence)
    prior = json.loads(gzip.decompress(v.source(repo, "verification/p1/receipts/exam.json.gz")))
    old_grades = grader.regrade(prior, expected_groups=12)
    check(not old_grades["full_service"] and old_grades["totals"]["default"]["unresolved"] == 6,
          "prior negative result differs")
    rows = evidence["result"]["records"]
    recovered = binding(rows, j, grader)
    variation = task_checks(rows, ref, prior, grader)
    controls = supporting_checks(repo)
    return {
        "decision": "PASS",
        "veto": False,
        "reviewer": "Owner-designated AI grading reviewer working separately from the builder",
        "scope": "P1 evaluation infrastructure for the three five-step synthetic service-1 pilots",
        "revision": v.REVISION,
        "shared_infrastructure": True,
        "human_or_institutional_certification": False,
        "policy_promotion": False,
        "decision_basis": [
            "All 16 frozen file digests match the named revision. Both public controls reproduced identical evidence on the registered workload.",
            "The initial tasks and follow-up measurements reconstruct the exact precommitted file, including its final newline. They also reproduce the canonical journal commitment.",
            "The frozen independent grader recovered every submission, trace, feasibility count, exhaustive optimum, request, certificate and summary on the second draw.",
            "Every method completed the full service. The recorded search budgets, training accounting and measured invocation limits agree with the protocol.",
            "This grading decision is limited to P1. The earlier original-order failure remains in the record. Neither a third draw nor deployment follows from this decision."
        ],
        "performance": [
            "The conditional rule met each descriptive margin against original order on this draw.",
            "Both learned methods matched the optimum 60 times. The conditional rule had worse mean costs on rail and manufacturing than the single rule. The no-harm condition rules out a favorable comparison against the single rule."
        ],
        "limits": [
            "The AI reviewers used separate working areas and shared computing infrastructure. This decision establishes neither third-party custody nor operational validity.",
            "Meters and the separate containment controls support the observed limits. They do not prove the child address-space setting or distinct container identities on every invocation.",
            "Search receipts agree with submitted visits. They cannot exclude unrecorded work. The supporting fault and isolation receipts were checked without repeating those probes.",
            "The duplicate check removes job identifiers and job ordering. It cannot establish independence of underlying mechanisms or generalization outside these synthetic families."
        ],
        "public": {"decision": public["public_controls"], "evidence_sha256": public["evidence_sha256"],
                   "report_sha256": v.sha((json.dumps(public, sort_keys=True, indent=2) + "\n").encode("ascii")),
                   "file_hashes": [r["file_sha256"] for r in public["runs"]]},
        "source_freeze": public["source_freeze"],
        "prior_original_unresolved": old_grades["totals"]["default"]["unresolved"],
        "independent_grader_sha256": v.GRADER,
        "second_draw": {"file_sha256": blob, "journal_sha256": v.sha(journal), "trial": j[0]["trial"],
                        "evidence_sha256": v.digest(evidence), "commitments": recovered,
                        "workload_checks": variation, "meters": accounting, "grades": grades,
                        "group_contrasts": effects},
        "supporting_controls": controls
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("retired_exam", type=Path)
    p.add_argument("public_controls", type=Path)
    p.add_argument("--repo", type=Path, required=True, help="Git repository with the frozen revision")
    p.add_argument("--grader", type=Path, default=HERE / "regrade.py")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    result = review(args.retired_exam, args.public_controls, args.repo, v.load_grader(args.grader))
    text = json.dumps(result, sort_keys=True, indent=2) + "\n"
    if args.out:
        args.out.write_bytes(text.encode("ascii"))
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
