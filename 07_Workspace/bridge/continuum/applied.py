"""Local test of a proposed transfer. Every use is limited to the supplied offline evidence."""
from contextlib import closing
from pathlib import Path
from pydantic import Field
from ..contracts import Skill, Result
from ..kit.engine import digest, need
from .problem import contract
from .methods import Ledger, origin_library
from .journal import Journal, directory
from .mapping import bind, transfer_apply, profile

EXAMPLE = Path(__file__).resolve().parents[2]/"verification"/"p5"/"example.json"



from .sources import Project


class Composition(Project):
    study: str = Field("", max_length=800000, json_schema_extra={"accept":".json"},
                       description="Two 16-row calibrations, world costs and new paired readings. Empty runs an example.")
    adapt: bool = Field(True,description="Test both calibration directions.")
    withdraw: str = Field("",max_length=64,description="Optional mapping ID to withdraw instead of running a study.")


def apply_methods(args):
    case = contract.loads(args.study or EXAMPLE.read_bytes())
    need(type(case) is dict and set(case)=={"losses","calibration","tests"} and
         type(case["tests"]) is list and 1<=len(case["tests"])<=32,"Unsupported study.")
    with closing(Journal(args.project)) as log, closing(Ledger(directory(args.project)/"methods.sqlite")) as db:
        log.begin("composition",evidence=digest(case),adapt=args.adapt)
        if args.withdraw:
            previous = db.get(args.withdraw)
            need(previous["kind"]=="mapping","Select an active mapping.")
            uid,invalid = db.commit(db.version(),"withdrawal",dict(scope=args.withdraw),
                                    withdraw=[args.withdraw],reason="user withdrawal")
            result=dict(type="composition",target="Withdraw a mapping",state="withdrawn",
                        invalid=invalid,record=uid,mapping=args.withdraw)
            summary=f"Withdrew {len(invalid)} records. Their source programs remain available."
        else:
            lib = origin_library()
            bodies = [s["body"] for s in lib]
            mapping = bind(profile(),case["calibration"],bodies,adapt=args.adapt)
            log.event("mapping-checked",mapping=digest(mapping),predicate=mapping["P012"])
            outcome = transfer_apply(dict(mapping=mapping,tests=case["tests"],tentative=False,losses=case["losses"]))
            result=dict(type="composition",target="Combine learned methods",state="refused",
                        match=mapping,decisions=outcome,losses=case["losses"],mapping=None)
            summary="No verified pair of methods. Only the uniform-prior fallback is available."
            if mapping["trusted"]:
                sources = [db.commit(db.version(),"source",p)[0] for p in mapping["programs"]]
                evidence = db.commit(db.version(),"target",case["calibration"])[0]
                uid = db.commit(db.version(),"mapping",mapping,[*sources,evidence])[0]
                result.update(mapping=uid,record=db.commit(db.version(),"predictions",outcome,[uid])[0],
                              state="predicted",sources=sources)
                identified=sum(w is not None for w in outcome["worlds"])
                summary=f"Combined two learned methods. Resolved {identified} of {len(case['tests'])} readings."
        with log.commit(result):
            pass
    return Result(summary=summary,data=result,sources=[digest(case)],
                  limitations=["Offline predictions. A withdrawal invalidates dependent uses and retains historical receipts."])


SKILLS=[Skill("eic.compose","Combine learned methods","Check a transfer, compose two earlier methods and "
              "inspect their predictions.",["Invent","Validate"],Composition,apply_methods,persistent=True)]
