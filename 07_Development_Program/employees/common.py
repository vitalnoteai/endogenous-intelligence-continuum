"""Shared artifact helpers for the architecture development program.

These helpers move JSON between employees and recompute the Wilson interval
already used by the public reproduction script. They do not decide whether a
claim survives.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

Z_WILSON = 1.959963984540054

PROGRAM_STATEMENT = (
    "This artifact is a development-program record. It is not a new scientific "
    "result and it is not a claim of superintelligence."
)

CLINICAL_DENIAL = (
    "No clinical validation or peer-review status is asserted by this repository."
)
FRONTIER_LIMIT = "do not benchmark frontier intelligence systems."
ZERO_RATE_LIMIT = (
    "Zero observed false promotions does not establish a zero underlying rate."
)
NOT_PATIENT_RECORDS = "Values are experiment ledger outputs, not patient records."
LIFECYCLE_SOURCE = "From the Full Healthcare Lifecycle"

DEFAULT_PATHS = {
    "validation": "03_Data/EIC/causal_discovery_validation.json",
    "recalculation": "04_Reproduction/RECALCULATION_OUTPUT.txt",
    "readme": "README.md",
    "data_dictionary": "05_Deposit_Metadata/Data_Dictionary_and_Methods.md",
}

CARRY_KEYS = (
    "evidence_paths",
    "source_note",
    "source_limits",
    "tested_signatures",
    "validity_status",
    "clause_results",
    "supported_clauses",
    "recount",
    "wilson",
    "capability",
    "discovery",
    "next_unanswered_question",
    "invention",
    "mathematics_status",
)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    path.write_text(text, encoding="utf-8")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inventory_sha256(root: Path, relative: str) -> str | None:
    listing = root / "SHA256SUMS.txt"
    if not listing.is_file():
        return None
    for line in listing.read_text(encoding="utf-8").splitlines():
        if "  " not in line:
            continue
        digest, name = line.split("  ", 1)
        if name == relative:
            return digest
    return None


def wilson(k: int, n: int, z: float = Z_WILSON) -> tuple[float, float] | None:
    """Wilson score interval, same algebra as reproduce_reported_eic_results.py."""
    if n <= 0:
        return None
    proportion = k / n
    denominator = 1 + z * z / n
    center = (proportion + z * z / (2 * n)) / denominator
    half = z * math.sqrt(proportion * (1 - proportion) / n + z * z / (4 * n * n)) / denominator
    return center - half, center + half


def wilson_percent(k: int, n: int) -> tuple[float, float] | None:
    interval = wilson(k, n)
    if interval is None:
        return None
    low, high = interval
    return round(100 * low, 2), round(100 * high, 2)


def recount_trials(trials: list) -> dict | None:
    if not isinstance(trials, list):
        return None
    hidden = [row for row in trials if isinstance(row, dict) and row.get("hidden") is True]
    controls = [row for row in trials if isinstance(row, dict) and row.get("hidden") is False]
    return {
        "hidden_n": len(hidden),
        "hidden_correct": sum(1 for row in hidden if row.get("correct") is True),
        "hidden_not_correct": sum(1 for row in hidden if row.get("correct") is False),
        "control_n": len(controls),
        "control_promoted": sum(1 for row in controls if row.get("promoted") is True),
    }


def clause_signature(clauses: list) -> str:
    payload = json.dumps(clauses, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def base_artifact(employee: int, job: str, status: str, input_artifact: str | None) -> dict:
    return {
        "employee": employee,
        "job": job,
        "status": status,
        "input_artifact": input_artifact,
        "scientific_result": False,
        "claim_of_superintelligence": False,
        "program": "architecture-development-program",
        "program_statement": PROGRAM_STATEMENT,
    }


def carry(prior: dict) -> dict:
    return {key: prior[key] for key in CARRY_KEYS if key in prior}


def require_prior(prior: dict, employee: int) -> None:
    if prior.get("employee") != employee:
        raise ValueError(f"expected artifact from employee {employee}, got {prior.get('employee')}")
