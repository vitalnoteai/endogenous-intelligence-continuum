"""The shared state, trust in evidence, and the coupled functions.

Run from 07_Workspace with python -m unittest discover -s tests -p test_eic_state.py.
"""
import ast
import os
import random
import re
import sqlite3
import unittest
from datetime import datetime, timezone
from decimal import Decimal as D
from math import exp
from pathlib import Path
from tempfile import TemporaryDirectory
from time import time
from unittest.mock import Mock, patch

from bridge.eic import constrain, trust, understand as U
from bridge.eic.field import EDGES, FUNCTIONS, STATED, SUPPOSED, Field
from bridge.eic.mind import Mind
from bridge.eic.solve import Solver
from bridge.eic.tactics import fill_blanks
from bridge.eic.state import State
from bridge.eic.values import pack, unpack
from bridge.eic.workers import JOBS, apply


class Shared(unittest.TestCase):
    def setUp(self):
        self.home = TemporaryDirectory()
        self.addCleanup(self.home.cleanup)
        held = patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": self.home.name, "EIC_SEED": "none"})
        held.start()
        self.addCleanup(held.stop)
        self.state = State("one")
        self.addCleanup(lambda: self.state.close())

    def test_a_request_outlives_the_process(self):
        rid = self.state.add("request", text="How much?", status="open", need={"examples": [["a", "b"]]}, meaning={"kind": "dose"})
        self.state.close()
        self.state = State("one")
        row = self.state.get("request", rid)
        self.assertEqual((row["text"], row["need"], row["meaning"]), ("How much?", {"examples": [["a", "b"]]}, {"kind": "dose"}))

    def test_changes_made_together_take_effect_together_or_not_at_all(self):
        with self.assertRaises(RuntimeError):
            with self.state.together():
                self.state.add("kind", title="half done")
                with self.state.together():
                    self.state.memo("note", {"a": 1})
                raise RuntimeError("stopped midway")
        self.assertEqual(self.state.count("kind"), 0)
        self.assertIsNone(self.state.memo("note"))

    def test_a_state_that_was_busy_once_still_undoes_half_a_change(self):
        """Another process was writing, so a change could not begin. From then on no change was ever made as a whole."""
        self.state.db.execute("PRAGMA busy_timeout=50")
        other = sqlite3.connect(self.state.root / "state.sqlite3", isolation_level=None)
        self.addCleanup(other.close)
        other.execute("BEGIN IMMEDIATE")
        with self.assertRaises(sqlite3.OperationalError):
            with self.state.together():
                pass
        other.execute("ROLLBACK")
        self.test_changes_made_together_take_effect_together_or_not_at_all()
        with self.state.together():
            self.state.memo("note", {"a": 2})
        self.assertEqual(State("one").memo("note"), {"a": 2})

    def test_values_come_back_exactly_as_they_went_in(self):
        for value in (("const", D("0.10")), (("a", (1, D("2.50"))), ()), "text", 10 ** 30, True, ()):
            with self.subTest(value=value):
                back = unpack(__import__("json").loads(__import__("json").dumps(pack(value))))
                self.assertEqual((back, repr(back)), (value, repr(value)))

    def test_a_state_begun_by_an_earlier_version_is_brought_up_to_date(self):
        path = self.state.root / "state.sqlite3"
        self.state.close()
        db = sqlite3.connect(path)
        db.execute("ALTER TABLE capability DROP COLUMN seen")
        db.commit()
        db.close()
        self.state = State("one")
        cid = self.state.add("capability", kind="k", status="qualified", program=["const", 1])
        self.assertEqual(self.state.get("capability", cid)["seen"], 0)


class Source(unittest.TestCase):
    def test_no_name_is_defined_twice(self):
        """A second function or text of the same name silently replaces the first, and nothing else complains."""
        root, twice = Path(__file__).resolve().parents[1], []
        for path in (p for folder in ("bridge", "translator", "evaluation", "tests") for p in (root / folder).rglob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for scope in [tree] + [n for n in ast.walk(tree) if isinstance(n, (ast.ClassDef, ast.FunctionDef))]:
                names = [n.name for n in scope.body if isinstance(n, (ast.ClassDef, ast.FunctionDef)) and not any(isinstance(d, ast.Attribute) for d in n.decorator_list)]
                if scope is tree:
                    names += [t.id for n in scope.body if isinstance(n, ast.Assign) for at in n.targets for t in ast.walk(at) if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store) and not any(isinstance(x, ast.Name) and x.id == t.id for x in ast.walk(n.value))]
                twice += [f"{path.relative_to(root)}: {n}" for n in set(names) if names.count(n) > 1]
        self.assertEqual(twice, [])


