"""Workspace entry for written projects, with revision links and an exportable artifact."""
from contextlib import closing
import csv
import io
import json
from pydantic import Field

from ..contracts import Result, Skill
from ..kit.engine import need
from .briefs.worker import deliver
from .journal import Journal
from .sources import Project, parse_object


SAMPLE = {
    "works.csv": "id,medium,width,appeal\nAster,ink,65,10\nCliff,oil,96,13\nFern,ink,38,7\nVale,wood,54,8\n",
    "frames.csv": "id,border\nCliff,7\nAster,5\nVale,3\nFern,6\n",
    "framing.spec": "span = width + 2 * border",
    "memo.txt": "Priority: 1\nTotal span cannot exceed 170.",
    "survey.txt": "Priority: 3\nTotal span cannot exceed 140."
}
EXAMPLE = ("Pick exactly two works for the gallery. No two entries can share a medium. "
           "Maximize total appeal, then minimize total span. Deliver gallery.csv with columns id, medium and span.")


class WrittenProject(Project):
    brief: str = Field(EXAMPLE, min_length=1, max_length=12000, title="Goal or amendment",
                       description="Write a short English request. Name the output CSV, columns and requirements.",
                       json_schema_extra={"accept":".txt,.md"})
    documents: str = Field(json.dumps(SAMPLE,indent=2), min_length=2, max_length=196608, title="Sources",
                           description="Attach all files together or edit the named texts below. For an amendment, "
                                       "supply only changed files or {}.",
                           json_schema_extra={"accept":".csv,.md,.txt,.spec,.dot,.json", "bundle":True})
    initial: str = Field("", pattern="^(?:[0-9a-f]{32})?$", title="Original run ID",
                         description="Leave blank for a new project. Amend a saved initial run in the same project.")


def run_project(args):
    supplied = args.model_fields_set
    documents = parse_object(args.documents) if "documents" in supplied or not args.initial else {}
    need("brief" in supplied or not args.initial and "documents" not in supplied,
         "Provide a written goal or an amendment.")
    need(args.brief.strip(), "The written request cannot be empty.")
    need(args.initial or "documents" in supplied or "brief" not in supplied,
         "Provide named source files with the new goal.")
    need(all(type(v) is str for v in documents.values()), "Provide text for every named file.")
    with closing(Journal(args.project)) as journal:
        parents = []
        packet = dict(goal=args.brief, files=documents)
        if args.initial:
            original = journal.record(args.initial)[1]
            need(original.get("type") == "written" and not original.get("initial"),
                 "An amendment requires the original project run.")
            packet = dict(goal=original["brief"], files=original["documents"], change=args.brief,
                          added=documents, previous=original["answer"])
            parents.append(args.initial)
        journal.begin("written", initial=args.initial)
        answer = deliver(packet)
        journal.event("read-sources", inputs=answer["sources"], previous=answer["previous"])
        journal.event("resolve-brief", active=answer["requirements"], discarded=answer["trace"]["discarded"])
        journal.event("check-delivery", checks=answer["checks"], status=answer["status"],
                      visited=answer["trace"]["visited"])
        file = answer["artifact"]
        heading = file["name"] if file else "Project needs clarification"
        data = dict(type="written", state=answer["status"], target=heading, answer=answer,
                    documents=documents, brief=args.brief, initial=args.initial)
        if file:
            data["rows_preview"] = list(csv.DictReader(io.StringIO(file["content"])))
        with journal.commit(data, parents=parents):
            pass
    summary = (f"{heading} is ready. EIC checked {len(data['rows_preview'])} output rows."
               if file else "Delivery held. "+answer["reason"])
    return Result(summary=summary, data=data, sources=[answer["request"]], limitations=answer["limits"])


SKILLS = [Skill("eic.projects","Solve a written project",
                "Combine documents and tables, solve a brief, download the result or change the requirements.",
                ["Invent","Analyze","Validate"], WrittenProject, run_project, persistent=True)]
