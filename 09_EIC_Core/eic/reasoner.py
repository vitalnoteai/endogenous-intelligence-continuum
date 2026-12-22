"""Box 4 of the flow map, the Reasoner (stage 3): EIC's own answer, with its rivals.

  generate what could be (BCSO)              the Compiler's models, one per cause
  constrain: remove what cannot be (UBSRL)   CANNOT_BE, by translator/logic.py: only `true` removes
  too many left? keep those that change      _narrow()
    the action or threaten the stake
  weigh: odds, and the cost of being wrong   weigh_proof(), _needed()
  what is left?                              none: revise. several: distinguish. one: commit. no time: out_of_time

Odds are for what is wrong now, so a loss already repaired counts as "none". What is dropped as
unimportant keeps its odds under "unknown cause": odds never vanish and still add to 1.

A cause never met in practice is still held to a kind of failure of the one mechanism BCSO describes: its store is being
lost, its load has grown, or what does the work is giving out. So "I have not seen this before" comes with what is
failing, which is enough to support it by, and tells the Inventor where a tool is missing.

Input faults: no models, or none with usable odds: revise with no rivals. Signals that cannot be trusted
(problem.present is None, and not for a "slight" gap): never commit. A test whose accuracy practice has not shown leaves the odds alone.
"""
import math

from . import reserve  # noqa: F401  puts the repository's translator on the path
from translator.logic import TRUE, evaluate

from .compiler import STRANGE, UNKNOWN
from .contracts import Answer, Hypothesis

CANNOT_BE = "links_gone | contradicted"
CONTRADICTED = 1e-4    # odds under this share of the best rival's: what was seen all but rules it out
MANY = 6               # rivals the Planner can play out in full at normal effort
ENOUGH = 0.8           # least odds to call one rival the answer, at normal caution: four to one on
THREAT = 0.05          # a rival threatens the stake if it does at least this share of the worst rival's harm
INFORMS = 0.02         # bits a test must be expected to give to count as a way to tell rivals apart


def reason(ontology, models, brief, problem, stake, readings, settings):
    readings = tuple(readings)
    left = brief["ticks"] - (readings[-1].tick if readings else 0)
    models = [m for m in models if m.odds is not None and math.isfinite(m.odds) and m.odds > 0]
    odds = weigh_proof(models, readings)
    models, odds = _constrain(ontology, models, odds)
    if not models:
        return Answer("eic", (), "revise")
    harm = {m.cause: _harm(m, readings, left) for m in models}
    models, odds = _narrow(models, odds, harm, settings)
    tests = _tests(models, odds, brief, stake)
    rivals = tuple(_hypothesis(m, odds, tests, brief) for m in sorted(models, key=lambda m: -odds[m.cause]))
    return Answer("eic", rivals, _state(rivals, models, odds, harm, tests, brief, problem, left, settings))


# --- weigh the evidence ---------------------------------------------------------------------------------
def _share(logs):
    top = max(logs.values(), default=-math.inf)
    if not math.isfinite(top):
        return {}
    raw = {c: math.exp(v - top) for c, v in logs.items()}
    total = sum(raw.values())
    return {c: v / total for c, v in raw.items()}


def weigh_proof(models, readings):
    """Bayes: the Compiler's odds, then every finished test at the accuracy practice has shown."""
    return _share({m.cause: math.log(m.odds) + m.heard(readings) for m in models})


def _harm(model, readings, left):
    """Harm to the end of the case if nothing is done, as this rival sees it."""
    return sum(model.forecast(readings, None, left).harm) if left > 0 else 0.0


# --- constrain ------------------------------------------------------------------------------------------
def _constrain(ontology, models, odds):
    """Remove a rival only when it is shown false. Unknown and conflict stay."""
    known = set(ontology.links)
    gone = {m.cause: bool(set(m.links) - known) if m.links else None for m in models}
    best, kept = max((odds.get(c, 0.0) for c, g in gone.items() if not g), default=0.0), []
    for m in models:
        # "Unknown cause" claims nothing, so nothing seen can contradict it.
        against = odds[m.cause] < CONTRADICTED * best if m.cause in odds and m.cause != UNKNOWN else None
        if evaluate(CANNOT_BE, dict(links_gone=gone[m.cause], contradicted=against)) != TRUE:
            kept.append(m)
    kept = [m for m in kept if m.cause in odds]
    return kept, _share({m.cause: math.log(odds[m.cause]) for m in kept if odds[m.cause] > 0})


