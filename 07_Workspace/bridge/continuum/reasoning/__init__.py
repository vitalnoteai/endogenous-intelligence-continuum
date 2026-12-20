"""Skills for learning reusable procedures and inspecting their predictions."""
from contextlib import closing

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import digest, need
from ..decisions import ID
from ..journal import Journal
from ..sources import Project, parse_object
from .collection import comparison, example
from .engine import study_project, version
from .evidence import Study, receipts
from .execution import Scene, expression


class Reason(Project):
    examples: str = Field("", max_length=240000, json_schema_extra={"accept": ".json"},
                          title="Optional teaching examples",
                          description="Leave blank for all 30 recorded domains. For a new task, supply JSON with "
                                      "fields, relations, goals and labeled examples from at least eight groups.")


class Infer(Project):
    method: str = Field(pattern=ID, description="Active reasoning study ID in this project.")
    domain: str = Field("", max_length=3, description="For a recorded replay, use D01 through D30.")
    meter: str = Field("", max_length=160, description="Optional recorded meter to inspect. Blank shows all.")
    case: str = Field("", max_length=32000, json_schema_extra={"accept": ".json"},
                      description="For a new case, leave domain and meter empty. Supply an unlabeled graph or "
                                  "an array of comparisons under measures.")


def reason(args):
    with closing(Journal(args.project)) as s:
        report, recalled = study_project(s, args.examples)
    score = report["score"]
    title = "Reopened the existing study" if recalled else "Completed four grouped tests"
    verdict = "Available for local trials." if report["state"] == "trial" else "Held for further evidence."
    limits = ["Each check compares an entire predicted set with a recorded set. Checks can be correlated.",
              "Search is limited to the supplied facts, set operations, conditions and graph traversals."]
    if report["domains"]:
        limits.append("Uses archived pairs and static dependency graphs. No simulator or intervention was run.")
    else:
        limits.append("Group independence and the correctness of supplied labels depend on the evidence provider.")
    return Result(summary=f"{title} for {report['target']}. The first attempt matched {score['initial_matches']} "
                          f"of {score['n']} withheld sets. After checking development errors, "
                          f"{score['matches']} matched. {verdict}", data=report,
                  sources=list(report["sources"]) or [report["corpus_hash"]], limitations=limits)


def apply_set(study, row, code, explain=True):
    scene, answers = Scene(row.scene), {}
    for goal, graph in zip(study.goals, code, strict=True):
        procedure = expression(graph, study)
        trace = [] if explain else None
        values = sorted(scene.run(graph, row.start, trace))
        answers[goal] = dict(count=len(values), members=values, expression=procedure, trace=trace)
    return answers


def replay(report, args):
    studies, catalog, sources = receipts()
    need(sources == report["sources"], "Panel sources changed. Re-evaluate before use.")
    need(args.domain in catalog, "Choose a domain from D01 through D30.")
    d = args.domain
    selected = catalog[d]
    fold = report["folds"][report["split"][selected["kernel"]]]
    pair = next(r for r in studies["outcomes"].rows if r.domain == d)
    comparison_sets = apply_set(studies["outcomes"], pair, fold["code"]["outcomes"])
    measures = []
    for i, m in enumerate(pair.detail["measures"]):
        labels = [k for k, v in comparison_sets.items() if k != "tradeoff" and i in v["members"]]
        measures.append(dict(**m, finding=", ".join(labels)))
    meters = []
    for row in studies["lineage"].rows:
        if row.domain != d or args.meter and args.meter != row.key:
            continue
        result = apply_set(studies["lineage"], row, fold["code"]["lineage"], not meters)
        preview = []
        for i in result["first definitions"]["members"][:12]:
            node = row.detail["nodes"][i]
            preview.append(dict(index=i, kind=node[1], span=node[2], token_hash=node[3]))
        for value in result.values():
            ids = value.pop("members")
            value.update(sha256=digest(ids), preview=ids[:12])
        meters.append(dict(meter=row.key, reference=row.detail["reference"], probe=row.detail["probe"],
                           unit=row.detail["unit"], terminals=row.start, definitions=preview, results=result))
    need(meters, "Unknown meter. Leave the meter empty to see all choices.")
    return dict(domain=d, target=selected["name"], fold=fold["number"], measures=measures, meters=meters,
                results=comparison_sets, tradeoff=bool(comparison_sets["tradeoff"]["members"]),
                state="replay", source=selected)


def infer_new(report, raw):
    key = "outcomes" if report["domains"] else "custom"
    study = Study(**report["schemas"][key], rows=[])
    data = parse_object(raw)
    row = comparison(data) if key == "outcomes" else example(data, study)
    labels = ([m["endpoint"] for m in row.detail["measures"]] if key == "outcomes" else row.detail["nodes"])
    predictions = [apply_set(study, row, f["code"][key], i == 0) for i, f in enumerate(report["folds"])]
    decisions = {}
    for goal in study.goals:
        proposed = [p[goal]["members"] for p in predictions]
        decisions[goal] = all(ids == proposed[0] for ids in proposed)
    if not all(decisions.values()):
        return dict(state="abstained", disagreements=[k for k, valid in decisions.items() if not valid],
                    target=report["target"])
    results = predictions[0]
    for answer in results.values():
        answer["members"] = [labels[i] for i in answer["members"]]
    return dict(state="prediction", target=report["target"], results=results, agreement=len(predictions),
                nodes=labels)


def infer(args):
    with closing(Journal(args.project)) as s:
        meta, report = s.record(args.method)
        need(meta["kind"] == "reason" and report["state"] == "trial" and s.active(report["scope"]) == report,
             "Choose an active reasoning study.")
        need(report["version"] == version(), "The reasoning engine changed. Re-evaluate before use.")
        if args.case.strip():
            need(not args.domain and not args.meter, "Leave domain and meter blank for a new case.")
            result = infer_new(report, args.case)
        else:
            need(report["domains"], "Supply a new unlabeled case for this study.")
            result = replay(report, args)
        result.update(type="inference", method=args.method)
        s.begin("infer", request=args.model_dump())
        with s.commit(result, [args.method]):
            pass
    if result["state"] == "replay":
        summary = (f"{args.domain} · {result['target']}. Replayed {len(result['measures'])} observations and "
                   f"{len(result['meters'])} meters with fold {result['fold']} held out during learning.")
    elif result["state"] == "abstained":
        summary = "Procedures disagreed. Withheld the answer for " + ", ".join(result["disagreements"]) + "."
    else:
        summary = "Four procedures agreed on the new case. The first procedure's execution is shown."
    return Result(summary=summary, data=result, sources=[args.method],
                  limitations=["A recorded replay adds no new test evidence. Agreement on new inputs can still be wrong.",
                               "Traces show up to ten member indices per step. Dependency previews show up to twelve."])


SKILLS = [
    Skill("eic.reason", "Reason across 30 domains", "Develop and test procedures for comparing outcomes and "
          "tracing dependencies. Or teach a new task from grouped examples.", ["Discover", "Invent", "Validate"],
          Reason, reason, persistent=True),
    Skill("eic.infer", "Apply a reasoning procedure", "Inspect a held-out domain or reason over fresh evidence. "
          "Each result is linked to its study.", ["Discover", "Analyze", "Validate"], Infer, infer, persistent=True),
]
