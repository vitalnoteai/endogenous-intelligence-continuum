"""Prospective, project-local language growth on the native instrument panel."""
from contextlib import closing
from pathlib import Path
import secrets

from pydantic import Field

from ...contracts import Result, Skill
from ...kit.engine import digest, need
from .. import control
from ..development import prepare_study
from ..journal import Journal
from ..native import cycle, methods
from ..native.instruments import SWITCHES
from ..native.panel import BUNDLE, Panel, REGISTRY
from ..sources import Project
from . import assessment as test
from . import induction


class Evolve(Project):
    workers: int = Field(4, ge=1, le=4, description="Concurrent native processes. One study runs 5,400 model "
                         "executions in three prospective blocks and can take several minutes.")


def identity(panel):
    files = [Path(__file__).with_name(f + ".py") for f in ("runtime", "induction", "discover", "assessment", "experiment")]
    return digest([cycle.identity(panel), [p.read_text(encoding="utf-8") for p in files]])


def design(domains, count):
    result = {}
    for d in sorted(domains):
        doses = [1] * count if d in SWITCHES else [.5, 1, 1.5] * (count // 3)
        secrets.SystemRandom().shuffle(doses)
        result[d] = doses
    return result


def draw(journal, used):
    for _ in range(1000):
        seed = 1_000_000 + secrets.randbelow(89_000_000)
        if seed in used:
            continue
        if not journal.db.db.execute("SELECT 1 FROM exposures WHERE scope=? AND point=?",
                                     ("native-" + BUNDLE, digest(seed))).fetchone():
            used.add(seed)
            return seed
    raise ValueError("Unable to draw a disjoint seed.")


def collect(journal, panel, study, workers, used, settings, stage, target):
    control.checkpoint(stage)
    plan = {d: [[draw(journal, used), dose] for dose in seq] for d, seq in sorted(settings.items())}
    journal.event("language-plan", stage=stage, plan=plan)

    def record(d, batch):
        need(d not in target and [[p["seed"], p["dose"]] for p in batch] == plan[d], "Native plan deviation.")
        for row in batch:
            row.pop("seconds", None)
            row["events"] = methods.classify(study, panel.entries[d], row)
        target[d] = batch
        journal.event("language-measurement", stage=stage, domain=d, fingerprint=digest(batch))

    panel.run(plan, stage, workers=workers, on_result=record)
    need(target.keys() == panel.entries.keys(), "Missing observations.")


def evaluate(s, panel, study, workers):
    scope = identity(panel)
    old = s.active(scope)
    records = old["library"] if old else []
    incumbent = old["selected"] if old else None
    split = {d: study["split"][v["kernel"]] for d, v in panel.entries.items()}
    need(len(split) == 30 and set(split.values()) == set(range(4)), "Invalid kernel partition.")
    s.begin("evolution", scope=scope, study=study["run"], bundle=BUNDLE)
    data = dict(type="evolution", scope=scope, target="Language expansion", complete=False, bundle=BUNDLE,
                catalog=panel.entries, study=study["run"], split=split, incumbent=old and old["run"],
                starting_library=records, starting_program=incumbent, pilot={}, blocks=[])
    used, first, selected = set(), None, incumbent
    try:
        collect(s, panel, study, workers, used, design(panel.entries, test.PILOT),
                "Development", data["pilot"])
        history = {d: list(v) for d, v in data["pilot"].items()}
        for number in range(1, test.BLOCKS + 1):
            stage = f"Block {number} of {test.BLOCKS}"
            control.checkpoint(stage + " · Discovering operators")
            growth = induction.grow(history, records, selected)
            records, selected = growth["records"], growth["selected"]
            if first is None:
                first = selected
            block = dict(number=number, growth=growth, anchors={}, replications={})
            data["blocks"].append(block)
            s.event("language-growth", number=number, fingerprint=digest(growth),
                    additions=growth["additions"], selected=selected, tried=growth["tried"])
            doses = design(panel.entries, test.PAIRS)
            collect(s, panel, study, workers, used, doses, stage + " · Anchors", block["anchors"])
            forecasts = test.predictions(history, block["anchors"], split, growth, first, incumbent)
            for values in forecasts.values():
                test.validate(values, panel.entries)
            seal = test.seal(number, growth, forecasts, block["anchors"])
            block.update(forecasts=forecasts, seal=seal)
            s.event("sealed-language", number=number, seal=seal, forecasts=digest(forecasts))
            # Replication seeds do not exist until the program and controls are sealed.
            collect(s, panel, study, workers, used, doses, stage + " · Replications", block["replications"])
            need(seal == test.seal(number, growth, forecasts, block["anchors"]), "Forecast changed.")
            scores, profiles = test.assess(forecasts, test.observed(block["replications"]), panel.entries)
            block.update(scores=scores, profiles=profiles)
            s.event("checked-language", number=number, scores=scores)
            for d in history:
                history[d].extend(block["anchors"][d])
            control.checkpoint(stage + " · Scored", committed=True)

        decision = test.verdict(data["blocks"])
        eligible = decision["sustained"] and decision["replaces"] and bool(records)
        control.checkpoint("Recording the prospective study")
        data.update(library=records, selected=selected, decision=decision, complete=True,
                    state="trial" if eligible else "held")
    except (control.Stopped, ValueError, OSError) as error:
        data.update(state="stopped" if isinstance(error, control.Stopped) else "incomplete", error=str(error)[:1800])

    batches = [data["pilot"]] + [b[k] for b in data["blocks"] for k in ("anchors", "replications")]
    data["executions"] = sum(2 * len(rows) for batch in batches for rows in batch.values())
    parents = [study["run"]] + ([old["run"]] if old else [])
    with s.commit(data, parents) as q:
        s.claim("native-" + BUNDLE, sorted(used))
        if data["complete"] and data["state"] == "trial":
            q("INSERT OR REPLACE INTO bindings VALUES(?,?)", (scope, s.run))
    return data


def research(args):
    control.checkpoint("Verifying the registered models")
    panel = Panel()
    origin = prepare_study(args.project)
    need(origin["state"] == "trial", "An active comparison study is required.")
    with closing(Journal(args.project)) as s:
        study = s.record(origin["run"])[1]
        need(s.active(study["scope"]) == study, "Inactive comparison study.")
        result = evaluate(s, panel, study, args.workers)
    if result["complete"]:
        decision = result["decision"]
        scores = decision["totals"]
        total = scores["evolved"]
        summary = (f"Passed {sum(decision['passed'])} of {test.BLOCKS} prospective blocks across 30 profiles. "
                   f"Correct on {total['correct']} of {total['n']} endpoints. "
                   f"Previous EIC scored {scores['previous_eic']['correct']} and repeating the anchor scored "
                   f"{scores['repeat_last']['correct']}. ")
        summary += "Library retained for trials." if result["state"] == "trial" else "Library held."
    else:
        summary = f"Study {result['state']} after {result['executions']} recorded executions. {result['error']}"
    return Result(summary=summary, data=result, sources=[REGISTRY, BUNDLE, origin["run"]],
                  limitations=["Synthetic replications use the same 30 profiles. Some responses are deterministic.",
                               "Endpoints are correlated. Improvements can differ across profiles.",
                               "Inspect the pooled, matched and no-library controls before attributing any gain."])


SKILLS = [
    Skill("eic.evolve", "Expand the reasoning language",
          "Discover reusable operations and test three fresh blocks across 30 source models.",
          ["Discover", "Invent", "Validate"], Evolve, research, persistent=True)
]
