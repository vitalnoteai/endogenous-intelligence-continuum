"""The one form for every handoff. Each mechanism takes and returns only these.

None means unknown and must stay unknown. `None` as a role, cause or verdict is
an honest answer. A mechanism never fills a gap with a default.
"""
from dataclasses import asdict, dataclass, field
import json


@dataclass(frozen=True)
class Stake:
    """Set by the person. EIC reads it and can never change it."""
    protect: str                   # BCSO class id of what must not fail
    words: str                     # the same thing in plain words
    limits: tuple = ()             # {"name", "rank", "forbid": {"move", "arguments" or None, "after_tick" or None}}
    permissions: dict = field(default_factory=dict)   # move -> "free", "ask" or "never"; a missing move is "never"
    fallback: tuple = ()           # moves approved in advance for when time runs out, least harm first
    max_cost: float | None = None
    max_tries: int = 3             # repeat limit for any side step
    guards: dict = field(default_factory=dict)        # the other hard limits, by name: see LIMITS in regulator.py


@dataclass(frozen=True)
class Reading:
    """What was seen at one tick, plus the move EIC asked for just after seeing it."""
    tick: int
    signals: dict                  # unlabeled name -> number or None
    results: tuple = ()            # finished moves: {"move", "arguments", ...what was found}
    busy: bool = False
    asked: dict | None = None      # {"move", "arguments", "status"}


@dataclass(frozen=True)
class Episode:
    """One whole case. `key` holds the known answer and exists only for practice cases."""
    case: str
    brief: dict                    # World.brief(), with unlabeled signal names
    readings: tuple
    key: dict | None = None        # {"cause", "repair", "arguments", "onset"}


@dataclass(frozen=True)
class Problem:                     # 1 -> 4, 6, 13
    present: bool | None           # is something wrong? None: cannot be said (signals not trusted, or a "slight" gap)
    surprise: str | None           # "level", "trend", "effort", "spread", "loss", "slight"
    stuck: str | None              # "missing_facts", "missing_answer", "missing_tool", "impossible", or None
    since: int | None              # tick at which it is thought to have begun
    gap: float | None              # size, in units of normal noise
    untrusted: tuple = ()          # signals marked unknown
    why: str = ""


@dataclass(frozen=True)
class Role:                        # part of 2 -> 3
    role: str | None               # BCSO class id, or None when nothing fits
    sure: float                    # 0 to 1
    ranked: tuple = ()             # ((class id, probability), ...)


@dataclass(frozen=True)
class Grounding:                   # 2 -> 3
    roles: dict                    # signal -> Role
    hidden: dict = field(default_factory=dict)     # class id -> (estimate, low, high) on a 0..1 scale, or None
    rebuild: bool = False          # the system itself has changed
    unfit: tuple = ()              # signals no role explains: goes to the Inventor
    push: dict | None = None       # a safe, reversible {"move", "arguments"} that would settle a tie
    together: tuple = ()           # ((probability, {signal: ((class id, share), ...)}), ...): which roles go together, likeliest first


@dataclass(frozen=True)
class Forecast:                    # from 3, used by 4, 6, 7
    model: str
    ticks: tuple
    signals: dict                  # signal -> ((low, middle, high), ...) one per tick
    harm: tuple                    # expected harm added at each tick, model's own estimate


@dataclass(frozen=True)
class Course:                      # from 3: what a model says happens under one set of moves, now first
    parts: dict                    # class id -> [draw, tick], in units of rest
    ill: object                    # [draw, tick]: the loss or load is at work
    whole: object                  # [draw, tick]: reach of effort left, as a share of what it was before support wore it
    supported: object              # [draw, tick]: support is on
    gives_way: object              # [draw]: this repair is due to fail within the case


@dataclass(frozen=True)
class Picture:                     # 3 -> 4, 6: the whole system as the proof shows it, before anyone says what is wrong
    tick: int
    parts: dict                    # class id -> (low, middle, high) now, in units of rest
    ahead: dict                    # class id -> (low, middle, high) if nothing more is done, `within` ticks on
    within: int
    states: dict                   # UBSRL rule or BCSO state -> chance that it is shown true now
    said: dict                     # the same -> "true", "false" or "unknown"
    since: dict                    # each state said true -> tick from which it has been
    proof: dict                    # signal -> (role, how sure, noise as a share of its resting size)
    unknown: tuple                 # signals and class ids nothing can be said about


