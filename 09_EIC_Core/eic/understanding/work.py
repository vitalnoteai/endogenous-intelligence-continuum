"""Applies a setup to EIC's own runs. It only uses what the foundation offers to anyone and changes nothing in it.

Read from the answers: which purpose may give way, what must stay possible, the real numbers, what will happen in use,
the working time, the deadline, whether to learn, who checks, who accepts and what may be done outside. The rest is
kept beside the work as the claim "brief", where a later ability can find it.
"""
from datetime import date
import time

from ..foundation.evaluate import evaluate
from ..foundation.rules import TRUE
from ..foundation.systems import load
from .questions import HARM, SECONDS, picked
from .store import OWNER, UNSURE, Refused

WORK = "work"
SMALL = 3                      # real numbers up to this are checked as they are; more of a kind soon takes too long
RISKS = {"halfway": "BCSOR:032", "copies": "BCSOR:098"}      # the relation behind each risk the foundation tries, see probe.py
WEIGHTS = {"could": 0, "should": 1}                          # "must" is never given up


def known(answers, id):
    value = answers.get(id)
    return None if value == UNSURE else value


def shaped(description, answers):
    """The description with the owner's real numbers and what must stay possible written in, and what goes unproven."""
    d, beyond = dict(description), {}
    counts = known(answers, "counts") or {}
    if counts:
        d["kinds"] = {k: counts[k] if counts.get(k, SMALL + 1) <= SMALL else n for k, n in d["kinds"].items()}
        d["exact"] = sorted({*d.get("exact", ()), *(k for k, n in counts.items() if n <= SMALL)})
        beyond = {k: n for k, n in counts.items() if n > SMALL}
    if known(answers, "keep"):
        d["keep"] = sorted({*d.get("keep", ()), *answers["keep"]})
    return d, beyond


def next_to_go(answers, question, purposes):
    """The least important purpose that stands in the way and that the owner marked as able to give way, or None."""
    if not picked(answers, "clash", "least"):
        return None
    ranked = known(answers, "purposes") or []
    inway = {x["purpose"] for x in question.get("possible_without") or ()} | set(question.get("purposes") or ())
    able = [(WEIGHTS[r["weight"]], -i, r["text"]) for i, r in enumerate(ranked) if r["weight"] in WEIGHTS and r["text"] in inway]
    return min(able)[2] if able and len(purposes) > 1 else None


def steering(description, answers):
    return dict(description=description, **{k: answers.get(k) for k in ("purposes", "clash", "keep", "counts")})


def begin(eic, setup, ledger, today=None, answers=None, id=WORK, brief=None):
    """Work on the attached system the way the owner asked for. Returns `report`.

    answers: what counts for one request, from its picture. Without them the settings of the project are used.
    """
    description, answers = setup.description(), setup.answers() if answers is None else answers
    if not description:
        raise Refused("Attach a system first. EIC cannot work from free wording yet.")
    for c in setup.clashes(today, answers):
        if c["blocks"] == "start":
            raise Refused(c["says"] + " Change it to start.")
    case = eic.record.open(id, known(answers, "want") or "")
    case.set("open")
    case.learn("brief", brief or setup.brief(today), "measured", OWNER)
    request, beyond = shaped(description, answers)
    # What the design rests on. A changed answer among these withdraws the design; a change of any other answer does not.
    case.learn("steering", steering(description, answers), "measured", OWNER)
    ends = time.monotonic() + SECONDS[(known(answers, "effort") or 2) - 1]
    gone, result, spent, stands, cannot = [], None, 0, [], None
    while True:
        wanted = dict(request, purposes=[p for p in request.get("purposes", ()) if p["name"] not in gone])
        case.learn("asked", wanted, "measured", OWNER, ["steering"])
        left = ends - time.monotonic()
        if result and left < 1:
            break
        result = eic.pursue(id, effort=10**9, seconds=left, learn=picked(answers, "memory", "yes"))
        spent += result["effort"]
        hit = copied(case, answers) if result["met"] and not stands and not cannot else []
        if hit:
            # The design fails when records are copied, so what is asked for now includes that. If nothing can stand it, say so.
            tougher = dict(wanted, moves=[*wanted["moves"], *hit])
            tried = eic.ask(id + " with copies", tougher).id
            more = eic.pursue(tried, effort=10**9, seconds=max(1, ends - time.monotonic()), learn=False)
            spent += more["effort"]
            if more["met"]:
                stands, request = hit, dict(request, moves=tougher["moves"])
                continue
            cannot = more["question"]
        drop = None if result["met"] or case.state != "open" else next_to_go(answers, result["question"] or {}, wanted["purposes"])
        if not drop:
            break
        gone.append(drop)
    case.learn("given way", gone, "measured", "EIC", ["asked"])
    case.learn("run", dict(why=result["why"], effort=spent, beyond=beyond, question=result["question"], cannot=cannot, stands=[m["name"] for m in stands]), "measured", "EIC", ["asked"])
    if result["met"]:
        if careful(answers):
            case.learn("judged", evaluate(wanted, result, case.value("design")["system"], ledger), "measured", "separate checker", ["answer"])
    return report(eic, setup, answers, id)


