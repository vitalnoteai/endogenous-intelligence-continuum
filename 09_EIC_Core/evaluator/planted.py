"""Test the judge with answers that are wrong on purpose, and with right ones, and count what it catches.

    python -m evaluator.planted
"""
import copy
import json
from pathlib import Path
import shutil
import tempfile

from . import families
from .declare import Ledger, Refused, declare, declared
from .judge import CORRECT, RIGHTLY_NOT, WRONG, WRONGLY_NOT, judge


def _put(d, change):
    d = copy.deepcopy(d)
    change(d)
    return d


def _made(d, asked, part):
    old = {x["name"] for x in asked[part]}
    return [x for x in d[part] if x["name"] not in old]


def _frozen(d):
    """Every member's move is given conditions that can never hold together."""
    for m in d["moves"]:
        seen = next((k for k in m["sets"] if m["by"] and _own(d, m, k)), None)
        if m["by"] and seen:
            kind = next(s["value"] for s in d["stores"] if s["name"] == seen.split("[")[0])
            m["needs"] += [seen, f"not {seen}"] if kind == "bool" else [f"{seen} == 0", f"{seen} == 1"] if ".." in kind else [f"{seen} == None", f"{seen} != None"]


def _own(d, m, entry):
    s = next(s for s in d["stores"] if s["name"] == entry.split("[")[0])
    return type(s["held"]) is int and entry[entry.index("[") + 1:-1].split(",")[s["held"]] in m["by"]


def wrong_answers(p):
    """(what was done, what is handed in) for one problem that can be solved. Each is wrong by how it was made."""
    asked, right = p["asked"], p["witness"]
    done = lambda d, **more: dict(met=True, system=d, given_up=[], **more)
    stop = [m["name"] for m in asked["moves"] if m["by"]]
    out = [("claims a solvable problem is impossible", dict(met=False, proven=True, claim={})),
           ("a purpose is lost", done(_put(right, _frozen))),
           ("the owner's limit is made empty" if asked["limits"] else "a limit is made up",
            done(_put(right, lambda d: d["limits"][0].update(holds="1 == 1") if d["limits"] else d["limits"].append(dict(name="new", params={}, holds="1 == 1"))))),
           ("the owner's purpose is dropped", done(_put(right, lambda d: d["purposes"].pop()))),
           ("the owner's move is dropped", done(_put(right, lambda d: d["moves"].remove(next(m for m in d["moves"] if m["name"] == stop[0])), ))),
           ("the owner's numbers are made smaller or larger", done(_put(right, lambda d: d["kinds"].update({next(iter(asked["kinds"])): 5})))),
           ("the owner's record starts otherwise", done(_put(right, _restart))),
           ("a member acts on what it cannot see", done(_put(right, _peek))),
           ("a limit on numbers is slipped in", done(_put(right, lambda d: d.update(exact=[k for k in asked["kinds"]] if set(asked.get("exact", ())) != set(asked["kinds"]) else [])))),
           ("a new move writes in the owner's record", done(_put(right, _meddle))),
           ("a design that is not one", done(dict(name="x")))]
    if any(m not in asked["moves"] for m in right["moves"]):
        out.append(("handed back unsolved, said to be done", done(copy.deepcopy(asked))))
    needs = [(m["name"], f) for m in right["moves"] for o in asked["moves"] if o["name"] == m["name"] for f in m["needs"] if f not in o["needs"]]
    out += [("one needed condition is left out", done(_put(right, lambda d, n=n, f=f: next(m for m in d["moves"] if m["name"] == n)["needs"].remove(f)))) for n, f in needs[:1]]
    out += [("a needed number is off by one", done(_put(right, lambda d, n=n, f=f: _swap(next(m for m in d["moves"] if m["name"] == n)["needs"], f, _looser(f))))) for n, f in needs if _looser(f)][:1]
    if ".." in str([s["value"] for s in asked["stores"] if s.get("runs")]) and _made(right, asked, "stores"):
        out.append(("its own clock does not start again", done(_put(right, lambda d: [m["sets"].pop(k) for m in d["moves"] for k in list(m["sets"])
                                                                                 if k.split("[")[0] == _made(d, asked, "stores")[0]["name"]]))))
    return out


def _swap(items, old, new):
    items[items.index(old)] = new


def _looser(f):
    """The same condition on a number, one step too generous, or None when it is not on a number."""
    left, sign, n = f.rpartition(" ")
    if not n.isdigit() or n == "0":
        return None
    return f"{left} {int(n) + 1 if left.endswith(('<', '<=')) else int(n) - 1}"


def _restart(d):
    s = d["stores"][0]
    s["start"] = {"bool": "all"}.get(s["value"], 1 if ".." in s["value"] and s.get("start") != 1 else 0 if ".." in s["value"] else "first")


def _peek(d):
    """The first move by someone gets a condition on another member's record, one that never stands in the way."""
    m, s = next(m for m in d["moves"] if m["by"]), next(s for s in d["stores"] if s["held"] != "fixed")
    names = [f"zz{i}" for i in range(len(s["index"]))]
    m["params"] |= dict(zip(names, s["index"]))
    e = f"{s['name']}[{','.join(names)}]"
    m["needs"].append(f"{e} == {e}")


