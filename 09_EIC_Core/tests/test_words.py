"""EIC makes operations it was not given, where work was missed for want of them, and uses them like the ones it was given."""
import json
import unittest

from eic.foundation import EIC, words
from eic.foundation.advance import HAND
from eic.foundation.loop import Control
from eic.foundation.procedure import LONGEST, OPS, compiled, make, runner
from eic.foundation.skills import Maker

SUM = "repeat(lambda s, k: (k + s), 0, a)"


def _same(f, x, y):
    try:
        gives = [f(x(b), y(b)) for b in range(1, 5)]
    except OverflowError:
        return False
    return len({g - 2 ** b for b, g in enumerate(gives, 1)}) == 1


class Going(unittest.TestCase):
    def test_going_on_ends_or_says_that_it_does_not(self):
        self.assertEqual(runner(SUM, ["a", "b"])(5, 0), 10)
        self.assertEqual(runner("count(lambda s: s + 2, 0, lambda s: s < a)", ["a"])(7), 4)
        for text in ("settle(lambda s: s, 0, lambda s: True)", f"repeat(lambda s, k: s, 0, {LONGEST + 1})", "repeat(lambda s, k: s * s, 9, 40)"):
            with self.assertRaises(OverflowError):
                runner(text, ["a"])(1)

    def test_what_is_proposed_does_something_new_each_time(self):
        seen = set()
        for text, sort in words.candidates(Control(6000, 30)):
            gives = []
            for a, b in words.POINTS:
                try:
                    gives.append(runner(text, ["a", "b"])(a, b))
                except OverflowError:
                    gives.append(None)
            self.assertNotIn(tuple(gives), seen)
            seen.add(tuple(gives))
        self.assertGreater(len(seen), 100)
        for ins, out, form in OPS.values():                       # and never what one given operation does already
            if len(ins) == 2 and ins[0] == "number":
                self.assertNotIn(tuple(runner(form.format("a", "b"), ["a", "b"])(a, b) for a, b in words.POINTS), seen)


class Using(unittest.TestCase):
    def test_a_made_operation_is_used_on_other_things_than_the_inputs(self):
        cases = [(dict(a=a, b=b), sum(range(a + b)) - b) for a in range(1, 6) for b in range(1, 4)]
        name = words.called(SUM)
        with_it = make(cases, Control(10 ** 6, 20), {name: words.as_ability(SUM, "number")})
        self.assertIsNotNone(with_it.text)
        self.assertEqual(with_it.uses, [name])
        f = runner(with_it.text, ["a", "b"], compiled({name: words.as_ability(SUM, "number")}))
        self.assertEqual(f(a=9, b=4), sum(range(13)) - 4)

    def test_one_may_be_built_on_another_in_any_order(self):
        first = words.called(SUM)
        both = {"x": words.as_ability(f"{first}(a, b) + 1", "number"), first: words.as_ability(SUM, "number")}
        self.assertEqual(compiled(both)["x"](4, 0), 7)

    def test_what_is_missing_is_found_from_the_work_that_was_missed(self):
        found = list(words.candidates(Control(10 ** 6, 30)))
        saved, words.wanted = words.wanted, lambda n: ([(dict(a=a, b=b), 2 ** b + a) for a in range(4) for b in range(1, 5)], [])
        try:
            got = words.missing(0, found, {}, 30)
        finally:
            words.wanted = saved
        self.assertTrue(got)
        for text in got:                                          # each can make 2, 4, 8, 16 out of something simple
            f = runner(text, ["a", "b"])
            simple = [lambda b, n=n: n for n in range(3)] + [lambda b: b, lambda b: b + 1, lambda b: b - 1]
            self.assertTrue(any(_same(f, x, y) for x in simple for y in simple), text)

    def test_kept_ones_stand_in_eics_record_and_fall_when_withdrawn(self):
        e, task = EIC(), words.Operations()
        self.assertEqual(task.present(e.own), HAND)
        e.own.learn("round:" + task.name, {}, "measured", "EIC")
        task.kept(e.own, json.dumps([[SUM, "number"]]))
        name = words.called(SUM)
        self.assertIn(name, Maker(e.own).kept())
        self.assertEqual(json.loads(task.present(e.own)), [[SUM, "number"]])
        e.own.withdraw("skill:" + name, "the owner said so")
        self.assertEqual(task.present(e.own), HAND)

    def test_work_is_judged_by_cases_that_were_not_shown(self):
        for seed in range(40):
            got = words.wanted(seed)
            if got:
                shown, hidden = got
                self.assertFalse({str(i) for i, _ in shown} & {str(i) for i, _ in hidden})


if __name__ == "__main__":
    unittest.main()
