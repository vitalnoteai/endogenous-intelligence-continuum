"""Two independent acquisition episodes with a metered probe channel and a frozen final audit."""
from collections import Counter
from contextlib import closing
import gzip
import json
import re

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import need, digest
from ...research import _read
from .. import control
from ..decisions import ID
from ..journal import Journal
from ..sources import Project, parse_object
from . import FINGERPRINT, frozen, meaning, policy
from .learner import apply_model, examples, fit
from .reference_interpreter import predict as reference
from .terms import PROGRAMS, context

SOURCE = "07_Workspace/verification/examiners/development.json.gz"


class Research(Project):
    examples: str = Field("", max_length=1200000, json_schema_extra={"accept": ".json"},
                          description="Leave blank for 1,000 public cases. Or supply a JSON object with rows of case and target.")
    probes: int = Field(4, ge=0, le=8, description="Additional observations EIC may request.")
    price: float = Field(.01, ge=0, le=1, description="Minimum expected reduction in error fraction per observation.")
    width: int = Field(8, ge=2, le=24, description="Procedure slots for each learner on each new task.")


class TryMethod(Project):
    method: str = Field("", max_length=32, description="Leave blank for the frozen candidate or enter a research run ID.")
    case: str = Field(max_length=32000, json_schema_extra={"accept": ".json"},
                      description="Supply query and 4–128 chronological [symbol, setting, size] rows under events.")


