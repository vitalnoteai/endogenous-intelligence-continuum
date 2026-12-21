"""Skills for the EIC local learning loop."""
from contextlib import closing

from pydantic import Field

from ..contracts import Result, Skill
from . import decisions, development, language, pilots, reasoning, series, sources, streams
from .invention import lab, transfer
from .pilots import successors, reassessment
from . import problem, investigation, construct_skill, applied, clinic, adaptation, service_campaign, projects
from .journal import Journal
from . import discovery_skill, repair_skill, finite_skill, translation_skill
from .learning import acquire


class Memory(sources.Project):
    run: str = Field("", max_length=32, description="Leave blank for recent runs or enter an ID for the evidence log.")


def memory(args):
    with closing(Journal(args.project)) as s:
        if args.run:
            record = s.explain(args.run)
            stored = record["result"]
            if stored.get("type")=="composition" and stored.get("mapping"):
                with closing(applied.Ledger(applied.directory(args.project)/"methods.sqlite")) as db:
                    record["active"] = db.get(stored["mapping"],True)["active"]
            if "program" in stored:
                record["formula"] = describe(stored["program"], stored["schema"]["features"])
            if "program" in stored or stored.get("type") in ("reasoning", "stream", "native", "evolution"):
                record["active"] = s.active(stored["scope"]) == stored
            heading = stored.get("target") or stored.get("schema", {}).get("target") or record["metadata"]["kind"]
            return Result(summary=f"{heading} · {len(record['events'])} recorded events.",
                          data=record, sources=[args.run], limitations=["Historical records include withdrawn claims."])
        rows = [dict(row) for row in s.db.db.execute("""
            SELECT e.run,kind,stamp,
                CASE WHEN valid=0 THEN 'withdrawn' WHEN b.run IS NOT NULL THEN 'active'
                     WHEN kind IN ('learn','reason','stream','native','evolution') AND json_extract(body,'$.state')='trial' THEN 'superseded'
                     ELSE json_extract(body,'$.state') END AS state,
                coalesce(json_extract(body,'$.schema.target'), json_extract(body,'$.target')) AS outcome
            FROM episodes e JOIN results USING(run) LEFT JOIN bindings b USING(run)
            ORDER BY seq DESC LIMIT 50""")]
        return Result(summary=f"{len(rows)} recent records in {args.project}.",
                      data=dict(rows=rows, project=args.project))


def describe(program, names):
    def pretty(code):
        parts = []
        for tok in code:
            if type(tok) is int:
                parts.append(names[tok])
            else:
                b, a = parts.pop(), parts.pop()
                parts.append(f"{tok}({a}, {b})" if tok in ("min", "max") else f"({a} {tok} {b})")
        return parts[0]
    parts = [f"{v:.8g} × {pretty(c)}" for v, c in program["terms"]]
    value = " + ".join(parts + [f"{program['bias']:.8g}"]).replace("+ -", "− ")
    for op, edge in program.get("readout", ()):
        value = f"{op}({value}, {edge:.8g})"
    return value


def learn(args):
    schema, points, channel, source = (sources.experiment(args) if isinstance(args, sources.Experiment)
                                       else sources.evidence(args))
    limits = args.model_dump(include={"depth", "budget", "tolerance"})
    with closing(Journal(args.project)) as s:
        report = acquire(s, schema, points, channel, source, limits, args.probes)
    score = report["score"]
    formula = describe(report["program"], schema["features"])
    status = "Retained for local trials" if report["state"] == "trial" else "Held for more evidence"
    summary = f"{status}. {score['matches']} of {score['n']} withheld predictions met the tolerance. "
    summary += f"{schema['target']} ≈ {formula}."
    return Result(summary=summary, data=dict(**report, formula=formula),
                  sources=[*source.get("paths", []), source.get("sha256", report["run"])],
                  limitations=["Bounded, observational fit on this sample only. Coefficients shown rounded.",
                               "The worker received numeric examples without column names or hidden outcomes.",
                               "Only a later disjoint evaluation can qualify a replacement."])


SKILLS = [
    *series.SKILLS,
    *language.SKILLS,
    *reasoning.SKILLS,
    *streams.SKILLS,
    Skill("eic.develop", "Autonomous practice", "Learn and test procedures across 30 recorded domains, "
          "then use them to review search methods during fresh simulator trials.",
          ["Invent", "Discover", "Automate"], development.Practice, development.practice, persistent=True),
    Skill("eic.experiment", "Run a learning experiment", "Let EIC choose measurements in a repository simulator, "
          "construct a method and test it against withheld measurements. Saves locally.",
          ["Invent", "Discover"], sources.Experiment, learn, persistent=True),
    Skill("eic.learn", "Learn from observations", "Construct and test an executable numeric model from a CSV. "
          "Evidence and methods persist locally.", ["Invent", "Analyze"], sources.Evidence, learn, persistent=True),
    Skill("eic.forecast", "Apply a learned method", "Predict and compare feasible combinations of changes. "
          "Records the forecast for later review.", ["Invent", "Analyze", "Validate"],
          decisions.Forecast, decisions.forecast, persistent=True),
    Skill("eic.outcome", "Check a later outcome", "Compare an observation with a forecast. A miss withdraws "
          "the method and proposes a replacement.", ["Validate", "Invent"], decisions.Outcome,
          decisions.outcome, persistent=True),
    Skill("eic.revise", "Correct or withdraw evidence", "Withdraw a learning run and dependent results. "
          "A correction triggers a fresh search.", ["Validate", "Invent"], decisions.Revision,
          decisions.revise, persistent=True),
    Skill("eic.memory", "Project memory", "Inspect stored evidence, active procedures and retired findings.",
          ["Discover", "Invent", "Validate"], Memory, memory, persistent=True, read_only=True),
    Skill("eic.station", "Check a field station", "Compare hourly demand, energy margin and power limits.",
          ["Analyze", "Validate"], sources.Station, sources.station),
    *transfer.SKILLS,
    *lab.SKILLS,
    *pilots.SKILLS,
    *successors.SKILLS,
    *reassessment.SKILLS,
    *problem.SKILLS,
    *investigation.SKILLS,
    *construct_skill.SKILLS,
    *applied.SKILLS,
    *clinic.SKILLS,
    *adaptation.SKILLS,
    *service_campaign.SKILLS,
    *projects.SKILLS,
    *discovery_skill.SKILLS,
    *repair_skill.SKILLS,
    *finite_skill.SKILLS,
    *translation_skill.SKILLS,
]
