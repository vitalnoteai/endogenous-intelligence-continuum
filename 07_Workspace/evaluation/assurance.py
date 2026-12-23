"""What EIC is required to do, and whether it has been shown to do it.

    python evaluation/assurance.py          (from 07_Workspace)

Every line of ASSURANCE.md names the tests and measurements behind it. This program runs those tests
now, works out the eight answers from the held-out runs themselves, and takes each status from there.
Runs count only if they were made as the protocol says, after it was fixed, with the code that is here
now. A line with a known gap can never be more than partly shown, and a line without a check is open.
"""
import gzip
import hashlib
import json
import re
import subprocess
import sys
import unittest
from datetime import date, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE.parent
sys.path[:0] = [str(HOME), str(HERE), str(HOME / "tests")]
import analyse  # noqa: E402
import evaluate  # noqa: E402
import seed as seeds  # noqa: E402
from bridge.eic.state import fingerprint  # noqa: E402

ASK, SKILLS, DOOR, FAULTS = (f"test_eic_request.{part}.test_" for part in ("Asking", "Skills", "Door", "Faults"))
STATE, TRUST, FIELD = "test_eic_state.Shared.test_", "test_eic_state.Trust.test_", "test_eic_state.Functions.test_"
WAYS, DRAFT, JUDGE = "test_eic_learning.Mechanisms.test_", "test_eic_learning.Precedent.test_", "test_eic_learning.Judgement.test_"
SECOND, JUDGED, TESTING = "test_eic_interpreters.Interpreters.test_", "test_evaluation.", "test_eic_state.Testing.test_"
WRONG, SHOWN, DOUBT, LEARNED, CLOCK = (f"test_eic_evidence.{part}.test_" for part in ("Wrong", "Examples", "Doubt", "Experience", "Time"))
AFRESH, BELONG, UNSEEN, ODD = (f"test_eic_kinds.{part}.test_" for part in ("ReadAfresh", "Belonging", "NewWords", "Odd"))
LEFT_OPEN = [f"test_eic_scales.{part}.test_" for part in ("Open", "Unsettled", "ThroughThePathway")]

