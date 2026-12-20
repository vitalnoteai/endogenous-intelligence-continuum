"""Check outcome-free grouping and decision logic on invented fixtures."""

from decimal import Decimal
import json

from evaluate import score, verify_files
from inputs import group_rows, need


def invented_score(observed, native, reference):
    rows = [{"id": i, "group": i} for i in range(len(observed))]
    lines = ["No,Compressive Strength (28-day)(Mpa)"] + [f"{i},{v}" for i, v in enumerate(observed)]
    arms = {name: {"arm": name, "predictions_mpa": pred, "fits": 4, "model_wall_s": 1,
                   "model_cpu_s": 1, "peak_job_process_memory_bytes": 1, "training_rows": 4,
                   "validation_rows": 1} for name, pred in (("native", native), ("lightgbm", reference))}
    return score({"rows": rows}, "\n".join(lines).encode(), {"ids": list(range(len(rows))), "arms": arms})


if __name__ == "__main__":
    verify_files()
    def point(x):
        return (Decimal(str(x)),) * 7
    native = [(1, point(2))]
    external = [(1, point(3)), (2, point(4)), (3, point(5)), (4, point(8)), (5, point(8.5))]
    kept, groups, excluded = group_rows(native, external)
    need(excluded == [1, 2, 3] and groups == [[4, 5]], "transitive leakage guard failed")
    obs = [34, 33, 40, 20]
    boundary = invented_score(obs, obs, [x+3.5 for x in obs])
    need(boundary["paired_95_mpa"] == [3.5, 3.5] and not boundary["primary_numeric_margin_exceeded"],
         "a margin tie passed")
    tradeoff = invented_score(obs, [35.1, 33, 40, 20], [x-10 for x in obs])
    need(tradeoff["primary_numeric_margin_exceeded"] and not tradeoff["observed_safeguards"]["false_accepts"]
         and not tradeoff["whole_system_acceptance"], "decision harm disappeared in primary accuracy")
    try:
        invented_score(obs, obs[:-1], obs)
    except ValueError:
        pass
    else:
        raise ValueError("incomplete prediction accepted")
    print(json.dumps({"synthetic_controls": {"transitive_leakage_excluded": True, "margin_tie_failed": True,
                      "better_mae_with_worse_decisions_flagged": True, "missing_prediction_rejected": True},
                      "real_strength_values_accessed": 0}))