def _narrow(models, odds, harm, settings):
    """Too many to handle: keep rivals that call for a different action or threaten the stake, most odds first."""
    room = max(2, round(MANY * settings.effort))
    if len(models) <= room:
        return models, odds
    ranked = sorted(models, key=lambda m: -odds[m.cause])
    worst, actions, kept = max(harm.values()), set(), []
    for m in ranked:
        action = repr(m.repair)
        if m.cause != UNKNOWN and len(kept) < room - 1 and (
                action not in actions or worst > 0 and harm[m.cause] >= THREAT * worst):
            actions.add(action)
            kept.append(m)
    rest = next((m for m in models if m.cause == UNKNOWN), None)
    left_out = 1 - sum(odds[m.cause] for m in kept)
    if rest is None:                       # nobody to carry the doubt, so it is shared out in proportion
        return kept, {m.cause: odds[m.cause] / (1 - left_out) for m in kept}
    return kept + [rest], {**{m.cause: odds[m.cause] for m in kept}, UNKNOWN: left_out}


# --- tests ----------------------------------------------------------------------------------------------
def _bits(spreads, weights):
    """Expected information, in bits, from reports with these chances under each rival."""
    reports = {r for s in spreads for r in s}
    total = 0.0
    for r in reports:
        mean = sum(w * s.get(r, 0.0) for w, s in zip(weights, spreads))
        total += sum(w * s[r] * math.log2(s[r] / mean) for w, s in zip(weights, spreads) if w > 0 and s.get(r, 0.0) > 0)
    return total


def _tests(models, odds, brief, stake):
    """Every permitted test practice has taught: what each rival says it will report."""
    out = {}
    for move, row in sorted(brief["moves"].items()):
        if row["kind"] == "test" and not row.get("options") and stake.permissions.get(move, "never") != "never":
            says = {m.cause: m.expects(move) for m in models}
            if all(says.values()) and says:
                out[move] = says
    return out


def _gain(says, weights):
    """The most any one item of a report is expected to tell. Items of one report are not added: they may repeat each other."""
    items = {i for s in says.values() for i in s}
    return max((_bits([says[c].get(i, {}) for c in weights], list(weights.values())) for i in items), default=0.0)


def _doubt_test(cause, odds, tests, brief):
    """The test most likely to prove this rival wrong: it against all the others together, per tick it takes."""
    others = 1 - odds[cause]
    if others <= 0:
        return None
    best = (0.0, None)
    for move, says in tests.items():
        pooled = {}
        for c, w in odds.items():
            if c != cause:
                for item, spread in says[c].items():
                    for r, p in spread.items():
                        row = pooled.setdefault(item, {})
                        row[r] = row.get(r, 0.0) + p * w / others
        gain = _gain({cause: says[cause], "others": pooled}, {cause: odds[cause], "others": others})
        best = max(best, (gain / max(brief["moves"][move]["ticks"], 1), move), key=lambda x: x[0])
    return dict(move=best[1], arguments={}) if best[1] else None


# --- what is left ----------------------------------------------------------------------------------------
def _hypothesis(model, odds, tests, brief):
    """`predicts` holds what each test would report: {move: {item: {report: chance}}}."""
    return Hypothesis(model.cause, model.repair, odds[model.cause],
                      {move: says[model.cause] for move, says in tests.items()},
                      _doubt_test(model.cause, odds, tests, brief), getattr(model, "mechanism", None))


def _needed(lead, odds, harm, brief, left, settings):
    """Odds the lead must reach. Acting pays when odds x harm saved > (1 - odds) x harm a wrong move causes."""
    if lead.repair is None:                # nothing to do: what is at risk is the harm the other rivals would do
        wrong, saved = max(harm.values()), max(harm.values())
    else:
        row = brief["moves"][lead.repair["move"]]
        others = sum(odds[c] * harm[c] for c in odds if c != lead.cause) / max(1 - odds[lead.cause], 1e-9)
        wrong = others * (min(row["ticks"] / left, 1.0) if row["reversible"] else 1.0)     # undone after its ticks, or never
        saved = harm[lead.cause]
    pays = wrong / (wrong + saved) if wrong + saved > 0 else 0.0
    doubt = (1 - max(ENOUGH, pays)) * settings.pace / max(settings.caution, 1e-9)
    return min(max(1 - doubt, 0.5), 0.99)


def _state(rivals, models, odds, harm, tests, brief, problem, left, settings):
    lead = next(m for m in models if m.cause == rivals[0].cause)
    if lead.cause == UNKNOWN or lead.cause in STRANGE:      # what is failing may be known, but no cause that explains it is
        return "revise"
    if (problem.present is not None or problem.surprise == "slight") and odds[lead.cause] >= _needed(lead, odds, harm, brief, left, settings):
        return "commit"
    telling = [m for m, says in tests.items() if _gain(says, odds) >= INFORMS]
    repairs = [brief["moves"][m.repair["move"]]["ticks"] for m in models if m.repair]
    # A test is in time only if a repair can still finish before the end of the case.
    if left <= 0 or telling and min(brief["moves"][m]["ticks"] for m in telling) + min(repairs, default=0) >= left:
        return "out_of_time"
    return "distinguish"
