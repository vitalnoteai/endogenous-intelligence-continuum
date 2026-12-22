"""UBSRL as the foundation reads it: whether a claim, a change or an action is allowed to stand."""
from functools import lru_cache
from pathlib import Path
import csv
import re
import sys

WORKSPACE = Path(__file__).resolve().parents[3] / "07_Workspace"
if str(WORKSPACE) not in sys.path:
    sys.path.append(str(WORKSPACE))

from translator import logic          # noqa: E402

TRUE, FALSE, UNKNOWN, CONFLICT = logic.TRUE, logic.FALSE, logic.UNKNOWN, logic.CONFLICT


@lru_cache(maxsize=1)
def formulas():
    """Every relation, predicate and constraint, by its id, as the translator holds them."""
    out = {}
    for name in ("relations", "predicates", "axioms"):
        with open(WORKSPACE / "translator" / f"{name}.tsv", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                out[row["id"]] = logic.expression(row)
    return out


def judge(rule, facts):
    """true, false, unknown or conflict. A fact nobody supplied is unknown, never false."""
    known = dict(facts)
    for name in logic.inputs(formulas()[rule]):
        if name in formulas() and name not in known:
            known[name] = judge(name, facts)
    return logic.evaluate(formulas()[rule], known)


def holds(rule, facts):
    return judge(rule, facts) == TRUE


def open_parts(rule, facts):
    """What still stands between the facts and the rule."""
    formula = formulas()[rule]
    unwanted = set(re.findall(r"~\s*(\w+)", formula))          # these have to be shown false
    return sorted(n for n in logic.inputs(formula)
                  if (judge(n, facts) if n in formulas() else logic.status(facts.get(n))) != (FALSE if n in unwanted else TRUE))
