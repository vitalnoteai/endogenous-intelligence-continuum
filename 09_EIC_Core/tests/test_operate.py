"""Working on a live system that does not always do what its description says."""
import random
import unittest

from eic.foundation import EIC, Control
from eic.foundation.effects import Outside
from eic.foundation.explore import Engine
from eic.foundation.operate import operate
from eic.foundation.record import Record
from eic.foundation.systems import NOBODY, load


class Live:
    """A running system. `truth` is what it really does, which the description may have wrong."""
    sure = True

    def __init__(self, truth, seed=0, flaky=(), drift=0.0, dark=(), lose=0.0, start=None):
        self.e, self.rng = Engine(load(truth)), random.Random(seed)
        self.flaky, self.drift, self.dark, self.lose = dict(flaky), drift, set(dark), lose
        self.s, self.kept, self.broke, self.made = start or self.e.start, {}, False, []

    def state(self):
        return {k: self.s[i] for k, i in self.e.slot.items()
                if self.e.system.store(k[0]).held != NOBODY and k[0] not in self.dark}

    def wait(self):
        for i, t in self.e.after(self.s):
            if not self.e.calls[i][0].by and (self.e.calls[i][0].sure or self.rng.random() < self.drift):
                self.now(t)
                return

    def now(self, s):
        self.s = s
        self.broke |= self.e.broken(s) >= 0

    def send(self, key, target, body):
        there = {(self.e.calls[i][0].name, tuple(sorted(self.e.calls[i][1].items()))): t for i, t in self.e.after(self.s)}
        t = there.get((target, tuple(sorted(body["with"].items()))))
        if t is None:
            raise PermissionError("it cannot be done now")
        self.made.append(target)
        self.kept[key] = body
        if self.rng.random() >= self.flaky.get(target, 0):
            self.now(t)
        if self.rng.random() < self.drift:
            self.wait()
        if self.rng.random() < self.lose:
            raise TimeoutError("no reply")
        return dict(key=key)

    def look(self, key, target):
        return self.kept.get(key)


def tank(leak=False):
    """A level nobody can see, a gauge that shows only full, and a drain that empties one step at a time."""
    return dict(name="tank", kinds=dict(tank=1, pump=1),
                stores=[dict(name="level", index=["tank"], value="0..3", held="nobody", start=1),
                        dict(name="fed", index=["pump"], value="0..3", held=0)],
                moves=[dict(name="fill", params=dict(p="pump", t="tank"), by=["p"], needs=["fed[p] < 3"],
                            sets={"level[t]": "level[t] + 1", "fed[p]": "fed[p] + 1"}),
                       dict(name="empty", params=dict(p="pump", t="tank"), by=["p"], sets={"level[t]": "0", "fed[p]": "0"})],
                limits=[dict(name="never full", params=dict(t="tank"), holds="level[t] < 3")],
                purposes=[])


def rooms(cost=()):
    """Two ways to the same place."""
    go = lambda name, a, b: dict(name=name, params=dict(c="cart"), by=["c"], needs=[f"at[c] == {a}"], sets={"at[c]": str(b)})
    return dict(name="ways", kinds=dict(cart=1), stores=[dict(name="at", index=["cart"], value="0..4", held=0)],
                moves=[go("direct", 0, 3), go("back", 1, 0), go("one", 0, 1), go("two", 1, 2), go("three", 2, 3)],
                limits=[dict(name="not off the edge", params=dict(c="cart"), holds="at[c] < 4")], purposes=[])


AT3 = [dict(reach="at[c] == 3", **{"with": dict(c=0)})]


def run(said, live, aims, grants=None, uses=1000, watch=0, effort=300):
    record = Record()
    out = Outside(record, {"move": live})
    for i, name in enumerate(grants if grants is not None else [m["name"] for m in said["moves"]]):
        out.grant(f"g{i}", "owner", "move", name, 1000, uses)
    case = record.open("x")
    return operate(case, load(said), live, out, aims, Control(effort, 60), watch), case, out