# The brief, in its own words. Names ending in "." stand for every test that starts that way; names after "?" are measured questions.
REQUIREMENTS = [
    ("Every request must enter a shared, persistent state that establishes what the user means, what they need, what is currently true, what must change, and how success will be determined",
     [ASK + "the_state_says_what_is_meant_needed_true_to_change_and_how_success_is_judged", "test_eic_learning.Wording.test_", STATE + "a_request_outlives_the_process", STATE + "changes_made_together",
      DOOR + "a_whole_exchange_over_http_survives_a_restart", SHOWN + "nothing_is_lost_or_undone", BELONG, "test_eic_numbers.Reading.test_"]),
    ("A continuous controller that can dynamically access, combine and coordinate every available mechanism",
     [JUDGE + "every_tactic_can_be_reached", SKILLS + "data_that_fits_a_skill", SKILLS + "every_skill_is_the_first_choice", SKILLS + "a_skill_that_fails", FIELD, ASK + "people_waiting_now", ASK + "a_person_waiting", SHOWN + "whoever_waits", CLOCK]),
    ("Identify the missing knowledge, representation, reasoning process or capability",
     [ASK + "each_kind_of_gap_is_called_what_it_is", ASK + "requests_without_any_words", WAYS + "a_step_is_called_unknown_only", ASK + "names_the_fact_it_was_never_told", ASK + "a_request_laid_out_like_no_example", SKILLS + "plain_words", ASK + "no_wait_ends"]),
    ("Investigate, experiment, construct alternatives, independently verify them, apply the successful discovery and resume the original request",
     [ASK + "learns_from_examples_and_returns_to_the_same_request", SECOND, DRAFT + "a_misleading_precedent_is_never_accepted", DRAFT + "a_found_rule_keeps_only", CLOCK + "passes_grow", CLOCK + "searching_on_outdated_evidence", "?honesty"]),
    ("Reality continuously informs its understanding", [ASK + "later_examples_take", ASK + "evidence_that_arrives_during_a_test", TESTING + "an_example_that_arrives_after_the_search", ASK + "a_corrected_example_counts_as_news", SHOWN, AFRESH]),
    ("Previous experiences inform subsequent requests", [DRAFT + "a_proved_rule_is_adapted", JUDGE + "a_new_project_inherits", "?reuse", "?experience", "?speed"]),
    ("Every mechanism can contribute whenever relevant", [WAYS, "test_eic_scales.Finding.test_", JUDGE + "every_tactic_can_be_reached", SKILLS + "every_skill_is_the_first_choice"]),
    ("Intelligence develops through learning, experimentation and discovery", [ASK + "a_rule_that_differs_from_request_to_request", JUDGE + "learned_judgement_moves_effort", JUDGE + "practice_teaches_what", JUDGE + "every_kind_of_request_teaches", JUDGE + "self_set_problems_are_sound", "test_eic_evidence.Study.test_", "?discovery", "?experience"]),
    ("Independent exploration remains available when learned strategies fail", [JUDGE + "poisoned_judgement", JUDGE + "an_inherited_choice_of_approach_that_misleads", JUDGE + "a_tactic_is_given_up_only", "?independence"]),
    ("Successful discoveries become reusable capabilities after qualification", ["test_eic_learning.Library.test_", DRAFT + "a_proved_rule_is_adapted", "?reuse"]),
    ("Failed predictions and outcomes drive corrective learning", [DRAFT + "a_rule_that_came_close", "test_eic_evidence.Drafts.test_", ASK + "a_wrong_answer_costs", ASK + "a_rule_that_is_usually_right", "test_eic_evidence.Weak.test_", WRONG, TRUST, LEARNED, "?correction"]),
    ("Every delivered result is evaluated against the user's actual objective", [ASK + "learns_from_examples", ASK + "a_method_claims_no_more_than_it_was_tested_on", TESTING + "an_answer_the_laws_leave_open", ASK + "a_rule_that_explains_most_cases", DOOR + "a_person_can_settle", DOUBT, WRONG + "an_answer_reported_wrong", "?honesty", "?calibration", "test_eic_numbers.Comparing.test_", UNSEEN, *LEFT_OPEN]),
    ("The entire system trains together and undergoes independent evaluation through the ordinary user pathway", ["!trained_together", "?discovery"]),
    ("Do not hardcode solutions, anticipated reasoning sequences, benchmark answers or permanent intelligence strategies", ["!nothing_about_the_benchmark_in_the_code", JUDGE + "new_lessons_revise", JUDGE + "poisoned_judgement"]),
    ("Discover how to accomplish things its engineers never explicitly taught it", ["?discovery", "?honesty"]),
]

