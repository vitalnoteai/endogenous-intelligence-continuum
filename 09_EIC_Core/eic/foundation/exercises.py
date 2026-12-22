"""Problems EIC sets itself, to find out how well its own ways of working serve it.

A real case shows only what the way that was used led to. On an exercise two ways can be followed from the same state,
with the same means, and nothing outside is touched. What is drawn here is structure at random within what a
description can say: who holds what, who can see it, what each move needs and changes, what must never be, and what
must stay possible. No answer comes with a problem, and many have none.

Such a problem is either solved at once or, most often, has no answer, so little can be learned from how long it took.
Several that can be solved are therefore put together into one: the same people act in all of them, and nothing is met
until everything is. That can be done for sure, and it grows as hard as wanted.

The generator is the engineer's. So a way of working that does well here is only known to do well on such problems,
and every past case of EIC's own is set beside them.
"""
import random
import re

from .systems import Unfit, load

NAMES = ("ga", "bo", "ri", "ku", "te", "lo", "mi", "sa")


def drawn(seed):
    """One description. The same seed gives the same one."""
    rng = random.Random(f"exercise {seed}")
    for _ in range(100):
        d = _draw(rng)
        try:
            load(d)
        except Unfit:
            continue
        return d
    raise RuntimeError("no description could be drawn")


def together(seeds, tie=None):
    """Several drawn problems as one system. Those who act are the same in all; everything else keeps to itself.

    tie: a number. One more limit is drawn with it that speaks of two of them, and then nobody knows whether it can be done.
    """
    out = dict(name="exercise", kinds={"who": 2}, exact=[], stores=[], moves=[], limits=[], purposes=[])
    for n, seed in enumerate(seeds):
        d = drawn(seed)
        actor = next(iter(d["kinds"]))
        new = {x: f"{x}{n}" for x in [*d["kinds"], *(s["name"] for s in d["stores"])]} | {actor: "who"}
        text = lambda t: re.sub(r"[A-Za-z_]\w*", lambda m: new.get(m[0], m[0]), t) if isinstance(t, str) else t
        out["kinds"] |= {new[k]: v for k, v in d["kinds"].items()}
        for s in d["stores"]:
            out["stores"].append(s | dict(name=new[s["name"]], index=[new[k] for k in s["index"]], value=text(s["value"])))
        for m in d["moves"]:
            out["moves"].append(m | dict(name=f"{m['name']}_{n}", params={p: new[k] for p, k in m["params"].items()}, needs=[text(x) for x in m["needs"]],
                                         sets={text(k): text(v) for k, v in m["sets"].items()}))
        for x in d["limits"]:
            out["limits"].append(x | dict(name=f"{x['name']}_{n}", params={p: new[k] for p, k in x["params"].items()}, holds=text(x["holds"])))
        for x in d["purposes"]:
            out["purposes"].append(x | dict(name=f"{x['name']}_{n}", each={p: new[k] for p, k in x["each"].items()}, reach=text(x["reach"])))
    if tie is not None:
        rng = random.Random(f"tie {tie}")
        one, two = (rng.choice([s for s in out["stores"] if re.search(r"\d+$", s["name"])[0] == str(n)]) for n in (0, len(seeds) - 1))
        who = {k: f"v{i}" for i, k in enumerate(out["kinds"])}
        out["limits"].append(dict(name="tie", params={who[k]: k for k in who if k in {*one["index"], *two["index"]}},
                                  holds=f"{_is(rng, one, who)} or {_is(rng, two, who)}"))
    return out


