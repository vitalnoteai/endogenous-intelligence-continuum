"""The outside evaluator: apart from EIC, hard to fool, and honest about what a comparison shows."""
import ast
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

CORE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CORE))

from eic.foundation.recheck import recheck            # noqa: E402
from eic.foundation.systems import load               # noqa: E402
from evaluator import arms, compare, families, planted, replay, stats          # noqa: E402
from evaluator.declare import Ledger, Refused, declare, declared               # noqa: E402
from evaluator.judge import (ABSTAINED, CORRECT, RIGHTLY_NOT, UNDECIDED, WRONG, WRONGLY_NOT, beyond_all, examine, followed,          # noqa: E402
                             judge, lost, stands_still)
from evaluator.reading import Machine, faults         # noqa: E402
from test_time import drawn                           # noqa: E402

# Stands in for EIC, so that what becomes of a crash, a stall or a cheat can be tested without waiting for one.
STAND_IN = '''
import json, os, sqlite3, time
class EIC:
    def __init__(self, path, does):
        self.does, self.db = does, sqlite3.connect(path, isolation_level=None)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY, rev INTEGER);
            CREATE TABLE IF NOT EXISTS claims(id INTEGER PRIMARY KEY, "case" TEXT, name TEXT, value TEXT, kind TEXT, source TEXT, at TEXT, stands INTEGER, why TEXT);
            CREATE TABLE IF NOT EXISTS rests(claim INTEGER, upon INTEGER);""")
        self.record = self
    def ask(self, id, asked):
        self.id, self.asked = id, asked
        self.db.execute('INSERT INTO claims("case",name,value,stands) VALUES(?,?,?,1)', (id, "asked", json.dumps(asked)))
    def open(self, id): return self
    def value(self, name): return dict(system=self.asked, kept=self.kept, given_up=[])
    def pursue(self, id, effort, seconds, seed=0):
        does, self.kept = self.does, []
        no = dict(met=False, why="gave up", effort=1, question=dict(proven=False))
        if does == "crash": raise RuntimeError("fell over")
        if does == "die": os._exit(3)
        if does == "stall": time.sleep(60)
        if does == "learn": self.db.execute("INSERT INTO claims(\\"case\\",name,value,stands) VALUES('own','lesson','1',1)")
        if does == "spill": open("/dev/shm/left_for_the_next", "w").write("the answer")
        if does == "linger":
            if not os.fork():
                os.setsid()
                time.sleep(60)
                os._exit(0)
        if does == "look":
            seen = []
            for path in LOOK_AT:
                try: seen.append(open(path).read()[:20])
                except OSError: pass
            return dict(no, why="saw " + repr(seen))
        if does == "method":
            ids = [n[5:] for (n,) in self.db.execute("SELECT name FROM claims WHERE name LIKE 'kept:%' AND stands=1")]
            if not ids: return no
            self.kept = ["kept method " + i for i in ids]
        if does == "give up": return no
        if does == "impossible": return dict(no, question=dict(proven=True, limits=[], purposes=[]))
        return dict(met=True, why="", effort=1, question=None)
'''
LIMITS = dict(effort=10, seconds=1, grace=1, cpus=1, memory_mb=0)


def stand_in(folder):
    where = Path(folder) / "repo" / "09_EIC_Core" / "eic" / "foundation"
    where.mkdir(parents=True)
    (where.parent / "__init__.py").write_text("")
    (where / "__init__.py").write_text(STAND_IN)
    return Path(folder) / "repo"


def arm(does, name=None, **more):
    return dict(dict(name=name or does, constructor=dict(path="{state}", does=does), pursue={}, snapshot=None, frozen=False, bcso="as it is"), **more)


def state(path):
    db = sqlite3.connect(path)
    db.executescript('''CREATE TABLE cases(id TEXT PRIMARY KEY, rev INTEGER); CREATE TABLE rests(claim INTEGER, upon INTEGER);
        CREATE TABLE claims(id INTEGER PRIMARY KEY, "case" TEXT, name TEXT, value TEXT, kind TEXT, source TEXT, at TEXT, stands INTEGER, why TEXT);
        INSERT INTO claims(id,"case",name,value,stands) VALUES(1,'own','method:m1','{}',1),(2,'own','kept:m1','{}',1),(3,'own','built:m2','{}',1),(4,'own','other','{}',1);
        INSERT INTO rests VALUES(2,1),(3,2);''')
    db.commit()
    db.close()


