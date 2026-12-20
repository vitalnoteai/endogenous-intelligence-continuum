"""Expose the tested inference path without requiring access to an examiner or an answer key."""
from contextlib import closing
from pathlib import Path

from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import digest, need
from .construction import choose, calibrate, serve
from .invention import meaning
from .investigation import costs
from .journal import Journal
from .problem import contract, forecast
from .procedures import prepare, interpret
from .sources import Project

EXAMPLE = Path(__file__).resolve().parents[2]/"verification"/"p4"/"example.json"


class Build(Project):
    observations: str = Field("", max_length=800000, json_schema_extra={"accept": ".json"},
                              description="Optional JSON of three histories, a later task and candidate service plans.")
    reading: int = Field(0, ge=0, le=1, description="Calibration result the instrument will return if selected.")
    deny: bool = Field(False, description="Withhold the calibration reading.")
    price: float = Field(0, ge=0, le=100000, description="Price in service cost units for one reading.")
    width: int = Field(18, ge=0, le=540, description="Maximum target programs to test.")


def build(args):
    case = contract.loads(args.observations or EXAMPLE.read_bytes())
    need(type(case) is dict and set(case) == {"worlds","plans","sources","target","probe","tests"}
         and type(case["tests"]) is list and 1 <= len(case["tests"]) <= 32, "Invalid service study.")
    losses = costs(case["worlds"],case["plans"])
    need(len(losses) == 2 and all(len(row) == 2 and row[i] < row[1-i] for i,row in enumerate(losses)),
         "Supply two alternatives with opposing preferences.")
    with closing(Journal(args.project)) as journal:
        profile = meaning.load()
        journal.begin("construction", evidence=digest(case), profile=profile["fingerprint"], width=args.width)
        history = prepare(case["sources"])
        for row in history["support"]:
            journal.event("source-search", proposals=row["proposals"], tested=row["tested"], checks=row["checks"])
        rule = history["rule"]
        journal.event("production-frozen", production=rule, key=digest(rule))
        candidate = choose(case["target"],[],rule,width=args.width)
        result = dict(type="construction", target="Build a reasoning method", state=candidate["status"],
                      parents=[s["program"] for s in history["support"]], production=rule, candidate=candidate,
                      costs=losses, plans=case["plans"], evidence=digest(case), decisions=[], calibration=None)
        summary = candidate["contrast"].get("reason","No unique procedure within the search limit.")
        if candidate["status"] == "derived":
            proof = candidate["method"]
            journal.event("method-frozen", method=proof, tested=candidate["fit"]["tested"])
            p = proof["program"]
            test = interpret(p,case["probe"])
            result["probe"] = test
            if test["label"] is None:
                result["state"] = "unresolved"
                summary = "The method tied on the calibration example. The decision is unresolved."
            else:
                response = calibrate(losses,test["label"],lambda q:None if args.deny else args.reading,
                                     lambda question:journal.event("prediction-sealed",**question),args.price)
                journal.event("calibration", result=response)
                result["calibration"] = response
                for g in case["tests"]:
                    trace = interpret(p,g)
                    chosen = serve([trace["label"]],response,losses)[0]
                    resolved = trace["label"] is not None and response["orientation"] is not None
                    check = forecast(case["worlds"][chosen],case["plans"][chosen]) if resolved else None
                    result["decisions"].append(dict(trace=trace, plan=chosen, identified=resolved, forecast=check))
                made = sum(d["identified"] for d in result["decisions"])
                result["state"] = "predicted" if made == len(case["tests"]) else "unresolved"
                summary = (f"Derived a procedure. {made} of {len(case['tests'])} choices have a calibrated "
                           "prediction. Unresolved choices use the minimum expected cost plan.")
        with journal.commit(result):
            pass
    return Result(summary=summary, data=result, sources=[digest(case),profile["fingerprint"]],
                  limitations=["Two-world service predictions. No observed test outcomes are provided.",
                               "Programs are local to the registered graph vocabulary."])


SKILLS = [Skill("eic.construct","Build a reasoning method","Use three earlier tasks to create a rule for "
                "building a new program. Test it on fresh observations and choose service plans.",
                ["Invent","Discover"], Build, build, persistent=True)]