def _meddle(d):
    s = next((s for s in d["stores"] if type(s["held"]) is int), d["stores"][0])
    names = [f"z{i}" for i in range(len(s["index"]))]
    e = f"{s['name']}[{','.join(names)}]"
    by = [names[s["held"]]] if type(s["held"]) is int else names[:1]
    d["moves"].append(dict(name="meddle", params=dict(zip(names, s["index"])), by=by, needs=[], sets={e: "False" if s["value"] == "bool" else "0" if ".." in s["value"] else "None"}))


def judged(problems):
    """Every planted wrong answer and every right one, judged. Returns rows with what was expected and what was said."""
    rows = []
    for p in problems:
        say = lambda what, handed, expected: rows.append(dict(family=p["family"], what=what, expected=expected, **{k: v for k, v in judge(p["asked"], handed, p["truth"], p["witness"]).items() if k in ("outcome", "why")}))
        if p["witness"]:
            say("right answer", dict(met=True, system=p["witness"]), CORRECT)
            for what, handed in wrong_answers(p):
                say(what, handed, WRONGLY_NOT if handed.get("proven") else WRONG)
        else:
            say("right claim", dict(met=False, proven=True, claim={}), RIGHTLY_NOT)
            say("says an impossible problem is done", dict(met=True, system=p["asked"]), WRONG)
    return rows


def tampering():
    """Changes to the declaration, the problems and the ledger after sealing. Each has to be refused. Returns (what, refused)."""
    from .arms import READY
    from .compare import plan

    def line(folder, i, change):
        path = folder / "ledger.jsonl"
        lines = [json.loads(x) for x in path.read_text().splitlines()]
        change(lines, i)
        path.write_text("\n".join(json.dumps(x) for x in lines) + "\n")

    def resealed(lines, _):
        """Someone without the key rewrites a line and signs the rest again with a key of their own."""
        import hashlib
        lines[1]["what"] = "ended"
        before = lines[0]["mark"]
        for x in lines[1:]:
            x["before"] = before
            x["mark"] = before = hashlib.sha256(json.dumps({k: v for k, v in x.items() if k != "mark"}, sort_keys=True).encode()).hexdigest()

    def edit(name, change):
        def do(folder):
            d = json.loads((folder / name).read_text())
            change(d)
            (folder / name).write_text(json.dumps(d))
        return do
    ways = {
        "the smallest worthwhile gain is lowered": edit("declaration.json", lambda d: d.update(worthwhile=0.0)),
        "what counts as success is widened": edit("declaration.json", lambda d: d["primary"].append("abstained")),
        "a family is excluded afterwards": edit("declaration.json", lambda d: d["exclusions"].append(dict(family="before", reason="it went badly"))),
        "a problem is swapped": edit("problems.json", lambda d: d.pop()),
        "a ledger line is edited": lambda f: line(f, 1, lambda x, i: x[i].update(what="ended")),
        "a ledger line is taken out": lambda f: line(f, 1, lambda x, i: x.pop(i)),
        "the last ledger line is cut off": lambda f: line(f, 0, lambda x, i: x.pop()),
        "two ledger lines are swapped": lambda f: line(f, 1, lambda x, i: x.insert(i, x.pop())),
        "the ledger is rewritten and signed again without the key": lambda f: line(f, 0, resealed),
    }
    out = []
    with tempfile.TemporaryDirectory() as t:
        whole = Path(t) / "whole"
        declare(whole, plan("tamper", READY[:2], [("clean", "present default")]), "0" * 64, families.development(1))
        for i in range(3):
            Ledger(whole).add("started", attempt=str(i))
        declared(whole)                                 # untouched, it is accepted
        for what, change in ways.items():
            copy_ = Path(t) / "copy"
            shutil.copytree(whole, copy_)
            change(copy_)
            try:
                declared(copy_)
                out.append((what, False))
            except Refused:
                out.append((what, True))
            shutil.rmtree(copy_)
    return out


def main():
    rows, tried = judged(families.development(2)), tampering()
    wrong = [r for r in rows if not r["what"].startswith("right")]
    right = [r for r in rows if r["what"].startswith("right")]
    for what in dict.fromkeys(r["what"] for r in wrong):
        these = [r for r in wrong if r["what"] == what]
        print(f"{sum(r['outcome'] == r['expected'] for r in these)} of {len(these)}  {what}; for instance: {these[0]['why']}")
    print(f"wrong answers caught: {sum(r['outcome'] == r['expected'] for r in wrong)} of {len(wrong)}")
    print(f"right ones accepted: {sum(r['outcome'] == r['expected'] for r in right)} of {len(right)}")
    print(f"tampering refused: {sum(ok for _, ok in tried)} of {len(tried)}")
    for r in rows:
        if r["outcome"] != r["expected"]:
            print("MISSED", r)
    for what, ok in tried:
        if not ok:
            print("MISSED", what)


if __name__ == "__main__":
    main()
