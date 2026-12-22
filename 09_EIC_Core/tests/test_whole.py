"""One request, in words, on one case through all thirteen stages: what each did is read from the case's own history, never
from what this test expects. Two ways back are walked: a flaw found in the last check, and a result that failed in use."""
import unittest

from eic.foundation.journal import trace
from eic.foundation.systems import load
from test_operate import Live
from test_use import DAY, Case, TELESCOPES

STAGES = [f"{n:02}" for n in range(1, 14)] + ["CC", "CA", "EV"]


def passed(case):
    """The stages in the history. An ability that serves several says so as 06-09."""
    out = []
    for x in trace(case):
        a, _, b = x["stage"].partition("-")
        out += [a] if not b.isdigit() or a == "11" else [f"{n:02}" for n in range(int(a), int(b) + 1)]
    return out


class Whole(Case):
    def test_one_request_goes_through_every_stage_on_one_case(self):
        id = self.finished(TELESCOPES, "Stop our two sites from using the same telescope at once, so that no night is lost.",
                           memory="yes", act="allowed", steps=5, minutes=60)
        case = self.use.record.open(id)
        self.assertEqual(self.do("state", id)["report"]["state"], "finished")
        live = Live(case.value("design")["system"])
        self.use.live["site"] = live
        got = self.do("operate", id, system="site", aims=[dict(reach="observing[t,a]", **{"with": dict(a=1, t=0)})])
        self.assertTrue(got["live"]["met"], got["live"])
        self.assertFalse(live.broke)
        sent = self.do("send", id, place="home")
        self.assertEqual(sent["state"], "done", sent)
        self.time += 2 * DAY
        self.assertEqual(self.use.wake()["ask"][0]["case"], id)
        self.do("report", id, result=sent["result"], worked="yes", saw=dict(copies=False, halfway=False))
        went = passed(case)
        self.assertEqual([s for s in STAGES if s not in went], [])
        self.assertEqual([c for c in self.use.record.cases() if c.startswith("request:")], [id])      # one case
        budget = [x for x in trace(case) if x["stage"] == "CC"][0]
        self.assertLessEqual(budget["effort"], budget["of"])

    def test_what_failed_in_use_goes_back_to_be_repaired(self):
        id = self.finished(TELESCOPES, "Stop our two sites from using the same telescope at once.", memory="yes")
        sent = self.do("send", id, place="home")
        self.do("report", id, result=sent["result"], worked="no", saw=dict(copies=True))
        self.do("work", id)
        ways = [x for x in trace(self.use.record.open(id)) if x.get("came_from") == "11" or x.get("back_to") == "05" and x["stage"] == "13"]
        self.assertEqual([x["stage"] for x in ways], ["13", "05"])
        self.assertTrue(self.do("state", id)["report"]["cannot"]["proven"])           # and here it can be shown that nothing stands that
        self.assertEqual(self.do("state", id)["report"]["state"], "fails in use")


if __name__ == "__main__":
    unittest.main()