class Remembering(unittest.TestCase):
    def test_a_request_is_read_once_under_one_way_of_reading(self):
        """Every waiting request is looked at on every pass. Reading each one again each time would slow everyone down."""
        texts = [f"Load {a} crates on {b} carts." for a, b in ((3, 4), (12, 5), (7, 60), (18, 2))]
        reading = U.Meaning.learn(texts).state()
        with TemporaryDirectory() as home, patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home}):
            mind = Mind("reading", crew=Mock(size=2), idle=0)
            self.addCleanup(mind.close)
            request = {"id": "r1", "text": "Load 9 crates on 8 carts.", "meaning": None}
            with patch.object(U.Meaning, "facts", autospec=True, side_effect=U.Meaning.facts) as read:
                first = mind.facts(request, reading)
                self.assertEqual([v for _, k, v, _ in first if k == "int"], [9, 8])
                self.assertEqual((mind.facts(request, reading), read.call_count), (first, 1))
                mind.facts(request, U.Meaning.learn(texts + ["Load 1 crates on 1 carts."]).state() | {"shape": []})
                mind.facts({**request, "id": "r2"}, reading)
                self.assertEqual(read.call_count, 3)                    # another way of reading, and another request


class Testing(unittest.TestCase):
    """The controller without workers: every step is taken by hand, so nothing depends on timing."""

    def open(self, text, examples):
        home = TemporaryDirectory()
        self.addCleanup(home.cleanup)
        held = patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home.name, "EIC_SEED": "none"})
        held.start()
        self.addCleanup(held.stop)
        mind = Mind("testing", crew=Mock(size=2), idle=0)
        self.addCleanup(mind.close)
        self.request = mind.state.add("request", text=text, status="open", need={}, basis={}, deadline=time() + 600)
        mind.recognise(mind.state.get("request", self.request))
        kid = mind.state.get("request", self.request)["kind"]
        mind.learn_examples(kid, examples, "worked example")
        for work in mind.reading():
            work.finish(JOBS[work.task["do"]](work.task))
        return mind, kid, mind.brief(kid)

    def test_the_time_people_gave_does_not_run_while_nobody_can_work(self):
        """The server was stopped in the middle of a piece of work. When it came back two hours later the time for that work was over, and all it would have done is to hand over nothing."""
        with TemporaryDirectory() as home, patch.dict(os.environ, {"EIC_MODEL_URL": "none", "EIC_STATE_DIR": home, "EIC_SEED": "none"}):
            mind = Mind("testing", crew=Mock(size=2), idle=0)
            stopped = time() - 7200
            asked = lambda left, ago: mind.state.add("request", text="Simulate it.", status="open", need={"within": 5400}, basis={}, deadline=stopped + left, created=datetime.fromtimestamp(stopped - ago, timezone.utc).isoformat())
            left = lambda rid: round((mind.state.get("request", rid)["deadline"] - time()) / 60)
            before, over, since = asked(2400, 3000), asked(-60, 9000), asked(7230, -7199)
            mind.state.memo("controller", {"owner": "the one that was stopped", "at": stopped})
            self.assertTrue(mind.leading())
            self.assertEqual((left(before), left(over), left(since)), (40, -121, 0))           # whose time was over before stays there, and who has asked since then has lost none
            mind.state.memo("controller", {"owner": mind.owner, "at": time() - 600})            # the whole machine was asleep
            self.assertTrue(mind.leading())
            self.assertEqual(left(before), 50)
            mind.close()
            again = Mind("testing", crew=Mock(size=2), idle=0)
            self.assertAlmostEqual(again.state.memo("controller")["last"], time(), delta=5)
            again.close()

    def carry_out(self, proposals, subject):
        work = next(w for w in proposals if w.subject == subject)
        return work.finish(apply(work.task) if work.task else None)

    def test_an_example_that_arrives_after_the_search_can_refute_what_it_found(self):
        say = "Blend {} parts of brine with {} parts of syrup and give the reading.".format
        rng = random.Random(4)
        pairs = [(rng.randint(2, 60), rng.randint(2, 60)) for _ in range(16)]
        for news, standing in ((), "qualified"), ([(say(50, 50), "7")], "fallible"):
            mind, kid, brief = self.open(say(3, 4), [(say(a, b), str(a + b)) for a, b in pairs])
            goal = brief.goals[0][1]
            a, b = (("var", n) for n in goal.names if goal.kinds[n] == "int")
            mind.propose(brief, [(0, ("add", a, b), 12.0, ("compose",), 1.0, U.freeze(brief.goals[0][0]))], "candidate")
            mind.learn_examples(kid, news, "worked example", withheld=False)
            self.carry_out(mind.testing(), kid)
            found = mind.state.find("capability", "kind=?", (kid,))[-1]
            self.assertEqual((found["status"], found["passed"], found["tested"]), (standing, 4, 4))

    def test_an_exception_among_many_examples_kept_aside_is_learned_from(self):
        """Only the first twelve were looked at, so a rule refuted by the thirteenth was found again and again, and nothing was learned."""
        say = "Pack {} jars and {} tins. How many labels are needed?".format
        rows = [(say(a, a + 1 + a % 7), str(2 * a + 1 + a % 7)) for a in range(5, 125)]
        mind, kid, brief = self.open(say(3, 4), rows)
        while len(brief.test) < 20:
            rows = [(say(a, a + 2), str(2 * a + 2)) for a in range(200 + len(brief.test), 260 + len(brief.test))]
            mind.learn_examples(kid, rows, "worked example")
            brief = mind.brief(kid)
        odd = brief.test[15][0]
        mind.state.db.execute("UPDATE evidence SET answer='0' WHERE kind=? AND question=?", (kid, odd))
        mind.briefs.clear()
        for work in mind.reading():
            work.finish(JOBS[work.task["do"]](work.task))
        brief = mind.brief(kid)
        goal = brief.goals[0][1]
        a, b = (("var", n) for n in goal.names if goal.kinds[n] == "int")
        mind.propose(brief, [(0, ("add", a, b), 12.0, ("compose",), 1.0, U.freeze(brief.goals[0][0]))], "candidate")
        self.carry_out(mind.testing(), kid)
        self.assertIn((odd, "0"), mind.brief(kid).train)

    def test_an_answer_the_laws_leave_open_is_not_called_tested(self):
        """One guard in every row and column. Two free rows can be filled in two ways, one free row in only one."""
        rng = random.Random(8)
        def case(gone):
            full = [["G" if c == k else "." for c in range(5)] for k in rng.sample(range(5), 5)]
            hide = set(rng.sample(range(5), gone))
            text = lambda rows: "\n".join(" ".join(r) for r in rows)
            return "Post the missing guards on this plan:\n" + text([["."] * 5 if i in hide else r for i, r in enumerate(full)]), text(full)
        shown = [case(rng.choice((1, 1, 2))) for _ in range(24)]
        new = lambda gone: next(q for q, _ in iter(lambda: case(gone), None) if q not in dict(shown))
        mind, kid, brief = self.open(new(1), shown)
        goal = brief.goals[0][1]
        solver = Solver(only={fill_blanks.__name__})
        found = min(solver.solve(goal, 5), key=lambda s: s.bits)
        self.assertEqual({law[:2] for law in constrain.core(found.expr)[1][2]} & {("row", "exactly"), ("column", "exactly")}, {("row", "exactly"), ("column", "exactly")})
        mind.propose(brief, [(0, found.expr, found.bits, found.how, found.rate, U.freeze(brief.goals[0][0]))], "candidate")
        self.carry_out(mind.testing(), kid)
        method = mind.ability(kid)
        self.assertEqual(method["passed"], method["tested"])
        self.assertLess(method["tested"], len(brief.test))              # those it could only guess prove nothing
        for gone, sure in ((1, True), (2, False)):
            rid = mind.state.add("request", text=new(gone), status="open", need={"settle": True}, basis={}, deadline=time() + 600)
            mind.recognise(mind.state.get("request", rid))
            self.carry_out(mind.delivering(), rid)
            view = mind.view(rid)
            self.assertEqual((view["status"], view["verified"]), ("delivered", sure), view)
            self.assertEqual("more than one answer" in (view["note"] or ""), not sure)


