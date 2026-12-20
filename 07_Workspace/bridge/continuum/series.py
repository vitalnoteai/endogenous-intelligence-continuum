"""Chain independently committed native cycles in one supervised local request."""
from contextlib import closing
from dataclasses import replace

from pydantic import Field

from ..contracts import Result
from . import control
from .journal import Journal
from .native import cycle


class Series(cycle.Research):
    cycles: int = Field(1, ge=1, le=5, title="Research cycles",
                        description="Repeat discovery and confirmation automatically. Each cycle saves its "
                                    "evidence and checks for improvements over the active procedure.")


def summarize(item):
    return dict(run=item["run"], state=item["state"], complete=item["complete"],
                executions=item["executions"], previous=item["previous"], incumbent=item.get("incumbent"),
                scores=item.get("scores", {}), states=item.get("candidate", {}).get("machine", {}).get("states"))


def research(args):
    if args.cycles == 1:
        return cycle.research(args)

    members = []
    status, issue = "complete", ""
    for i in range(args.cycles):
        try:
            control.checkpoint(f"Starting cycle {i + 1} of {args.cycles}")
            receipt = cycle.research(args)
        except (OSError, ValueError) as error:
            if not members:
                raise
            status = "stopped" if isinstance(error, control.Stopped) else "incomplete"
            issue = str(error)[:2400]
            break
        member = summarize(receipt.data)
        members.append(member)
        if not member["complete"]:
            status, issue = member["state"], receipt.data["error"]
            break
        control.checkpoint(f"Saved cycle {i + 1} of {args.cycles}", committed=True)

    ids = [r["run"] for r in members]
    completed = sum(r["complete"] for r in members)
    executions = sum(r["executions"] for r in members)
    data = dict(type="series", target="Native research series", state=status, error=issue,
                requested=args.cycles, completed=completed, executions=executions, cycles=members)
    # A summary introduces no new measurements and never binds a method.
    with closing(Journal(args.project)) as journal:
        journal.begin("series", cycles=args.cycles, rounds=args.rounds)
        with journal.commit(data, ids):
            pass
    summary = (f"Completed {completed} of {args.cycles} cycles across 30 domains. "
               f"Recorded {executions} native executions. ")
    return Result(summary=summary + (issue or "Open a cycle to inspect its measurements and decisions."),
                  data=data, sources=ids, limitations=receipt.limitations + [
                      "Later cycles can learn from earlier ones. Their scores are dependent."])


# Keep the individual experiment, method identity and evidence format independent
# of the number of times the client requests it.
single, = cycle.SKILLS
SKILLS = [replace(single, inputs=Series, run=research)]