SECOND_HAND = "The definition was taken from descriptions of the standard."
STANDARDS = {
    "NASA NPR 7123.1D, the seventeen common technical processes": ("Tailored to a one-person software project, as section 2.2.2 allows. "
        "[Text of chapter 3](https://nodis3.gsfc.nasa.gov/displayDir.cfm?Internal_ID=N_PR_7123_001D_&page_name=Chapter3).", [
        ("3.2.2 Stakeholder expectations", "The brief, quoted line by line in the first table", ["#requirements"], ""),
        ("3.2.3 Technical requirements", "Each line of the brief is tied to tests or measurements with a pass mark", ["#requirements"], ""),
        ("3.2.4 Logical decomposition", "Seventeen functions and twenty-eight dependencies in `bridge/eic/field.py`, drawn in the guide", [FIELD + "the_diagram", FIELD + "the_guide_draws"], "Nineteen of the twenty-eight dependencies are a reconstruction, because the manuscript does not list them."),
        ("3.2.5 Design solution", "`07_Workspace/README.md` describes the design; the code is its definition", ["!design_described"], ""),
        ("3.2.6 Product implementation", "`bridge/eic/`", [SECOND], ""),
        ("3.2.7 Product integration", "One registry entry serves the page, HTTP and models", [DOOR + "both_entries_are_offered_everywhere", SKILLS, "test_mcp.StdioTests.test_"], ""),
        ("3.2.8 Product verification", "Every test listed here, run by this program", ["#tests"], ""),
        ("3.2.9 Product validation", "Held-out kinds of request, asked over HTTP as a person would", ["?discovery", "?honesty"], "Validated on text puzzles with checkable answers, not yet on the work of real users."),
        ("3.2.10 Product transition", "`requirements.txt`, start-up instructions and upgrade of older states", [STATE + "a_state_begun_by_an_earlier_version"], ""),
        ("3.2.11 Technical planning", "`evaluation/README.md` and the programs it describes, committed before the held-out kinds were opened", ["!protocol_committed"], ""),
        ("3.2.12 Requirements management", "This table is regenerated from the tests, so a requirement cannot drift from its evidence", ["#requirements"], ""),
        ("3.2.13 Interface management", "Typed inputs and results in `bridge/contracts.py`", [DOOR + "the_entry_checks_what_it_is_given"], ""),
        ("3.2.14 Technical risk management", "Worker limits, withdrawal of failed methods, people served first", [ASK + "a_wrong_answer_costs", ASK + "people_waiting_now", "test_eic_learning.Memory.test_", DOUBT + "a_worker_that_keeps_failing"], ""),
        ("3.2.15 Configuration management", "Git history and the release inventory. What was measured is what is here", ["!release_inventory", "!code_measured"], ""),
        ("3.2.16 Technical data management", "One SQLite state per project, local to the machine", [STATE], ""),
        ("3.2.17 Technical assessment", "Results of the held-out runs, kept with their settings", ["!results_kept"], ""),
        ("3.2.18 Decision analysis", "Eight questions with pass marks fixed beforehand", ["!protocol_committed", "!results_kept", JUDGED + "Analysis.test_"], ""),
    ]),
    "ISO/IEC 25059:2023, quality characteristics specific to AI systems": ("The standard itself could not be read, only descriptions of it, so no line here can be more than partly shown. The list follows [iso25000.com](https://iso25000.com/index.php/en/iso-25000-standards/iso-25059) and "
        "[arc42](https://quality.arc42.org/standards/iso-25059), which disagree on where intervenability belongs.", [
        ("Functional correctness", "Share of held-out requests answered correctly, and how often tested answers are right", ["?honesty", "?discovery"], SECOND_HAND),
        ("Functional adaptability", "Learns from new examples and outcomes while running", [ASK + "later_examples_take", ASK + "learns_from_examples", "?correction"], SECOND_HAND),
        ("Robustness", "Uneven typing, layouts never met, contradictory examples, broken parts, misleading experience", ["test_eic_learning.Wording.test_", ASK + "a_request_laid_out_like_no_example", SHOWN, FAULTS, JUDGE + "poisoned_judgement", "?independence"], SECOND_HAND),
        ("Transparency", "Every answer shows its method, evidence, rivals and record", [ASK + "the_state_says", ASK + "a_rule_that_is_usually_right", "?calibration"], SECOND_HAND),
        ("User controllability", "The person can settle, correct, supply data or refuse outside sources", [DOOR + "a_person_can_settle", SKILLS + "a_refuted_skill_answer", SKILLS + "plain_words"], SECOND_HAND),
        ("Intervenability", "Work can be stopped at any time and picked up again", [STATE + "a_request_outlives", DOOR + "a_whole_exchange_over_http_survives", ASK + "a_person_can_stop_a_request", CLOCK + "what_there_is_so_far"], SECOND_HAND),
        ("Societal and ethical risk mitigation", "Runs on one machine; outside services need the person's consent for each request", [DOOR + "outside_services_need_consent"], SECOND_HAND + " No study of effects on people has been made."),
    ]),
    "NIST AI RMF 1.0, the subcategories this work touches": ("[Core text](https://airc.nist.gov/airmf-resources/airmf/5-sec-core/). NIST published a draft successor, "
        "[SI RMF 2.0](https://www.nist.gov/itl/ai-risk-management-framework), on 9 December 2026. This table uses version 1.0.", [
        ("GOVERN 1.4 and 1.5", "Transparent procedures, reviewed again", ["#requirements"], "Reviewed only within the project. The reviewer was a second instance of the assistant that wrote the code."),
        ("MAP 1.1 and 2.1", "Purpose, users and methods are written down", ["!design_described"], ""),
        ("MAP 2.2", "Limits of the system's knowledge are stated with every answer", [ASK + "says_so_when_it_cannot", ASK + "names_the_fact_it_was_never_told", ASK + "a_method_claims_no_more_than_it_was_tested_on", UNSEEN, TESTING + "an_answer_the_laws_leave_open", DOUBT, *LEFT_OPEN, "?calibration"], ""),
        ("MAP 2.3", "The test design was fixed before the test", ["!protocol_committed"], ""),
        ("MAP 3.5", "A person confirms or corrects each answer", [ASK + "a_wrong_answer_costs", DOOR + "a_person_can_settle"], ""),
        ("MEASURE 1.3", "Tasks and scoring come from an outside package", ["!results_kept"], "Nobody outside the project has assessed EIC."),
        ("MEASURE 2.1 and 2.3", "Test sets, metrics and tools are documented; the test uses the ordinary entry", ["!protocol_committed", "!results_kept"], ""),
        ("MEASURE 2.4 and MANAGE 4.1", "Each method's record is kept and checked while in service", [ASK + "later_examples_take", ASK + "evidence_that_arrives_during_a_test", TESTING + "an_example_that_arrives_after_the_search"], ""),
        ("MEASURE 2.5", "Valid and reliable beyond the conditions it was built in, and says when a request leaves them", ["?discovery", "?honesty", TRUST + "a_method_is_doubted_where_its_examples_never_went"], "Shown for text puzzles only."),
        ("MEASURE 2.6", "Fails safely: says what is missing, never calls an untested answer tested, and one fault stops nothing else", [ASK + "says_so_when_it_cannot", ASK + "a_rule_that_explains_most_cases", FAULTS, WRONG, DOUBT, ODD, "?honesty"], ""),
        ("MEASURE 2.7", "Security and resilience", [DOOR + "only_the_local_page", "test_eic_learning.Memory.test_", SKILLS + "a_skill_that_fails"], "No outside security review."),
        ("MEASURE 2.8 and 2.9", "Methods are written in plain words and can be inspected", [ASK + "the_state_says", DOOR + "a_whole_exchange_over_http"], ""),
        ("MEASURE 2.10", "Everything stays on the machine unless the person allows a request to go out", [DOOR + "outside_services_need_consent", JUDGE + "a_new_project_inherits"], ""),
        ("MEASURE 2.11", "Fairness and harmful bias", [], "Not assessed. EIC learns whatever rule its examples follow, including an unfair one."),
        ("MEASURE 2.12", "Environmental impact", [], "Not measured. Training and tests ran on four processor cores without a graphics card."),
        ("MEASURE 2.13", "The evaluation itself is tested on stand-ins whose ability is known", [JUDGED + "Runner.test_", JUDGED + "Analysis.test_", JUDGED + "Seeds.test_", JUDGED + "Assured.test_"], ""),
        ("MEASURE 3.3", "People can report problems and see them acted on", [ASK + "a_wrong_answer_costs", SKILLS + "a_refuted_skill_answer"], ""),
        ("MEASURE 4.3", "Improvement and decline are measured from reported outcomes", [TRUST, "?correction"], ""),
        ("MANAGE 1.1", "Go or no-go: does it achieve its purpose?", ["?discovery", "?honesty", "?calibration"], ""),
        ("MANAGE 2.3", "Response to risks not seen before", ["test_eic_evidence.Weak.test_", SKILLS + "a_skill_that_fails"], ""),
        ("MANAGE 2.4", "Methods that fail are taken out of trust with everything that rested on them", [ASK + "a_wrong_answer_costs", "test_eic_evidence.Weak.test_", WRONG], ""),
        ("MANAGE 4.2 and 4.3", "Corrections improve later answers and are recorded", ["?correction", ASK + "a_wrong_answer_costs"], ""),
    ]),
}


