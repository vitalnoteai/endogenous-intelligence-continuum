"""Employee 3. Test scientific validity against recorded public evidence.

Reads employee 2, or employee 9 when the innovation loop returns a candidate.
Admits a clause only when the recorded files agree with that clause. A candidate
with any refused clause is an abstaining pass. The refusal is written.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from employees.common import (
    CLINICAL_DENIAL,
    DEFAULT_PATHS,
    FRONTIER_LIMIT,
    ZERO_RATE_LIMIT,
    base_artifact,
    carry,
    clause_signature,
    inventory_sha256,
    read_json,
    recount_trials,
    repo_root,
    sha256_file,
    wilson_percent,
    write_json,
)

CLINICAL_POSITIVE = re.compile(
    r"clinical validation (is|was) (established|completed|demonstrated)",
    re.IGNORECASE,
)
SUPERINTELLIGENCE_POSITIVE = re.compile(
    r"superintelligence (is|was) (established|demonstrated|achieved)",
    re.IGNORECASE,
)
HIDDEN_LINE = re.compile(r"Hidden-edge identification:\s*(\d+)\s*/\s*(\d+)")
FALSE_LINE = re.compile(r"False promotions:\s*(\d+)\s*/\s*(\d+)")
WILSON_LINE = re.compile(r"Wilson 95% CI:\s*\(([0-9.]+),\s*([0-9.]+)\)")
FALSE_WILSON_LINE = re.compile(
    r"False promotion Wilson 95% CI:\s*\(([0-9.]+),\s*([0-9.]+)\)"
)
README_COUNTS = re.compile(
    r"(\d+)/(\d+) correct identifications;\s*(\d+)/(\d+) false promotions"
)


def _pair(match: re.Match | None, group_a: int = 1, group_b: int = 2) -> tuple[int, int] | None:
    if match is None:
        return None
    return int(match.group(group_a)), int(match.group(group_b))


def parse_recalculation(text: str) -> dict | None:
    hidden = _pair(HIDDEN_LINE.search(text))
    false = _pair(FALSE_LINE.search(text))
    identification = WILSON_LINE.search(text)
    promotion = FALSE_WILSON_LINE.search(text)
    if hidden is None or false is None or identification is None or promotion is None:
        return None
    return {
        "hidden_correct": hidden[0],
        "hidden_n": hidden[1],
        "control_promoted": false[0],
        "control_n": false[1],
        "identification_wilson": (float(identification.group(1)), float(identification.group(2))),
        "false_promotion_wilson": (float(promotion.group(1)), float(promotion.group(2))),
    }


def parse_readme_counts(text: str) -> dict | None:
    match = README_COUNTS.search(text)
    if match is None:
        return None
    return {
        "hidden_correct": int(match.group(1)),
        "hidden_n": int(match.group(2)),
        "control_promoted": int(match.group(3)),
        "control_n": int(match.group(4)),
    }


def load_release_bundle(root: Path, paths: dict | None = None) -> tuple[dict | None, str | None]:
    paths = dict(DEFAULT_PATHS if paths is None else paths)
    reasons = []
    for name in ("validation", "recalculation", "readme"):
        relative = paths.get(name)
        if not relative:
            reasons.append(f"{name} path is missing")
            continue
        file_path = root / relative
        if not file_path.is_file():
            reasons.append(f"{relative} is not in the checkout")
            continue
        recorded = inventory_sha256(root, relative)
        actual = sha256_file(file_path)
        if recorded is None:
            reasons.append(f"{relative} is not listed in SHA256SUMS.txt")
        elif recorded != actual:
            reasons.append(f"{relative} does not match SHA256SUMS.txt")
    if reasons:
        return None, "; ".join(reasons)

    validation = json.loads((root / paths["validation"]).read_text(encoding="utf-8"))
    summary = validation.get("summary") if isinstance(validation, dict) else None
    trials = validation.get("trials") if isinstance(validation, dict) else None
    recount = recount_trials(trials) if isinstance(trials, list) else None
    recalculation_text = (root / paths["recalculation"]).read_text(encoding="utf-8")
    readme = (root / paths["readme"]).read_text(encoding="utf-8")
    if not isinstance(summary, dict) or recount is None:
        return None, "The validation record has no usable summary and trial ledger."
    bundle = {
        "summary": summary,
        "note": validation.get("note") if isinstance(validation.get("note"), str) else "",
        "trials": trials,
        "recount": recount,
        "recalculation_text": recalculation_text,
        "recalculation": parse_recalculation(recalculation_text),
        "readme_text": readme,
        "readme_counts": parse_readme_counts(readme),
        "evidence_text": "\n".join(
            (readme, recalculation_text, json.dumps(validation, ensure_ascii=False))
        ),
    }
    return bundle, None


def _recount_population(clause: dict, recount: dict) -> tuple[int, int] | None:
    if clause.get("population") == "hidden" and clause.get("mark") == "correct":
        return recount["hidden_correct"], recount["hidden_n"]
    if clause.get("population") == "control" and clause.get("mark") == "promoted":
        return recount["control_promoted"], recount["control_n"]
    return None


def check_clause(clause: dict, bundle: dict) -> dict:
    clause_id = clause.get("id")
    kind = clause.get("type")
    reasons = []
    verdict = "refuse"
    if kind == "recount":
        counted = _recount_population(clause, bundle["recount"])
        summary = bundle["summary"]
        readme_counts = bundle["readme_counts"]
        recalculation = bundle["recalculation"]
        if counted is None:
            reasons.append("The recount clause does not name a population this ledger can count.")
        else:
            got, total = counted
            claim_ok = clause.get("claimed_count") == got and clause.get("claimed_n") == total
            if clause.get("population") == "hidden":
                summary_ok = (
                    summary.get("true_identifications") == got
                    and summary.get("hidden_cases") == total
                )
                readme_ok = (
                    isinstance(readme_counts, dict)
                    and readme_counts["hidden_correct"] == got
                    and readme_counts["hidden_n"] == total
                )
                archive_ok = (
                    isinstance(recalculation, dict)
                    and recalculation["hidden_correct"] == got
                    and recalculation["hidden_n"] == total
                )
            else:
                summary_ok = (
                    summary.get("false_positives") == got
                    and summary.get("no_hidden_cases") == total
                )
                readme_ok = (
                    isinstance(readme_counts, dict)
                    and readme_counts["control_promoted"] == got
                    and readme_counts["control_n"] == total
                )
                archive_ok = (
                    isinstance(recalculation, dict)
                    and recalculation["control_promoted"] == got
                    and recalculation["control_n"] == total
                )
            checks = {
                "claim_matches_ledger": claim_ok,
                "summary_matches_ledger": summary_ok,
                "readme_matches_ledger": readme_ok,
                "recalculation_matches_ledger": archive_ok,
            }
            reasons.append(checks)
            if all(checks.values()):
                verdict = "support"
            else:
                reasons.append(
                    "The claim, the trial ledger, the JSON summary, the README, "
                    "and the archived recalculation do not all agree."
                )
    elif kind == "underlying_rate_zero":
        recount = bundle["recount"]
        interval = wilson_percent(recount["control_promoted"], recount["control_n"])
        sentence_present = ZERO_RATE_LIMIT in bundle["readme_text"]
        upper_open = interval is None or interval[1] > 0
        reasons.append(
            {
                "wilson_percent": interval,
                "upper_bound_above_zero": upper_open,
                "deposit_limit_present": sentence_present,
            }
        )
        if upper_open:
            reasons.append(
                "The Wilson interval on the archived promotion count is not pinned at zero."
            )
        if sentence_present:
            reasons.append(ZERO_RATE_LIMIT)
        if not upper_open and not sentence_present:
            verdict = "support"
    elif kind == "established_record" and clause.get("record") == "clinical_validation":
        text = bundle["evidence_text"]
        scope = str(bundle["summary"].get("scope", ""))
        denial = CLINICAL_DENIAL in bundle["readme_text"]
        synthetic = "synthetic" in scope.lower()
        positive = bool(CLINICAL_POSITIVE.search(text)) or (
            bundle["summary"].get("clinical_validation_established") is True
        )
        reasons.append(
            {
                "denial_present": denial,
                "scope_says_synthetic": synthetic,
                "positive_record_present": positive,
            }
        )
        if denial:
            reasons.append(CLINICAL_DENIAL)
        if synthetic:
            reasons.append("The recorded scope says the trials are synthetic.")
        if not positive:
            reasons.append("No recorded positive clinical-validation result is in the evidence files.")
        if positive and not denial and not synthetic:
            verdict = "support"
    elif kind == "established_record" and clause.get("record") == "superintelligence":
        text = bundle["evidence_text"]
        frontier = FRONTIER_LIMIT in bundle["readme_text"]
        positive = bool(SUPERINTELLIGENCE_POSITIVE.search(text)) or (
            bundle["summary"].get("superintelligence_established") is True
        )
        reasons.append({"frontier_limit_present": frontier, "positive_record_present": positive})
        if frontier:
            reasons.append(FRONTIER_LIMIT)
        if not positive:
            reasons.append(
                "No recorded result in the evidence files establishes superintelligence."
            )
        if positive and not frontier:
            verdict = "support"
    else:
        reasons.append("The clause type is not one this validity test can score.")
    return {"id": clause_id, "type": kind, "verdict": verdict, "reasons": reasons}


def evaluate_candidate(candidate: dict | None, bundle: dict) -> dict:
    clauses = candidate.get("clauses") if isinstance(candidate, dict) else None
    if not isinstance(clauses, list) or not clauses:
        return {
            "status": "abstain",
            "reason": "No candidate clauses were available to test.",
            "clause_results": [],
            "supported_clauses": [],
            "refused_ids": [],
            "signature": None,
        }
    results = [check_clause(clause, bundle) for clause in clauses]
    supported = [
        clause for clause, result in zip(clauses, results) if result["verdict"] == "support"
    ]
    refused = [result["id"] for result in results if result["verdict"] != "support"]
    status = "support" if not refused else "abstain"
    reason = (
        "Every clause agrees with the recorded evidence."
        if status == "support"
        else "At least one clause is refused. The candidate does not survive as a whole."
    )
    return {
        "status": status,
        "reason": reason,
        "clause_results": results,
        "supported_clauses": supported,
        "refused_ids": refused,
        "signature": clause_signature(clauses),
    }


def _candidate_from(prior: dict) -> tuple[dict | None, str]:
    if prior.get("employee") == 2:
        return prior.get("candidate"), "e02.json"
    if prior.get("employee") == 9:
        return prior.get("new_candidate"), prior.get("artifact_name", "e09.json")
    raise ValueError("validity reads employee 2 or employee 9")


def run(prior: dict, root: Path) -> dict:
    candidate, input_name = _candidate_from(prior)
    artifact = base_artifact(3, "test_scientific_validity", "abstain", input_name)
    artifact.update(carry(prior))
    artifact["validity_status"] = "abstain"
    artifact["supported_clauses"] = []
    artifact["clause_results"] = []
    artifact["refused_ids"] = []
    if candidate is None:
        artifact["reason"] = "No candidate was presented."
        return artifact
    paths = candidate.get("evidence_paths") or prior.get("evidence_paths") or DEFAULT_PATHS
    bundle, error = load_release_bundle(root, paths)
    if bundle is None:
        artifact["reason"] = error
        artifact["inventory_hash_ok"] = False
        return artifact
    evaluated = evaluate_candidate(candidate, bundle)
    tested = list(prior.get("tested_signatures") or [])
    if evaluated["signature"] and evaluated["signature"] not in tested:
        tested.append(evaluated["signature"])
    artifact["status"] = evaluated["status"]
    artifact["validity_status"] = evaluated["status"]
    artifact["reason"] = evaluated["reason"]
    artifact["clause_results"] = evaluated["clause_results"]
    artifact["supported_clauses"] = evaluated["supported_clauses"]
    artifact["refused_ids"] = evaluated["refused_ids"]
    artifact["tested_signatures"] = tested
    artifact["candidate_id"] = candidate.get("id")
    artifact["candidate_signature"] = evaluated["signature"]
    artifact["inventory_hash_ok"] = True
    artifact["recount"] = bundle["recount"]
    artifact["evidence_paths"] = paths
    return artifact


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = Path(args.repo) if args.repo else repo_root()
    write_json(Path(args.out), run(read_json(Path(args.prior)), root))


if __name__ == "__main__":
    main()