def copied(case, answers):
    """The moves that stand for copied records, when the owner expects copies and the design does not survive one."""
    if not any(f["event"] == "copies" for f in failing(case, answers)):
        return []
    system = load(case.value("design")["system"])
    kinds = sorted({s.index[s.held] for s in system.stores if s.name in system.made and isinstance(s.held, int)})
    return [dict(name=f"{k} records are copied", params=dict(a=k, b=k), copies=["a", "b"], open=False) for k in kinds]


def careful(answers):
    """Whether finished work goes to the separate checker."""
    return picked(answers, "sure", "separate") or picked(answers, "worst", "loss", *HARM)


def failing(case, answers):
    """What the owner expects in real use and the design does not survive."""
    return [dict(event=e, says=x["says"], breaks=[x["breaks"]] if x["keeps"] is False else x["costs"])
            for e, relation in RISKS.items() if picked(answers, "events", e)
            for x in case.value("conditions")["tried"] if x["relation"] == relation and (x["keeps"] is False or x.get("costs"))]


def standing(case, setup, answers):
    """Where the work stands, in one word or two. Only "finished" means finished."""
    run = case.value("run")
    if not case.value("steering"):
        return "not started"
    if case.value("steering") != steering(setup.description(), answers):
        return "changed"                                    # the answers it was made for no longer hold
    if case.status("answer") != TRUE or not run:
        if case.state == "stopped" or not run:
            return "stopped"
        return "impossible" if (run["question"] or {}).get("proven") else "not found"
    if failing(case, answers):
        return "fails in use"
    judged = case.value("judged")
    if careful(answers) and not judged:
        return "unchecked"                                  # the check was asked for after the work was done
    if judged and (judged.get("judged") != "holds" or judged["larger"]["broken"]):
        return "fails the check"
    word = case.value("accepted")
    if word is False:
        return "turned down"
    return "finished" if word is True or picked(answers, "accept", "eic") else "waiting"


def report(eic, setup, answers=None, id=WORK):
    """What came of it, as long as the owner wants it."""
    case, answers = eic.record.open(id), setup.answers() if answers is None else answers
    state, run = standing(case, setup, answers), case.value("run")
    out = dict(state=state, words=case.words)
    if not run:
        return out
    out |= dict(gone=case.value("given way"), beyond=run["beyond"], why=run["why"], question=run["question"], cannot=run["cannot"], stands=run["stands"])
    answer, detail = case.value("answer"), known(answers, "detail")
    if not answer:
        return out
    out |= dict(fails=failing(case, answers), accepter=known(answers, "judge") if picked(answers, "accept", "person") else None)
    if detail != "short":
        out |= dict(changes=answer["changes"], lost=answer["given_up"], only_if=answer["holds_only_if"])
    if detail == "full":
        out |= dict(checked=answer["checked"], judged=case.value("judged"), effort=run["effort"], module=answer["module"])
    return out


def accept(eic, setup, yes, answers=None, id=WORK):
    """The owner's word on finished work. It falls when the work it was about changes."""
    case, answers = eic.record.open(id), setup.answers() if answers is None else answers
    if standing(case, setup, answers) not in ("waiting", "finished", "turned down"):
        raise Refused("There is no finished work to decide about.")
    case.learn("accepted", bool(yes), "measured", OWNER, ["answer"])
    return report(eic, setup, answers, id)


def allow(eic, setup, moves, approved=False, answers=None):
    """Permission for these moves in a live system, as far as the owner's answers go. Returns the moves that are allowed.

    approved: the owner has just said yes to exactly these. Without it, only steps allowed in advance pass.
    """
    answers = setup.answers() if answers is None else answers
    if any(c["blocks"] == "act" for c in setup.clashes(answers=answers)) and not approved:
        return []
    ahead = picked(answers, "act", "allowed")
    if not (ahead or approved and picked(answers, "act", "ask")):
        return []
    uses = (known(answers, "steps") or 1) if ahead else 1
    seconds = 60 * ((known(answers, "minutes") or 10) if ahead else 10)
    for move in moves:
        eic.outside.grant(f"setup:{move}", OWNER, "move", move, seconds, uses)
    return list(moves)
