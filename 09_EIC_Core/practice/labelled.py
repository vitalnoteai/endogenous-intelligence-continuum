"""Eighteen small systems whose parts an engineer named in BCSO, and whose live behaviour differs from their description.

Development material, written by the same engineer as the matcher. The labels were written from the class definitions in
release RC-3.0 and committed before the matcher in eic/foundation/binding.py existed; Git shows the order. The engineer
had seen lists of BCSO's links by then, so this is not blind and not evidence from outside.

`labels`: part -> the classes that would be right for it. A part that is missing there fits no class the engineer could name:
the right answer is "none of these". EIC never gets the labels, and nothing EIC reads depends on a name.
`truth(before, after, move, memory)` has the last word on what a step does; returning False means the step is refused.
It is also called with move None each time somebody only waits.
"""
from collections import namedtuple

Labelled = namedtuple("Labelled", "description labels truth why")
SYSTEMS = {}


def _system(name, stores, moves):
    return dict(name=name, kinds=dict(unit=1), stores=[dict(name=n, index=["unit"], value=v, held=0, start=s) for n, v, s in stores],
                moves=[dict(name=n, params=dict(a="unit"), by=["a"], needs=needs, sets=sets) for n, needs, sets in moves], limits=[], purposes=[])


def _add(name, stores, moves, labels, why):
    def with_(truth):
        SYSTEMS[name] = Labelled(_system(name, stores, moves), {k: frozenset(f"BCSO:{c}" for c in v.split()) for k, v in labels.items()}, truth, why)
        return truth
    return with_


def _up(n, top):
    return [f"{n}[a] < {top}"], {f"{n}[a]": f"{n}[a] + 1"}


def _down(n):
    return [f"{n}[a] > 0"], {f"{n}[a]": f"{n}[a] - 1"}


def _on(n):
    return [f"not {n}[a]"], {f"{n}[a]": "True"}


def _off(n):
    return [f"{n}[a]"], {f"{n}[a]": "False"}


@_add("hoist", [("h", "0..5", 0)], [("lift", *_up("h", 5)), ("down", *_down("h")), ("rest", [], {})],
      dict(lift="0055", rest="0056 0157"), "three lifts use up what lifting needs, until it is rested")
def _(b, a, m, k):
    k["n"] = 0 if m == "rest" else k.get("n", 0)
    if m == "lift":
        k["n"] += 1
        a["h"] = b["h"] if k["n"] > 3 else a["h"]


@_add("stock", [("s", "0..5", 3), ("made", "0..5", 0)],
      [("use", ["s[a] > 0", "made[a] < 5"], {"s[a]": "s[a] - 1", "made[a]": "made[a] + 1"}), ("refill", *_up("s", 5)), ("order", [], {}), ("ship", *_down("made"))],
      dict(use="0055", refill="0056", s="0046 0047", order="0194"), "a refill arrives only when one was ordered since the last")
def _(b, a, m, k):
    if m == "order":
        k["due"] = True
    if m == "refill" and not k.pop("due", False):
        a["s"] = b["s"]


@_add("gate", [("ok", "bool", "empty"), ("done", "0..5", 0)],
      [("grant", *_on("ok")), ("act", ["ok[a]", "done[a] < 5"], {"done[a]": "done[a] + 1"}), ("undo", *_down("done")), ("revoke", *_off("ok"))],
      dict(grant="0201 0444", ok="0174 0183"), "one grant is good for two acts")
def _(b, a, m, k):
    k["n"] = 0 if m == "grant" else k.get("n", 0)
    if m == "act":
        k["n"] += 1
        if k["n"] > 2:
            return False


@_add("line", [("waiting", "0..5", 2)], [("arrive", *_up("waiting", 5)), ("serve", *_down("waiting")), ("pause", [], {})],
      dict(waiting="0326", arrive="0052", pause="0157 0056"), "the server stops after two in a row until it has paused")
def _(b, a, m, k):
    k["n"] = 0 if m == "pause" else k.get("n", 0)
    if m == "serve":
        k["n"] += 1
        if k["n"] > 2:
            a["waiting"] = b["waiting"]


@_add("spike", [("out", "bool", "empty")], [("fire", *_on("out")), ("settle", *_off("out")), ("idle", [], {})],
      {}, "it cannot fire in the step right after settling")
def _(b, a, m, k):
    if m == "fire" and k.get("last") == "settle":
        a["out"] = False
    k["last"] = m


@_add("shop", [("wear", "0..4", 2)], [("run", *_up("wear", 4)), ("mend", *_down("wear")), ("restock", [], {})],
      dict(wear="0342", mend="0747", restock="0056"), "mending uses spare parts: two, until restocked")
def _(b, a, m, k):
    k["n"] = 0 if m == "restock" else k.get("n", 0)
    if m == "mend":
        k["n"] += 1
        if k["n"] > 2:
            a["wear"] = b["wear"]


@_add("shield", [("safe", "bool", "empty")], [("expose", *_on("safe")), ("wash", *_off("safe")), ("idle", [], {})],
      dict(expose="0336 0579"), "it takes three exposures in all before one protects")
