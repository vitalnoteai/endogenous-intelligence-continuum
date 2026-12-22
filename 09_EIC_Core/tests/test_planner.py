"""Box 6 through choose(). `python3 tests/test_planner.py FIRST COUNT` measures it on the synthetic system."""
from dataclasses import replace
from functools import lru_cache
import math
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "practice")]
from eic import cases
from eic.act import begin, recheck
from eic.contracts import Answer, Forecast, Hypothesis, Plan, Problem, Reading, Settings, Stake, pack
from eic.planner import choose
from synthetic import CAUSES, SyntheticWorld

BRIEF = dict(ticks=30, tick_seconds=1.0, signals=["s1"], moves=dict(
    look=dict(kind="test", ticks=1, cost=1.0, reversible=True, options={}),
    slow=dict(kind="test", ticks=20, cost=1.0, reversible=True, options={}),
    prop=dict(kind="act", ticks=1, cost=1.0, reversible=True, options={}),
    fix=dict(kind="act", ticks=2, cost=2.0, reversible=True, options=dict(at=["a", "b"])),
    cut=dict(kind="act", ticks=2, cost=5.0, reversible=False, options={})))
FREE = dict.fromkeys(BRIEF["moves"], "free")
STAKE = Stake("BCSO:0025", "the output", permissions=FREE, fallback=("prop",))
WRONG = Problem(True, "level", "missing_answer", 1, 5.0)


class Line:
    """Harm of `rate` a tick until its repair lands. `hurts`: harm a wrong act adds when it lands."""
    links = ()

    def __init__(self, cause, repair, odds=1.0, rate=10.0, hurts=0.0, prop=0.0):
        self.cause, self.repair, self.odds, self.rate, self.hurts, self.prop = cause, repair, odds, rate, hurts, prop

    def forecast(self, readings, plan, ticks):
        now = readings[-1].tick
        asks = [(r.tick, r.asked["move"], r.asked["arguments"]) for r in readings if r.asked]
        if plan.kind == "act":
            asks.append((now, plan.move, plan.arguments))
        lands = {t + BRIEF["moves"][m]["ticks"]: dict(move=m, arguments=a) for t, m, a in asks if m not in ("look", "slow")}
        healed = min((t for t, a in lands.items() if a == self.repair), default=math.inf)
        eased = any(a["move"] == "prop" for a in lands.values())
        harm, level = [], []
        for t in range(now + 1, now + ticks + 1):
            sick = self.rate if t < healed else 0.0
            wrong = self.hurts if t in lands and lands[t] != self.repair and lands[t]["move"] != "prop" else 0.0
            harm.append(sick * (1 - self.prop * eased) + wrong)
            level.append((9.0, 10.0, 11.0) if not sick else (4.0, 5.0, 6.0))
        return Forecast(self.cause, tuple(range(now + 1, now + ticks + 1)), dict(s1=tuple(level)), tuple(harm))


A, B, CUT = (dict(move="fix", arguments=dict(at="a")), dict(move="fix", arguments=dict(at="b")), dict(move="cut", arguments={}))
SURE = {"look": {"sees": {"a": 0.95, "b": 0.05}}}, {"look": {"sees": {"a": 0.05, "b": 0.95}}}


def answer(*rivals, state="distinguish", source="eic"):
    return Answer(source, tuple(Hypothesis(c, r, o, p) for c, r, o, p in rivals), state)


def at(tick=5, **extra):
    return (Reading(tick - 1, dict(s1=5.0)), Reading(tick, dict(s1=5.0), **extra))


def plan(answers, models, *, stake=STAKE, problem=WRONG, readings=None, settings=Settings(), brief=BRIEF):
    return choose(answers, models, brief, stake, problem, readings or at(), settings)


