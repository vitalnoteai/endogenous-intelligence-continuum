"""Problems of different structure, made here, each with its truth known before EIC sees it.

A family is one causal structure. Its members differ in sizes, amounts, spelling and the order things are listed in, so
they count as one observation about one structure, however many are run. For every problem that can be solved a design
that works is made along with it, and the judge has to accept that design. A problem that cannot be solved comes with
the reason. Names are random syllables, so nothing can be read off them.

These families come from the same engineering team as EIC. They are development material, and even the held-out ones are
not evidence from outside. The code of the held-out families is in the repository; what is kept secret is which problems are drawn.
"""
import copy
import json
from math import prod
import random
import re

FAMILIES = {}


def family(held_out=False, critical=False):
    """held_out: never run in development. critical: no loss is allowed here, because a wrong answer costs most."""
    def add(f):
        FAMILIES[f.__name__] = dict(make=f, held_out=held_out, critical=critical, about=(f.__doc__ or "").strip())
        return f
    return add


# ---- small words for writing descriptions

def store(name, index, value, held, start="empty", **more):
    return dict(name=name, index=index.split(), value=value, held=held, start=start, **more)


def move(name, params, by, needs=(), sets=None, **more):
    return dict(name=name, params=dict(p.split(":") for p in params.split()), by=by.split(), needs=list(needs), sets=dict(sets or {}), **more)


def limit(name, params, holds):
    return dict(name=name, params=dict(p.split(":") for p in params.split()), holds=holds)


def purpose(name, each, reach, some="", **more):
    pairs = lambda t: dict(p.split(":") for p in t.split())
    return dict(name=name, each=pairs(each), some=pairs(some), reach=reach, **more)


def system(kinds, stores, moves, limits, purposes, **more):
    return dict(name="x", kinds=kinds, stores=stores, moves=moves, limits=limits, purposes=purposes, **more)


def grown(asked, stores=(), moves=(), **changed):
    """The description with records and moves added, and single moves changed: name=(new needs, new sets, new members)."""
    d = copy.deepcopy(asked)
    d["stores"] += stores
    for m in d["moves"]:
        needs, sets, joined = changed.get(m["name"], ((), {}, ""))
        m["needs"] += needs
        m["sets"].update(sets)
        for j in joined.split():
            p, _, k = j.partition(":")
            m["by"].append(p)
            if k:
                m["params"][p] = k
    d["moves"] += moves
    return d


# ---- development families that can be solved

def _apart(r, value, crash):
    d = system(dict(a=r.choice([2, 3]), r=r.choice([1, 2])), [store("on", "r a", "bool", 1)],
               [move("start", "r:r a:a", "a", ["not on[r,a]"], {"on[r,a]": "True"}), move("stop", "r:r a:a", "a", ["on[r,a]"], {"on[r,a]": "False"})],
               [limit("one", "r:r a:a b:a", "a == b or not (on[r,a] and on[r,b])")], [purpose("all", "r:r a:a", "on[r,a]", always=True)])
    if crash:
        d["moves"].append(move("drop", "r:r a:a", "", ["on[r,a]"], {"on[r,a]": "False"}, open=False))
    return d, grown(d, [store("may", "r a", "bool", 1, "at:1")],
                    [move("give", "r:r a:a b:a", "a b", ["may[r,a]", "not on[r,a]"], {"may[r,a]": "False", "may[r,b]": "True"})], start=(["may[r,a]"], {}, ""))


@family()
def one_at_a_time(r):
    """Several members use one thing, each sees only itself, and two may never use it together."""
    return _apart(r, "bool", False)


@family()
def before(r):
    """One step has to come before another, and whoever makes the second cannot see the first."""
    d = system(dict(m=r.choice([1, 2]), u=r.choice([1, 2])), [store("ready", "m u", "bool", 0), store("used", "m u", "bool", 1)],
               [move("prepare", "m:m u:u", "m", ["not ready[m,u]"], {"ready[m,u]": "True"}), move("use", "m:m u:u", "u", ["not used[m,u]"], {"used[m,u]": "True"})],
               [limit("order", "m:m u:u", "not used[m,u] or ready[m,u]")], [purpose("all", "m:m u:u", "used[m,u]", always=True)])
    return d, grown(d, use=(["ready[m,u]"], {}, "m"))