class Trust(unittest.TestCase):
    def test_outcomes_teach_which_evidence_deserves_belief(self):
        """In this made-up world only hard tests predict being right. The weights have to find that out."""
        rng, rows = random.Random(5), []
        for _ in range(600):
            x = trust.facts(rng.uniform(10, 60), rng.uniform(10, 120), rng.uniform(0, 20))
            rows.append((x, int(rng.random() < 1 / (1 + exp(-(2.0 * x[2] - 3))))))
        learned = trust.refit(rows)
        self.assertGreater(learned[2], 1.4)
        self.assertLess(learned[1], 0.3)
        self.assertLess(trust.score(rows, learned), 0.8 * trust.score(rows, trust.START))

    def test_one_miss_among_several_hits_lowers_belief_and_repeated_misses_end_it(self):
        """The controller first refits after five methods have been judged."""
        x = trust.facts(20, 100, 18)
        before, once, often = trust.chance(trust.START, x), trust.chance(trust.refit([(x, 1)] * 4 + [(x, 0)]), x), trust.chance(trust.refit([(x, 0)] * 60), x)
        self.assertTrue(0.6 < once < before)
        self.assertLess(often, 0.12)
        self.assertAlmostEqual(trust.chance(trust.refit([(x, 1)] * 190 + [(x, 0)] * 10), x), 0.95, delta=0.01)

    def test_a_method_is_doubted_where_its_examples_never_went(self):
        n = lambda a, b, tail="": [("v1", "int", a, "blend"), ("v2", "str", b, "with"), ("v3", "str", tail, "of syrup"), ("v4", ("list", "int"), (a, a + 1), "loads")]
        scope = trust.scope([n(i, "brine" if i % 2 else "whey") for i in range(12)])
        level = lambda told: trust.beyond(scope, told)[0]
        self.assertEqual(level(n(5, "whey")), 0)
        self.assertEqual(level(n(12, "brine")), 0)                                  # every example had another number, so a new one is no news
        self.assertEqual([level(n(v, "brine")) for v in (20, 27)], [0.5, 0.75])     # unless it lies so far out that chance hardly ever takes one there
        self.assertEqual(level(n(-1, "brine")), 0.5)                                # the first number below 0 is news, however close
        self.assertIn("777 for “blend”, and the examples go from 0 to 11", trust.beyond(scope, n(777, "brine"))[1][0])
        self.assertEqual(level(n(5, "tar")), 0.5)                                   # two names kept coming back, and this is neither
        self.assertEqual(level(n(5, "whey", "and 5 parts of brine")), 1.0)          # a quantity where there never was one
        self.assertEqual(level(n(5, "whey", "please")), 0.5)
        self.assertEqual(level([*n(5, "whey")[:3], ("v4", ("list", "int"), (5, 6, 7), "loads")]), 0.5)
        self.assertIn("3 items for “loads”, and the examples hold 2", trust.beyond(scope, [("v4", ("list", "int"), (5, 6, 7), "loads")])[1][0])
        self.assertEqual(level([("v2", "str", "brine", "with as written"), ("v2", "str", "tar", "with as written")]), 0)

    def test_how_far_methods_reach_beyond_their_examples_is_learned_from_such_requests_only(self):
        """However well a method serves the requests it was made for, that says nothing about one unlike them."""
        known, odd, far, new = (trust.facts(20, 100, 18, strange=s) for s in (0.0, *trust.LEVELS))
        often = trust.refit([(known, 1)] * 500)
        self.assertEqual([round(v, 9) for v in often[5:]], list(trust.START[5:]))
        self.assertGreater(trust.chance(often, known), 0.98)
        self.assertLess(trust.chance(often, new), 0.51)
        self.assertGreater(trust.chance(trust.refit([(known, 1)] * 40 + [(new, 1)] * 40 + [(odd, 1)] * 40), new), 0.85)      # it may matter less than feared
        self.assertLess(trust.chance(trust.refit([(known, 1)] * 40 + [(odd, 0)] * 40), odd), 0.1)                             # or more
        self.assertLess(trust.chance(trust.refit([(known, 1)] * 40 + [(odd, 0)] * 40), new), 0.1)                             # and what lies further off is never safer
        self.assertEqual(trust.refit([(known, 0)] * 40 + [(odd, 1)] * 40 + [(new, 1)] * 40)[5:], [1.0] * 3)                  # being strange never counts in favour of an answer
        wide = trust.refit([(known, 1)] * 40 + [(odd, 1)] * 40 + [(far, 0)] * 40)
        self.assertTrue(trust.chance(wide, odd) > 0.9 and trust.chance(wide, far) < 0.55, wide[5:])                           # a little beyond says nothing about far beyond
        self.assertEqual(len(trust.refit([(known[:5], 1)] * 6)), len(trust.START))                                            # records from before this was measured still count

    def test_limits_on_the_weights_hold_without_distorting_the_rest(self):
        """Longer methods did better in this world. The weight may not say so, and belief must still match the rate seen."""
        rng, rows = random.Random(8), []
        for _ in range(500):
            short = rng.random() < 0.5
            rows.append((trust.facts(20 if short else 100, 100, 5), int(rng.random() < (0.3 if short else 0.7))))
        learned = trust.refit(rows)
        self.assertEqual(learned[1], 0.0)
        self.assertAlmostEqual(sum(trust.chance(learned, x) for x, _ in rows) / len(rows), sum(r for _, r in rows) / len(rows), delta=0.03)

    def test_surprise_is_what_a_guess_would_have_cost(self):
        self.assertGreater(trust.surprise("813", ["1", "2", "3"] * 5), trust.surprise("yes", ["yes", "no"] * 5))
        self.assertLess(trust.surprise("yes", ["yes"] * 20), 0.1)

    def test_rivals_share_belief_by_length(self):
        best, share, every = trust.blend([("a", 20, 1.0), ("b", 23, 1.0), ("a", 30, 1.0)])
        self.assertEqual((best, every), ("a", ["a", "b"]))
        self.assertTrue(0.6 < share < 0.75)


