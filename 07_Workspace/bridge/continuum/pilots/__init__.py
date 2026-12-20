"""Run a public service rehearsal with a frozen rule, accounting and a separate verifier."""
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from pydantic import Field
import pilot_contract

from ...contracts import Result, Skill
from ...kit.engine import digest, need
from .. import control
from ..journal import Journal
from ..sources import Project
from . import problems

HERE = Path(__file__).resolve().parent
WORKER = HERE / "worker.py"
JUDGE = HERE.parents[2] / "verification" / "pilots" / "judge.py"
LIMIT = 48
MAX_BYTES = 4_000_000


class Pilots(Project):
    cohorts: int = Field(4, ge=1, le=12, description="Fresh workload groups per service, each with four conditions.")


def call(path, body, meter):
    """Fixed local programs only. This process split does not sandbox untrusted software."""
    need(path in (WORKER, JUDGE), "Unregistered pilot program.")
    raw = json.dumps(body, separators=(",", ":"), allow_nan=False).encode()
    need(len(raw) <= MAX_BYTES, "Pilot request too large.")
    stamp = monotonic()
    account = dict(program=path.name, input_bytes=len(raw), outcome="failed")
    meter.append(account)
    try:
        env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
        with TemporaryDirectory() as folder:
            child = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", str(path)], cwd=folder,
                                   env=env, input=raw, capture_output=True, timeout=40,
                                   creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        account.update(output_bytes=len(child.stdout), code=child.returncode)
        need(child.returncode == 0, f"{path.name} rejected the pilot batch.")
        need(len(child.stdout) <= MAX_BYTES, "Oversized pilot response.")
        report = pilot_contract.loads(child.stdout)
        if path == JUDGE:
            from verification.pilots.judge import check
            need(digest(report) == digest(check(body)), "Grading response changed in transit.")
        else:
            from .worker import main
            need(digest(report) == digest(main(body)), "Candidate response changed in transit.")
        account["outcome"] = "returned"
        return report
    except subprocess.TimeoutExpired as exc:
        account["outcome"] = "timeout"
        raise ValueError("Pilot program timed out.") from exc
    finally:
        account["elapsed_ms"] = round(1000*(monotonic()-stamp))


def summarize(records):
    summaries = {}
    for d, (_, unit, _) in problems.PROFILES.items():
        rows = [r["score"] for r in records if r["domain"] == d]
        pairs = [r["assessments"] for r in rows]
        common = [(x["cost"], y["cost"]) for x, _, y in pairs if x["verdict"] == y["verdict"] == "valid"]
        versus = [(x["cost"], y["cost"]) for _, x, y in pairs if x["verdict"] == y["verdict"] == "valid"]
        summaries[d] = dict(unit=unit, paired=len(common), better=sum(b < a for a, b in common),
                            worse=sum(b > a for a, b in common), tied=sum(a == b for a, b in common),
                            global_paired=len(versus), global_wins=sum(b < a for a, b in versus),
                            global_losses=sum(b > a for a, b in versus))
        for i, arm in enumerate(("default", "global", "learned")):
            valid = [p[i] for p in pairs if p[i]["verdict"] == "valid"]
            summaries[d][arm] = dict(plans=len(valid), optimal=sum(v["optimal"] for v in valid),
                                     mean=round(sum(v["value"] for v in valid)/len(valid), 4) if valid else None,
                                     requests=sum(p[i]["verdict"] == "request" for p in pairs),
                                     proved=sum(p[i]["verdict"] == "proved" for p in pairs),
                                     unresolved=sum(p[i]["verdict"] == "unresolved" for p in pairs))
    return summaries


def campaign(journal, seed, cohorts):
    stamps = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
              (WORKER, JUDGE, HERE / "problems.py", Path(pilot_contract.__file__))}
    journal.begin("pilots", cohorts=cohorts, instrument=stamps, commitment=digest(seed), limit=LIMIT)
    meter, records = [], []
    report = dict(type="pilots", state="incomplete", target="Service pilot rehearsal", seed=seed,
                  version=problems.VERSION, cohorts=cohorts, limit=LIMIT, instrument=stamps, meter=meter,
                  records=records, complete=False)
    try:
        control.checkpoint("Learning a service search rule")
        train = problems.training(seed)
        need(len({digest(t) for t in train}) == len(train), "Repeated development observation.")
        learned = call(WORKER, dict(mode="train", tasks=train, budget=LIMIT), meter)
        frozen = digest(learned)
        report.update(training=learned, source=digest(train), policy=frozen)
        journal.event("policy-frozen", training=digest(train), policy=frozen, rule=learned["rule"],
                      conditional=learned["conditional"])
        inputs = [(i, *row) for i in range(cohorts) for row in problems.exam(f"{seed}/{i}")]
        seen = {digest(t) for t in train}
        for stage in ("initial", "measured"):
            control.checkpoint("Scoring the " + stage + " pilot submissions")
            tasks = [t for _, _, _, t, _ in inputs]
            for task in tasks:
                key = digest(task)
                need(key not in seen, "Repeated pilot observation.")
                seen.add(key)
            proposals = call(WORKER, dict(mode="apply", rule=learned["rule"], conditional=learned["conditional"],
                                          tasks=tasks, budget=LIMIT), meter)
            seal = digest([frozen, tasks, proposals])
            journal.event("service-submissions", stage=stage, seal=seal, count=len(tasks))
            scores = call(JUDGE, dict(tasks=tasks, submissions=proposals, budget=LIMIT), meter)
            need(seal == digest([frozen, tasks, proposals]) and frozen == digest(learned), "Changed pilot method.")
            journal.event("service-scores", stage=stage, result=digest(scores))
            followup = []
            for (i, d, variant, t, sensor), pair, score in zip(inputs, proposals, scores, strict=True):
                records.append(dict(cohort=i, domain=d, variant=variant, task=t, pair=pair, score=score))
                if sensor:
                    name, value = sensor
                    need(all(a["verdict"] == "request" and a["field"] == name for a in score["assessments"]),
                         "Measurement access denied.")
                    followup.append((i, d, "measured", dict(t, **{name: value}), None))
            inputs = followup
        report.update(complete=True, state="measured", summary=summarize(records))
    except (OSError, ValueError) as exc:
        report.update(error=str(exc), state="stopped" if isinstance(exc, control.Stopped) else "incomplete")
        journal.event("pilot-failure", reason=report["error"])
    with journal.commit(report):
        journal.claim("public-service-"+problems.VERSION, [seed])
    return report


def run(args):
    with closing(Journal(args.project)) as journal:
        data = campaign(journal, secrets.token_hex(16), args.cohorts)
    summary = data.get("error")
    if data["complete"]:
        rows = data["summary"].values()
        summary = (f"Across {len(rows)} simulated services the learned rule improved "
                   f"{sum(r['better'] for r in rows)} of {sum(r['paired'] for r in rows)} paired plans, "
                   f"lost {sum(r['worse'] for r in rows)} and left "
                   f"{sum(r['learned']['unresolved'] for r in rows)} attempts unresolved.")
    return Result(summary=summary, data=data, sources=list(data["instrument"].values()),
                  limitations=["Public synthetic rehearsal with separate local programs. No external qualification.",
                               "Five-step service models only. Each arm gets 48 transition checks per plan."])


SKILLS = [Skill("eic.pilots", "Test service plans", "Learn one search rule and check rail, water and "
                "manufacturing plans against complete enumeration.", ["Invent", "Validate"], Pilots, run, persistent=True)]