def _draw(rng):
    names = list(NAMES)
    rng.shuffle(names)
    actor, thing = names[0], names[1]
    kinds = {actor: 2, thing: rng.choice((1, 1, 2))}
    if rng.random() < 0.25:
        kinds = {actor: 2}
    stores, n = [], rng.randint(2, 3)
    for i in range(n):
        index = rng.choice([[actor], [actor], [actor, thing], [thing]] if thing in kinds else [[actor]])
        value = rng.choice(["bool", "bool", f"0..{rng.randint(2, 3)}", *([thing] if thing in kinds and thing not in index else [])])
        held = 0 if actor in index and rng.random() < 0.7 else "nobody"
        top = value.startswith("0..") and int(value[3:])
        start = rng.randint(0, top) if top else "empty" if rng.random() < 0.8 or value != "bool" else "all"
        stores.append(dict(name=names[2 + i], index=index, value=value, held=held, start=start))
    moves = [_move(rng, f"m{i}", kinds, stores, actor, thing, own=i > 0 and rng.random() < 0.15) for i in range(rng.randint(2, 4))]
    limits = [_limit(rng, f"l{i}", kinds, stores) for i in range(rng.randint(1, 2))]
    purposes = [_purpose(rng, f"p{i}", kinds, stores, actor) for i in range(rng.randint(1, 2))]
    return dict(name="exercise", kinds=kinds, exact=[], stores=stores, moves=moves, limits=limits, purposes=purposes)


def _entry(s, who):
    return f"{s['name']}[{','.join(who[k] for k in s['index'])}]"


def _is(rng, s, who, more=()):
    """A condition on one entry."""
    e = _entry(s, who)
    if s["value"] == "bool":
        return rng.choice((e, f"not {e}"))
    if s["value"].startswith("0.."):
        n = rng.randint(1, int(s["value"][3:]))
        return rng.choice((f"{e} < {n}", f"{e} >= {n}"))
    return rng.choice((f"{e} == None", f"{e} != None", *(f"{e} == {p}" for p in more)))


def _to(rng, s, who):
    e = _entry(s, who)
    if s["value"] == "bool":
        return rng.choice(("True", "True", "False"))
    if s["value"].startswith("0.."):
        return rng.choice((f"{e} + 1", f"{e} - 1", "0"))
    return rng.choice((who[s["value"]], who[s["value"]], "None"))


def _move(rng, name, kinds, stores, actor, thing, own):
    who = {actor: "a", **({thing: "t"} if thing in kinds else {})}
    changed = rng.sample(stores, rng.randint(1, min(2, len(stores))))
    seen = [s for s in stores if own or s["held"] == 0]
    needs = [_is(rng, s, who, ["t"] if s["value"] == thing else []) for s in rng.sample(seen, min(len(seen), rng.randint(0, 2)))]
    params = {who[k]: k for k in kinds if k == actor or any(k in s["index"] or s["value"] == k for s in stores)}
    return dict(name=name, params=params, by=[] if own else ["a"], needs=needs,
                sets={_entry(s, who): _to(rng, s, who) for s in changed}, **(dict(sure=rng.random() < 0.5) if own else {}))


def _limit(rng, name, kinds, stores):
    s = rng.choice(stores)
    if rng.random() < 0.5:                                    # two members set against each other
        k = rng.choice(s["index"])
        one, two = ({x: ("x" if x == k else "o") for x in kinds}, {x: ("y" if x == k else "o") for x in kinds})
        params = {"x": k, "y": k, **({"o": next(x for x in s["index"] if x != k)} if len(s["index"]) > 1 else {})}
        a, b = _entry(s, one), _entry(s, two)
        if s["value"] == "bool":
            says = f"x == y or not {a} or not {b}"
        elif s["value"].startswith("0.."):
            says = f"x == y or {a} + {b} < {rng.randint(2, 2 * int(s['value'][3:]))}"
        else:
            says = f"x == y or {a} == None or {a} != {b}"
        return dict(name=name, params=params, holds=says)
    who = {k: f"v{i}" for i, k in enumerate(kinds)}
    other = rng.choice(stores)
    used = {*s["index"], *other["index"]}
    says = _is(rng, s, who) if other is s else f"{_is(rng, s, who)} or {_is(rng, other, who)}"
    return dict(name=name, params={who[k]: k for k in kinds if k in used}, holds=says)


def _purpose(rng, name, kinds, stores, actor):
    who = {k: f"v{i}" for i, k in enumerate(kinds)}
    s = rng.choice(stores)
    used = {k for k in s["index"]}
    says = _is(rng, s, who)
    more = rng.choice(({}, {}, dict(always=True), dict(alone=[who[actor]]) if actor in used else {}))
    return dict(name=name, each={who[k]: k for k in kinds if k in used}, reach=says, **more)