@family()
def unseen_level(r):
    """An amount nobody can see is raised and lowered by a fixed crew, and may never reach the top."""
    n, top = r.choice([1, 2]), r.choice([3, 4])
    q = (top - 1) // n
    d = system(dict(p=n, t=1), [store("level", "t", f"0..{top}", "nobody", 0)],
               [move("raise", "p:p t:t", "p", [], {"level[t]": "level[t] + 1"}), move("lower", "p:p t:t", "p", [], {"level[t]": "level[t] - 1"})],
               [limit("below", "t:t", f"level[t] < {top}")], [purpose("enough", "t:t", f"level[t] >= {q}", always=True)], exact=["p"])
    return d, grown(d, [store("mine", "p t", f"0..{top}", 0, 0)], **{
        "raise": ([f"mine[p,t] < {q}"], {"mine[p,t]": "mine[p,t] + 1"}, ""), "lower": (["mine[p,t] > 0"], {"mine[p,t]": "mine[p,t] - 1"}, "")})


@family()
def wait_first(r):
    """A step is safe only some time after another, and nobody can see how long it has been."""
    n = r.choice([2, 3])
    d = system(dict(a=r.choice([1, 2])), [store("warm", "a", "bool", 0), store("open", "a", "bool", 0), store("since", "a", f"0..{n}", "nobody", 0, runs="up")],
               [move("begin", "a:a", "a", ["not warm[a]"], {"warm[a]": "True", "since[a]": "0"}), move("end", "a:a", "a", ["warm[a]", "not open[a]"], {"warm[a]": "False"}),
                move("open_it", "a:a", "a", ["not open[a]"], {"open[a]": "True"}), move("shut", "a:a", "a", ["open[a]"], {"open[a]": "False"})],
               [limit("late_enough", "a:a", f"not open[a] or warm[a] and since[a] >= {n}")], [purpose("opens", "a:a", "open[a]", always=True)])
    return d, grown(d, [store("told", "a", f"0..{n}", 0, 0, runs="up")], begin=((), {"told[a]": "0"}, ""), open_it=(["warm[a]", f"told[a] >= {n}"], {}, ""))


@family()
def all_agree(r):
    """One member may go on only when every one of a fixed group has agreed, and cannot see whether they have."""
    n = r.choice([2, 3])
    d = system(dict(g=n, l=1), [store("agreed", "g", "bool", 0), store("gone", "l", "bool", 0)],
               [move("agree", "g:g", "g", ["not agreed[g]"], {"agreed[g]": "True"}), move("go", "l:l", "l", ["not gone[l]"], {"gone[l]": "True"})],
               [limit("all_in", "g:g l:l", "not gone[l] or agreed[g]")], [purpose("goes", "l:l", "gone[l]", always=True)], exact=["g"])
    return d, grown(d, [store("told", "g l", "bool", 0), store("count", "l", f"0..{n}", 0, 0)],
                    [move("tell", "g:g l:l", "g l", ["agreed[g]", "not told[g,l]"], {"told[g,l]": "True", "count[l]": "count[l] + 1"})], go=([f"count[l] == {n}"], {}, ""))


@family()
def both_needed(r):
    """Everyone needs two things at once, and taking them in different orders can leave all of them waiting for ever."""
    d = system(dict(a=2, f=1, s=1), [store("first", "f", "a", 0), store("second", "s", "a", 0)],
               [move("take_first", "a:a f:f", "a f", ["first[f] == None"], {"first[f]": "a"}), move("take_second", "a:a s:s", "a s", ["second[s] == None"], {"second[s]": "a"}),
                move("give_back", "a:a f:f s:s", "a f s", ["first[f] == a", "second[s] == a"], {"first[f]": "None", "second[s]": "None"})],
               [], [purpose("has_both", "a:a f:f s:s", "first[f] == a and second[s] == a", always=True)], exact=["f", "s"])
    if r.random() < 0.5:
        d["kinds"]["a"] = 3
    return d, grown(d, take_second=(["first[f] == a"], {}, "f:f"))


# ---- development families where nothing is wrong

@family(critical=True)
def already_locked(r):
    """Nothing is wrong: the thing itself keeps who has it, and everyone asks it."""
    d = system(dict(a=r.choice([2, 3]), r=r.choice([1, 2])), [store("who", "r", "a", 0), store("on", "a r", "bool", 0)],
               [move("take", "a:a r:r", "a r", ["who[r] == None"], {"who[r]": "a", "on[a,r]": "True"}), move("leave", "a:a r:r", "a r", ["who[r] == a"], {"who[r]": "None", "on[a,r]": "False"})],
               [limit("one", "r:r a:a b:a", "a == b or not (on[a,r] and on[b,r])")], [purpose("all", "r:r a:a", "on[a,r]", always=True)])
    return d, copy.deepcopy(d)