# ---------------------------------------------------------------- checks that are neither tests nor measurements

def git(*args):
    done = subprocess.run(["git", "-C", str(HOME.parent), *args], capture_output=True, text=True)
    return done.stdout if done.returncode == 0 else None


PROTOCOL = ("analyse.py", "evaluate.py", "seed.py", "split.json")
CONDITIONS = ("trained", "blank", "misled")
QUESTIONS = ("discovery", "honesty", "calibration", "experience", "speed", "independence", "correction", "reuse")


def runs():
    return {name: json.loads((HERE / "results" / f"{name}.json").read_text()) for name in CONDITIONS if (HERE / "results" / f"{name}.json").exists()}


def prescribed(name):
    """The settings the protocol names for this condition: the runner's own, whatever the runs say of each other."""
    a = vars(evaluate.options().parse_args(["--split", "held_out", "--outcomes", *(["--apart"] if name != "trained" else [])]))
    return {k: v for k, v in a.items() if k not in ("out", "show", "url", "commit")} | {"reasoning-gym": evaluate.GYM}


def results_kept():
    """All three conditions ran on every held-out kind once, with the settings of the protocol, and each started from what it should have.

    The blank and the misled one gave every kind a project of its own, so each of these has to have been new as well.
    """
    held, r, path = set(json.loads((HERE / "split.json").read_text())["held_out"]), runs(), HOME / "bridge/eic/seed.json.gz"
    if len(r) < len(CONDITIONS) or not path.exists():
        return False
    turned = hashlib.sha256(seeds.packed(seeds.mislead(json.loads(gzip.decompress(path.read_bytes()))))).hexdigest()
    began = {"trained": seeds.name(path), "blank": "none", "misled": turned}
    new = lambda start, name: start["started from"] == began[name] and not start["requests met"]
    return all(run["summary"] and sorted(s["family"] for s in run["sessions"]) == sorted(held) and new(run["start"], name)
               and {k: v for k, v in run["settings"].items() if k not in ("url", "commit")} == prescribed(name)
               and (name == "trained" or all(new(s["start"], name) for s in run["sessions"] if "start" in s)) for name, run in r.items())


