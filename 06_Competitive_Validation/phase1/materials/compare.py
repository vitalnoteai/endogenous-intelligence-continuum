"""Run a public gradient-boosting competitor with the unchanged D06 recipe selector."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import tempfile

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

from lightgbm import LGBMRegressor, __version__ as lightgbm_version
import numpy as np
import sklearn
from threadpoolctl import threadpool_limits

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())
sys.path.insert(0, str(HERE.parent / "source"))
from run_incumbent import stage


def run(archive):
    if lightgbm_version != P["lightgbm_version"]:
        raise ValueError("Use the registered LightGBM version")
    with tempfile.TemporaryDirectory() as tmp:
        source = stage("D06", archive, Path(tmp))
        sys.path.insert(0, tmp)
        import materials_engine as m
        df = m.dataset()
        train, validation, test = m.split_groups(df, seed=2031)
        x, y = df[m.FEATURES].to_numpy(), df.strength_mpa.to_numpy()
        native, native_name, native_scores, native_margin = m.fit_strength_models(df, train, validation)
        fits, errors = [], []
        for preset in P["presets"]:
            fit = LGBMRegressor(**preset, random_state=17, n_jobs=1, verbosity=-1, deterministic=True, force_col_wise=True)
            fit.fit(x[train], y[train])
            pred = fit.booster_.predict(x[validation], num_threads=1)
            errors.append(float(np.mean(np.abs(y[validation] - pred))))
            fits.append(fit)
        best = int(np.argmin(errors))
        selected = fits[best].booster_
        margin = float(np.quantile(np.maximum(0, selected.predict(x[validation], num_threads=1) - y[validation]), .90))
        panels = {}
        predictions = {}
        for name, model, threshold in (("native", native, native_margin), ("lightgbm", selected, margin)):
            predictions[name] = model.predict(x[test])
            decisions = m.comparative_trial(df, model, threshold, test, episodes=120, seed=20261210)
            records = decisions.loc[decisions.policy == "bcso_recovery"].drop(columns=["policy"])
            panels[name] = json.loads(records.to_json(orient="records", double_precision=15))
        # Both models use the same held-out observations and the native exact grouping key.
        groups = m.exact_recipe_key(x[test])
        pairs = [{"source_row": int(df.source_28day_row.iloc[idx]), "group": str(groups[i]),
                  "lab_mpa": float(y[idx]), "native_mpa": float(predictions["native"][i]),
                  "lightgbm_mpa": float(predictions["lightgbm"][i])} for i, idx in enumerate(test)]
        return {"scope": P["scope"], "source": source, "python": platform.python_version(),
                "numpy": np.__version__, "sklearn": sklearn.__version__, "lightgbm": lightgbm_version,
                "protocol_sha256": hashlib.sha256((HERE / "protocol.json").read_bytes()).hexdigest(),
                "train_validation_test_rows": [len(train), len(validation), len(test)],
                "validation": {"native": native_scores, "selected_native": native_name, "native_margin": native_margin,
                               "lightgbm_mae": errors, "selected_preset_index": best, "lightgbm_margin": margin},
                "test_predictions": pairs, "recipe_decisions": panels}


def summarize(record):
    rows = record["test_predictions"]
    grouped = {}
    for r in rows:
        delta = abs(r["lightgbm_mpa"] - r["lab_mpa"]) - abs(r["native_mpa"] - r["lab_mpa"])
        grouped.setdefault(r["group"], []).append(delta)
    totals = np.array([sum(v) for v in grouped.values()])
    sizes = np.array([len(v) for v in grouped.values()])
    draw = np.random.default_rng(60127).integers(0, len(sizes), size=(20000, len(sizes)))
    means = totals[draw].sum(axis=1) / sizes[draw].sum(axis=1)
    summary = {"independent_resampling_unit": "held-out recipe group", "groups": len(sizes),
               "paired_mae_delta_mpa": totals.sum() / sizes.sum(),
               "paired_delta_descriptive_ci95_mpa": np.quantile(means, [.025, .975]).tolist()}
    for model, decisions in record["recipe_decisions"].items():
        selected = [r for r in decisions if r["selected"]]
        summary[model] = {"mae_mpa": np.mean([abs(r[model + "_mpa"] - r["lab_mpa"]) for r in rows]),
                          "episodes": len(decisions), "recipes_selected": len(selected),
                          "target_met": sum(r["meets_target"] for r in selected),
                          "mean_modeled_cost_if_selected_usd_m3": np.mean([r["cost_proxy"] for r in selected])}
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with threadpool_limits(limits=1):
        result = run(args.archive)
    result["summary"] = summarize(result)
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps(result["summary"]))
