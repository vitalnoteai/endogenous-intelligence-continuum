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
from .probe import described, probe, settled
from .proof import apart, beyond, clash
from .recheck import recheck
from .search import search
from .rules import FALSE, TRUE
from .shared import generalise
from .systems import Unfit, dump, load
from .work import Ability
from .write import module

SHARE = 0.6          # of what is left, for growing a missing ability


def abilities(library=None):
    return [
        Ability("read the description", "02", ("system",), {"asked": TRUE}, _understand),
        Ability("follow every situation it can reach", "05", ("sound",), {"system": TRUE}, _examine, 2),
        Ability("keep what already works", "05", ("design",), {"sound": TRUE}, _keep),
        Ability("build what is missing", "06-09", ("design",), {"sound": FALSE}, lambda c, k: _grow(c, k, library), 8),
        Ability("check it a second way", "11", ("verified",), {"design": TRUE}, _recheck, 2),
        Ability("ask what BCSO links to the new parts", "08", ("conditions",), {"verified": TRUE}, lambda c, k: _probe(c, library), 2),
        Ability("write it out", "10", ("work",), {"verified": TRUE, "conditions": TRUE}, _write),
        Ability("run what was written", "11", ("usable",), {"work": TRUE}, _use, 2),
        Ability("put the answer together", "10", ("answer",), {"usable": TRUE}, _answer),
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
    start, spent = load(case.value("system")), control.part(SHARE)
    against = clash(start) or apart(start)
    if against:
        case.learn("design", None, "inferred", "EIC", ["system", "sound"])
        case.learn("question", dict(says="No design can do this. Each of these must be possible alone, and together they break "
                                         "the limit.", proven=True, **against), "inferred", "EIC", ["system"])
        return
    wall = beyond(start, wider(start), spent)
    if wall:
        control.spend(spent.spent)
        names = ", ".join(f'"{n}"' for n in wall["limits"] + wall["purposes"])
        case.learn("design", None, "inferred", "EIC", ["system", "sound"])
        case.learn("question", dict(says=f"No design can do this. Even if everyone knew all that anyone can see and steered every step, "
                                         f"these cannot be had together: {names}.", proven=True, **wall), "inferred", "EIC", ["system"])
        return
    whole = careful(start)                 # keep everything it could do; if that is too much, what was asked for
    got = search([whole, start] if whole != start else start, library, spent)
    given_up = taken_away(start, got.course.state.system) if got.course.met and got.aim else []
    found = got.course
    control.spend(spent.spent)
    upon = ["system", "sound"]
    if found.met:
        d = trim(found.state, control)
        if library:
            library.practise(got, d.edits)
        case.learn("design", dict(system=dump(d.system), changes=[str(e) for e in d.edits],
                                  method=generalise(bare(d), d.edits), kept=[s for s in found.steps if s.startswith("kept method")],
                                  effort=spent.spent, tried=found.tried, failures=len(got.failures), given_up=given_up, origin=list(d.origin)), "simulated", "EIC", upon)
        return
    if library:
        library.practise(got, ())
    case.learn("design", None, "simulated", "EIC", upon)
    freed = []
    for p in start.purposes if len(start.purposes) > 1 else ():       # is one purpose what stands in the way?
        part, known = control.part(0.5), [f for f in got.failures if f[1].limit != p.name]
        less = search(replace(start, purposes=tuple(x for x in start.purposes if x != p)), library, part, known).course
        control.spend(part.spent)
        if less.met:
            freed.append(dict(purpose=p.name, changes=[str(e) for e in trim(less.state, control).edits]))
    case.learn("question", dict(says="No way was found to keep every limit and every purpose together.", proven=False, why=found.why,
                                nearest=found.problems[0] if found.problems else None,
                                possible_without=freed), "simulated", "EIC", upon)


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


def _write(case, control):
    case.learn("work", dict(module=module(load(case.value("design")["system"]))), "simulated", "EIC", ["design", "verified"])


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
        meanings=conditions["meanings"], limits="Checked in every situation up to these sizes. Larger ones are not proven."),
        "inferred", "EIC", ["design", "verified", "conditions", "work", "usable"])