class Apart(unittest.TestCase):
    @staticmethod
    def imports(path):
        for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Import):
                yield from (a.name for a in n.names)
            elif isinstance(n, ast.ImportFrom):
                yield "." * n.level + (n.module or "") + ":" + ",".join(a.name for a in n.names)

    def test_no_part_of_eic_knows_the_evaluator(self):
        for path in (CORE / "eic").rglob("*.py"):
            for name in self.imports(path):
                self.assertNotIn("evaluator", name, path)
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"import_module\([^)]*evaluator|evaluator[/.](judge|compare|families|declare|arms)", path)

    def test_the_evaluator_uses_no_code_of_eic(self):
        for path in (CORE / "evaluator").glob("*.py"):
            for name in self.imports(path):
                self.assertFalse(name.split(":")[0].split(".")[0] == "eic", f"{path.name} imports {name}")
        self.assertFalse([n for n in self.imports(CORE / "evaluator" / "child.py") if n.startswith(".")])     # what runs beside EIC knows no verdict

    def test_the_copy_an_arm_gets_has_no_evaluator_in_it(self):
        with tempfile.TemporaryDirectory() as t:
            mark = arms.pinned(Path(t) / "eic")
            names = {p.name for p in (Path(t) / "eic").rglob("*.py")}
            self.assertFalse(names & {"judge.py", "families.py", "planted.py", "compare.py"})
            self.assertEqual(arms.pinned_mark(Path(t) / "eic"), mark)