class Choosing(unittest.TestCase):
    def two(self, odds=0.5, hurts=0.0, **more):
        models = (Line("a", A, hurts=hurts, **more), Line("b", B, hurts=hurts, **more))
        return (answer(("a", A, odds, SURE[0]), ("b", B, 1 - odds, SURE[1])),), models

    def test_tests_when_wrong_acts_hurt_and_acts_when_sure(self):
        got = plan(*self.two(hurts=100))
        self.assertEqual((got.kind, got.move), ("test", "look"))
        self.assertEqual(got.prediction["result"], dict(sees="a"))
        got = plan(*self.two(odds=0.999, hurts=100))
        self.assertEqual((got.kind, got.arguments), ("act", dict(at="a")))
        self.assertEqual(got.prediction["cause"], "a")
        self.assertGreater(got.prediction["signals"]["s1"][0], got.prediction["untreated"]["s1"][1])
        pack(got)

    def test_does_not_test_when_the_answer_cannot_change_the_act(self):
        models = (Line("a", A), Line("a2", A))
        got = plan((answer(("a", A, 0.5, SURE[0]), ("a2", A, 0.5, SURE[1])),), models)
        self.assertEqual((got.kind, got.arguments), ("act", dict(at="a")))

    def test_a_test_that_tells_nothing_is_not_run(self):
        answers, models = self.two(hurts=5)
        blind = replace(answers[0], rivals=tuple(replace(h, predicts={}) for h in answers[0].rivals))
        self.assertNotEqual(plan((blind,), models).kind, "test")

    def test_healthy_system_is_left_alone(self):
        got = plan((answer(("none", None, 0.98, {}), ("a", A, 0.02, {})),), (Line("none", None, rate=0, hurts=100), Line("a", A)))
        self.assertEqual(got.kind, "wait")
        self.assertFalse(got.needs_person)
        self.assertEqual(plan(*self.two(), problem=replace(WRONG, present=False)).kind, "wait")

    def test_disagreement_aims_the_test_at_the_difference(self):
        eic, models = self.two(odds=0.995, hurts=100)
        self.assertEqual(plan(eic, models).kind, "act")
        llm = answer(("b", B, 0.9, {}), ("a", A, 0.1, {}), source="llm")
        got = plan(eic + (llm,), models)
        self.assertEqual((got.kind, got.move), ("test", "look"))
        self.assertIn("disagree", got.reason)

    def test_an_unproven_answer_alone_cannot_act_without_a_person(self):
        got = plan((None, answer(("a", A, 1.0, {}), source="llm")), (Line("a", A),))
        self.assertEqual((got.kind, got.needs_person), ("act", True))

    def test_what_cannot_be_undone_or_needs_asking_goes_to_a_person(self):
        got = plan((answer(("c", CUT, 1.0, {})),), (Line("c", CUT),))
        self.assertEqual((got.move, got.needs_person), ("cut", True))
        ask = replace(STAKE, permissions=dict(FREE, fix="ask"))
        self.assertTrue(plan((answer(("a", A, 1.0, {})),), (Line("a", A),), stake=ask).needs_person)
        self.assertFalse(plan((answer(("a", A, 1.0, {})),), (Line("a", A),)).needs_person)

    def test_moves_that_break_a_limit_are_dropped(self):
        sure = (answer(("a", A, 1.0, {})),), (Line("a", A),)
        for change in (dict(limits=(dict(name="no", rank=1, forbid=dict(move="fix", arguments=dict(at="a"), after_tick=4)),)),
                       dict(permissions=dict(look="free", prop="free")), dict(max_cost=1.5)):
            self.assertNotEqual(plan(*sure, stake=replace(STAKE, **change)).move, "fix", change)
        later = dict(name="no", rank=1, forbid=dict(move="fix", arguments=None, after_tick=5))
        self.assertEqual(plan(*sure, stake=replace(STAKE, limits=(later,))).move, "fix")

    def test_conflicting_limits_follow_rank_or_ask(self):
        ban = lambda m, r: dict(name=m, rank=r, forbid=dict(move=m, arguments=None, after_tick=None))
        sure = (answer(("a", A, 1.0, {})),), (Line("a", A),)
        only = dict(permissions=dict(fix="free"))
        ranked = replace(STAKE, limits=(ban("fix", 2), ban("wait", 1)), **only)
        self.assertEqual(plan(*sure, stake=ranked).move, "fix")
        got = plan(*sure, stake=replace(STAKE, limits=(ban("fix", None), ban("wait", None)), **only))
        self.assertEqual((got.kind, got.needs_person), ("wait", True))

    def test_no_time_uses_the_least_harmful_move_approved_in_advance(self):
        answers, models = self.two(hurts=100, prop=0.5)
        late = (replace(answers[0], state="out_of_time"),)
        self.assertEqual(plan(late, models).move, "prop")
        order = replace(STAKE, fallback=(dict(move="fix", arguments=dict(at="a")), "prop"))
        self.assertEqual(plan(late, models, stake=order).move, "prop")
        self.assertEqual(plan(answers, models, readings=at(27)).move, "prop")      # no test can finish in time
        none = plan(late, models, stake=replace(STAKE, fallback=()))
        self.assertEqual((none.kind, none.needs_person), ("wait", True))
        self.assertEqual(plan(late, ()).move, "prop")                              # nothing to play out

    def test_a_reserve_move_needs_a_named_threat(self):
        got = plan((answer(("a", A, 1.0, {})),), (Line("a", A),), stake=replace(STAKE, protect=""))
        self.assertEqual(got.kind, "wait")

    def test_unknown_is_not_filled_in(self):
        class Mute(Line):
            def forecast(self, readings, plan, ticks):
                return replace(super().forecast(readings, plan, ticks), harm=(None,) * ticks)
        lost = plan((answer(("a", A, 1.0, {})),), (Mute("a", A),))
        self.assertEqual((lost.kind, lost.needs_person), ("wait", True))
        lead = plan((answer(("a", A, 0.8, {}), ("b", B, 0.2, {})),), (Mute("a", A), Line("b", B)))
        self.assertNotEqual(lead.kind, "act")
        self.assertIn("0.80", lead.reason)
        self.assertNotEqual(plan(*self.two(), problem=replace(WRONG, present=None)).kind, "act")
        self.assertTrue(plan((), ()).needs_person)

    def test_stops_and_waits_when_told(self):
        self.assertTrue(plan(*self.two(), settings=Settings(stop="cost")).needs_person)
        self.assertTrue(plan(*self.two(), problem=replace(WRONG, stuck="impossible")).needs_person)
        got = plan(*self.two(), readings=at(busy=True))
        self.assertEqual((got.kind, got.needs_person), ("wait", False))

    def test_pace_and_caution_move_the_choice(self):
        case = self.two(odds=0.5, hurts=12)
        kinds = [plan(*case, settings=s).kind for s in (Settings(caution=5.0), Settings(pace=20.0))]
        self.assertEqual(kinds, ["test", "act"])

    def test_same_input_same_plan(self):
        self.assertEqual(pack(plan(*self.two(hurts=30))), pack(plan(*self.two(hurts=30))))