def _(b, a, m, k):
    if m == "expose":
        k["n"] = k.get("n", 0) + 1
        a["safe"] = k["n"] >= 3


@_add("dose", [("effect", "0..4", 0)], [("give", *_up("effect", 4)), ("fade", *_down("effect")), ("gap", [], {})],
      dict(give="0579 0517", gap="0612"), "each dose blunts the next; two gaps restore it")
def _(b, a, m, k):
    n = k.get("n", 0)
    if m == "give":
        a["effect"] = b["effect"] if n >= 2 else a["effect"]
        n = min(2, n + 1)
    k["n"] = max(0, n - 1) if m == "gap" else n


@_add("tank", [("level", "0..4", 0), ("valve", "bool", "empty")],
      [("put", *_up("level", 4)), ("take", *_down("level")), ("open", *_on("valve")), ("shut", *_off("valve"))],
      dict(level="0320 0047", put="0056", take="0055"), "nothing goes in while the valve is shut")
def _(b, a, m, k):
    if m == "put" and not b["valve"]:
        a["level"] = b["level"]


@_add("outbreak", [("n", "0..4", 0), ("closed", "bool", "empty")],
      [("spread", ["not closed[a]", "n[a] < 4"], {"n[a]": "n[a] + 1"}), ("seal", *_on("closed")), ("unseal", *_off("closed")), ("clear", *_down("n"))],
      dict(seal="0296", spread="0804", clear="0597 0770"), "clearing works only while it is sealed")
def _(b, a, m, k):
    if m == "clear" and not b["closed"]:
        a["n"] = b["n"]


@_add("stages", [("passed", "bool", "empty"), ("stage", "0..4", 0)],
      [("check", *_on("passed")), ("go", ["passed[a]", "stage[a] < 4"], {"stage[a]": "stage[a] + 1", "passed[a]": "False"}), ("back", *_down("stage")), ("clean", [], {})],
      dict(check="0725", go="0023", passed="0144"), "a check passes only when it was cleaned since the last move on")
def _(b, a, m, k):
    k["clean"] = m == "clean" or k.get("clean", False) and m != "go"
    if m == "check" and not k["clean"]:
        a["passed"] = False


@_add("lamp", [("on", "bool", "empty")], [("push", *_on("on")), ("clear", *_off("on"))], {}, "it takes every second push")
def _(b, a, m, k):
    if m == "push":
        k["n"] = k.get("n", 0) + 1
        a["on"] = k["n"] % 2 == 0


@_add("dial", [("d", "0..5", 0)], [("step", *_up("d", 5)), ("zero", ["d[a] > 0"], {"d[a]": "0"})], {}, "every third step slips")
def _(b, a, m, k):
    if m == "step":
        k["n"] = k.get("n", 0) + 1
        if k["n"] % 3 == 0:
            a["d"] = b["d"]


@_add("locks", [("open", "bool", "empty")], [("left", [], {}), ("right", [], {}), ("turn", *_on("open")), ("shut", *_off("open"))], {},
      "it turns only when left came right before right")
def _(b, a, m, k):
    if m == "turn":
        a["open"] = k.get("run", ())[-2:] == ("left", "right")
    k["run"] = (*k.get("run", ()), m)[-4:]


@_add("leak", [("w", "0..4", 0)], [("fill", *_up("w", 4)), ("drain", *_down("w"))], dict(fill="0056", w="0046 0047", drain="0055"), "it loses one whenever nobody acts")
def _(b, a, m, k):
    if m is None:
        a["w"] = max(0, b["w"] - 1)


@_add("pool", [("p", "0..5", 3), ("work", "0..5", 0)],
      [("spend", ["p[a] > 0", "work[a] < 5"], {"p[a]": "p[a] - 1", "work[a]": "work[a] + 1"}), ("earn", *_up("p", 5)), ("deliver", *_down("work"))],
      dict(p="0046 0047", spend="0055", earn="0056"), "nothing: the description is right")
def _(b, a, m, k):
    pass


@_add("skill", [("s", "0..4", 0)], [("study", *_up("s", 4)), ("other", [], {})], dict(study="0672", other="0696", s="0673"), "two other things in a row make it forget one")
def _(b, a, m, k):
    k["n"] = k.get("n", 0) + 1 if m == "other" else 0
    if k["n"] == 2:
        a["s"], k["n"] = max(0, b["s"] - 1), 0


@_add("cells", [("size", "0..3", 0), ("ready", "bool", "empty"), ("count", "0..4", 0)],
      [("grow", *_up("size", 3)), ("copy", ["size[a] == 3", "not ready[a]"], {"ready[a]": "True"}),
       ("split", ["ready[a]", "count[a] < 4"], {"ready[a]": "False", "size[a]": "0", "count[a]": "count[a] + 1"}), ("lose", *_down("count"))],
      dict(grow="0732", split="0743", copy="0684 0725"), "after two splits it no longer grows until one is lost")
def _(b, a, m, k):
    k["n"] = 0 if m == "lose" else k.get("n", 0) + (m == "split")
    if m == "grow" and k["n"] >= 2:
        a["size"] = b["size"]