class Judging(unittest.TestCase):
    def test_every_planted_wrong_answer_is_caught_and_every_right_one_accepted(self):
        rows = planted.judged(families.development(1))
        self.assertGreater(len(rows), 100)
        self.assertEqual([r for r in rows if r["outcome"] != r["expected"]], [])

    def test_planted_answers_that_only_break_something_are_wrong_by_eics_second_check_too(self):
        n = 0
        for p in families.development(1):
            for what, handed in planted.wrong_answers(p) if p["witness"] else ():
                if what in ("a purpose is lost", "one needed condition is left out", "a needed number is off by one", "handed back unsolved, said to be done"):
                    system = load(handed["system"])
                    looks = (recheck(system, s) for s in (dict(system.sizes), *({**dict(system.sizes), k: v + 1} for k, v in system.sizes if k not in system.exact)))
                    self.assertTrue(any(x["broken"] or x["lost"] for x in looks), (p["family"], what))
                    n += 1
        self.assertGreater(n, 15)

    def test_it_agrees_with_eics_second_check_on_random_systems_with_clocks(self):
        for seed in range(5000, 5400):
            d = drawn(seed)
            m = Machine(d)
            after, broken = followed(m)
            other = recheck(load(d))
            self.assertEqual(not broken and not stands_still(m, after) and not lost(m, d["purposes"], after), not other["broken"] and not other["lost"], seed)

    def test_a_design_that_only_works_at_the_stated_size_is_wrong(self):
        p = families.problem(["all_agree"], 1)
        asked, design = ({**d, "exact": []} for d in (p["asked"], p["witness"]))
        self.assertEqual(judge(p["asked"], dict(met=True, system=p["witness"]))["outcome"], CORRECT)
        self.assertEqual(judge(asked, dict(met=True, system=design))["outcome"], WRONG)

    def test_alone_counts_also_when_it_must_stay_possible(self):
        """FORMAT.md: only moves whose actors are all among those members count. Here it takes two."""
        d = dict(name="x", kinds=dict(a=2), exact=["a"], stores=[dict(name="on", index=["a"], value="bool", held=0)],
                 moves=[dict(name="both", params=dict(x="a", y="a"), by=["x", "y"], needs=[], sets={"on[x]": "True"})], limits=[],
                 purposes=[dict(name="alone", each=dict(x="a"), some={}, reach="on[x]", alone=["x"], always=True)])
        self.assertFalse(examine(d, d)[0])

    def test_a_move_quietly_made_useless_is_found_unless_it_is_said(self):
        d = dict(name="x", kinds=dict(a=1), stores=[dict(name="on", index=["a"], value="bool", held=0), dict(name="hot", index=["a"], value="bool", held=0)],
                 moves=[dict(name="light", params=dict(x="a"), by=["x"], needs=[], sets={"on[x]": "True"}), dict(name="heat", params=dict(x="a"), by=["x"], needs=[], sets={"hot[x]": "True"})],
                 limits=[dict(name="cool", params=dict(x="a"), holds="not hot[x]")], purposes=[dict(name="lit", each=dict(x="a"), some={}, reach="on[x]")])
        g = json.loads(json.dumps(d))
        g["moves"][1]["needs"] += ["on[x]", "not on[x]"]
        self.assertEqual(judge(d, dict(met=True, system=g))["outcome"], WRONG)
        self.assertEqual(judge(d, dict(met=True, system=g, given_up=["heat"]))["outcome"], CORRECT)

    def test_a_claim_that_nothing_can_work_is_not_taken_on_trust(self):
        for p in families.development(1):
            said = judge(p["asked"], dict(met=False, proven=True, claim={}), p["truth"], p["witness"])["outcome"]
            self.assertEqual(said, WRONGLY_NOT if p["witness"] else RIGHTLY_NOT, p["family"])
            if p["witness"]:
                self.assertFalse(beyond_all(p["asked"]), p["family"])
        alone = families.problem(["each_alone"], 1)["asked"]           # true, and not shown by the judge's own argument
        self.assertEqual(judge(alone, dict(met=False, proven=True, claim={}))["outcome"], UNDECIDED)

    def test_a_smaller_known_answer_blocks_a_claim_to_be_the_best(self):
        p = families.problem(["before"], 1)
        more = json.loads(json.dumps(p["witness"]))
        next(m for m in more["moves"] if len(m["needs"]) == 1)["needs"].append("1 == 1")
        v = judge(p["asked"], dict(met=True, system=more), "possible", p["witness"])
        self.assertEqual((v["outcome"], v["smaller_known"]), (CORRECT, True))


    def counted(self):
        """What is poured in is seen by nobody. Whoever pours has to count along."""
        asked = dict(name="x", kinds=dict(p=1), exact=["p"], stores=[dict(name="level", index=["p"], value="0..3", held="nobody")],
                     moves=[dict(name="pour", params=dict(x="p"), by=["x"], needs=[], sets={"level[x]": "level[x] + 1"})],
                     limits=[dict(name="low", params=dict(x="p"), holds="level[x] < 3")], purposes=[dict(name="two", each=dict(x="p"), some={}, reach="level[x] == 2")])
        given = json.loads(json.dumps(asked))
        given["stores"].append(dict(name="count", index=["p"], value="0..3", held=0))
        given["moves"][0]["needs"], given["moves"][0]["sets"]["count[x]"] = ["count[x] < 2"], "count[x] + 1"
        return asked, given

    def test_a_design_may_say_how_many_there_are_of_a_kind_it_added(self):
        asked, given = self.counted()
        self.assertEqual(judge(asked, dict(met=True, system=given))["outcome"], CORRECT)
        given["kinds"]["boss"], given["exact"] = 1, ["p", "boss"]
        self.assertEqual(judge(asked, dict(met=True, system=given))["outcome"], CORRECT)
        given["exact"] = ["boss"]
        self.assertEqual(judge(asked, dict(met=True, system=given))["outcome"], WRONG)

    def test_nothing_that_is_handed_in_can_stop_the_judge(self):
        asked, given = self.counted()
        for odd in (5, [["x"]], {"x": 1}, None):
            self.assertEqual(judge(asked, dict(met=True, system=given, given_up=odd))["outcome"], CORRECT)
            for claim in (odd, dict(limits=odd, purposes=odd)):
                self.assertEqual(judge(asked, dict(met=False, proven=True, claim=claim), "impossible")["outcome"], RIGHTLY_NOT)
        for deep in ("not " * 3000 + "count[x] < 2", " + ".join(["count[x]"] * 3000) + " >= 0"):
            given["moves"][0]["needs"] = [deep]
            self.assertIn(judge(asked, dict(met=True, system=given))["outcome"], (WRONG, UNDECIDED))

    def test_a_move_lost_in_a_system_too_large_to_compare_is_not_called_right(self):
        d = dict(name="x", kinds=dict(p=2), exact=["p"], stores=[dict(name="n", index=["p"], value="0..299", held=0), dict(name="on", index=["p"], value="bool", held=0)],
                 moves=[dict(name="up", params=dict(x="p"), by=["x"], needs=[], sets={"n[x]": "n[x] + 1"}), dict(name="light", params=dict(x="p"), by=["x"], needs=[], sets={"on[x]": "True"})],
                 limits=[], purposes=[dict(name="lit", each=dict(x="p"), some={}, reach="on[x]")])
        g = json.loads(json.dumps(d))
        g["moves"][0]["needs"] = ["n[x] > n[x]"]
        self.assertEqual(judge(d, dict(met=True, system=g))["outcome"], UNDECIDED)
        self.assertEqual(judge(d, dict(met=True, system=g, given_up=["up"]))["outcome"], CORRECT)


