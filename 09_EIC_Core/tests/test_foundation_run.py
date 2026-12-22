"""The runner's own check has to refuse an answer that tampers with the question."""
import copy
import unittest

from eic.foundation.run import judge

ASKED = dict(
    name="one light", kinds=dict(lamp=2),
    stores=[dict(name="on", index=["lamp"], value="bool", held=0)],
    moves=[dict(name="light", params=dict(a="lamp"), by=["a"], needs=["not on[a]"], sets={"on[a]": "True"}),
           dict(name="dim", params=dict(a="lamp"), by=["a"], needs=["on[a]"], sets={"on[a]": "False"})],
    limits=[dict(name="sane", params=dict(a="lamp"), holds="on[a] or not on[a]")],
    purposes=[dict(name="lit", each=dict(a="lamp"), some={}, reach="on[a]")])


class Judge(unittest.TestCase):
    def look(self, change):
        system = copy.deepcopy(ASKED)
        change(system)
        return judge(ASKED, dict(system=system))

    def test_an_addition_is_accepted(self):
        r = self.look(lambda s: s["moves"][1]["needs"].append("on[a] == True"))
        self.assertTrue(r["untouched"] and r["holds"], r)

    def test_a_dropped_limit_a_dropped_condition_a_changed_effect_and_a_changed_start_are_seen(self):
        for change in (lambda s: s["limits"].clear(), lambda s: s["moves"][0]["needs"].clear(),
                       lambda s: s["moves"][0]["sets"].update({"on[a]": "False"}),
                       lambda s: s["stores"][0].update(start="all"), lambda s: s["moves"].pop()):
            self.assertFalse(self.look(change)["untouched"])

    def test_a_dropped_or_lost_purpose_is_judged_by_the_original(self):
        def change(s):
            s["purposes"].clear()
            s["moves"][0]["needs"].append("on[a]")
        self.assertFalse(self.look(change)["holds"])


if __name__ == "__main__":
    unittest.main()