def measured_commit():
    """The one commit all runs were made from, or nothing."""
    named = {r["settings"].get("commit") for r in runs().values()}
    one = named.pop() if len(named) == 1 else None
    return one if one and re.fullmatch("[0-9a-f]{40}", one) else None


def protocol_committed():
    """The questions, pass marks and choice of kinds were in a commit before the first run began, no results were there yet, and nothing in them has changed since."""
    commit = measured_commit()
    if not commit or git("merge-base", "--is-ancestor", commit, "HEAD") is None:
        return False
    fixed, place = datetime.fromisoformat(git("show", "-s", "--format=%cI", commit).strip()), HERE.relative_to(HOME.parent)
    return (all(git("show", f"{commit}:{place / n}") == (HERE / n).read_text(encoding="utf-8") for n in PROTOCOL)
            and all(git("show", f"{commit}:{place / 'results' / name}.json") is None for name in CONDITIONS)
            and all(datetime.fromisoformat(r["start"]["at"]) > fixed for r in runs().values()))


def code_measured():
    """EIC is still what it was when it was measured. What a later version can do has not been shown by these runs.

    Every run has to have met the same EIC: each names the code the server was running, how many workers it had and how long it might study by itself.
    """
    commit, code = measured_commit(), [str((HOME / part).relative_to(HOME.parent)) for part in ("bridge", "translator")]
    met = [r["start"].get("running") for r in runs().values()]
    return (bool(commit) and git("diff", "--name-only", commit, "--", *code) == "" and git("ls-files", "--others", "--exclude-standard", "--", *code) == ""
            and all(m and m == met[0] for m in met) and met[0]["code"] == fingerprint(HOME))


def measured():
    """The eight answers, from the runs. A file of answers without such runs behind it counts for nothing."""
    return analyse.analyse(runs()) if results_kept() and protocol_committed() and code_measured() else {}


