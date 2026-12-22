"""The abilities EIC starts with for making a system do what is asked of it. Each settles claims in the case."""
from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from .explore import Engine
from .growth import Design, Growth, bare, careful, trim, wider
from .meaning import unstated
from .probe import HAZARD, UNCERTAIN, described, probe, settled
from .proof import apart, beyond, clash
from .recheck import recheck
from .search import search
from .rules import FALSE, TRUE
from .shared import generalise
from .systems import COPIED, HALFWAY, Unfit, dump, load
from .work import Ability
from .write import module

SHARE = 0.6          # of what is left, for growing a missing ability


def abilities(library=None):
    """Listed in the order of the stages. `beside`: what it writes next to what it settles; `last`: it may use what is kept back for finishing."""
    def able(says, stage, gives, needs, run, cost=1.0, beside=(), last=False):
        return Ability(says, stage, gives, needs, run, cost, also=beside, finishing=last)
    return [
        able("read the description", "04", ("system",), {"asked": TRUE}, _understand, beside=("question",)),
        able("follow every situation it can reach", "05", ("sound",), {"system": TRUE}, _examine, 2, ("problem",)),
        able("keep what already works", "05", ("design",), {"sound": TRUE}, _keep),
        able("build what is missing", "06-09", ("design",), {"sound": FALSE}, lambda c, k: _grow(c, k, library), 8, ("question",)),
        able("check it a second way", "11", ("verified",), {"design": TRUE}, _recheck, 2, ("checks",), True),
        able("try what may go wrong with the new parts", "08", ("conditions",), {"verified": TRUE}, lambda c, k: _probe(c, library), 2, last=True),
        able("see whether it stands what will happen in use", "11", ("stands",), {"conditions": TRUE}, _stands, last=True),
        able("change it until it stands that", "11-05", ("stands",), {"conditions": TRUE, "stands": FALSE}, lambda c, k: _repair(c, k, library), 8, ("design", "cannot stand")),
        able("write it out", "10", ("work",), {"verified": TRUE, "stands": TRUE}, _write, last=True),
        able("run what was written", "11", ("usable",), {"work": TRUE}, _use, 2, ("trial",), True),
        able("put the answer together", "10", ("answer",), {"usable": TRUE}, _answer, last=True),
    ]


def _understand(case, control):
    try:
        case.learn("system", dump(load(case.value("asked"))), "inferred", "EIC", ["asked"])
    except (Unfit, KeyError, TypeError) as e:
        case.learn("system", None, "inferred", "EIC", ["asked"])
        case.learn("question", f"The description cannot be used as it is: {e}", "inferred", "EIC", ["asked"])


def _examine(case, control):
    g, d = Growth(), Design(load(case.value("system")))
    picture = g.picture(d, control)
    problem = g.problem(d, picture)
    case.learn("sound", problem is None, "simulated", "EIC", ["system"])
    if problem:
        case.learn("problem", dict(says=str(problem), kind=problem.kind, blind=problem.blind), "simulated", "EIC", ["system"])


def _keep(case, control):
    case.learn("design", dict(system=case.value("system"), changes=[], method=None, given_up=[], origin=[]), "simulated", "EIC", ["system", "sound"])


def _grow(case, control, library):
    design, question = _sought(case, load(case.value("system")), control, library)
    case.learn("design", design, "simulated" if design or not question.get("proven") else "inferred", "EIC", ["system", "sound"])
    if question:
        case.learn("question", question, "inferred" if question.get("proven") else "simulated", "EIC", ["system", "sound"])


def impossible(start, control):
    """Why no design at all can do this, or None when that cannot be shown."""
    against = clash(start) or apart(start)
    if against:
        return dict(says="No design can do this. Each of these must be possible alone, and together they break the limit.", proven=True, **against)
    wall = beyond(start, wider(start), control)
    if wall:
        names = ", ".join(f'"{n}"' for n in wall["limits"] + wall["purposes"])
        return dict(says=f"No design can do this. Even if everyone knew all that anyone can see and steered every step, "
                         f"these cannot be had together: {names}.", proven=True, **wall)
    return None


