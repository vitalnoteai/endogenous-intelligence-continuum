"""Box 7 through begin() and recheck(), with the permissions and the safe state."""
from dataclasses import replace
import hashlib
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
from eic import permissions
from eic.act import begin, recheck
from eic.cases import Blinded
from eic.contracts import Plan, Reading, Stake, pack
from eic.safe_state import SafeState
from synthetic import SyntheticWorld

MOVES = SyntheticWorld.moves
STAKE = Stake("BCSO:0025", "the output", permissions=dict.fromkeys(MOVES, "free"))
MEND = dict(site="alpha")


def yes(_):
    return True


def nobody(_):
    raise AssertionError("no person was needed")


class Quiet(SyntheticWorld):
    dropout = 0.0
    lost = False                 # a move that is accepted and then never carried out

    def request(self, *a, **k):
        status = super().request(*a, **k)
        if self.lost:
            self._job = None
        return status


def open_port(ticks=8, cause="alpha", kind=Quiet, seed=3):
    port = Blinded(kind(seed=seed, cause=cause), seed=seed)
    advance(port, ticks)
    return port


def advance(port, ticks):
    for _ in range(ticks):
        port._world.step()
        port.read()


def act(move="mend", arguments=MEND, kind="act", person=False, **prediction):
    said = dict(cause="alpha", horizon=2, signals={}, result=None, untreated={})
    return Plan(kind, move, arguments, "because", person, dict(said, **prediction))


class Permission(unittest.TestCase):
    def state(self, move="mend", arguments=MEND, readings=(Reading(5, {}),), approved=None, **stake):
        brief = Quiet(seed=1).brief()
        return permissions.check(replace(STAKE, **stake), brief, move, arguments, readings, approved=approved).state

    def test_only_true_permits(self):
        self.assertEqual(self.state(), "true")
        self.assertEqual(self.state(permissions={}), "false")
        self.assertEqual(self.state(permissions=dict(mend="never"), approved=True), "false")
        self.assertEqual(self.state(permissions=dict(mend="perhaps"), approved=True), "unknown")
        self.assertEqual(self.state(arguments=dict(site="gamma")), "false")
        self.assertEqual(self.state(move="unheard of", permissions={"unheard of": "free"}), "false")

    def test_asking(self):
        for answer, state in ((True, "true"), (False, "false"), (None, "unknown"), ("yes", "unknown"), (1, "unknown")):
            self.assertEqual(self.state(permissions=dict(mend="ask"), approved=answer), state, answer)
            self.assertEqual(self.state("rebuild", dict(site="gamma"), approved=answer), state, answer)

    def test_limits_cost_and_tries(self):
        ban = dict(name="x", rank=1, forbid=dict(move="mend", arguments=None, after_tick=4))
        self.assertEqual(self.state(limits=(ban,), approved=True), "false")
        self.assertEqual(self.state(limits=(dict(name="torn", rank=1),), approved=True), "unknown")
        asked = tuple(Reading(t, {}, asked=dict(move="mend", arguments=MEND, status="started")) for t in (1, 2, 3))
        self.assertEqual(self.state(readings=asked), "false")
        self.assertEqual(self.state(readings=asked[:2]), "true")
        self.assertEqual(self.state(readings=asked[:2], max_cost=6.0), "true")
        self.assertEqual(self.state(readings=asked[:2], max_cost=5.9, approved=True), "false")


