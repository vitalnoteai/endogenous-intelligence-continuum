"""What EIC may use of what it learned, and who said so.

A trained state is a candidate until three things are on record: an outside test that supports a gain, a check that older skills
still stand, and the owner's own approval of this very state. `released.json` names for each skill the state in use and the
ones before it. Nothing here decides for the owner: without their message there is no release.
"""
import json
from pathlib import Path

from .arms import fingerprint

STATES = Path(__file__).parent / "states"


class NotReleased(LookupError):
    pass


def _register(states):
    path = Path(states) / "released.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _write(states, register):
    new = Path(states) / "released.json.new"
    new.write_text(json.dumps(register, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    new.replace(Path(states) / "released.json")


def release(skill, file, evidence, approval, scope, states=STATES):
    """evidence: dict(test=where the report is, supported=bool, unseen=bool, older_skills=dict(name -> kept or not)). approval: dict(by, message, state)."""
    state = fingerprint(json.loads((Path(states) / file).read_text(encoding="utf-8")))
    missing = [what for what, there in dict(
        a_supported_gain=evidence.get("supported") is True and evidence.get("unseen") is True and evidence.get("test"),
        older_skills_that_still_stand=evidence.get("older_skills") and all(v is True for v in evidence["older_skills"].values()),
        the_owners_approval_of_this_state=approval.get("by") == "owner" and approval.get("message") and approval.get("state") == state,
        a_scope=scope).items() if not there]
    if missing:
        raise NotReleased(f"{skill} is not released. Missing: {', '.join(m.replace('_', ' ') for m in missing)}.")
    register = _register(states)
    before = register.get(skill, dict(now=None, before=[]))
    register[skill] = dict(now=dict(file=file, state=state, scope=scope, evidence=evidence, approval=approval), before=[*before["before"], *([before["now"]] if before["now"] else [])])
    _write(states, register)
    return register[skill]["now"]


def back(skill, why, states=STATES):
    """Takes the state in use out and puts the one before it back, or none. Always allowed, and kept on record."""
    register = _register(states)
    now = register[skill]
    now.setdefault("withdrawn", []).append(dict(now["now"], why=why))
    now["now"] = now["before"].pop() if now["before"] else None
    _write(states, register)
    return now["now"]


def state(skill, states=STATES):
    """The released state of a skill, checked against its fingerprint. Raises NotReleased when there is none."""
    now = _register(states).get(skill, {}).get("now")
    if not now:
        raise NotReleased(f"{skill}: nothing has been released")
    data = json.loads((Path(states) / now["file"]).read_text(encoding="utf-8"))
    if fingerprint(data) != now["state"]:
        raise NotReleased(f"{skill}: the file is not the one that was approved")
    return data
