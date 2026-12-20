"""Three-valued, scoped adapters for five RC-2.2 predicates."""

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum


class Truth(StrEnum):
    TRUE = "TRUE"
    FALSE = "FALSE"
    UNKNOWN = "UNKNOWN"


T, F, U = Truth.TRUE, Truth.FALSE, Truth.UNKNOWN


def as_truth(value):
    if not isinstance(value, Truth):
        raise ValueError("Expected explicit TRUE, FALSE or UNKNOWN")
    return value


def conjunction(values):
    values = [as_truth(v) for v in values]
    if F in values:
        return F
    return T if values and all(v == T for v in values) else U


def required(keys, evidence):
    if set(evidence) - set(keys):
        raise ValueError("Unrecognized prerequisite")
    return conjunction(evidence.get(k, U) for k in keys)


RESERVE = ("magnitude", "topology_and_accessibility", "mobilization_time", "replenishment", "horizon")
EVIDENCE = ("freshness", "scope", "provenance", "integrity", "dependence_policy", "uncertainty_policy")
RECOVERY = ("viable_throughout", "recovery_criterion", "reserve_adequate", "sustainable_compensation",
            "acceptable_burden", "acceptable_residual_deficit", "obligations_resolved", "safety", "robustness")


def reserve_adequate(evidence):
    return required(RESERVE, evidence)


def evidence_sufficient(evidence):
    return required(EVIDENCE, evidence)


@dataclass(frozen=True)
class Obligation:
    # One record denotes a known, triggered critical obligation. Clock uses
    # one unit for deadline, evaluation and disposition under the chosen profile.
    deadline: int
    disposition: str | None
    disposition_time: int | None
    authority: Truth = U
    provenance: Truth = U
    escalation_recorded: Truth = U


def obligation_status(item, now):
    if item.disposition not in (None, "open", "completed", "cancelled", "superseded"):
        raise ValueError("Unrecognized disposition")
    if now < 0 or item.deadline < 0 or (item.disposition_time is not None and item.disposition_time < 0):
        raise ValueError("Invalid obligation time")
    for evidence in (item.authority, item.provenance, item.escalation_recorded):
        as_truth(evidence)
    if item.disposition is None:
        return U
    if item.disposition == "open":
        return F
    if item.disposition_time is None:
        return U
    if item.disposition_time > now:
        return U
    terms = [T]
    if item.disposition == "cancelled":
        terms.append(item.authority)
    if item.disposition == "superseded":
        terms.append(item.provenance)
    if item.disposition_time > item.deadline:
        terms.append(item.escalation_recorded)
    return conjunction(terms)


def obligations_resolved(items, inventory_complete, now):
    # An incomplete ledger prevents universal closure, except that one known
    # open/invalid obligation is already a counterexample. A certified empty
    # ledger has no triggered critical obligations to close.
    if now < 0:
        raise ValueError("Invalid evaluation time")
    completeness = as_truth(inventory_complete)
    if completeness != T:
        completeness = U
    return conjunction([completeness, *(obligation_status(o, now) for o in items)])


def recovered(evidence):
    return required(RECOVERY, evidence)


def apparent_recovery(visible_normalization, holistic):
    as_truth(visible_normalization)
    as_truth(holistic)
    if visible_normalization == F or holistic == T:
        return F
    if visible_normalization == T:
        return T  # P010 explicitly includes FALSE or UNKNOWN holistic recovery.
    return U


def persistent_window(series, start=143, horizon=24, consecutive=6, floor=Decimal("0.99")):
    if start < 0 or not 0 < consecutive <= horizon or not floor.is_finite() or not 0 <= floor <= 1:
        raise ValueError("Invalid observation profile")
    candidates = []
    for offset in range(horizon - consecutive + 1):
        terms = []
        for hour in range(start + offset, start + offset + consecutive):
            value = series.get(hour)
            if value is None:
                terms.append(U)
            elif not value.is_finite() or not 0 <= value <= 1:
                raise ValueError("Availability must be a finite fraction")
            else:
                terms.append(T if value >= floor else F)
        candidates.append(conjunction(terms))
    if T in candidates:
        return T, start + candidates.index(T), start + candidates.index(T) + consecutive
    return (U if U in candidates else F), None, None