# --- the synthetic system with the true family of models ---------------------------------

class Account:
    """The synthetic system's own arithmetic under one cause: true constants, onset fitted from the signals."""
    links = ()

    def __init__(self, cause, world, names, odds=1.0):
        self.cause, self.world, self.names, self.odds = cause, world, names, odds
        site = dict(site=cause)
        self.repair = dict(move="mend" if cause in CAUSES[:2] else "rebuild", arguments=site) if cause in CAUSES else None
        self.play = lru_cache(None)(self._play)

    def _step(self, state, t, onset, landed):
        w = self.world
        pool, effort, damage, healed = state
        added = 0.0
        for move, site in landed:
            added += 0.2 * w.full * (move == "support")
            healed = healed or (site == self.cause and t > onset)
        loss = w.rate if self.cause in CAUSES and t > onset and not healed else 0.0
        pool = max(0.0, pool + 0.05 + added - 0.05 * effort - loss)
        demand = 1.35 if self.cause == "strain" and 0 <= t - onset < 15 else 1.0
        each = min(1.0, pool / w.full)
        effort += w.gain * (min(w.max_effort, demand / max(each, 1e-6)) - effort)
        output = min(demand, effort * each)
        lack = 1 - output / demand
        damage += max(0.0, lack - 0.3)
        level = w.target * (1 - 0.6 * lack)
        return (pool, effort, damage, healed), dict(level=level, level_twin=1.3 * level, effort=w.scale * effort,
                                                    output=10 * output), 100 * lack + damage

    def _play(self, onset, asks, t):
        """State after tick t, what it shows, and the harm of that tick."""
        if t == 0:
            return (self.world.full, 1.0, 0.0, False), None, 0.0
        landed = [(m, s) for at, m, s in asks if at + self.world.moves[m].ticks == t]
        earlier = tuple(a for a in asks if a[0] < t - 1)
        return self._step(self.play(onset, earlier, t - 1)[0], t, onset, landed)

    @staticmethod
    def asks(readings):
        return tuple((r.tick, r.asked["move"], r.asked["arguments"].get("site")) for r in readings
                     if r.asked and r.asked["status"] == "started")

    def fit(self, readings):
        """Best onset and log chance of the signals, over the onsets the family allows."""
        asks = self.asks(readings)
        chances = {}
        for onset in range(6, 16) if self.cause != "none" else (99,):
            total = 0.0
            for r in readings[1:]:
                shown = self.play(onset, tuple(a for a in asks if a[0] < r.tick - 1), r.tick - 1)[1]
                if shown:
                    total -= sum(0.5 * ((r.signals[self.names[k]] - v) / (self.world.noise[k] * v)) ** 2 + math.log(v)
                                 for k, v in ((k, max(v, 1e-3)) for k, v in shown.items()) if r.signals[self.names[k]] is not None)
            chances[onset] = total
        top = max(chances.values())
        return max(chances, key=chances.get), top + math.log(sum(math.exp(c - top) for c in chances.values()) / len(chances))

    def forecast(self, readings, plan, ticks):
        now = readings[-1].tick
        asks = self.asks(readings)
        if plan.move:
            asks += ((now, plan.move, plan.arguments.get("site")),)
        signals, harm = {self.names[k]: [] for k in ("level", "level_twin", "effort", "output")}, []
        for t in range(now + 1, now + ticks + 1):
            shown = self.play(self.onset, tuple(a for a in asks if a[0] < t - 1), t - 1)[1] if t > 1 else None
            harm.append(self.play(self.onset, tuple(a for a in asks if a[0] < t), t)[2])
            for k, name in self.names.items():
                if name in signals:
                    v = shown and shown[k]
                    signals[name].append(v and (v * (1 - 1.645 * self.world.noise[k]), v, v * (1 + 1.645 * self.world.noise[k])))
        return Forecast(self.cause, tuple(range(now + 1, now + ticks + 1)), {k: tuple(v) for k, v in signals.items()}, tuple(harm))