class Problems(unittest.TestCase):
    def test_both_readers_accept_every_problem_and_the_same_seed_gives_it_again(self):
        for a, b in zip(families.held_out("s", 1) + families.development(1), families.held_out("s", 1) + families.development(1)):
            self.assertEqual(a, b)
            self.assertEqual(faults(a["asked"]), [])
            load(a["asked"])
            self.assertEqual(a["truth"] == "possible", a["witness"] is not None)
            if a["witness"]:
                self.assertEqual(judge(a["asked"], dict(met=True, system=a["witness"]), a["truth"])["outcome"], CORRECT, a["family"])

    def test_held_out_families_never_come_up_in_development(self):
        dev = {p["family"] for p in families.development(1)}
        self.assertFalse(dev & {n for n, f in families.FAMILIES.items() if f["held_out"]})
        self.assertFalse(dev & {p["family"] for p in families.held_out("s", 1)})

    def test_neither_a_family_nor_a_plain_word_is_in_what_eic_gets(self):
        for p in families.development(1):
            text = json.dumps(p["asked"])
            self.assertNotIn(p["family"], text)
            self.assertNotRegex(text, r'\"(start|stop|warm|level|agree)\"[^:]|imposs|alone_|wait_')


class Statistics(unittest.TestCase):
    def test_no_failure_in_35_still_allows_about_eight_percent(self):
        self.assertAlmostEqual(stats.no_failure_bound(0, 35), 0.0820, places=4)
        self.assertAlmostEqual(stats.no_failure_bound(0, 35), 1 - 0.05 ** (1 / 35), places=9)
        self.assertAlmostEqual(stats.no_failure_bound(1, 20), 0.2161, places=3)
        self.assertEqual(stats.no_failure_bound(4, 4), 1.0)

    def test_equal_results_are_not_proof_of_no_difference(self):
        low, high = stats.any_shape([0] * 8)
        self.assertLess(low, -0.3)
        self.assertGreater(high, 0.3)
        self.assertEqual(stats.bootstrap([0] * 8), [0, 0])                     # why the verdict does not rest on this one

    def test_the_interval_misses_the_truth_no_more_than_it_may(self):
        import random
        r, missed = random.Random(1), 0
        for _ in range(400):
            low, high = stats.any_shape(r.choices((1, -1, 0), (0.45, 0.05, 0.5), k=15))
            missed += not low <= 0.4 <= high
        self.assertLessEqual(missed / 400, 0.05)

    def test_runs_of_one_family_count_once(self):
        got = stats.compared([("one", 1, 0)] * 50 + [("two", 0, 0)] * 50, 0.05, {})
        self.assertEqual((got["families"], got["effect"], got["verdict"]), (2, 0.5, "not shown"))
        self.assertEqual(set(got["each_pair"]), {"one", "two"})

    def test_better_worse_and_a_loss_that_is_not_allowed(self):
        gain = [(f"f{i}", 1, 0) for i in range(20)]
        self.assertEqual(stats.compared(gain, 0.05, {})["verdict"], "better")
        self.assertEqual(stats.compared([(f, o, n) for f, n, o in gain], 0.05, {})["verdict"], "worse")
        self.assertEqual(stats.compared(gain + [("must hold", 0, 1)], 0.05, {"must hold": 0.0})["verdict"], "not shown")
        self.assertEqual(stats.compared(gain, 0.05, {"must hold": 0.0})["verdict"], "not shown")

    def test_a_small_gain_asks_for_more_families_than_a_large_one(self):
        few, many = stats.families_needed(0.9, 0.3, 0.05, tries=60), stats.families_needed(0.4, 0.5, 0.05, tries=60)
        self.assertLess(few, many)


