"""Employee 1. Source the bioclinical relationship.

Reads the public deposit. Writes one sourced relationship, or an abstention
when the recorded files are missing or incomplete.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from employees.common import (
    CLINICAL_DENIAL,
    DEFAULT_PATHS,
    FRONTIER_LIMIT,
    LIFECYCLE_SOURCE,
    NOT_PATIENT_RECORDS,
    ZERO_RATE_LIMIT,
    base_artifact,
    repo_root,
    sha256_file,
    write_json,
)

SUMMARY_FIELDS = (
    "true_identifications",
    "hidden_cases",
    "false_positives",
    "no_hidden_cases",
    "missed_or_rejected",
)


def _limit(text: str, sentence: str) -> dict:
    return {"sentence": sentence, "present": sentence in text}


def run(root: Path, paths: dict | None = None) -> dict:
    paths = dict(DEFAULT_PATHS if paths is None else paths)
    artifact = base_artifact(1, "source_bioclinical_relationship", "abstain", None)
    artifact["evidence_paths"] = paths
    artifact["relationship"] = None
    missing = [name for name, relative in paths.items() if not (root / relative).is_file()]
    artifact["missing_files"] = missing
    if missing:
        artifact["reason"] = "A public evidence file named by this pass is not in the checkout."
        return artifact

    validation_path = root / paths["validation"]
    try:
        validation = json.loads(validation_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        artifact["reason"] = f"The validation record could not be read: {error.__class__.__name__}."
        return artifact

    summary = validation.get("summary") if isinstance(validation, dict) else None
    trials = validation.get("trials") if isinstance(validation, dict) else None
    if not isinstance(summary, dict) or not isinstance(trials, list):
        artifact["reason"] = "The validation record has no summary object and trial list."
        return artifact
    if any(not isinstance(summary.get(field), int) for field in SUMMARY_FIELDS):
        artifact["reason"] = "The validation summary is missing an integer identification field."
        return artifact

    readme = (root / paths["readme"]).read_text(encoding="utf-8")
    dictionary = (root / paths["data_dictionary"]).read_text(encoding="utf-8")
    note = validation.get("note")
    limits = [
        _limit(readme, CLINICAL_DENIAL),
        _limit(readme, FRONTIER_LIMIT),
        _limit(readme, ZERO_RATE_LIMIT),
        _limit(dictionary, NOT_PATIENT_RECORDS),
        {"sentence": LIFECYCLE_SOURCE, "present": LIFECYCLE_SOURCE in readme},
    ]
    artifact["status"] = "sourced"
    artifact["reason"] = None
    artifact["source_note"] = note if isinstance(note, str) else None
    artifact["source_limits"] = limits
    artifact["relationship"] = {
        "id": "public-structural-identification",
        "bioclinical_source": (
            "The public README states that this deposit accompanies a thesis that "
            "begins from the full healthcare lifecycle. The relationship this pass "
            "can read and recompute is the archived synthetic structural-identification "
            "record. Sourcing that record does not turn it into a patient measurement."
        ),
        "statement": (
            "Hidden-dependency trials and matched controls are stored with "
            "identification and promotion marks. The deposit's own summary, scope "
            "line, and note are part of the sourced relationship."
        ),
        "summary": {field: summary[field] for field in SUMMARY_FIELDS},
        "scope": summary.get("scope"),
        "trial_count": len(trials),
        "note": note if isinstance(note, str) else None,
        "file_sha256": {
            name: sha256_file(root / relative) for name, relative in paths.items()
        },
    }
    return artifact


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    root = Path(args.repo) if args.repo else repo_root()
    write_json(Path(args.out), run(root))


if __name__ == "__main__":
    main()