def _sought(case, start, control, library, alone=False):
    """(a design for this, None), or (None, why there is none). alone: only look for one, and prove and explain nothing."""
    spent = control.part(SHARE)
    shut = None if alone else impossible(start, spent)
    if shut:
        return None, shut
    whole = careful(start)                 # keep everything it could do; if that is too much, what was asked for
    offered = library.methods() if library else {}
    got = search([whole, start] if whole != start else start, library, spent)
    found = got.course
    given_up = taken_away(start, found.state.system) if found.met and got.aim else []
    case.mark("06", "gathered the ways of changing it", offered=sorted(offered), frame=(library.lore() if library else {}).get("frame", "whole"))
    case.mark("07", "built and compared designs", changes_tried=sum(got.tried.values()), sorts=len(got.tried), looked=found.tried)
    case.mark("08", "followed each until it broke, and tried every later one on what broke an earlier one", told_apart_by=len(got.failures))
    if found.met:
        d = trim(found.state, control)
        if library:
            library.practise(got, d.edits)
        case.mark("09", "took the best of those that hold", passes=found.tried, changes=len(d.edits), back_to="05" if found.tried > 1 else None)
        return dict(system=dump(d.system), changes=[str(e) for e in d.edits], method=generalise(bare(d), d.edits),
                    kept=[s for s in found.steps if s.startswith("kept method")], effort=spent.spent, tried=found.tried, failures=len(got.failures),
                    given_up=given_up, origin=list(d.origin)), None
    if library:
        library.practise(got, ())
    case.mark("09", "stopped without one that holds", passes=found.tried, why=found.why)
    if alone:
        return None, dict(says=found.why, proven=False)
    freed = []
    for p in start.purposes if len(start.purposes) > 1 else ():       # is one purpose what stands in the way?
        part, known = control.part(0.5), [f for f in got.failures if f[1].limit != p.name]
        less = search(replace(start, purposes=tuple(x for x in start.purposes if x != p)), library, part, known).course
        if less.met:
            freed.append(dict(purpose=p.name, changes=[str(e) for e in trim(less.state, control).edits]))
    return None, dict(says="No way was found to keep every limit and every purpose together.", proven=False, why=found.why,
                      nearest=found.problems[0] if found.problems else None, possible_without=freed)


def taken_away(before, after):
    """What the system could do before, was not asked to keep, and can do no longer."""
    old = careful(before)
    e = Engine(replace(after, limits=(), purposes=(), keep=old.keep))
    lost = [name for name, _ in e.lost()]
    for a, b in zip(before.purposes, old.purposes):
        if b.always and not a.always and Engine(replace(after, limits=(), purposes=(b,), keep=())).breach():
            lost.append(f"{a.name}, more than once")
    return lost


def _recheck(case, control):
    system = load(case.value("design")["system"])
    looks = [recheck(system, dict(s)) for s in (system.sizes, *wider(system))]
    good = all(x["complete"] and not x["broken"] and not x["lost"] for x in looks)
    case.learn("checks", looks, "simulated", "second check", ["design"])
    case.learn("verified", good, "simulated", "second check", ["design"])


def _probe(case, library):
    system, more = load(case.value("design")["system"]), library.links() if library else ()
    case.learn("conditions", dict(meanings=described(system, more), tried=probe(system, more), unstated=unstated(system, more)), "simulated", "EIC", ["design"])


MUST = "must stand"              # the relations behind what will happen in use: UNCERTAIN, HAZARD, see probe.py


def _failing(case):
    must = case.value(MUST) or ()
    return [x for x in case.value("conditions")["tried"] if x["relation"] in must and (x["keeps"] is False or x.get("costs"))]


def _stands(case, control):
    """Whether it goes on working when what is known to happen in use does happen."""
    fails, given_up = _failing(case), case.value("cannot stand")
    good = dict(expected=list(case.value(MUST) or ()), fails=[x["says"] for x in fails]) if not fails or given_up else False
    case.learn("stands", good, "simulated", "EIC", ["conditions", MUST, "cannot stand"])


def _repair(case, control, library):
    """A flaw found at the end goes back to where the work is done, with the flaw as part of what has to be stood.

    When it can be shown that nothing stands it, that is the end of it. Otherwise the design there is gets changed further, and if
    that leads nowhere, everything is thought out again from the beginning.
    """
    old, start, stands = case.value("design"), load(case.value("system")), []
    now = load(old["system"])
    for x in _failing(case):
        stands += [HALFWAY] if x["relation"] == UNCERTAIN else [COPIED + k for k in sorted({s.index[s.held] for s in now.stores if s.name in now.made and isinstance(s.held, int)})]
    stands = tuple(dict.fromkeys([*now.stands, *stands]))
    case.mark("05", "went back with the flaw as part of the problem", came_from="11", must_stand=list(stands))
    more, question = None, None if stands == now.stands else impossible(replace(start, stands=stands), control.part(0.3))
    if stands != now.stands and not question:
        more, _ = _sought(case, replace(now, stands=stands, purposes=start.purposes, keep=start.keep), control, library, alone=True)
    if more:
        more |= dict(changes=[*old["changes"], *more["changes"]], origin=[*old["origin"], *more["origin"]], method=None,
                     given_up=sorted({*old["given_up"], *more["given_up"]}))
    if not more and not question and stands != now.stands:
        more, question = _sought(case, replace(start, stands=stands), control, library)
    if more:
        case.learn("design", more, "simulated", "EIC", ["system", "sound", MUST])
    else:
        case.learn("cannot stand", question or dict(says="It was changed for this and still does not stand it.", proven=False), "simulated", "EIC", ["design", "conditions", MUST])
        fails = [x["says"] for x in _failing(case)]
        case.learn("stands", dict(expected=list(case.value(MUST)), fails=fails), "simulated", "EIC", ["conditions", MUST, "cannot stand"])