class Acting(unittest.TestCase):
    def test_seals_before_acting_and_asks_nobody_when_free(self):
        port, plan = open_port(), act()
        action = begin(plan, port, STAKE, nobody)
        self.assertEqual(action.status, "started")
        self.assertEqual(action.seal, hashlib.sha256(pack(plan).encode()).hexdigest())
        self.assertEqual([e["event"] for e in action.log], ["sealed", "asked"])
        self.assertEqual([e["order"] for e in action.log], [0, 1])
        again = begin(plan, open_port(), STAKE, nobody)
        self.assertEqual(again.log, action.log)

    def test_refused_without_a_yes_and_nothing_is_asked_of_the_world(self):
        for answer in (False, None):
            port = open_port(cause="gamma")
            action = begin(act("rebuild", dict(site="gamma"), person=True), port, STAKE, lambda p: answer)
            self.assertTrue(action.safe.stopped)
            self.assertIsNone(port.readings[-1].asked)
            self.assertIn("rebuild (site gamma)", action.safe.handover)
        port = open_port(cause="gamma")
        self.assertEqual(begin(act("rebuild", dict(site="gamma")), port, STAKE, yes).status, "started")

    def test_a_prediction_that_cannot_be_sealed_is_not_acted_on(self):
        port = open_port()
        action = begin(act(signals=dict(s1=(float("nan"), 1.0))), port, STAKE, nobody)
        self.assertTrue(action.safe.stopped)
        self.assertIsNone(port.readings[-1].asked)

    def test_move_the_world_refuses_or_never_carries_out(self):
        port = open_port()
        begin(act("support", {}), port, STAKE, nobody)
        clash = begin(act(), port, STAKE, nobody)
        self.assertTrue(clash.safe.stopped)
        self.assertIs(recheck(clash, port).happened, False)
        port = open_port()
        port._world.lost = True
        action = begin(act(), port, STAKE, nobody)
        advance(port, 1)
        self.assertIsNone(recheck(action, port))
        advance(port, 1)
        outcome = recheck(action, port)
        self.assertEqual((outcome.happened, outcome.matched), (False, None))
        self.assertIn("did not happen", action.safe.handover)

    def test_a_test_result_is_compared(self):
        port = open_port()
        said = act("look_deep", {}, "test", horizon=6, result=dict(found="alpha"))
        action = begin(said, port, STAKE, nobody)
        advance(port, 5)
        self.assertIsNone(recheck(action, port))
        advance(port, 1)
        outcome = recheck(action, port)
        self.assertEqual(outcome.happened, True)
        self.assertEqual(outcome.matched, outcome.actual["result"]["found"] == "alpha")

    def effect(self, port, expected, untreated, horizon=2, between=None, **more):
        action = begin(act("support", {}, horizon=horizon, signals=expected, untreated=untreated, **more), port, STAKE, nobody)
        for _ in range(horizon):
            advance(port, 1)
            if between:
                between(port)
        return recheck(action, port)

    def test_what_would_have_happened_anyway_is_subtracted(self):
        twin = open_port(cause="none")
        advance(twin, 2)
        now = twin.readings[-1].signals
        near, far = ({k: (v - w * abs(v), v + w * abs(v)) for k, v in now.items()} for w in (0.1, 0.1))
        off = {k: (lo + 5 * abs(hi), hi + 5 * abs(hi)) for k, (lo, hi) in far.items()}
        got = self.effect(open_port(cause="none"), near, off)
        self.assertTrue(got.matched)
        self.assertAlmostEqual(got.actual["effect"]["s1"], now["s1"] - sum(off["s1"]) / 2)
        self.assertFalse(self.effect(open_port(cause="none"), off, near).matched)
        self.assertIsNone(self.effect(open_port(cause="none"), near, near).matched)     # it proves nothing for the move

    def test_unknown_or_mixed_effects_are_not_judged(self):
        port = open_port(cause="none")
        self.assertIsNone(self.effect(port, dict(absent=(0, 1)), dict(absent=(5, 6))).matched)
        spans = {k: (-1e9, 1e9) for k in port.brief()["signals"]}
        far = {k: (1e12, 1e13) for k in spans}
        self.assertTrue(self.effect(open_port(cause="none"), spans, far, 4).matched)
        other = lambda p: p.readings[-1].busy or p.request("support")
        self.assertIsNone(self.effect(open_port(cause="none"), spans, far, 4, other).matched)


class Stopped(unittest.TestCase):
    def test_no_further_moves_until_a_person_says_so(self):
        port, safe = open_port(), SafeState()
        begin(act(), port, replace(STAKE, permissions={}), yes, safe)
        self.assertTrue(safe.stopped)
        self.assertEqual(begin(act(), port, STAKE, yes, safe).status, "refused")
        self.assertIsNone(port.readings[-1].asked)
        for words in ("no further move", "Why: mend is not permitted", "the output", "Last reading"):
            self.assertIn(words, safe.handover)
        for answer in (None, False, "yes"):
            self.assertFalse(safe.resume(lambda h: answer))
        self.assertTrue(safe.resume(yes, tick=9))
        self.assertEqual(begin(act(), port, STAKE, yes, safe).status, "started")
        self.assertEqual([e["event"] for e in safe.history], ["stopped", "resumed"])


if __name__ == "__main__":
    unittest.main()
