"""Build the workspace view of the local practice and the two independent trials."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_bytes())


def practice():
    previous=read("policy.json")
    extra=read("recovery.json")
    rows=[]
    for label,run in (("Previous ranking",previous["before"]),("Learned ranking",previous["after"]),
                      ("Single pass",extra["single"]),("Recovery",extra["composed"]),("Wider search",extra["wider"])):
        rows.append(dict(method=label,solved=run["passed"],attempts=len(run["cases"]),visits=run["visits"]))
    return dict(rows=rows,selected=previous["active"],schedules=len(read("proposal.json")["plans"]),
                repairs=len(previous["change"]["gains"]),losses=len(previous["change"]["losses"]),
                recovery=len(extra["change"]["gains"]),regressed=len(extra["change"]["losses"]))


def dashboard():
    data=dict(mode="study",target="P11 comparison",state="open",practice=practice(),sections=[],
              summary="The comparative study is in progress. Local practice results are available.",
              limits=["A correct fit on the examples can fail on hidden inputs.",
                      "The local algorithm and the model-assisted system are separate comparisons."])
    return data
