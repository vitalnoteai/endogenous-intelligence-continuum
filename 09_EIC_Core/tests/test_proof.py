"""Saying that something is impossible is the strongest claim EIC makes, so it is checked against finding a way."""
import random
import unittest

from eic.foundation import EIC
from eic.foundation.growth import wider
from eic.foundation.loop import Control
from eic.foundation.proof import apart, beyond, clash
from eic.foundation.search import search
from eic.foundation.systems import load


def tank(rises="l[a] < 3", held=0):
    return dict(name="tank", kinds=dict(u=1), stores=[dict(name="l", index=["u"], value="0..3", held=held, start=1)], moves=[
        dict(name="rises", params=dict(a="u"), by=[], sure=True, needs=[rises], sets={"l[a]": "l[a] + 1"}),
        dict(name="drain", params=dict(a="u"), by=["a"], needs=[], sets={"l[a]": "l[a] - 1"})],
        limits=[dict(name="never full", params=dict(a="u"), holds="l[a] < 3")], purposes=[])


def purse(start):
    return dict(name="purse", kinds=dict(buyer=2, purse=1), exact=["buyer", "purse"], stores=[
        dict(name="left", index=["purse"], value="0..4", held="nobody", start=start), dict(name="got", index=["buyer"], value="bool", held=0)],
        moves=[dict(name="buy", params=dict(b="buyer", q="purse"), by=["b"], needs=[], sets={"left[q]": "left[q] - 1", "got[b]": "True"})],
        limits=[dict(name="one stays", params=dict(q="purse"), holds="left[q] >= 1")],
        purposes=[dict(name="each can buy alone", each=dict(b="buyer"), reach="got[b]", alone=["b"])])


def drawn(rng):
    """A small request at random. Many of these cannot be met."""
    held = rng.choice([0, "nobody"])
    stores = [dict(name="u", index=["box"], value="0..3", held=held, start=rng.randrange(3)), dict(name="v", index=["box"], value="bool", held=0)]
    moves = []
    for i in range(rng.randint(2, 4)):
        by = ["a"] if i < 2 or rng.random() < 0.5 else []
        can = ["v[a]", "not v[a]"] + ([] if held == "nobody" and by else ["u[a] < 2", "u[a] >= 1"])
        sets = dict(rng.sample([("u[a]", rng.choice(["u[a] + 1", "u[a] - 1"])), ("v[a]", rng.choice(["True", "False"]))], rng.randint(1, 2)))
        moves.append(dict(name=f"m{i}", params=dict(a="box"), by=by, needs=rng.sample(can, rng.randint(0, 1)), sets=sets))
    two = rng.random() < 0.5
    limit = rng.choice(["a == b or not v[a] or not v[b]", "a == b or u[a] + u[b] < 4"] if two else ["u[a] < 3", "u[a] >= 1", "u[a] != 2 or v[a]"])
    return dict(name="drawn", kinds=dict(box=2), exact=["box"], stores=stores, moves=moves,
                limits=[dict(name="limit", params=dict(a="box", b="box") if two else dict(a="box"), holds=limit)],
                purposes=[dict(name="purpose", each=dict(a="box"), reach=rng.choice(["u[a] == 2", "v[a]", "u[a] == 0 and v[a]"]),
                               **rng.choice([{}, dict(always=True), dict(alone=["a"])]))])


class Impossible(unittest.TestCase):
    def test_what_just_happens_and_cannot_be_kept_up_with(self):
        self.assertEqual(beyond(load(tank()))["limits"], ["never full"])
        self.assertIsNone(beyond(load(tank("l[a] < 2"))))

    def test_only_what_stands_in_the_way_is_named(self):
        d = tank("l[a] < 2")
        d["limits"].append(dict(name="never empty", params=dict(a="u"), holds="l[a] != 0"))
        d["purposes"] = [dict(name="can be two", each=dict(a="u"), reach="l[a] == 2"), dict(name="can be emptied", each=dict(a="u"), reach="l[a] == 0")]
        got = beyond(load(d))
        self.assertEqual((got["limits"], got["purposes"]), (["never empty"], ["can be emptied"]))

    def test_two_who_cannot_tell_each_other_and_a_thing_neither_holds(self):
        self.assertEqual(apart(load(purse(2)))["limit"], "one stays")
        self.assertIsNone(apart(load(purse(3))))
        r = EIC()
        r.ask("purse", purse(2))
        got = r.pursue("purse", seconds=10)
        self.assertFalse(got["met"])
        self.assertTrue(got["question"]["proven"])

    def test_a_way_is_never_found_where_it_was_said_there_is_none(self):
        rng, said, found = random.Random(4), 0, 0
        for _ in range(80):
            s = load(drawn(rng))
            wall = clash(s) or apart(s) or beyond(s, wider(s))
            got = search(s, None, Control(400, 2, reserve=0), workers=1).course
            said, found = said + bool(wall), found + got.met
            self.assertFalse(wall and got.met, (s, wall, got.steps))
        self.assertGreater(said, 20)
        self.assertGreater(found, 5)
        print(f"\n{said} said to be impossible, {found} solved, of 80; none both")


if __name__ == "__main__":
    unittest.main()
