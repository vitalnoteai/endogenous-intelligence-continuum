"""A place where EIC works with its hands: the machine that somebody has set up for a task and named in the request.

What EIC writes for itself runs in a sealed room and touches nothing. A task such as "make this build pass" is not done there. It is done in the task's own machine, by commands,
as care is given at a bedside. What is wanted is written down first, like every request. Then the patient is looked at: a survey of the machine. Then one thing is done at a time,
and its effect is seen before the next is ordered. Everything is charted, so that whoever goes on has the whole course before them. And before the patient is handed over, a part
that did not do the work checks by commands of its own whether what was asked for is there. What that check finds missing goes back to whoever does the work.

The machine is a container. EIC reaches only containers whose names begin as the operator allows (EIC_PLACES, "eic-task-" if nothing is set), so that no request can point it
at anything else on the host. Nothing that a command prints is followed as an order.

A task belongs to the machine that was looked at for it, and to no other that comes to stand under the same name: a patient is known by two identifiers. So the machine's own
number is charted with the first look, and before every further step the name has to lead to that number still.
"""
import json
import os
import re
import subprocess
from threading import Thread
from time import monotonic, time
from uuid import uuid4

from . import thoughts as T

SURVEY = ("pwd; ls -la 2>&1 | head -40; (cat /etc/os-release 2>/dev/null | head -2); "
          "for t in bash python3 python pip gcc g++ make cmake git node npm cargo go java curl wget; do command -v $t >/dev/null 2>&1 && printf '%s ' $t; done; echo")
INSIDE = 'if command -v bash >/dev/null 2>&1; then bash -c "$0"; else sh -c "$0"; fi'       # the command is handed over as one argument, so nothing of it is read by a shell on the host
KILL = ('all=""; for d in /proc/[0-9]*; do if tr "\\000" "\\n" 2>/dev/null < "$d/environ" | grep -q "^EIC_RUN=MARK\\$"; then all="$all ${d#/proc/}"; fi; done; '
        'if [ -n "$all" ]; then kill -STOP $all 2>/dev/null; kill -9 $all 2>/dev/null; fi; true')
# Whatever a command started carries the command's mark with it, also where the shell that started it has made way for it or is gone. All of it is halted before any of it is ended, or a shell would see its command end and carry on
NOTHING, NONE = "(nothing left to do)", "(no command)"         # how a turn without a command is charted
HEAD, TAIL = 1200, 2400             # letters of what a command prints that are kept from its beginning and from its end, where the errors stand
CHART = 9000                        # letters of the course so far that whoever orders the next step reads. Of older steps the command and how it ended are kept
BLOCK = 8                           # steps whose output leaves the chart together, so that the chart seldom changes anywhere but at its end
MOST = 60                           # commands after which a task is handed over as it stands
ROUNDS = 3                          # checks before handing over that may fail before the work is handed over as it stands
IDLE = 3                            # turns one after another in which nothing ran, after which somebody else looks at the machine: the check before handing over, whose finding goes back to the work
LAST = 45.0                         # seconds before the time is up that are kept for the check and the report
WAIT = 120                          # seconds that a command may run, unless whoever orders it says how long it needs

HAND = {"type": "function", "function": {"name": "bash", "description": "Run one shell command in the task's machine. You get back how it ended and what it printed.", "parameters": {"type": "object", "properties": {
    "command": {"type": "string", "description": "The command, as it would be typed."}, "seconds": {"type": "integer", "description": "How long it may run, if it needs more than two minutes. At most 900."}}, "required": ["command"]}}}
# The model gives a command the way it was trained to give one, and the model's server translates at the boundary. In a trial it had been told to write its commands in a fence. Its third command
# came in its own form all the same, nobody could read it, and it gave the same command eight times

ACT = """Your part: carry out the task in the machine that was set up for it. You work by shell commands, one at a time: you call bash with one command, you are shown how it ended and what it printed, and then you call it with the next.
What you have done so far stands in this talk. Go on from there, and give no command a second time whose output you have seen.
Say in one short line what you do next, and call bash with exactly one command.
How this machine works: every command starts in the same directory again, so write `cd there && …` in one command. To write a file, use a here-document with a quoted end mark: cat > name <<'EOF' … EOF. Nothing that waits for somebody to type. A command is cut off after two minutes. If one needs longer, say with the call how many seconds it needs, at most 900.
Look before you change anything: read the files that the task names. After a change, run it and look at what it prints.
When everything the task asks for has been done and you have seen it work, say so in one sentence and call nothing more.
"""