def _write(case, control):
    case.learn("work", dict(module=module(load(case.value("design")["system"]))), "simulated", "EIC", ["design", "verified", "stands"])


DRIVER = '''
import importlib.util, json, random, sys
spec = importlib.util.spec_from_file_location("made", sys.argv[1]); made = importlib.util.module_from_spec(spec)
spec.loader.exec_module(made)
d = json.loads(made.DESIGN); kinds = d["kinds"]; rng = random.Random(7); done = refused = broken = 0
stores = {s["name"]: s for s in d["stores"]}
class View:
    def __init__(self, name, people): self.s, self.people = stores[name], people
    def __getitem__(self, key):
        key = key if isinstance(key, tuple) else (key,)
        if self.s["held"] == "fixed": return getattr(made, self.s["name"])(*key)
        if self.s["held"] == "nobody": return getattr(self.people["world"], "get_" + self.s["name"])(*key)
        me = self.people[self.s["index"][self.s["held"]], key[self.s["held"]]]
        return getattr(me, "get_" + self.s["name"])(*[k for i, k in enumerate(key) if i != self.s["held"]])
def called(m):
    name = __import__("re").sub(r"\\W+", "_", m["name"].strip()).strip("_").lower()
    return name + "_" if __import__("keyword").iskeyword(name) else name
def given(m): return made.RECORDS[called(m)]
def fill(params): return {p: rng.randrange(kinds[k]) for p, k in params.items()}
import itertools
for _ in range(60):
    people = {}
    for k in kinds:
        cls = getattr(made, "".join(w.title() for w in __import__("re").split(r"\\W+", k)) .replace("_", "") + "Records", None)
        if cls: people.update({(k, i): cls(i) for i in range(kinds[k])})
    if hasattr(made, "World"): people["world"] = made.World()
    view = {n: View(n, people) for n in stores}
    def make(m, a):
        global done, refused
        try:
            getattr(made, called(m))(
                *[people[k, a[p]] if p in given(m) else a[p] for p, k in m["params"].items()],
                *([people["world"]] if called(m) in made.WORLD_TOO else [])); done += 1; return True
        except made.Refused: refused += 1; return False
    acts = [m for m in d["moves"] if hasattr(made, called(m)) and called(m) != "time_passes"]; timed = hasattr(made, "time_passes")
    prompt = [m for m in acts if timed and called(m) in made.AT_ONCE]
    for _ in range(40):
        m = rng.choice(acts + [None] * timed * (1 + len(acts) // 2))
        if m: make(m, fill(m["params"]))
        else:
            while any(make(m, dict(zip(m["params"], v))) for m in prompt for v in itertools.product(*(range(kinds[k]) for k in m["params"].values()))): pass
            made.time_passes(*people.values())
        for x in d["limits"]:
            for v in itertools.product(*(range(kinds[k]) for k in x["params"].values())):
                broken += not eval(x["holds"], {"__builtins__": {}}, {**view, **dict(zip(x["params"], v))})
print(json.dumps(dict(made=done, refused=refused, broken=broken)))
'''


def _use(case, control):
    """Load the written module in its own process and drive it at random, reading the limits off its own records."""
    with tempfile.TemporaryDirectory() as folder:
        path, driver = Path(folder) / "made.py", Path(folder) / "drive.py"
        path.write_text(case.value("work")["module"], encoding="utf-8")
        driver.write_text(DRIVER, encoding="utf-8")
        ran = subprocess.run([sys.executable, "-I", str(driver), str(path)], capture_output=True, text=True, timeout=60)
    seen = json.loads(ran.stdout) if ran.returncode == 0 else dict(error=ran.stderr[-600:])
    case.learn("trial", seen, "measured", "separate run", ["work"])
    case.learn("usable", bool(seen.get("made")) and seen.get("broken") == 0, "measured", "separate run", ["work"])


def _answer(case, control):
    d, looks, conditions = case.value("design"), case.value("checks"), case.value("conditions")
    case.learn("answer", dict(
        changes=d["changes"], made_from=[dict(change=a, came_from=b) for a, b in zip(d["changes"], d["origin"])], given_up=d["given_up"], module=case.value("work")["module"],
        checked=[dict(sizes=x["sizes"], situations=x["looked"]) for x in looks],
        holds_only_if=[x["says"] + " never happens" for x in conditions["tried"] if x["keeps"] is False],
        not_settled=[dict(what=x["says"], because=x.get("reason") or "only some of the moments it can happen at were looked at")
                     for x in conditions["tried"] if not settled(x) or x.get("all_costs_seen") is False],
        can_strand=[dict(when=x["says"], purposes=x["costs"]) for x in conditions["tried"] if x.get("costs")],
        stands=case.value("stands")["expected"], fails_when=case.value("stands")["fails"], meanings=conditions["meanings"], limits="Checked in every situation up to these sizes. Larger ones are not proven."),
        "inferred", "EIC", ["design", "verified", "conditions", "stands", "work", "usable"])
