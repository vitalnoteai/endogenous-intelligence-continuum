"""One catalog and execution path for humans, HTTP clients and model tools."""
import hashlib
import json
import re
import time
from datetime import datetime, timezone
from uuid import uuid4

from pydantic import ValidationError

from . import artifacts, continuum, local, media, public, research, workflow
from .eic import pathway
from .contracts import Result, Skill


def register(*modules) -> dict[str, Skill]:
    registered = {}
    for module in modules:
        for skill in module.SKILLS:
            if skill.name in registered or not re.fullmatch(r"[a-z][a-z0-9_.]{1,63}", skill.name):
                raise ValueError(f"Invalid or duplicate skill: {skill.name}")
            registered[skill.name] = skill
    return registered


SKILLS = register(pathway, public, local, artifacts, media, continuum, research, workflow)
OPEN_CALLS = 400            # calls that an interface keeps open at the same time. Nearly all of them wait for an answer and cost next to nothing


def catalog():
    return [{"name": skill.name, "title": skill.title, "description": skill.description,
             "capabilities": skill.capabilities, "destination": skill.destination,
             "persistent": skill.persistent, "writes": skill.persistent and not skill.read_only,
             "inputSchema": skill.inputs.model_json_schema()} for skill in SKILLS.values()]


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(raw).hexdigest()


def execute(name: str, arguments: dict, *, allow_public: bool = False) -> dict:
    skill = SKILLS.get(name)
    if not skill:
        raise ValueError("Unknown skill. Refresh the catalog.")
    if skill.destination and not allow_public:
        raise PermissionError(f"Confirm access to {skill.destination} before running this skill.")
    started = time.monotonic()
    try:
        args = skill.inputs.model_validate(arguments)
    except ValidationError as exc:
        issue = exc.errors(include_input=False, include_url=False)[0]
        field = ".".join(map(str, issue["loc"])) or "Input"
        raise ValueError(f"{field}: {issue['msg']}") from None
    if getattr(args, "public_sources", False) and not allow_public:     # a request may not open a door its caller was not given
        raise PermissionError("This connection may not use public data services.")
    fingerprint = digest(args.model_dump(mode="json"))
    try:
        result = Result.model_validate(skill.run(args)).model_dump(mode="json")
    except ValidationError:
        raise ValueError("The provider returned an invalid result.") from None
    return {"id": uuid4().hex, "skill": name, "destination": skill.destination,
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "duration_ms": round(1000 * (time.monotonic() - started), 2),
            "input_sha256": fingerprint, "result_sha256": digest(result), "result": result}
