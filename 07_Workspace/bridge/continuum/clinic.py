"""Read-only offline incident and recovery previews. No proposal grants itself deployment authority."""
from contextlib import closing
from pathlib import Path
import json
import zlib

from pydantic import Field
from .diagnosis import investigate_failure, check_repair
from .recovery import reassess, deploy
from .methods import origin_library, P4
from .problem import contract
from .journal import Journal
from .sources import Project
from ..kit.engine import digest, need
from ..contracts import Skill, Result

EXAMPLES = Path(__file__).resolve().parents[2]/"verification"/"p6"


class Incident(Project):
    incident: str = Field("",max_length=500000,json_schema_extra={"accept":".json"},
                          description="Optional evidence JSON with a source slot, original incident and three checks.")
    missing_method: bool = Field(False,description="Investigate an unsupported mapping instead, with a transfer study.")


def archive():
    available={}
    for letter in "ABC":
        raw=(P4/"results"/letter/"full-fit.zlib").read_bytes()
        for row in json.loads(zlib.decompress(raw)):
            p=row["program"]
            need(p==row["evidence"]["method"]["program"],"Changed method evidence.")
            available[digest(p)]=p
    return [available[k] for k in sorted(available)]


def diagnose_case(args):
    example="retrieval.json" if args.missing_method else "example.json"
    case=contract.loads(args.incident or (EXAMPLES/example).read_bytes())
    need(type(case) is dict,"Expected a diagnostic record.")
    initial=[r["body"] for r in origin_library()]
    with closing(Journal(args.project)) as log:
        log.begin("diagnosis",source=digest(case))
        if args.missing_method:
            need(set(case)=={"calibration","losses","tests"} and type(case["tests"]) is list and
                 1<=len(case["tests"])<=32,"Expected an offline mapping study.")
            proposal=reassess(dict(calibration=case["calibration"],original=initial,proposals=archive()))
            log.event("new-scope-sealed",fingerprint=digest(proposal),tests=proposal["tests"])
            application=deploy(dict(mapping=proposal,seal=digest(proposal),tests=case["tests"],losses=case["losses"]))
            state="proposed" if proposal["change"] else "unchanged" if proposal["trusted"] else "unresolved"
            summary=f"Mapping {state}. Checked {proposal['tests']} additional instrument readings."
        else:
            need(set(case)=={"slot","samples"} and type(case["slot"]) is int and
                 0<=case["slot"]<len(initial) and type(case["samples"]) is list and len(case["samples"])==4,
                 "Expected a valid source slot and four observations.")
            p=initial[case["slot"]]
            proposal=investigate_failure(dict(incident=case["samples"][0],program=p))
            log.event("incident-prediction",fingerprint=digest(proposal),predicted=proposal["predicted"])
            application=check_repair(dict(proposal=proposal,seal=digest(proposal),samples=case["samples"],program=p))
            state=proposal["status"]
            summary={"repair":"A local correction reproduced the predicted effect.",
                     "clean":"The trace agrees with its recorded inputs.",
                     "contain":"Held because the cause could not be established."}[state]
        log.event("checked",application=digest(application))
        result=dict(type="diagnosis",target="Diagnose a failure",state=state,proposal=proposal,
                    changed_scope=args.missing_method,trials=application)
        with log.commit(result):
            pass
    return Result(summary=summary,data=result,sources=[digest(case)],
                  limitations=["A recorded proposal requires independent verification before installation."])


SKILLS=[Skill("eic.diagnose","Diagnose a failure","Trace the first inconsistent operation or find a missing "
              "mapping. Test proposed corrections without changing active methods.",["Validate","Invent"],
              Incident,diagnose_case,persistent=True)]