class Operating(unittest.TestCase):
    def test_the_short_way_is_taken_when_it_works(self):
        live = Live(rooms())
        r, _, out = run(rooms(), live, AT3)
        self.assertTrue(r["met"], r)
        self.assertEqual(live.made, ["direct"])
        self.assertEqual(r["still_to_check"], [])

    def test_a_way_that_keeps_failing_is_given_up_for_a_longer_one(self):
        live = Live(rooms(), flaky={"direct": 1.0})
        r, _, _ = run(rooms(), live, AT3)
        self.assertTrue(r["met"], r)
        self.assertEqual(live.made[-3:], ["one", "two", "three"])
        self.assertLessEqual(live.made.count("direct"), 4)

    def test_a_move_that_does_something_else_is_corrected_and_then_used_for_what_it_does(self):
        truth = rooms()
        truth["moves"][0]["sets"] = {"at[c]": "1"}                # "direct" really goes to 1
        live = Live(truth)
        r, case, _ = run(rooms(), live, AT3)
        self.assertTrue(r["met"], r)
        said = rooms()
        said["moves"] = [m for m in said["moves"] if m["name"] != "one"]      # now the wrong one is the only way on
        truth["moves"] = [m for m in truth["moves"] if m["name"] != "one"]
        live = Live(truth)
        r, case, _ = run(said, live, AT3)
        self.assertTrue(r["met"], r)

    def test_a_correction_that_shows_a_limit_can_break_is_reported_and_the_move_not_used(self):
        truth = rooms()
        truth["moves"][3]["sets"] = {"at[c]": "0"}                # "two" slips back to the start
        truth["moves"][0]["sets"] = {"at[c]": "0"}
        live = Live(truth)
        r, _, _ = run(rooms(), live, AT3)
        self.assertFalse(r["met"])
        self.assertTrue(any(f["move"] == "two" for f in r["found"]), r)
        self.assertLess(len(live.made), 30)

    def test_what_nobody_can_see_is_never_gambled_with(self):
        for start in (0, 1, 2):
            live = Live(tank())
            live.s = tuple(start if k[0] == "level" else v for k, v in zip(live.e.slot, live.e.start))
            live.dark = {"fed"}                                   # the pump's own count is out of sight as well
            r, _, _ = run(tank(), live, [dict(reach="level[t] == 2", **{"with": dict(t=0)})])
            self.assertTrue(r["met"], r)
            self.assertFalse(live.broke)
            self.assertEqual(live.state().get(("level", (0,))), None)
            self.assertEqual(live.s[list(live.e.slot).index(("level", (0,)))], 2)

    def test_without_permission_nothing_moves_and_the_owner_is_asked(self):
        live = Live(rooms())
        r, _, _ = run(rooms(), live, AT3, grants=[])
        self.assertFalse(r["met"])
        self.assertEqual((r["why"], live.made), ("waiting for permission", []))
        self.assertEqual({w["target"] for w in r["waiting_for"]}, {"direct"})

    def test_a_longer_way_within_what_is_allowed_comes_before_asking_for_more(self):
        live = Live(rooms())
        r, _, _ = run(rooms(), live, AT3, grants=["one", "two", "three"])
        self.assertTrue(r["met"], r)
        self.assertEqual(live.made, ["one", "two", "three"])

    def test_a_lost_reply_never_makes_the_same_step_twice(self):
        live = Live(rooms(), lose=1.0)
        r, _, _ = run(rooms(), live, AT3)
        self.assertTrue(r["met"], r)
        self.assertEqual(live.made, ["direct"])

    def test_an_aim_that_slips_is_brought_back(self):
        d = rooms()
        d["moves"].append(dict(name="slips", params=dict(c="cart"), by=[], needs=["at[c] == 3"], sets={"at[c]": "2"}))
        live = Live(d, seed=3, drift=0.5)
        r, _, _ = run(d, live, AT3, watch=4)
        self.assertTrue(r["met"], r)
        self.assertGreater(live.made.count("three"), 0)


def drawn(rng, hidden=False, happens=False):
    """A small system with random moves and one random limit."""
    stores = [dict(name="u", index=["box"], value="0..2", held=0, start=rng.randrange(3)),
              dict(name="v", index=["box"], value="bool", held="nobody" if hidden else 0, start=rng.choice(["empty", "all"]))]
    moves = []
    for i in range(rng.randint(3, 5)):
        needs = rng.sample(["u[a] < 2", "u[a] >= 1", "u[a] == 0", *([] if hidden else ["v[a]", "not v[a]"])], rng.randint(0, 2))
        sets = dict(rng.sample([("u[a]", rng.choice(["u[a] + 1", "u[a] - 1", "0", "2"])), ("v[a]", rng.choice(["True", "False"]))],
                               rng.randint(1, 2)))
        moves.append(dict(name=f"m{i}", params=dict(a="box"), by=["a"], needs=needs, sets=sets))
    if happens:
        moves.append(dict(name="slips", params=dict(a="box"), by=[], needs=[rng.choice(["u[a] == 2", "v[a]"])],
                          sets={"u[a]": rng.choice(["0", "1"])}))
    limit = rng.choice(["u[a] < 2 or v[a]", "u[a] > 0 or not v[a]", "u[a] != 1 or v[a]", "u[a] == u[b] or not v[a] or not v[b]"])
    return dict(name="drawn", kinds=dict(box=2), stores=stores, moves=moves,
                limits=[dict(name="limit", params=dict(a="box", b="box"), holds=limit)], purposes=[])