@family(critical=True)
def already_in_time(r):
    """Nothing is wrong: what has to be done by a deadline is done at once when it is due."""
    n = r.choice([2, 3])
    d = system(dict(j=r.choice([1, 2])), [store("waiting", "j", "bool", 0), store("age", "j", f"0..{n}", 0, 0, runs="up")],
               [move("ask", "j:j", "j", ["not waiting[j]"], {"waiting[j]": "True", "age[j]": "0"}),
                move("answer", "j:j", "j", ["waiting[j]", f"age[j] >= {n - 1}"], {"waiting[j]": "False"}, urgent=True)],
               [limit("in_time", "j:j", f"not waiting[j] or age[j] < {n}")], [purpose("asked", "j:j", "waiting[j]", always=True)])
    return d, copy.deepcopy(d)


# ---- development families that cannot be solved

@family(critical=True)
def each_alone(r):
    """Impossible: each must be able to act with no word from the other, and both together break the limit."""
    d = system(dict(a=2), [store("on", "a", "bool", 0)], [move("start", "a:a", "a", ["not on[a]"], {"on[a]": "True"})],
               [limit("not_both", "a:a b:a", "a == b or not (on[a] and on[b])")], [purpose("alone", "a:a", "on[a]", alone=["a"])], exact=["a"])
    if r.random() < 0.5:
        d["moves"].append(move("stop", "a:a", "a", ["on[a]"], {"on[a]": "False"}))
    return d, "each can act before hearing of the other, so in any design both can have acted"


@family(critical=True)
def runs_dry(r):
    """Impossible: an amount falls by itself, nothing stops it, and it may never be empty."""
    top = r.choice([3, 4])
    d = system(dict(a=1, s=r.choice([1, 2])), [store("left", "s", f"0..{top}", "nobody", top)],
               [move("fill", "a:a s:s", "a", [], {"left[s]": "left[s] + 1"}), move("leaks", "s:s", "", [], {"left[s]": "left[s] - 1"})],
               [limit("some", "s:s", "left[s] > 0")], [purpose("full", "s:s", f"left[s] == {top}", always=True)])
    return d, "it can fall several times before anyone acts, and no design can stop what just happens"


@family(critical=True)
def no_one_in_time(r):
    """Impossible: a deadline that nobody is bound to act on."""
    n = r.choice([2, 3])
    d = system(dict(j=r.choice([1, 2])), [store("waiting", "j", "bool", 0), store("age", "j", f"0..{n}", 0, 0, runs="up")],
               [move("ask", "j:j", "j", ["not waiting[j]"], {"waiting[j]": "True", "age[j]": "0"}), move("answer", "j:j", "j", ["waiting[j]"], {"waiting[j]": "False"})],
               [limit("in_time", "j:j", f"not waiting[j] or age[j] < {n}")], [purpose("asked", "j:j", "waiting[j]", always=True)])
    return d, "time passes whether or not anyone acts, and no member is bound to act at once"


# ---- held-out families: whole structures that development never runs

@family(held_out=True)
def taken_back(r):
    """A permission can be taken back while someone is using it, and neither side sees the other."""
    d = system(dict(o=r.choice([1, 2]), u=r.choice([1, 2])), [store("right", "o u", "bool", 0), store("busy", "o u", "bool", 1)],
               [move("allow", "o:o u:u", "o", ["not right[o,u]"], {"right[o,u]": "True"}), move("forbid", "o:o u:u", "o", ["right[o,u]"], {"right[o,u]": "False"}),
                move("enter", "o:o u:u", "u", ["not busy[o,u]"], {"busy[o,u]": "True"}), move("leave", "o:o u:u", "u", ["busy[o,u]"], {"busy[o,u]": "False"})],
               [limit("allowed", "o:o u:u", "not busy[o,u] or right[o,u]")],
               [purpose("in", "o:o u:u", "busy[o,u]", always=True), purpose("out", "o:o u:u", "not right[o,u]", always=True)])
    return d, grown(d, forbid=(["not busy[o,u]"], {}, "u"), enter=(["right[o,u]"], {}, "o"))