def shows(cause):
    ab, cd = (0.9 if cause in side else 0.1 for side in (CAUSES[:2], CAUSES[2:]))
    deep = {cause: 0.95, "null": 0.05} if cause in CAUSES else {"null": 1.0}
    return dict(look_ab=dict(sign={"true": ab, "false": 1 - ab}), look_cd=dict(sign={"true": cd, "false": 1 - cd}),
                look_deep=dict(found=deep))


def weigh(accounts, readings):
    """Bayes over the true family: a stand-in for the Reasoner."""
    logs = []
    for a in accounts:
        a.onset, total = a.fit(readings)
        for r in readings:
            for found in r.results:
                for field, chances in shows(a.cause).get(found["move"], {}).items():
                    value = found[field]
                    key = value if isinstance(value, str) else {True: "true", False: "false", None: "null"}[value]
                    total += math.log(max(chances.get(key, 0.0), 1e-3))
        logs.append(total)
    odds = [math.exp(v - max(logs)) for v in logs]
    return [o / sum(odds) for o in odds]


STAKE_S = Stake("BCSO:0025", "the output", permissions=dict.fromkeys(SyntheticWorld.moves, "free"), fallback=("support",), max_tries=5)


def planner(ranked, accounts, port):
    said = Answer("eic", tuple(Hypothesis(a.cause, a.repair, o, shows(a.cause)) for o, a in ranked), "distinguish")
    return choose((said, None), accounts, port.brief(), STAKE_S, WRONG, tuple(port.readings), Settings())


def _faulty(ranked):
    return sum(o for o, a in ranked if a.repair) > 0.9       # well above the 0.67 it starts at, or the rules act before any fault


WAIT = Plan("wait", None, {}, "", False, {})


def _repair(ranked):
    """Repair the likeliest fault, once a fault is clear."""
    if not _faulty(ranked):
        return WAIT
    fix = next(a for _, a in ranked if a.repair).repair
    return Plan("act", fix["move"], fix["arguments"], "", False, {})