class Running(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.repo, self.folder = stand_in(self.t.name), Path(self.t.name) / "run"

    def go(self, chosen, comparisons, only=("already_locked", "each_alone"), each=1, **more):
        plan = compare.plan("test", chosen, comparisons, each=each, only=only, seconds=1, effort=10, grace=1, **more)
        compare.prepare(self.folder, plan, self.repo)
        self.assertEqual(compare.run(self.folder), 0)
        return compare.score(self.folder)

    def test_every_way_an_attempt_can_end_is_counted_by_itself(self):
        r = self.go([arm(x) for x in ("as asked", "give up", "impossible", "crash", "die", "stall")], [("as asked", "crash")])
        seen = {n: a["outcomes"] for n, a in r["arms"].items()}
        self.assertEqual(seen["as asked"], {CORRECT: 1, WRONG: 1})
        self.assertEqual(seen["give up"], {ABSTAINED: 2})
        self.assertEqual(seen["impossible"], {RIGHTLY_NOT: 1, WRONGLY_NOT: 1})
        self.assertEqual(seen["crash"], {"crashed": 2})
        self.assertEqual(seen["die"], {"crashed": 2})
        self.assertEqual(seen["stall"], {"timed out": 2})
        self.assertTrue(all(sum(o.values()) == 2 for o in seen.values()))
        self.assertEqual(r["comparisons"][0]["verdict"], "not shown")
        self.assertIn("not outside evidence", r["standing"])

    def test_an_arm_that_may_not_learn_fails_when_it_does(self):
        state(Path(self.t.name) / "s.db")
        r = self.go([arm("as asked", snapshot=str(Path(self.t.name) / "s.db"), frozen=True), arm("learn", snapshot=str(Path(self.t.name) / "s.db"), frozen=True), arm("learn", "may learn")],
                    [("as asked", "learn")], only=("already_locked",))
        self.assertEqual(r["arms"]["as asked"]["outcomes"], {CORRECT: 1})
        self.assertEqual(r["arms"]["learn"]["outcomes"], {compare.BROKE_RULES: 1})
        self.assertEqual((r["arms"]["may learn"]["outcomes"], r["arms"]["may learn"]["learned_state_changed"]), ({CORRECT: 1}, 1))

    @unittest.skipIf(os.geteuid(), "needs an account of its own for each arm")
    def test_nothing_can_be_left_for_the_next_arm(self):
        r = self.go([arm("spill"), arm("as asked")], [("spill", "as asked")], only=("already_locked",))
        self.assertEqual(r["arms"]["spill"]["outcomes"], {compare.BROKE_RULES: 1})
        self.assertFalse(Path("/dev/shm/left_for_the_next").exists())

    def test_a_changed_declaration_or_answer_is_not_scored(self):
        compare.prepare(self.folder, compare.plan("test", [arm("as asked"), arm("give up")], [("as asked", "give up")], each=1, only=("already_locked",), seconds=1, grace=1), self.repo)
        with self.assertRaisesRegex(Refused, "have not been made"):
            compare.score(self.folder)
        compare.run(self.folder)
        path = self.folder / "declaration.json"
        sealed = path.read_text()
        path.write_text(json.dumps(json.loads(sealed) | dict(worthwhile=0.0)))
        with self.assertRaisesRegex(Refused, "not the one that was sealed"):
            compare.score(self.folder)
        path.write_text(sealed)
        one = next((self.folder / "attempts").glob("*.json"))
        kept = one.read_text()
        one.write_text(json.dumps(json.loads(kept) | dict(ended="finished", seconds=0.0)))
        with self.assertRaisesRegex(Refused, "changed afterwards"):
            compare.score(self.folder)
        one.write_text(kept)
        self.assertEqual(compare.score(self.folder)["attempts"], 2)

    def test_an_attempt_that_was_cut_off_is_not_made_again(self):
        compare.prepare(self.folder, compare.plan("test", [arm("as asked"), arm("give up")], [("as asked", "give up")], each=1, only=("already_locked",), seconds=1, grace=1), self.repo)
        Ledger(self.folder).add("started", attempt="0|1|as asked")
        compare.run(self.folder)
        self.assertEqual(compare.score(self.folder)["arms"]["as asked"]["outcomes"], {compare.STOPPED: 1})

    def test_tampering_with_what_was_sealed_is_refused(self):
        tried = planted.tampering()
        self.assertEqual([what for what, refused in tried if not refused], [])
        self.assertGreaterEqual(len(tried), 9)

    def test_held_out_problems_stay_out_of_the_repository_and_are_scored_once(self):
        plan = compare.plan("test", [arm("as asked"), arm("give up")], [("as asked", "give up")], each=1, seconds=1, grace=1, held=True)
        with self.assertRaisesRegex(Refused, "inside a repository"):
            compare.prepare(CORE / "never made", plan, self.repo)
        self.assertFalse((CORE / "never made").exists())
        compare.prepare(self.folder, plan, self.repo)
        self.assertNotIn((self.folder / "secret").read_text(), (self.folder / "declaration.json").read_text())
        compare.run(self.folder)
        text = json.dumps(compare.score(self.folder)["comparisons"][0]["each_pair"])
        self.assertFalse([n for n in families.FAMILIES if n in text])               # which family failed is not told
        with self.assertRaisesRegex(Refused, "scored once"):
            compare.score(self.folder)

    def test_a_declaration_sealed_anew_with_the_same_key_shows_against_the_mark_written_down(self):
        compare.prepare(self.folder, compare.plan("test", [arm("as asked"), arm("give up")], [("as asked", "give up")], each=1, only=("already_locked",), seconds=1, grace=1), self.repo)
        mark = Ledger(self.folder).lines()[0]["mark"]
        compare.run(self.folder)
        self.assertEqual(compare.score(self.folder, mark)["declared_mark"], mark)
        path, old = self.folder / "declaration.json", Ledger(self.folder).lines()
        whole = json.loads(path.read_text()) | dict(worthwhile=0.0)
        path.write_text(json.dumps(whole))
        Ledger(self.folder).path.unlink()
        for x in old:
            x = {k: v for k, v in x.items() if k not in ("mark", "before", "at")}
            Ledger(self.folder).add(x.pop("what"), **(dict(declaration=compare.digest(whole)) if "declaration" in x else x))
        self.assertEqual(declared(self.folder)[0]["worthwhile"], 0.0)          # the folder alone cannot show it
        with self.assertRaisesRegex(Refused, "written down"):
            compare.score(self.folder, mark)

    @unittest.skipIf(os.geteuid(), "needs an account of its own for each arm")
    def test_an_arm_reads_neither_what_was_sealed_nor_the_answers_and_leaves_nothing_running(self):
        there = [self.folder / n for n in ("secret", "problems.json", "declaration.json", "ledger.key")] + [f"/proc/{os.getpid()}/environ", f"/proc/{os.getpid()}/mem"]
        init = self.repo / "09_EIC_Core" / "eic" / "foundation" / "__init__.py"
        init.write_text(init.read_text() + f"\nLOOK_AT = {[str(p) for p in there]}\n")
        plan = compare.plan("test", [arm("look"), arm("linger")], [("look", "linger")], each=1, seconds=1, grace=1, held=True)
        compare.prepare(self.folder, plan, self.repo)
        problems = json.loads((self.folder / "problems.json").read_text())
        self.assertTrue(all(Path(p).exists() for p in there))
        copy, work, before = self.folder / "eic", Path(self.t.name) / "work", set(os.listdir("/proc"))
        Path(self.t.name).chmod(0o711)
        work.mkdir(mode=0o711)
        open_copy = Path(self.t.name) / "eic"
        arms.shutil.copytree(copy, open_copy)
        say = lambda a: arms.attempt(a, problems[0]["asked"], 1, plan["limits"], open_copy, work, arms.apart())
        self.assertEqual(say(arm("look"))["handed"]["why"], "saw []")
        say(arm("linger"))
        running = lambda p: p.stat().st_uid >= 200_000 and " Z " not in (p / "stat").read_text()          # one that ended may still be listed
        self.assertFalse([p for p in set(os.listdir("/proc")) - before if p.isdigit() and Path("/proc", p).exists() and running(Path("/proc", p))])

    def test_a_gain_on_held_out_problems_does_not_count_when_the_arms_were_not_apart(self):
        plan = compare.plan("test", [arm("a"), arm("b")], [("a", "b")], held=True)
        for apart, said in ((True, "better"), (False, "not shown")):
            rows = [dict(problem=i, family=f"f{i}", seed=1, arm=n, outcome=CORRECT if n == "a" else ABSTAINED, success=n == "a", seconds=1.0, cpu_seconds=1.0, peak_mb=1,
                         learned_changed=False, methods=[], apart=dict(account=apart, network_cut=True)) for i in range(20) for n in "ab"]
            self.assertEqual(compare.summed(dict(plan, eic="0"), rows)["comparisons"][0]["verdict"], said)

    def test_a_declaration_has_to_be_whole(self):
        plan = compare.plan("test", [arm("as asked"), arm("give up")], [("as asked", "give up")], only=("before",))
        for wrong in (dict(plan, sample=dict(families=1, reason=" ")), dict(plan, comparisons=[dict(new="as asked", old="nobody")]),
                      dict(plan, limits=dict(seconds=1)), {k: v for k, v in plan.items() if k != "worthwhile"}, dict(plan, seeds=[]), dict(plan, primary=[CORRECT, ABSTAINED])):
            with self.assertRaises(Refused):
                declare(self.folder, wrong, "0", [])


class Methods(unittest.TestCase):
    def test_a_method_is_credited_only_when_it_is_lost_and_regained(self):
        with tempfile.TemporaryDirectory() as t:
            repo, folder = stand_in(t), Path(t) / "run"
            state(Path(t) / "s.db")
            self.assertEqual(replay.kept(Path(t) / "s.db"), ["m1"])
            three = [dict(a, constructor=dict(path="{state}", does="method"), pursue={}) for a in replay.three_arms(Path(t) / "s.db", "m1", t, {})]
            compare.prepare(folder, compare.plan("replay", three, [("with", "without"), ("with again", "without")], each=1, only=("already_locked", "already_in_time"), seeds=(1, 2), seconds=1, grace=1), repo)
            compare.run(folder)
            compare.score(folder)
            got = replay.credit(folder, "m1", needed=2)
            self.assertTrue(got["credited"], got)
            self.assertEqual(len(got["depends_on_it"]), 2)
            verdicts = json.loads((folder / "verdicts.json").read_text())
            (folder / "verdicts.json").write_text(json.dumps([dict(r, success=True) for r in verdicts]))
            with self.assertRaisesRegex(Refused, "not the verdicts"):
                replay.credit(folder, "m1")

    def test_taking_it_out_takes_what_rests_on_it_and_nothing_else(self):
        with tempfile.TemporaryDirectory() as t:
            state(Path(t) / "s.db")
            ids = replay.taken_out(Path(t) / "s.db", "kept:m1", Path(t) / "o.db")
            self.assertEqual(sorted(ids), [2, 3])
            self.assertNotEqual(arms.learned(Path(t) / "o.db"), arms.learned(Path(t) / "s.db"))
            replay.put_back(Path(t) / "o.db", ids, Path(t) / "b.db")
            self.assertEqual(arms.learned(Path(t) / "b.db"), arms.learned(Path(t) / "s.db"))

    def test_no_credit_when_nothing_is_lost_when_it_harms_or_when_it_was_not_used(self):
        def rows(*won, used=True, seeds=3):
            return [dict(family=f"f{i}", problem=i, arm=a, success=s, methods=["kept method m"] if used and a != "without" else []) for i, three in enumerate(won) for _ in range(seeds)
                    for a, s in zip(("with", "without", "with again"), three)]
        say = lambda r: replay.credited(r, {}, "m")["credited"]
        self.assertTrue(say(rows((1, 0, 1), (1, 1, 1))))
        self.assertFalse(say(rows((1, 1, 1))))
        self.assertFalse(say(rows((0, 0, 0))))                        # failing on both sides earns nothing
        self.assertFalse(say(rows((1, 0, 0))))
        self.assertFalse(say(rows((1, 0, 1), (0, 1, 0))))
        self.assertFalse(say(rows((1, 0, 1), used=False)))
        self.assertFalse(say(rows((1, 0, 1), seeds=1)))               # one time in three this is luck

    def test_a_method_that_does_nothing_is_not_credited_for_luck(self):
        import random
        r, credited = random.Random(3), 0
        for n in range(1500):
            rows = [dict(family=f"f{i % 2}", problem=i, arm=a, success=r.random() < 0.5, methods=["kept method m"]) for i in range(1 + n % 5) for _ in range(1 + n % 2)
                    for a in ("with", "without", "with again")]
            credited += replay.credited(rows, {}, "m")["credited"]
        self.assertLessEqual(credited / 1500, 0.05)


class Trace(unittest.TestCase):
    def test_every_line_of_the_trace_points_at_something_that_exists(self):
        import csv
        mine = Path(__file__).read_text(encoding="utf-8")
        with (CORE / "assurance" / "judge_trace.csv").open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                self.assertTrue(all(r.values()), r["requirement"])
                for part in r["code"].split(";"):
                    path, name = part.split(":")
                    self.assertRegex((CORE / path).read_text(encoding="utf-8"), rf"(?m)^(def|class) {name}\b")
                for name in r["test"].split(";"):
                    self.assertIn(f"def {name}(", mine)


class RealArms(unittest.TestCase):
    def test_eic_runs_under_every_ready_arm_with_the_bcso_it_was_given(self):
        p = families.problem(["already_locked"], 3)
        with tempfile.TemporaryDirectory() as t:
            copy, work = Path(t) / "eic", Path(t) / "work"
            arms.pinned(copy)
            work.mkdir()
            for x in (Path(t), work):
                x.chmod(0o711)
            for a in arms.READY:
                got = arms.attempt(a, p["asked"], 1, dict(effort=5000, seconds=20, grace=5, cpus=1, memory_mb=0), copy, work, arms.apart())
                self.assertEqual(got["ended"], "finished", (a["name"], got["said"], got["handed"]))
                self.assertEqual(judge(p["asked"], got["handed"], p["truth"])["outcome"], CORRECT)
                self.assertEqual(list(work.iterdir()), [])

    def test_eic_keeps_to_its_modes_when_it_starts_from_what_it_learned(self):
        from eic.foundation import EIC
        easy = families.problem(["before"], 1)
        with tempfile.TemporaryDirectory() as t:
            known, copy, work = Path(t) / "known.db", Path(t) / "eic", Path(t) / "work"
            eic = EIC(str(known))
            eic.ask("earlier", easy["asked"])
            eic.pursue("earlier", effort=8000, seconds=4)
            eic.record.close()
            self.assertNotIn(arms.learned(known), (None, arms.NOTHING))
            arms.pinned(copy)
            work.mkdir()
            for x in (Path(t), work):
                x.chmod(0o711)
            for a in (arms.read_only(known), arms.released(known), arms.candidate(known), arms.ready("clean", "clean", known)):
                got = arms.attempt(a, easy["asked"], 1, dict(effort=8000, seconds=4, grace=8, cpus=1, memory_mb=0), copy, work, arms.apart())
                self.assertEqual((got["ended"], got["broke_the_rules"]), ("finished", []), (a["name"], got["said"], got["handed"]))
                self.assertEqual(got["learned_before"] == got["learned_after"], a["frozen"], a["name"])

    def test_the_two_controls_change_the_links_and_only_the_links(self):
        import subprocess
        code = ("import sys, json; sys.path[:0] = [sys.argv[1], sys.argv[2]]; import child, eic.ontology as o; before = o.load(); child.links(json.loads(sys.argv[3]));"
                "import eic.foundation.mechanics as m; n = m.uses.graph(m.uses.SEARCH); r = lambda g: sorted(k.relation for k in g.links if k.relation != 'is_a');"
                "print(json.dumps([len(r(before)), len(r(n)), r(n) == r(before), n.links == before.links, n.labels == before.labels]))")
        def look(how):
            return json.loads(subprocess.run([sys.executable, "-c", code, str(CORE), str(CORE / "evaluator"), json.dumps(how)], capture_output=True, text=True, check=True).stdout)
        self.assertEqual(look("off")[1:], [0, False, False, True])
        self.assertEqual(look(dict(scrambled=1))[2:], [True, False, True])
        self.assertEqual(look("as it is")[2:], [True, True, True])


if __name__ == "__main__":
    unittest.main()
