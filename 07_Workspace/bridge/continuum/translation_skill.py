"""RC-3.0 interpreter, synthesis, replay and offline use through the shared catalog."""
from contextlib import closing
import json

from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import digest, need
from .journal import Journal
from .sources import Project, parse_object


class Translation(Project):
    source: str = Field("",max_length=12,title="Inspect a source ID",
        description="Try BCSO:0065, BCSOR:047, A20 or P009. Enter P8 to check the shared cost of 30 recorded domains.")
    request: str = Field("",max_length=150000,title="Profile or readings",
        description="Leave empty to solve the shared service example. Supply a JSON profile for another model. "
                    "For a saved policy, supply only the selected readings.",
        json_schema_extra={"accept":".json"})
    saved: str = Field("",pattern="^(?:[0-9a-f]{32})?$",title="Saved policy ID",
        description="Use a saved translation in this project. EIC rechecks the original evidence first.")


def lookup(key):
    from translator.records import registry
    from translator.operators import inventory, probes
    from translator.logic import expression
    data = registry()
    for group in ("classes","relations","axioms","predicates"):
        row = data[group].get(key)
        if row:
            if group=="classes":
                return dict(group=group,row=row,question=inventory()[key],examples=probes()[key])
            return dict(group=group,row=row,question=dict(condition=expression(row)))
    raise ValueError("Use an exact RC-3.0 identifier.")


def bounds(spec):
    """Bound live response size independently of local proof harness limits."""
    try:
        work = len(spec.get("worlds",[]))*len(spec.get("actions",[]))
        shared = sum(len(json.dumps(spec.get(k,[]))) for k in ("records","links","paths"))
        need(shared*work<=500000, "Split repeated evidence into smaller studies.")
        need(len(spec.get("laws",[]))*work<=10000,"Reduce the number of live equations or cases.")
    except (TypeError, RecursionError):
        raise ValueError("Malformed profile.") from None


def run(args):
    from translator.finite import apply
    from translator.model import example, translate, revision
    from translator.records import registry
    d = registry()
    key, text = args.source.strip().upper(), args.request.strip()
    item = dict(type="translation",ontology=d["revision"],translator=revision(),
                counts={k:len(d[k]) for k in ("modules","classes","relations","axioms","predicates")})
    with closing(Journal(args.project)) as journal:
        if key=="P8":
            from translator.campaigns import retrospective
            need(not text and not args.saved, "Run the historical check separately.")
            study = retrospective()
            summary = (f"Checked {study['matched_jobs']:,} archived service jobs. "
                       "The methods agreed on the recorded outcomes, settings, forecasts and artifacts.")
            item.update(state="replayed",target="Shared budget across 30 services",study=study)
        elif key:
            need(not text and not args.saved, "Inspect a source separately from running a profile.")
            detail = lookup(key)
            row = detail["row"]
            summary = key+" · "+row.get("label",row.get("name"))
            item.update(state="inspected",target=summary,detail=detail)
        elif args.saved:
            prior = journal.record(args.saved)[1]
            need(prior.get("type")=="translation" and prior.get("state")=="realized","Choose a realized profile.")
            need(item["translator"]==prior.get("translator"), "The interpreter changed. Translate again.")
            rerun = translate(prior["spec"])
            need(rerun==prior["assessment"], "Replay differs from the saved result.")
            readings = parse_object(text or "{}")
            need(readings.keys()<=set(rerun["measurements"]), "Supply selected measurement names only.")
            answer = apply(rerun["policy"],readings)
            summary = ("Offline choice · "+answer if answer is not None else
                       "Withheld. The readings are incomplete or outside the modeled cases.")
            item.update(state="withheld" if answer is None else "applied",target=prior["target"],
                        readings=readings,choice=answer,saved=args.saved)
        else:
            spec = parse_object(text) if text else example()
            bounds(spec)
            out = translate(spec)
            state = out["state"]
            if state=="realized":
                names = ", ".join(out["measurements"]) or "no measurements"
                summary = (f"Use {names} at cost {out['cost']}. "
                           f"The decision passed replay in {out['replays']} modeled cases.")
            else:
                summary = dict(infeasible="At least one case has no feasible action. Inspect its blockers.",
                               indistinguishable="The available measurements cannot separate incompatible cases.",
                               unresolved="The search reached its limit. A minimum has not been established.")[state]
            item.update(state=state,target=spec["context"],spec=spec,assessment=out)
        proof = digest(item)
        journal.begin(item["type"],source=proof,translator=item["translator"])
        journal.event("translation",state=item["state"],record=proof)
        with journal.commit(item,parents=[args.saved] if args.saved else []):
            pass
    return Result(summary=summary,data=item,sources=[proof,item["translator"],item["ontology"]],
                  limitations=["This is a finite software model. A class question establishes one property.",
                               "Evidence and parameters are supplied assumptions. No real-world action is authorized."])


SKILLS = [Skill("eic.translate","Translate the continuum",
    "Inspect any RC-3.0 entry or derive and test a decision from shared evidence, resources and goals.",
    ["Invent","Analyze","Validate"],Translation,run,persistent=True)]