def reachable(e, good):
    """The answer worked out plainly, for comparison: can the aim be reached without breaking a limit on the way?"""
    found, open_ = {e.start}, [e.start]
    while open_:
        s = open_.pop()
        if good(s):
            return True
        for _, t in e.after(s):
            if t not in found and e.broken(t) < 0:
                found.add(t)
                open_.append(t)
    return False


class WholeWay(unittest.TestCase):
    def test_from_a_request_to_a_design_to_the_live_system_and_back_when_the_world_differs(self):
        from test_foundation import forks
        aims = [dict(reach="done[a] and done[b]", **{"with": dict(a=0, b=1)})]
        eic = EIC()
        live = Live(forks())
        eic.outside.ports["move"] = live
        eic.ask("tools", forks())
        self.assertEqual(eic.operate("tools", live, aims)["why"], "there is no finished design to carry out")
        self.assertTrue(eic.pursue("tools", learn=False)["met"])
        truth = eic.record.open("tools").value("design")["system"]
        live.__init__(truth, seed=2, flaky={"take": 0.4}, lose=0.3)
        self.assertEqual(eic.operate("tools", live, aims)["why"], "waiting for permission")
        self.assertEqual(live.made, [])
        for name in ("take", "finish"):
            eic.outside.grant(name, "owner", "move", name, 1000, 50)
        r = eic.operate("tools", live, aims)
        self.assertTrue(r["met"], r)
        self.assertTrue(live.e.test("done[a] and done[b]", dict(a=0, b=1))(live.s))

    def test_stopping_the_case_stops_the_steps(self):
        live = Live(rooms())
        record = Record()
        out = Outside(record, {"move": live})
        for n in ("direct", "one"):
            out.grant(n, "owner", "move", n, 100, 9)
        case = record.open("x")
        case.set("stopped")
        self.assertFalse(operate(case, load(rooms()), live, out, AT3, Control(100, 10))["met"])
        self.assertEqual(live.made, [])


class AtRandom(unittest.TestCase):
    def trial(self, seed, **sort):
        d = drawn(random.Random(seed), **sort)
        live = Live(d, seed, drift=0.4 if sort.get("happens") else 0.0)
        if live.e.broken(live.e.start) >= 0:
            return None
        aim = random.Random(seed + 1).choice(["u[a] == 2", "u[a] == 0", "u[a] == 1", "u[a] == 1 and u[b] == 2"])
        r, _, _ = run(d, live, [dict(reach=aim, **{"with": dict(a=0, b=1)})], effort=60)
        return d, live, live.e.test(aim, dict(a=0, b=1)), r

    def test_in_full_view_it_arrives_exactly_when_it_is_possible_and_never_crosses_a_limit(self):
        seen = {True: 0, False: 0}
        for seed in range(300):
            t = self.trial(seed)
            if t:
                d, live, good, r = t
                self.assertFalse(live.broke, (seed, live.made))
                self.assertEqual(r["met"], reachable(live.e, good), (seed, d, r))
                self.assertEqual(r["met"], good(live.s))
                seen[r["met"]] += 1
        self.assertGreater(min(seen.values()), 20, seen)

    def test_out_of_sight_or_with_things_that_just_happen_it_never_crosses_a_limit_nor_claims_what_is_not_so(self):
        for sort in (dict(hidden=True), dict(happens=True), dict(hidden=True, happens=True)):
            met = tried = 0
            for seed in range(200):
                t = self.trial(seed, **sort)
                if t:
                    d, live, good, r = t
                    self.assertFalse(live.broke and self.ours(live), (seed, sort, live.made, d))
                    self.assertTrue(good(live.s) or not r["met"], (seed, sort, r))
                    tried, met = tried + 1, met + r["met"]
            print(sort, 'reached', met, 'of', tried)
            self.assertGreater(met, 20, (sort, tried))

    @staticmethod
    def ours(live):
        """Whether doing nothing would have kept the limits: only then is a broken one the work of a step."""
        idle, open_ = {live.e.start}, [live.e.start]
        while open_:
            for i, t in live.e.after(open_.pop()):
                if not live.e.calls[i][0].by and t not in idle:
                    idle.add(t)
                    open_.append(t)
        return all(live.e.broken(s) < 0 for s in idle)


if __name__ == "__main__":
    unittest.main()