class Functions(unittest.TestCase):
    def healthy(self, **changed):
        rows = {f: (1.0, 1.0, 0.3, 0.2, 0.0) for f in FUNCTIONS}
        rows.update(changed)
        return rows

    def test_the_diagram_has_seventeen_functions_and_twenty_eight_dependencies(self):
        self.assertEqual((len(FUNCTIONS), len(set(EDGES)), len(STATED) + len(SUPPOSED)), (17, 28, 28))
        self.assertTrue(all(a in FUNCTIONS and b in FUNCTIONS and a != b for a, b in EDGES))

    def test_the_guide_draws_the_dependencies_the_code_has(self):
        guide = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8")
        drawn = next(part for part in guide.split("```mermaid")[1:] if "meta-learning" in part.split("```")[0]).split("```")[0]
        name = dict(re.findall(r"^\s*(\w+)\[([^\]]+)\]$", drawn, re.M))
        arrows = lambda kind: {(name[a], name[b]) for a, b in re.findall(rf"^\s*(\w+) {re.escape(kind)} (\w+)$", drawn, re.M)}
        self.assertEqual((set(name.values()), arrows("-->"), arrows("-.->")), (set(FUNCTIONS), set(STATED), set(SUPPOSED)))

    def test_shortage_in_one_function_weakens_those_that_depend_on_it(self):
        well, short = Field().observe(self.healthy()), Field().observe(self.healthy(evidence=(0.2, 0.5, 2.0, 0.5, 0.0)))
        self.assertLess(short["evidence"], 0)
        for downstream in ("verification", "causal model"):
            self.assertLess(short[downstream], well[downstream])
        self.assertEqual(short["recovery"], well["recovery"])

    def test_unmet_demand_becomes_debt_and_slack_repays_it(self):
        field = Field()
        for _ in range(6):
            field.observe(self.healthy(verification=(0.3, 1.0, 3.0, 0.2, 0.0)))
        owed = field.debt["verification"]
        self.assertGreater(owed, 0.1)
        for _ in range(30):
            field.observe(self.healthy())
        self.assertLess(field.debt["verification"], 0.2 * owed)


if __name__ == "__main__":
    unittest.main()
