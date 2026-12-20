"""Read-only witness of the retired P1 exam and its two named public controls."""
import argparse
import importlib.util
import json
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("public_witness", HERE / "public_witness.py")
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
check = review.check


def grouped(evidence):
    rows = evidence["result"]["records"]
    outcomes = {}
    for domain, margin in review.MARGINS.items():
        block = {"margin": margin}
        subset = [x for x in rows if x["domain"] == domain and x["variant"] in ("base", "tighter", "measured")]
        for i, arm in enumerate(review.ARMS[:2]):
            pairs = []
            for group in range(12):
                g = [x["score"]["assessments"] for x in subset if x["cohort"] == group]
                check(len(g) == 3, "missing member of group")
                values = [a[i]["value"] - a[2]["value"] for a in g
                          if a[i]["verdict"] == a[2]["verdict"] == "valid"]
                pairs.append(round(statistics.mean(values), 6) if len(values) == 3 else None)
            known = [p for p in pairs if p is not None]
            mean = round(statistics.mean(known), 6) if len(known) == 12 else None
            block[arm] = dict(groups=pairs, high=max(known, default=None), low=min(known, default=None), mean=mean)
        outcomes[domain] = block
    for arm in review.ARMS[:2]:
        eligible = all(d[arm]["mean"] is not None and d[arm]["mean"] >= 0 for d in outcomes.values())
        for block in outcomes.values():
            block[arm]["meets_margin"] = eligible and block[arm]["mean"] >= block["margin"]
    check(outcomes == evidence["effects"], "difference in case pairing or comparison verdicts")
    return outcomes


def assess(exam, public, grader):
    report = review.compare(public, grader)
    ref, _ = grader.read(public / "public1.json.gz")
    receipt, file_digest = grader.read(exam / "exam.json.gz")
    evidence = receipt["evidence"]
    grades = grader.regrade(evidence, 12)
    check(grades == evidence["independent"], "independent assessment mismatch")
    journal = (exam / "exam.jsonl").read_bytes()
    j = [json.loads(row, object_pairs_hook=grader.unique) for row in journal.splitlines()]
    check(j == receipt["events"] and j[0]["split"] == "exam", "journal does not match receipt")
    check(j[0]["trial"] not in [r["trial"] for r in report["runs"]], "reused public trial ID")
    check(j[0]["frozen"] == report["receipt_freeze_sha256"], "different freeze")
    check(j[5]["policies"] == ref["events"][5]["policies"] and j[5]["training"] == ref["events"][5]["training"]
          and evidence["training"] == ref["evidence"]["training"], "different learning record")
    account = review.audit(evidence, j)
    rows = evidence["result"]["records"]
    public_seen = {grader.workload(r["task"]) for r in ref["evidence"]["result"]["records"]}
    check(not any(grader.workload(r["task"]) in public_seen for r in rows), "repeated public observation")
    missed = []
    changed = {}
    for domain in review.MARGINS:
        changed[domain] = 0
        for cohort in range(12):
            g = {r["variant"]: r for r in rows if r["domain"] == domain and r["cohort"] == cohort}
            a, b = [g[k]["score"]["reference"] for k in ("base", "tighter")]
            if b["feasible"] < a["feasible"] or b["optimum"] > a["optimum"]:
                changed[domain] += 1
            for variant in ("base", "tighter", "measured"):
                r = g[variant]
                for i, arm in enumerate(review.ARMS):
                    if r["pair"][i]["status"] == "unresolved":
                        missed.append(dict(domain=domain, cohort=cohort, variant=variant, method=arm,
                                           declared_visits=r["pair"][i]["visits"],
                                           reference=r["score"]["reference"]))
    minimum = min(r["score"]["reference"]["feasible"] for r in rows if r["variant"] in grader.PLANNED)
    check(minimum >= 4 and all(n == 12 for n in changed.values()), "registered task difficulty mismatch")
    contrasts = grouped(evidence)
    check(len(missed) == 6 and all(m["method"] == "default" and m["declared_visits"] == 48
                                  for m in missed), "changed unresolved set")
    check(not any(d[k]["meets_margin"] for d in contrasts.values() for k in review.ARMS[:2]),
          "unexpected favorable comparison")
    return {
        "scope": "Internal AI review after retirement of P1 exam 02. No human certification.",
        "revision_supplied_by_builder": "59d7516",
        "grader_sha256": review.GRADER,
        "receipt_freeze_sha256": j[0]["frozen"],
        "exam_file_sha256": file_digest,
        "journal_sha256": review.sha(journal),
        "trial": j[0]["trial"],
        "events": len(j),
        "event_task_commitment": j[6]["commitment"],
        "exam_evidence_sha256": review.digest(evidence),
        "public_evidence_sha256": report["evidence_sha256"],
        "agreement": True,
        "external_qualified": False,
        "full_service": grades["full_service"],
        "independent_grades": grades,
        "unresolved": missed,
        "group_contrasts": contrasts,
        "accounting": account,
        "groups_with_fewer_feasible_plans_or_higher_optimum": changed,
        "lowest_feasible_count_among_solvable_tasks": minimum,
        "findings": [
            "The independent regrade, task and grade sequence, sealed submission links, output digests and reported meters were consistent. No measured invocation exceeded its registered limit.",
            "Both learned methods completed all 108 feasible plans. Original order left six tasks unresolved across five groups. Every arm correctly requested 36 measurements and proved 36 workloads impossible.",
            "Missing pairs invalidate primary comparisons on rail and manufacturing. The water gain cannot override the original method's incomplete service.",
            "Against the single rule, the conditional rule lost 0.511111 late min/train on rail. Its 0.116667 late min/part manufacturing gain fell below the 0.20 margin. No descriptive comparison qualifies.",
            "The exam and public control receipts show the same policies, training records and frozen digest. No identical public observation was found after removing job identifiers and job-list ordering."
        ],
        "limits": report["limits"][:3] + [
            "The exam file and journal expose a task commitment. Reconciliation with the raw private-input file digest requires the custodian's separate record.",
            "Exact workload comparison cannot establish complete lineage independence. These synthetic evaluations cannot establish operational value."
        ]
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("retired_exam", type=Path)
    p.add_argument("public_controls", type=Path)
    p.add_argument("--grader", type=Path, default=HERE / "regrade.py")
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    report = assess(args.retired_exam, args.public_controls, review.load_grader(args.grader))
    text = json.dumps(report, sort_keys=True, indent=2) + "\n"
    if args.out:
        args.out.write_bytes(text.encode("ascii"))
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