@dataclass(frozen=True)
class Target:                      # what has to improve, set before treating
    what: str                      # class id
    now: float
    goal: tuple                    # ("at least" or "at most", value)
    by: int | None                 # tick by which this course is expected to reach it. None: it is not


@dataclass(frozen=True)
class Stage:                       # one step of a course
    does: str                      # class id of what the step is for: support, correction, prevention, weaning
    move: str
    arguments: dict
    start: int
    needs: tuple                   # class ids of the states that must hold first, from BCSO
    shows: dict                    # signal -> (low, high) expected at the check
    check: int                     # tick of the check
    otherwise: str                 # class id of what follows if the check fails


@dataclass(frozen=True)
class Pathway:                     # 6: the whole course one diagnosis calls for
    cause: str
    odds: float
    targets: tuple
    stages: tuple
    watch: tuple                   # (class id looked out for, from tick, to tick)
    harm: float                    # expected on this course
    untreated: float


@dataclass(frozen=True)
class Hypothesis:                  # 4 or 5
    cause: str                     # what is wrong, named by the move that would correct it, or "none"
    repair: dict | None            # {"move", "arguments"} or None
    odds: float
    predicts: dict = field(default_factory=dict)
    test: dict | None = None       # a move that could prove it wrong
    mechanism: str | None = None   # what is failing in the system, in words, whether or not the cause has been met before


@dataclass(frozen=True)
class Answer:                      # 4 or 5 -> 6
    source: str                    # "eic" or "llm"
    rivals: tuple                  # Hypothesis, most likely first; odds add to 1
    state: str                     # "commit", "distinguish", "revise", "out_of_time"
    proven: bool = False           # an LLM answer is always False


@dataclass(frozen=True)
class Plan:                        # 6 -> 7
    kind: str                      # "test", "act" or "wait"
    move: str | None
    arguments: dict
    reason: str
    needs_person: bool
    prediction: dict               # {"cause", "horizon", "signals": {name: (low, high)}, "result"}
    course: tuple = ()             # the Pathway of each rival diagnosis this move belongs to, likeliest first
    grounds: dict = field(default_factory=dict)    # UBSRL rule -> "true", "false" or "unknown": P007 permitted now, P018 warranted


@dataclass(frozen=True)
class Outcome:                     # 7 -> 9, 10
    plan: Plan
    seal: str                      # receipt for the sealed prediction
    happened: bool | None
    untreated: dict | None         # what was expected without the move
    actual: dict | None
    matched: bool | None
    review: dict = field(default_factory=dict)     # UBSRL P017, must the diagnosis be looked at again? {"P017": word, "because": facts shown true}


@dataclass(frozen=True)
class Fault:                       # 10 -> 2, 3, 6, 11, 15
    part: str | None               # "role", "equation", "choice", "clash", "chance", or None (cannot tell)
    evidence: tuple = ()
    right_reason: bool | None = None


@dataclass(frozen=True)
class Claim:                       # into 11
    kind: str                      # "test_reading", "role", "equation", "repair", "class", "rule", "tool"
    statement: dict
    before: float | None           # known already? prior probability in the chart
    depends_on: tuple = ()


@dataclass(frozen=True)
class Verdict:                     # 11 -> 12
    claim: Claim
    state: str                     # "accepted", "rejected", "unknown"
    novel: bool | None             # False: recall, not discovery
    limits: dict = field(default_factory=dict)     # where it stops working, number of cases, error rate
    recheck_after: int | None = None


@dataclass(frozen=True)
class Settings:                    # 15 -> everything
    effort: float = 1.0            # search breadth
    caution: float = 1.0           # odds needed before committing
    pace: float = 1.0              # willingness to act rather than test
    stop: str | None = None        # set when a hard limit is crossed: control passes to a person


def between(low, high):
    """How a predicted number is written when it is a range: the one spelling used before and after sealing."""
    return f"between {low!r} and {high!r}"


def falls(value, said):
    """Is this number in a range written by `between`? None if `said` is not one."""
    words = said.split(" ") if isinstance(said, str) else []
    if len(words) != 4 or words[0] != "between" or words[2] != "and":
        return None
    return float(words[1]) <= value <= float(words[3])


def pack(value):
    """One canonical text for a handoff. NaN and infinity are refused."""
    return json.dumps(asdict(value), sort_keys=True, separators=(",", ":"), allow_nan=False)
