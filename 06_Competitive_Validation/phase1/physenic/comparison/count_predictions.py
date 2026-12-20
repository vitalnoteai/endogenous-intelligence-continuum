"""Count native predictor calls on the recorded evaluation cases after the frozen comparison."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import runner


def count(archive):
    results_path = runner.HERE / "results.json"
    panel = json.loads(results_path.read_bytes())
    cases = []
    with TemporaryDirectory(prefix="physenic-predict-count-") as tmp:
        root = Path(tmp)
        source = runner.prepare_source(archive, root, json.loads(runner.PROTOCOL.read_bytes()))
        runner.initialize(root)
        original = runner.released.predict
        for row, label in zip(panel["decisions"], panel["scoring_labels"], strict=True):
            (samples, graph), truth = runner.blind_fixture(label["seed"], label["hidden"])
            if (runner.canon(samples) != row["transcript_sha256"] or runner.canon(graph) != row["prior_graph_sha256"]
                    or row["case_id"] != label["case_id"] or truth != label["ground_truth_pair"]):
                raise ValueError("Input differs from the sealed comparison")
            calls = 0

            def measured(*args, **kwargs):
                nonlocal calls
                calls += 1
                return original(*args, **kwargs)

            with patch.object(runner.released, "predict", measured):
                decision = runner.incumbent(samples, graph)
            if decision != row["native"]:
                raise ValueError("Counting changed the native decision or its receipt")
            cases.append({"case_id": row["case_id"], "native_calls": calls,
                          "reference_calls": row["reference"]["released_prediction_calls"]})
    return {"scope": "Post-run predictor-call count on evaluation decisions only. Excludes calibration and trial generation.",
            "archive_sha256": source["archive_sha256"], "panel_sha256": runner.sha(results_path.read_bytes()),
            "native_decisions_and_receipts_reproduced": len(cases),
            "native_total": sum(c["native_calls"] for c in cases),
            "reference_total": sum(c["reference_calls"] for c in cases), "cases": cases}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    receipt = count(args.archive)
    with args.output.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(receipt, out, indent=2, allow_nan=False)
        out.write("\n")
    print(receipt["native_total"], receipt["reference_total"])
