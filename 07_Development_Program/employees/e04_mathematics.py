"""Employee 4. Develop the mathematics of a relationship that survived testing.

Reads employee 3. Recomputes the archived Wilson intervals. Writes no new
interval when the relationship did not survive, or when the recomputation
disagrees with the archived output.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from employees.common import base_artifact, carry, repo_root, require_prior, wilson_percent, write_json
from employees.e03_validity import load_release_bundle

FORMULA = (
    "Wilson score interval with z = 1.959963984540054. "
    "p = k/n; den = 1 + z^2/n; center = (p + z^2/(2n)) / den; "
    "half = z * sqrt(p*(1-p)/n + z^2/(4n^2)) / den; "
    "interval = (center - half, center + half). "
    "Percents are rounded to two decimal places, as in "
    "04_Reproduction/reproduce_reported_eic_results.py. "
    "This is that archived calculation, not a new estimator."
)


def _close(left: tuple[float, float] | None, right: tuple[float, float] | None) -> bool:
    if left is None or right is None:
        return False
    return abs(left[0] - right[0]) <= 0.001 and abs(left[1] - right[1]) <= 0.001


def run(prior: dict, root: Path) -> dict:
    require_prior(prior, 3)
    artifact = base_artifact(4, "develop_mathematics", "abstain", "e03.json")
    artifact.update(carry(prior))
    artifact["mathematics"] = None
    artifact["mathematics_status"] = "abstain"
    if prior.get("validity_status") != "support":
        artifact["reason"] = "No relationship survived validity, so no mathematics is developed."
        return artifact
    recount = prior.get("recount") or {}
    bundle, error = load_release_bundle(root, prior.get("evidence_paths"))
    if bundle is None or not isinstance(bundle.get("recalculation"), dict):
        artifact["reason"] = error or "The archived recalculation could not be read."
        return artifact
    identification = wilson_percent(recount.get("hidden_correct", -1), recount.get("hidden_n", 0))
    promotion = wilson_percent(recount.get("control_promoted", -1), recount.get("control_n", 0))
    archived = bundle["recalculation"]
    identification_ok = _close(identification, tuple(archived["identification_wilson"]))
    promotion_ok = _close(promotion, tuple(archived["false_promotion_wilson"]))
    mathematics = {
        "formula": FORMULA,
        "novelty": "none",
        "identification_wilson_percent": identification,
        "false_promotion_wilson_percent": promotion,
        "archived_identification_wilson_percent": list(archived["identification_wilson"]),
        "archived_false_promotion_wilson_percent": list(archived["false_promotion_wilson"]),
        "agrees_with_archived_output": identification_ok and promotion_ok,
    }
    if not (identification_ok and promotion_ok):
        artifact["reason"] = (
            "The recomputed intervals disagree with the archived recalculation. "
            "No replacement interval is adopted."
        )
        artifact["comparison"] = mathematics
        return artifact
    artifact["status"] = "developed"
    artifact["mathematics_status"] = "developed"
    artifact["reason"] = "The surviving counts carry the archived Wilson intervals."
    artifact["mathematics"] = mathematics
    artifact["wilson"] = {
        "identification_percent": list(identification),
        "false_promotion_percent": list(promotion),
    }
    return artifact


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--repo", default=None)
    args = parser.parse_args()
    from employees.common import read_json

    root = Path(args.repo) if args.repo else repo_root()
    write_json(Path(args.out), run(read_json(Path(args.prior)), root))


if __name__ == "__main__":
    main()