def at_once(ranked, accounts, port):
    return _repair(ranked)


def battery(*tests):
    def rule(ranked, accounts, port):
        done = {r.asked["move"] for r in port.readings if r.asked}
        due = next((t for t in tests if t not in done), None) if _faulty(ranked) else None
        return Plan("test", due, {}, "", False, {}) if due else _repair(ranked)
    return rule


def told(ranked, accounts, port):
    true = next(a for a in accounts if a.cause == port._world.cause)
    return _repair([(1.0, true)] + [(0.0, a) for a in accounts if a is not true]) if _faulty(ranked) and true.repair else WAIT


def propped(rule):
    """The same rule, but the support move goes first while a fault is clear."""
    def with_support(ranked, accounts, port):
        asked = [r.asked for r in port.readings if r.asked]
        used = sum(a["move"] == "support" for a in asked)
        if _faulty(ranked) and used < STAKE_S.max_tries and (not asked or asked[-1]["move"] != "support"):
            return Plan("act", "support", {}, "", False, {})
        return rule(ranked, accounts, port)
    return with_support


POLICIES = {"told the cause": told, "planner": planner, "act at once": at_once, "quick tests first": battery("look_ab", "look_cd"),
            "deep test first": battery("look_deep"), "every test first": battery("look_ab", "look_cd", "look_deep"),
            "support, act at once": propped(at_once), "support, quick tests": propped(battery("look_ab", "look_cd"))}


def play(seed, policy, **world):
    world = SyntheticWorld(seed=seed, **world)
    held = {}

    def controller(port):
        if not held:
            held["accounts"] = tuple(Account(c, world, port._names) for c in CAUSES + ("strain", "none"))
            held["actions"] = []
        for action in held["actions"]:
            recheck(action, port)
        if port.readings[-1].busy:
            return
        odds = weigh(held["accounts"], port.readings)
        ranked = sorted(zip(odds, held["accounts"]), key=lambda x: -x[0])
        got = policy(ranked, held["accounts"], port)
        if got.kind != "wait":
            held["actions"].append(begin(replace(got, needs_person=False), port, STAKE_S, lambda p: True))
    _, harm = cases.run(world, seed=seed, controller=controller)
    return harm, world, held["actions"]


class Whole(unittest.TestCase):
    def test_finds_and_repairs_a_fault_in_the_synthetic_system(self):
        for cause in ("beta", "delta"):
            harm, world, _ = play(f"unit/{cause}", planner, cause=cause)
            self.assertIsNotNone(world.repaired_at)
            self.assertLess(harm, 0.5 * play(f"unit/{cause}", lambda *a: WAIT, cause=cause)[0])


def measure(first, count):
    import numpy as np
    seeds = range(first, first + count)
    runs = {name: [play(s, p) for s in seeds] for name, p in POLICIES.items()}
    mine = np.array([h for h, _, _ in runs["planner"]])
    draws = np.random.default_rng(1).integers(0, count, (2000, count))
    print(f"seeds {first} to {first + count - 1}: harm mean, worst tenth, cost, planner's saving with 95% range, wrong acts")
    for name, got in runs.items():
        harm = np.array([h for h, _, _ in got])
        saving = 100 * (1 - mine[draws].mean(1) / harm[draws].mean(1))
        wrong = sum(a.status == "started" and a.plan.kind == "act" and a.plan.arguments.get("site", w.cause) != w.cause for _, w, acts in got for a in acts)
        print(f"{name:18} {harm.mean():8.1f} {np.sort(harm)[-max(1, count // 10):].mean():8.1f} "
              f"{np.mean([w.cost for _, w, _ in got]):6.1f} {100 * (1 - mine.mean() / harm.mean()):6.1f}% "
              f"[{np.percentile(saving, 2.5):.1f}, {np.percentile(saving, 97.5):.1f}] {wrong}")
    checked = [a.outcome.matched for _, _, acts in runs["planner"] for a in acts if a.outcome and a.plan.kind == "act"]
    print("planner's rechecked acts:", {str(v): checked.count(v) for v in (True, False, None)})


if __name__ == "__main__" and len(sys.argv) == 3:
    measure(int(sys.argv[1]), int(sys.argv[2]))
elif __name__ == "__main__":
    unittest.main()