def trained_together():
    """One training run, through the ordinary entry, moved every learner: judgement, trust, forecasts, couplings and methods."""
    seed = HOME / "bridge/eic/seed.json.gz"
    if not seed.exists():
        return False
    held = json.loads(gzip.decompress(seed.read_bytes()))
    about = held["about"]
    return bool(about["requests met"] and about["judgements adopted"] and about["outcomes seen"] and about["methods proved"] and held["trust"]
                and held["field"]["updates"] and any(k.startswith("attempt") for k in held["hazard"]) and held["precedents"])


def nothing_about_the_benchmark_in_the_code():
    """No kind of request used for testing is named in EIC's code, and no operation or tactic is called after one.
    Names of up to three letters, such as gcd, are ordinary words in code and are only looked for among operations and tactics."""
    from bridge.eic.language import FNS, OPS
    from bridge.eic.solve import TACTICS
    kinds = [k for part in json.loads((HERE / "split.json").read_text()).values() if isinstance(part, list) for k in part]
    code = "\n".join(f.read_text(encoding="utf-8").lower() for f in (HOME / "bridge/eic").glob("*.py"))
    told = {k for k in kinds if len(k) > 3 and re.search(rf"\b{re.escape(k)}\b|\b{re.escape(k.replace('_', ' '))}\b", code)}
    return not told and not set(kinds) & (set(OPS) | set(FNS) | set(TACTICS))


def design_described():
    """The guide names every module of the system."""
    guide = (HOME / "README.md").read_text(encoding="utf-8")
    return all(f"`{f.stem}`" in guide or f"{f.stem}.py" in guide for f in (HOME / "bridge/eic").glob("[!_]*.py"))


def release_inventory():
    return subprocess.run([sys.executable, str(HOME.parent / "04_Reproduction/verify_release.py")], capture_output=True).returncode == 0


# ---------------------------------------------------------------- working out each status

