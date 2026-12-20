"""Apply active cross-domain procedures to EIC's own measured search results."""
import json


def active_study(system):
    # Import here because the skill layer also exposes numeric decisions.
    from .reasoning.engine import version
    entry = system.db.db.execute("""
        SELECT b.scope FROM bindings b JOIN episodes e USING(run) JOIN results USING(run)
        WHERE e.kind='reason' AND e.valid=1 AND json_array_length(body,'$.domains')>0
        ORDER BY e.seq DESC LIMIT 1
    """).fetchone()
    if entry:
        study = system.active(entry[0])
        if study["version"] == version():
            return study
    return None


def compare(study, before, after, *, include_cost=False):
    from .reasoning import infer_new
    fields = {"matches": "higher", "mean_error": "lower", "max_error": "lower"}
    if include_cost:
        fields.update(train_error="lower", search_work="lower")

    def value(measurement, key):
        if key == "search_work":
            return measurement["visits"] + measurement["projections"]
        return measurement[key]

    measures = [dict(endpoint=k, direction=d, reference=value(before, k), probe=value(after, k))
                for k, d in fields.items()]
    prediction = infer_new(study, json.dumps(dict(measures=measures), allow_nan=False))
    if prediction["state"] != "prediction":
        return dict(state="abstained", disagreements=prediction["disagreements"])
    results = prediction["results"]
    return dict(state="agreed", gains=results["gains"]["members"], losses=results["losses"]["members"],
                unchanged=results["ties"]["members"], tradeoff=bool(results["tradeoff"]["members"]))


def review(system, baseline, score, comparison):
    """Review after scoring. A verdict can veto priority on future searches only."""
    study = active_study(system)
    if study is None:
        return None
    report = dict(method=study["run"], prediction=compare(study, baseline, score))
    if comparison:
        verdict = compare(study, comparison["unguided"], comparison["learned"], include_cost=True)
        report.update(strategy=verdict, original_decision=comparison["decision"])
        if verdict["state"] != "agreed" or verdict["losses"] or not verdict["gains"]:
            comparison["decision"] = "restore default"
        report["veto"] = comparison["decision"] != report["original_decision"]
    system.event("reasoning-review", **report)
    return report