def split(rows):
    # Group by the observable history. Symbol renaming and input reordering cannot move a case.
    need(type(rows) is list and 160 <= len(rows) <= 1200, "Supply 160 to 1,200 labeled cases.")
    known = {}
    for r in rows:
        need(type(r) is dict and set(r) == {"case", "target"}, "Training takes a case and target only.")
        symbols, history = context(r["case"])
        need(len(symbols) >= 2 and r["target"] in symbols, "Expected an observed target and alternatives.")
        key = digest([history.rows, history.q])
        need(key not in known, "Repeated or relabeled case.")
        known[key] = r
    ordered = [known[k] for k in sorted(known)]
    n = len(rows)
    return (ordered[:n*3//10], ordered[n*3//10:n*4//10], ordered[n*4//10:n//2],
            ordered[n//2:n*8//10], ordered[n*8//10:])


def question(rows):
    """Look for collisions under a lossy frequency representation, without seeing the audit."""
    seen = {}
    for row in rows:
        labels, h = context(row["case"])
        counts = Counter(r[0] for r in h.rows)
        signature = tuple(counts[i] for i in range(len(labels)))
        answer = labels.index(row["target"])
        if signature in seen and seen[signature][0] != answer:
            return dict(type="BCSO:0118", projection="counts in order of first appearance",
                        values=list(signature), evidence=[seen[signature][1], digest(row)],
                        discrepancy="Identical counts led to different observed labels.",
                        question="Which measured distinction can reduce the forecast errors left by these counts?")
        seen[signature] = (answer, digest(row))
    return dict(type="BCSO:0118", evidence=[], question="Can a conditional procedure improve on a fixed expression?")


def forecast_cases(model, cases):
    return [apply_model(model, case)["output"] for case in cases]


def study(journal, rows, args):
    profile = meaning.load()
    meaning.require_edge(profile, "BCSO:0115", "BCSOR:118", "BCSO:0114")
    meaning.require_edge(profile, "BCSO:0842", "BCSOR:101", "BCSO:0114")
    train, pool, tune, support, audit = split(rows)
    source = digest(rows)
    intent = dict(source=source, profile=profile["fingerprint"], width=args.width,
                  probes=args.probes, price=args.price, partitions=list(map(len, (train, pool, tune, support, audit))))
    journal.begin("invention", **intent)
    gap = question(train)
    journal.event("research-question", **gap)
    sample = examples(train)
    committee, growth = fit(sample, range(len(train)), count=7)
    questions = policy.probe(committee, [r["case"] for r in pool], lambda i: pool[i]["target"],
                             lambda **event: journal.event("probe-predictions", **event),
                             args.probes, args.price)
    additions = [pool[q["index"]] for q in questions if q["outcome"] is not None]
    fit_rows = train + additions
    development = examples(fit_rows + tune)
    proposal = policy.invent(development, list(range(len(fit_rows))),
                             list(range(len(fit_rows), len(fit_rows)+len(tune))), args.width)
    journal.event("rule-frozen", expression=proposal["rule"], decisions=digest(proposal))
    # Empty task memory. No development trees, shortlists or previous case targets cross this boundary.
    fresh = examples(support)
    group = list(range(len(support)))
    models, methods, traces = {}, {}, {}
    for name, rule in (("parent", "correct"), ("child", proposal["rule"])):
        model, trace, order = policy.acquire(fresh, group, rule, args.width)
        models[name] = model
        methods[name] = [list(PROGRAMS[j]) for j in order]
        traces[name] = trace
    programs = dict(models, memory=committee, primitive=dict(trees=[dict(use=methods["child"][0])]))
    # Test actual probe outcomes against a price-blind, fixed order using the same number of observations.
    if additions:
        for name, observed in (("active", additions), ("fixed", pool[:len(additions)])):
            data = examples(train + observed)
            programs[name], _ = fit(data, range(len(train)+len(observed)), count=7)
    cases = [r["case"] for r in audit]
    sealed = digest([intent, cases, programs])
    journal.event("models-frozen", seal=sealed)
    forecasts = {name: forecast_cases(model, cases) for name, model in programs.items()}
    proof = digest([sealed, forecasts])
    journal.event("audit-forecasts", seal=proof)
    for name, model in programs.items():
        need(forecasts[name] == [reference(model, case) for case in cases],
             "Prediction disagrees with the examiner's interpreter.")
    actual = [r["target"] for r in audit]
    results = {name: sum(a == b for a, b in zip(values, actual, strict=True))
               for name, values in forecasts.items()}
    results["n"] = len(audit)
    # Remove and restore the change from the same support evidence. No validation examples are added.
    restored, _, _ = policy.acquire(fresh, group, proposal["rule"], args.width)
    removed, _, _ = policy.acquire(fresh, group, "correct", args.width)
    stable = (digest([intent, cases, programs]) == sealed and digest([sealed, forecasts]) == proof
              and restored == models["child"] and removed == models["parent"]
              and forecast_cases(restored, cases) == forecasts["child"]
              and forecast_cases(removed, cases) == forecasts["parent"])
    verdict = meaning.assessment(profile, sealed=stable, same_version=meaning.load() == profile,
                                 changed=proposal["rule"] != "correct", results=results)
    need(stable and verdict["P014"] == "supported", "Version or replay mismatch.")
    control.checkpoint("Writing the research record")
    journal.event("audit-results", results=results, decision=verdict)
    report = dict(type="invention", target="Learn how to search", state="measured", protocol=intent,
                  source=source, question=gap, probes=questions, ontology=profile, proposal=proposal,
                  controls=methods, growth=traces, hypotheses=len(growth), results=results, verdict=verdict,
                  model=models["child"], seal=proof, forecasts=forecasts, observations=actual,
                  library_size=len(PROGRAMS), examples=rows if args.examples else None)
    with journal.commit(report):
        pass
    return report


def research(args):
    rows = (parse_object(args.examples).get("rows") if args.examples else
            json.loads(gzip.decompress(_read(SOURCE))))
    with closing(Journal(args.project)) as journal:
        report = study(journal, rows, args)
    result = report["results"]
    return Result(summary=f"After resetting task memory, the proposed rule scored {result['child']} of "
                  f"{result['n']}. The parent scored {result['parent']}. {len(report['probes'])} probes requested.",
                  data=report, sources=[report["source"], report["ontology"]["fingerprint"]],
                  limitations=["Development experiment with a bounded language. Same-distribution tasks may be related.",
                               "No independent promotion. Equal shortlist width does not establish equal total cost."])


def apply(args):
    case = parse_object(args.case)
    with closing(Journal(args.project)) as journal:
        if args.method:
            need(re.fullmatch(ID, args.method), "Supply a research run ID.")
            meta, report = journal.record(args.method)
            need(meta["kind"] == "invention" and report["ontology"] == meaning.load(),
                 "Select a research run with current bindings.")
            model = report["model"]
        else:
            model = frozen()
        result = apply_model(model, case, detail=True)
        need(reference(model, case) == result["output"], "The two interpreters disagree.")
        result.update(type="procedure", target="Test one history", inputs=case, method=args.method)
        journal.begin("procedure", method=args.method or FINGERPRINT)
        with journal.commit(result, [args.method] if args.method else []):
            pass
    summary = result.get("reason") or ("Predicted " + result["output"] + (" by recency tie-break." if result["tied"] else "."))
    return Result(summary=summary, data=result, sources=[args.method or FINGERPRINT],
                  limitations=["Experimental local forecast. Votes are not calibrated probabilities."])


SKILLS = [
    Skill("eic.invent", "Learn how to search", "Generate conditional procedures, choose measurements and "
          "test a change to the learning rule after resetting task memory.", ["Invent", "Discover"],
          Research, research, persistent=True),
    Skill("eic.try_method", "Test one history", "Trace a research procedure on a new anonymous history.",
          ["Invent", "Analyze"], TryMethod, apply, persistent=True),
]