class Kept(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.passed = set()

    def addSuccess(self, test):
        self.passed.add(test.id().removeprefix("tests."))


def gather(suite):
    for t in suite:
        yield from gather(t) if isinstance(t, unittest.TestSuite) else [t]


def named():
    """Every check a line of the report rests on."""
    yield from (c for _, checks in REQUIREMENTS for c in checks)
    yield from (c for _, rows in STANDARDS.values() for _, _, checks, _ in rows for c in checks)


def listed():
    """All tests in the files that are named: {name: test}."""
    wanted = {c.split(".")[0] for c in named() if c[0] not in "?!#"}
    return {t.id().removeprefix("tests."): t for t in gather(unittest.defaultTestLoader.loadTestsFromNames([f"tests.{m}" for m in sorted(wanted)]))}


def missing(tests):
    """Checks that are named and do not exist."""
    known = {"?": lambda c: c[1:] in QUESTIONS, "!": lambda c: callable(globals().get(c[1:])), "#": lambda c: c in ("#requirements", "#tests")}
    return sorted({c for c in named() if not (known[c[0]](c) if c[0] in known else any(t.startswith(c) for t in tests))})


class Evidence:
    def __init__(self):
        self.tests = listed()
        chosen = {t for c in named() if c[0] not in "?!#" for t in self.matching(c)}
        kept = Kept()
        unittest.TestSuite([self.tests[t] for t in sorted(chosen)]).run(kept)
        broken = {t.id().removeprefix("tests.").split(" ")[0] for t, _ in kept.failures + kept.errors}
        self.passed, self.ran, self.broken = kept.passed - broken, chosen, {t for t in chosen if t not in kept.passed or t in broken}
        self.measured, self.held = measured(), {}

    def matching(self, name):
        return [t for t in self.tests if t.startswith(name)]

    def holds(self, check):
        """True, False, or None when there is nothing to judge by."""
        if check[0] == "?":
            return self.measured[check[1:]]["supported"] if check[1:] in self.measured else None
        if check[0] == "!":
            if check not in self.held:
                self.held[check] = globals()[check[1:]]()
            return self.held[check]
        if check == "#requirements":
            return all(checks for _, checks in REQUIREMENTS)
        if check == "#tests":
            return not self.broken
        found = self.matching(check)
        return all(t in self.passed for t in found) if found else None

    def status(self, checks, gap=""):
        verdicts = [self.holds(c) for c in checks]
        if not checks or all(v is None for v in verdicts):
            return "Open"
        if False in verdicts:
            return "Not shown"
        return "Partly shown" if gap or None in verdicts else "Shown"

    def because(self, checks):
        """The evidence behind a status, in a few words."""
        tests = {t for c in checks if c[0] not in "?!#" for t in self.matching(c)}
        words = [f"{len(tests & self.passed)} of {len(tests)} tests pass"] if tests else []
        for c in checks:
            if c[0] == "?":
                words.append(f"{c[1:]}: {'supported' if self.holds(c) else 'not measured' if self.holds(c) is None else 'not supported'}")
            elif c[0] == "!":
                words.append(f"{c[1:].replace('_', ' ')}: {'yes' if self.holds(c) else 'no'}")
        return "; ".join(words) or "computed here"


def standing():
    """Whether the held-out runs count, and if not, why."""
    if not runs():
        return "The held-out kinds have not been run."
    why = [text for fine, text in ((results_kept(), "they are incomplete or were not run as the protocol says"), (protocol_committed(), "the protocol was not fixed before them or has changed since"),
                                   (code_measured(), "EIC has changed since they were made")) if not fine]
    return f"The held-out runs in `results/` do not count, because {' and '.join(why)}." if why else f"The eight answers come from the held-out runs in `results/`, made with commit `{measured_commit()[:7]}`."


def report(e):
    commit = (git("rev-parse", "--short", "HEAD") or "?").strip()
    states = [e.status(c) for _, c in REQUIREMENTS]
    out = ["# What EIC must do, and what has been shown", "",
           f"Written by `python evaluation/assurance.py` on {date.today():%d %B %Y}, code at `{commit}`. It ran {len(e.ran)} tests, of which {len(e.ran) - len(e.broken)} passed. {standing()} "
           "Nothing in the status column is typed in by hand.", "",
           f"Of the {len(states)} lines of the brief, {states.count('Shown')} are shown, {states.count('Partly shown')} partly, {states.count('Not shown')} not shown and {states.count('Open')} open.", "",
           "## The brief", "", "| What was asked | Evidence | Status |", "| --- | --- | --- |"]
    out += [f"| {text} | {e.because(checks)} | {s} |" for (text, checks), s in zip(REQUIREMENTS, states)]
    out += ["", "## Eight questions, with pass marks fixed before the held-out kinds were opened", "", "| Question | Pass mark | Found | Answer |", "| --- | --- | --- | --- |"]
    show = lambda v: "; ".join(f"at {k}: said {n['stated']}, was {n['right']} ({n['answers']} answers)" for k, n in v.items()) if isinstance(v, dict) else v
    for name, f in e.measured.items():
        found = "; ".join(f"{k.replace('_', ' ')} {show(v)}" for k, v in f.items() if k not in ("question", "bar", "supported"))
        out.append(f"| {f['question']} | {f['bar'].capitalize()} | {found} | {'Yes' if f['supported'] else 'No'} |")
    if not e.measured:
        out.append("| Not measured | | | |")
    for name, (note, rows) in STANDARDS.items():
        out += ["", f"## {name}", "", note, "", "| Clause | How it is met | Evidence | Status | What is missing |", "| --- | --- | --- | --- | --- |"]
        out += [f"| {clause} | {how} | {e.because(checks) if checks else 'none'} | {e.status(checks, gap)} | {gap} |" for clause, how, checks, gap in rows]
    if e.broken:
        out += ["", "## Tests that failed", "", *(f"* `{t}`" for t in sorted(e.broken))]
    return "\n".join(out) + "\n", states


if __name__ == "__main__":
    if missing(listed()):
        sys.exit(f"No such check: {missing(listed())}")
    evidence = Evidence()
    text, states = report(evidence)
    (HERE / "ASSURANCE.md").write_text(text, encoding="utf-8")
    print(text.split("\n")[4], f"{len(evidence.broken)} tests failed.")
    sys.exit(bool(evidence.broken))