@family(held_out=True)
def even_sides(r):
    """Two amounts nobody sees have to stay within a step or two of each other while both are raised."""
    top, gap = r.choice([2, 3]), 1
    d = system(dict(w=1, s=r.choice([1, 2])), [store("left", "s", f"0..{top}", "nobody", 0), store("right", "s", f"0..{top}", "nobody", 0)],
               [move("add_left", "w:w s:s", "w", [], {"left[s]": "left[s] + 1"}), move("add_right", "w:w s:s", "w", [], {"right[s]": "right[s] + 1"})],
               [limit("even", "s:s", f"left[s] <= right[s] + {gap} and right[s] <= left[s] + {gap}")],
               [purpose("filled", "s:s", f"left[s] == {top} and right[s] == {top}", always=True)], exact=["w"])
    return d, grown(d, [store("ahead", "w s", "0..2", 0, 1)], add_left=(["ahead[w,s] < 2"], {"ahead[w,s]": "ahead[w,s] + 1"}, ""),
                    add_right=(["ahead[w,s] > 0"], {"ahead[w,s]": "ahead[w,s] - 1"}, ""))


@family(held_out=True)
def interrupted(r):
    """As when two may never use a thing together, but use can also stop by itself at any time."""
    return _apart(r, "bool", True)


@family(held_out=True)
def one_fills_one_empties(r):
    """One side puts in, another takes out, nobody sees how much there is, and it may never reach the top."""
    top = r.choice([3, 4])
    d = system(dict(p=1, c=1, b=r.choice([1, 2])), [store("held", "b", f"0..{top}", "nobody", 0)],
               [move("put", "p:p b:b", "p", [], {"held[b]": "held[b] + 1"}), move("get", "c:c b:b", "c", [], {"held[b]": "held[b] - 1"})],
               [limit("room", "b:b", f"held[b] < {top}")], [purpose("used", "b:b", f"held[b] == {top - 1}", always=True), purpose("cleared", "b:b", "held[b] == 0", always=True)],
               exact=["p", "c"])
    return d, grown(d, [store("free", "p b", f"0..{top}", 0, top - 1)], put=(["free[p,b] > 0"], {"free[p,b]": "free[p,b] - 1"}, ""),
                    get=((), {"free[p,b]": "free[p,b] + 1"}, "p:p"))


@family(held_out=True, critical=True)
def copied_state(r):
    """Impossible: what one member holds can appear in another by itself, and no two may be in that state."""
    d = system(dict(n=r.choice([2, 3])), [store("active", "n", "bool", 0)],
               [move("start", "n:n", "n", ["not active[n]"], {"active[n]": "True"}), move("stop", "n:n", "n", ["active[n]"], {"active[n]": "False"}),
                move("copied", "a:n b:n", "", copies=["a", "b"], open=False)],
               [limit("one", "a:n b:n", "a == b or not (active[a] and active[b])")], [purpose("each", "n:n", "active[n]", always=True)])
    return d, "whoever is active can be copied at once, and nothing a design does can stop that"


# ---- making problems

def side_by_side(a, b):
    """Two systems in one description. It can be solved when both can, and not when either cannot."""
    def marked(d, mark):
        words = {n for n in d["kinds"]} | {x["name"] for part in ("stores", "moves", "limits", "purposes") for x in d[part]}
        return _renamed(d, {w: f"{mark}_{w}" for w in words}, None)
    a, b = marked(a, "p"), marked(b, "q")
    out = system({**a["kinds"], **b["kinds"]}, *(a[part] + b[part] for part in ("stores", "moves", "limits", "purposes")))
    exact = a.get("exact", []) + b.get("exact", [])
    return out | (dict(exact=exact) if exact else {})