HANDOVER = """Your part: before the work is handed over, find out whether the task has been carried out. You did not do the work. Under <course> stands which commands were given in it, and how each ended. Reply in JSON:
commands: up to three shell commands whose output shows whether what the task asks for is there and works. They must change nothing
"""

VERDICT = """Your part: say whether the task has been carried out, from what the commands under <check> printed. You did not do the work. Reply in JSON:
fulfilled: true only if everything the task asks for is shown to be there and to work
missing: what is not there or does not work, in one sentence. "" if nothing
report: what was done, for the person who set the task, in at most three sentences
"""


def reach(place):
    """The container that a request may be worked on in, or None. A request names it, and the operator says which names are open."""
    name = str(place or "").removeprefix("docker:")
    opened = [p.strip() for p in os.environ.get("EIC_PLACES", "eic-task-").split(",") if p.strip()]
    return name if re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,62}", name) and any(name.startswith(p) for p in opened) else None


def identity(name):
    """Which machine stands behind a name just now: its own number, which no other machine has. None if there is none."""
    try:
        done = subprocess.run(["docker", "inspect", "-f", "{{.Id}}", name], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done.stdout.strip() or None if done.returncode == 0 else None


def clip(head, tail=b"", over=0):
    """What a command printed, with the middle of a long output left out. over: how much came after the head in all."""
    text = lambda b: b.decode("utf-8", "replace").replace("\x00", "")
    return text(head) + (f"\n[… {over - len(tail)} letters left out …]\n" if over > len(tail) else "") + text(tail)


def run(name, command, seconds=WAIT, stop=None):
    """One command in the machine. Returns {"code": how it ended, or None if it was cut off, "out": what it printed, "seconds"}. It has no terminal and nobody to ask."""
    began, mark, kept = monotonic(), uuid4().hex, [b"", b"", 0]
    try:
        job = subprocess.Popen(["docker", "exec", "-e", f"EIC_RUN={mark}", name, "sh", "-c", INSIDE, command], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    except OSError as e:
        return {"code": None, "out": f"The machine could not be reached: {e}", "seconds": 0.0}

    def gather():                                   # however much a command prints, only its beginning and its end are held
        for chunk in iter(lambda: job.stdout.read1(65536), b""):
            room = HEAD - len(kept[0])
            kept[0], chunk = kept[0] + chunk[:room], chunk[room:]
            kept[1], kept[2] = (kept[1] + chunk)[-TAIL:], kept[2] + len(chunk)
    reader = Thread(target=gather, daemon=True)
    reader.start()
    cut = None
    while cut is None:
        try:
            job.wait(timeout=0.2)
            break
        except subprocess.TimeoutExpired:
            cut = "It was stopped." if stop is not None and stop.is_set() else f"It was cut off after {seconds:.0f} seconds." if monotonic() - began > seconds else None
    if cut:                                         # whatever the command started goes with it, or it would hold the machine for the next one
        try:
            subprocess.run(["docker", "exec", name, "sh", "-c", KILL.replace("MARK", mark)], stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            pass
        job.kill()
        job.wait()
    reader.join(2.0)
    said = clip(*kept).strip("\n")
    return {"code": None if cut else job.returncode, "out": f"{said}\n{cut}".strip() if cut else said, "seconds": round(monotonic() - began, 1)}


def ordered(reply):
    """What whoever does the work has ordered: the command, how long it may run, whether they hold the task to be done, and what they said about it.

    An order is taken in the form in which it is given. The model calls, and the model's server reads the call. Whoever writes the command out in a fence instead is understood as well.
    And whoever says something and orders nothing has handed the work back: whether it is done is for the check to say."""
    calls, fences = list(getattr(reply, "calls", None) or ()), T.blocks(reply, "sh|bash|shell|console|zsh")
    given = calls[0]["arguments"] if calls and calls[0].get("name") == HAND["function"]["name"] and isinstance(calls[0].get("arguments"), dict) else {}
    wait, said = re.search(r"(?im)^\s*TIME:\s*(\d+)", reply), re.sub(r"```.*", "", reply, flags=re.S).strip()
    command, seconds = (str(given.get("command") or "").strip(), given.get("seconds")) if calls else (fences[0] if fences else "", wait and wait.group(1))
    try:
        seconds = min(900, max(5, int(float(seconds)))) if seconds else WAIT
    except (TypeError, ValueError):
        seconds = WAIT
    broken = getattr(reply, "cut", False) or reply.count("```") % 2 == 1
    out = {"command": command, "seconds": seconds, "done": not calls and not fences and not broken, "plan": T.brief(said, 200)}
    if not command and not out["done"]:
        out["error"] = ("Your reply was cut off before the command was complete. Write a long file in several commands, each of which adds a part to it." if broken else
                        "No command could be read from that. Call bash with one command." if calls else "No command came. Call bash with one command, or say that the task is done.")
    return out


def course(acts, most=CHART):
    """The chart of what was done so far, for whoever orders the next step: every command and how it ended, and what the later ones printed.

    A chart is added to at its end and is not rewritten, so whoever reads it again reads only what is new. Where it grows too long, what the oldest steps printed leaves it, several steps at a time."""
    def row(f, whole):
        body, out = f["body"], f["answer"] or ""
        ended = "cut off" if body.get("code") is None else f"exit {body['code']}"
        return f"$ {f['what']}\n[{ended}, {body.get('seconds', 0)} s]" + (f"\n{out}" if whole and out.strip() else "\n[what it printed is no longer shown]" if out.strip() else "")
    start = 0
    while start < len(acts) - 1 and sum(len(row(f, i >= start)) for i, f in enumerate(acts)) > most:
        start = min(len(acts) - 1, start + BLOCK)
    return "\n\n".join(row(f, i >= start) for i, f in enumerate(acts))


def turns(done, most=CHART):
    """What was done so far, as the talk that it was: every order as the doer's own call, then what it brought, and what a check found missing in the words of whoever checked.

    Whoever is handed a chart to read begins anew each time, and whoever looks back on their own orders goes on from the last. A talk is added to at its end and is not rewritten, so only what is new
    has to be read. Where it grows too long, what the oldest steps printed leaves it, several steps at a time. done: the steps and the failed checks, in the order they came."""
    acts, start, out = [f for f in done if f["way"] == "act"], 0, []
    while start < len(acts) - 1 and sum(len(f["answer"] or "") for f in acts[start:]) > most:
        start = min(len(acts) - 1, start + BLOCK)
    old = {f["id"] for f in acts[:start]}
    plain = lambda role: bool(out) and out[-1]["role"] == role and "tool_calls" not in out[-1]

    def say(role, text):                            # two things that the same side says one after another are one turn
        if plain(role):
            out[-1]["content"] += f"\n\n{text}"
        else:
            out.append({"role": role, "content": text})
    for f in done:
        body, printed = f["body"], f["answer"] or ""
        if f["way"] != "act":
            say("user", f"A check before handing over found this missing: {body.get('missing') or 'It could not show that the task is done.'}\nGo on with the work.")
        elif f["what"] == NOTHING:
            say("assistant", body.get("plan") or "It is done.")
        elif f["what"] == NONE:
            say("assistant", body.get("plan") or NONE)
            say("user", printed or "No command came.")
        else:
            before = out.pop()["content"] + "\n\n" if plain("assistant") else ""
            out.append({"role": "assistant", "content": before + (body.get("plan") or ""), "tool_calls": [{"id": str(f["id"]), "type": "function", "function": {"name": HAND["function"]["name"], "arguments": json.dumps({"command": f["what"]})}}]})
            ended = "not run" if body.get("repeat") else "cut off" if body.get("code") is None else f"exit {body['code']}"
            out.append({"role": "tool", "tool_call_id": str(f["id"]), "content": f"[{ended}, {body.get('seconds', 0)} s]\n" + ("[what it printed is no longer shown]" if f["id"] in old and printed.strip() else printed if printed.strip() else "(it printed nothing)")})
    return out


def order(model, request, survey, done, lessons, stop):
    """The next command, from whoever does the work. A reply is over with its first command: whatever would follow it was written before anybody saw what that command prints."""
    said = [*T.talk(request, ACT, T.taught(lessons), T.tag("machine", survey)), *turns(done)]
    return ordered(model.say(said, None, 1400, 0.2, stop, until=lambda text: text.count("```") > 1, tools=[HAND]))


def idle(act):
    """Did nothing run in this turn?"""
    return act["what"] == NONE or bool(act["body"].get("repeat"))


def examine(model, request, criteria, name, survey, acts, stop, left=120.0):
    """The check before handing over, by a part that did not do the work: commands of its own, and a verdict on what those printed. It sees what was done and what came of it, and nothing that the doer said about it."""
    wanted = T.tag("success", "\n".join(f"{i}. {c}" for i, c in enumerate(criteria, 1))) if criteria else ""
    asked = model.say(T.talk(request, HANDOVER, wanted, T.tag("machine", survey), T.tag("course", course(acts, 2500))), T.shape(commands={"type": "array", "items": {"type": "string", "maxLength": 1500}, "maxItems": 3}), 700, 0.1, stop)
    seen = [(c, run(name, c, max(5.0, min(120.0, left / 4)), stop)) for c in asked["commands"] if c.strip()]
    shown = "\n\n".join(f"$ {c}\n[{'cut off' if out['code'] is None else 'exit ' + str(out['code'])}]\n{out['out']}" for c, out in seen)
    said = model.say(T.talk(request, VERDICT, wanted, T.tag("check", shown or "No command was named.")), T.shape(fulfilled={"type": "boolean"}, missing={"type": "string", "maxLength": 300}, report={"type": "string", "maxLength": 500}), 400, 0.1, stop)
    return {**said, "fulfilled": said["fulfilled"] and bool(seen), "commands": [c for c, _ in seen], "shown": shown}


class Hands:
    """Carries out a request in the machine it names. Every step is weighed by the one controller, like every other step of EIC."""

    def __init__(self, thinking):
        self.thinking, self.mind, self.state, self.taught = thinking, thinking.mind, thinking.state, {}

    def steps(self, r, model):
        """The step that makes sense next for one such request."""
        rid, need, meaning, trail = r["id"], r["need"] or {}, r["meaning"] or {}, self.thinking.trail(r["id"])
        if any(w.subject == rid and not w.over for w in self.mind.running.values()):
            return                                  # one thing at a time, and its effect is seen before the next is ordered
        name, think = reach(need.get("place")), self.thinking
        survey = next((f for f in trail if f["way"] == "survey"), None)
        again = bool(need.get("again")) and survey is not None        # the person says that it is not done
        gone = name is not None and survey is not None and survey["status"] == "found" and identity(name) != survey["body"].get("machine")          # it has left, or another stands under its name: in a trial the task
                                                    # of a run that had been broken off was still open in the kept memory, and went on working in the machine of the next run, which had been given the same name
        if name is None or gone or survey is not None and survey["status"] != "found":
            why = ("I may not work in the machine that this request names." if name is None else "The machine for this task is no longer there, so I cannot go on with it." if gone else
                   f"I could not reach the machine that was set up for this: {T.brief(survey['answer'], 200)}")
            yield think.work("deliver", r, None, lambda _: self.hand_over(rid, why, False, []), 0.05, worth=3.0, chance=0.99)
        elif again:                                 # the machine still stands, so the work goes on from what the person said
            yield think.work("reconsider", r, None, lambda _: self.reopened(rid), 0.05, worth=3.0, chance=0.99)
        elif "asks" not in meaning:                 # what is meant, what is needed and how success will be told are written down first, like for every request
            yield think.work("understand", r, lambda stop, r=dict(r): T.understand(model, r, think.ways(r), [*think.lessons(r), *think.experience.records()], think.works(), stop), lambda out: think.understood(rid, out), worth=4.0)
        elif survey is None:
            yield think.work("survey", r, lambda stop: {"machine": identity(name), **run(name, SURVEY, 30.0, stop)}, lambda out: self.noted(rid, "survey", None, out), 5.0, worth=3.0)
        else:
            acts, checks = [f for f in trail if f["way"] == "act"], [f for f in trail if f["way"] == "handover"]
            left = (r["deadline"] or 0) - time() if need.get("within") else 1e9
            fresh = bool(checks) and (not acts or checks[-1]["seq"] > acts[-1]["seq"])            # nothing has been done since the last check
            since = [f for f in acts if not checks or f["seq"] > checks[-1]["seq"]]
            stuck = len(since) >= IDLE and all(idle(f) for f in since[-IDLE:])          # the same thing is not tried a third time: somebody else looks, and what they find goes back to the work
            ending = left < LAST or len(acts) >= MOST or sum(c["status"] == "failed" for c in checks) >= ROUNDS
            if fresh and (ending or checks[-1]["status"] == "passed") or left < LAST / 3:
                passed, report = fresh and checks[-1]["status"] == "passed", checks[-1]["body"].get("report") if checks else ""
                said = report or ("The time ran out before I could check the work." if acts else "The time ran out before anything was done.")
                yield think.work("deliver", r, None, lambda _: self.hand_over(rid, said, passed, checks), 0.05, worth=3.0, chance=0.99)
            elif not fresh and (ending or stuck or acts and acts[-1]["body"].get("done")):
                criteria = (r["success"] or {}).get("criteria") or []
                work = think.work("check", r, lambda stop: examine(model, r, criteria, name, survey["answer"], acts, stop, left), lambda out: self.examined(rid, out), 60.0, worth=3.0, stage="hands")
                work.now = "checking in the task's machine whether the work is done"
                yield work
            else:
                done = [f for f in trail if f["way"] == "act" or f["way"] == "handover" and f["status"] == "failed"]
                lessons = self.taught[rid] if rid in self.taught else self.taught.setdefault(rid, think.lessons(r))

                def act(stop):
                    said = order(model, r, survey["answer"], done, lessons, stop)
                    if not said["command"]:
                        return {**said, "code": 0 if said["done"] else None, "out": said.get("error", ""), "seconds": 0.0}
                    if acts and said["command"] == acts[-1]["what"]:         # the very command that was given just before is not run a second time: what it would add, it has added
                        return {**said, "code": None, "repeat": True, "seconds": 0.0, "out": "This very command was given just before and was not run again. What it printed stands above. Go on with the next step of the task, or say that the task is done."}
                    return {**said, **run(name, said["command"], max(5.0, min(float(said["seconds"]), left - LAST)), stop)}
                work = think.work("carry out", r, act, lambda out: self.noted(rid, "act", out["command"] or (NOTHING if out["done"] else NONE), out), stage="hands")
                work.now = "working in the task's machine"
                yield work

    def noted(self, rid, way, what, out):
        """Chart a step: what was ordered, how it ended and what it printed."""
        if not self.thinking.going(rid):
            return False
        reached = way != "survey" or out["code"] == 0
        self.thinking.note(rid, way, what, status="found" if reached else "failed", answer=out["out"], body={k: out.get(k) for k in ("code", "seconds", "plan", "done", "repeat", *(["machine"] if way == "survey" else []))})
        if way == "survey" and reached:
            self.thinking.true(rid, out["out"], "a look at the machine")
        return reached

    def examined(self, rid, out):
        if not self.thinking.going(rid):
            return False
        missing = out["missing"] or ("" if out["fulfilled"] else "The check could not show that the task is done.")
        self.thinking.note(rid, "handover", "; ".join(out["commands"]), status="passed" if out["fulfilled"] else "failed", answer=out["shown"], body={"missing": missing, "report": out["report"]})
        return out["fulfilled"]

    def reopened(self, rid):
        """The person says that the task is not done. Their word is a check that failed, and it goes back to whoever does the work like any other."""
        with self.state.together():
            request = self.mind._request(rid)
            need = request["need"] or {}
            if request["status"] != "open" or not need.get("again"):
                return False
            said = (need.get("remarks") or ["The person says that the task is not done."])[-1]
            self.thinking.note(rid, "handover", "the person's own check", status="failed", answer=said, body={"missing": said, "report": ""})
            self.state.amend("request", rid, "need", again=False)
        return True

    def hand_over(self, rid, said, passed, checks):
        """Tell the person what was done, and whether a part that did not do it has seen it work."""
        with self.state.together():
            request = self.mind._request(rid)
            if request["status"] not in ("open", "waiting"):
                return False
            meaning, need, acts = request["meaning"] or {}, request["need"] or {}, [f for f in self.thinking.trail(rid) if f["way"] == "act"]
            ground = "seen working" if passed else "not seen working"
            sure = round(self.thinking.learned(ground, meaning.get("work")), 3) if acts else 0.05
            method = ("A check by commands, made by a part of EIC that did not do the work, showed that it is done." if passed else
                      "The check before handing over did not show that the task is done." if checks else "The work was not checked.")
            doubts = [c["body"]["missing"] for c in checks[-1:] if c["status"] == "failed" and c["body"].get("missing")]
            basis = {"standing": "thought out", "ground": ground, "method": method, "sources": ["Project memory"], "result": None, "lines": [], "checked": {"by": "commands of its own in the task's machine", "passed": bool(passed)} if checks else None,
                     "lessons": need.get("lessons") or [], "searched": [], "doubts": doubts, "commands": len(acts)}
            if need.get("again"):
                self.state.amend("request", rid, "need", again=False)
            self.mind.answer(request, said, basis, sure, None, None if passed else "What I could not show: " + (doubts[0] if doubts else "that the task is done."))
        self.taught.pop(rid, None)
        return True