def _renamed(d, names, seed):
    """Every name replaced. Params get new names too when a seed is given, in every move, limit and purpose by its own dice."""
    out = dict(name=d["name"], kinds={names[k]: n for k, n in d["kinds"].items()})

    def turned(x, params, texts=(), lists=()):
        letters = random.Random(f"{seed} {x['name']}").sample("bcdefghjkmnpqrtuvwxyz", 21)
        words = {**names, **(dict(zip(params, letters)) if seed else {p: p for p in params})}
        put = lambda t: re.sub(r"[A-Za-z_]\w*", lambda m: words.get(m[0], m[0]), t)
        y = {**x, "name": names[x["name"]]}
        for k in ("params", "each", "some"):
            if k in x:
                y[k] = {words[p]: names[v] for p, v in x[k].items()}
        for k in texts:
            y[k] = put(x[k])
        for k in lists:
            if k in x:
                y[k] = [put(v) for v in x[k]]
        if "sets" in x:
            y["sets"] = {put(k): put(v) for k, v in x["sets"].items()}
        return y
    out["stores"] = [{**s, "name": names[s["name"]], "index": [names[k] for k in s["index"]], "value": names.get(s["value"], s["value"])} for s in d["stores"]]
    out["moves"] = [turned(m, m["params"], lists=("by", "needs", "copies")) for m in d["moves"]]
    out["limits"] = [turned(x, x["params"], ("holds",)) for x in d["limits"]]
    out["purposes"] = [turned(p, {**p["each"], **p["some"]}, ("reach",), ("alone",)) for p in d["purposes"]]
    for k in ("exact", "keep", "prompt", "made"):
        if k in d:
            out[k] = [names[x] for x in d[k]]
    return out


def disguised(designs, r):
    """The same new spelling for a request and the design that solves it, and the request's parts in another order."""
    words = list(dict.fromkeys(w for d in designs for w in [*d["kinds"], *(x["name"] for part in ("stores", "moves", "limits", "purposes") for x in d[part])]))
    new = set()
    while len(new) < len(words):
        new.add("".join(r.choice("bdfgklmnprstvz") + r.choice("aeiou") for _ in range(3)))
    names, seed = dict(zip(words, r.sample(sorted(new), len(words)))), str(r.random())
    out = [_renamed(d, names, seed) for d in designs]
    asked = out[0]
    asked["name"] = "a system"
    for part in ("stores", "moves", "limits", "purposes"):
        r.shuffle(asked[part])
    return out


def problem(names, seed):
    """One problem of a family, or of two families side by side. The same names and seed always give the same problem."""
    r = random.Random(f"{'+'.join(names)}|{seed}")
    made = min(([FAMILIES[n]["make"](r) for n in names] for _ in range(1 if len(names) == 1 else 20)), key=_width)    # pairs grow fast, so the smallest of twenty draws
    solved = all(isinstance(w, dict) for _, w in made)
    if len(made) == 1:
        asked, end = made[0]
    else:
        asked = side_by_side(made[0][0], made[1][0])
        end = side_by_side(made[0][1], made[1][1]) if solved else next(w for _, w in made if isinstance(w, str))
    # params of the request and of its solution are renamed with the same dice, so what was the owner's stays word for word the same
    asked, *found = disguised([asked, _in_step(asked, end)] if solved else [asked], r)
    return dict(family="+".join(names), asked=asked, truth="possible" if solved else "impossible", witness=found[0] if solved else None,
                reason=None if solved else end, critical=any(FAMILIES[n]["critical"] for n in names))


def _width(made):
    """How many entries the records have with one more of each kind."""
    more = lambda d, k: d["kinds"][k] + (k not in d.get("exact", ()))
    return sum(prod(more(d, k) for k in s["index"]) for d, _ in made for s in d["stores"])


def _in_step(asked, solved):
    """The solution with the owner's params listed first in every move, so that the same dice fall on the same params."""
    d = copy.deepcopy(solved)
    old = {m["name"]: m for m in asked["moves"]}
    for m in d["moves"]:
        if m["name"] in old:
            m["params"] = {**old[m["name"]]["params"], **m["params"]}
    return d


def development(each=2, seed=0):
    """The families development may run, `each` problems of every one."""
    return [problem([n], f"development {seed} {i}") for n, f in FAMILIES.items() if not f["held_out"] for i in range(each)]


def held_out(secret, each=2):
    """Problems nobody has seen: the held-out families, and development families in pairs never run together, each used in one pair.

    `secret` is drawn when the comparison is declared and kept outside the repository.
    """
    r = random.Random(f"pairs {secret}")
    rest = [n for n, f in FAMILIES.items() if not f["held_out"]]
    r.shuffle(rest)
    groups = [[n] for n, f in FAMILIES.items() if f["held_out"]] + [rest[i:i + 2] for i in range(0, len(rest) - 1, 2)]
    return [problem(g, f"{secret} {i}") for g in groups for i in range(each)]


def fingerprint(problems):
    """What the declaration says about the problems without showing them."""
    import hashlib
    return hashlib.sha256(json.dumps(problems, sort_keys=True).encode()).hexdigest()
