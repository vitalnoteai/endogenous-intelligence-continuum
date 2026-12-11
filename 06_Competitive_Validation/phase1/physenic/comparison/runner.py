"""Replay the frozen one-edge discovery comparison using an owner-supplied Physenic v0.3 archive."""

import argparse
import copy
import hashlib
import importlib.util
import io
import json
import math
import platform
import random
import runpy
import subprocess
import sys
import tempfile
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
NATIVE = HERE.parent / "causal"
PROTOCOL = HERE / "protocol.json"
PROTOCOL_SHA256 = "da2bef38a56c7869c54f70362f8480fdfb46bb73d952c2b8ce93eef11b745c7b"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canon(value):
    return sha(json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode())


def write(path, value):
    data = (json.dumps(value, indent=2, allow_nan=False) + "\n").encode()
    path.write_bytes(data)
    return sha(data)


def prepare_source(path, directory, protocol):
    helper = NATIVE / "replay.py"
    spec = importlib.util.spec_from_file_location("physenic_archive_loader", helper)
    loader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loader)
    archive = loader.original_archive(path, protocol["archive_sha256"])
    expected = json.loads((NATIVE / "protocol.json").read_bytes())["source_members_sha256"]
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        for member, digest in expected.items():
            raw = z.read(loader.INNER_ROOT + member)
            if sha(raw) != digest:
                raise ValueError(f"Native source digest mismatch for {member}")
            out = directory / member
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(raw)
    return {"archive_sha256": sha(archive), "loader_sha256": sha(helper.read_bytes()),
            "members_sha256": expected}


def initialize(directory):
    # Spawned workers use only authenticated files for all model and fixture modules.
    global fixture, released, Edge
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(directory))
    from ocrir import causal_discovery as released
    from ocrir.global_system import Edge
    fixture = runpy.run_path(str(directory / "examples/validate_causal_learning.py"))["trial"]


def blind_fixture(seed, hidden):
    captured = []

    def capture(plant, **unused):
        captured.append((copy.deepcopy(plant.causal_evidence), [asdict(e) for e in plant.inferred_edges]))
        # The simulator may finish its own bookkeeping; neither estimator sees the plant or this return.
        return {"promoted": False}

    with patch.dict(fixture.__globals__, {"discover": capture}):
        label = fixture(seed, hidden)["ground_truth_pair"]
    if len(captured) != 1 or len(captured[0][0]) != 12:
        raise ValueError("Expected exactly one native discovery call with twelve observations")
    return captured[0], label


def incumbent(samples, graph):
    # Supply the attributes used by unmodified discover(). This object has no physical graph.
    view = SimpleNamespace(cells=dict.fromkeys(samples[0]["cells"]), inferred_edges=[Edge(**e) for e in graph],
                           causal_evidence=copy.deepcopy(samples), causal_discoveries=[], mental_model_version=0)
    receipt = released.discover(view)
    decision = [receipt["source"], receipt["target"]] if receipt and receipt.get("promoted") else None
    return {"pair": decision, "receipt": receipt}


def exhaustive(samples, graph):
    edges = [Edge(**e) for e in graph]
    known = {(e.source, e.target) for e in edges}
    nodes = sorted(samples[0]["cells"])
    calls = 0

    def residual_sum(proposal):
        nonlocal calls
        terms = []
        for sample in samples:
            predicted = released.predict(sample, proposal)
            calls += 1
            terms.extend((predicted[node] - actual) ** 2 for node, actual in sample["margins"].items())
        return math.fsum(terms)

    baseline_sse = residual_sum(edges)
    best = None
    best_sse = math.inf
    candidates = 0
    for source in nodes:
        for target in nodes:
            if source == target or (source, target) in known:
                continue
            for step in range(1, 9):
                strength = step / 10
                trial_sse = residual_sum([*edges, Edge(source, target, strength)])
                candidates += 1
                if trial_sse < best_sse:
                    best_sse, best = trial_sse, [source, target, strength]
    if best is not None and not math.isfinite(best_sse):
        raise ValueError("Non-finite winning squared residual")
    score = (baseline_sse - best_sse) / baseline_sse if baseline_sse and best else 0.0
    return {"candidate": best, "baseline_sse": baseline_sse, "winning_sse": best_sse if best else None,
            "score": score, "candidate_count": candidates, "released_prediction_calls": calls}


def evaluate_case(args):
    seed, hidden = args
    (samples, graph), label = blind_fixture(seed, hidden)
    transcript_digest = canon(samples)
    graph_digest = canon(graph)
    row = {"case_id": canon(["physenic-discovery-v1", seed, hidden]),
           "transcript_sha256": transcript_digest, "prior_graph_sha256": graph_digest,
           "native": incumbent(samples, graph), "reference": exhaustive(samples, graph)}
    if canon(samples) != transcript_digest or canon(graph) != graph_digest:
        raise ValueError("An estimator modified shared input")
    return row, {"case_id": row["case_id"], "seed": seed, "hidden": hidden, "ground_truth_pair": label}


def classify(reference, threshold):
    c = reference["candidate"]
    return c[:2] if c and reference["score"] > threshold else None


def quantify(decisions, labels):
    totals = {arm: {"correct": 0, "identified": 0, "false_promotions": 0,
                    "wrong_hidden_pair": 0, "missed_hidden": 0} for arm in ("native", "reference")}
    clusters = {}
    for row, label in zip(decisions, labels, strict=True):
        if row["case_id"] != label["case_id"]:
            raise ValueError("Case/label alignment mismatch")
        truth = label["ground_truth_pair"]
        correct = {}
        for arm, metrics in totals.items():
            decision = row[arm]["pair"]
            hit = decision == truth
            correct[arm] = int(hit)
            metrics["correct"] += int(hit)
            metrics["identified"] += int(hit and truth is not None)
            metrics["false_promotions"] += int(truth is None and decision is not None)
            metrics["wrong_hidden_pair"] += int(truth is not None and decision is not None and not hit)
            metrics["missed_hidden"] += int(truth is not None and decision is None)
        clusters.setdefault(label["seed"], []).append(correct["reference"] - correct["native"])
    if len(clusters) != 32 or any(len(pair) != 2 for pair in clusters.values()):
        raise ValueError("Expected 32 paired seed clusters")
    means = [sum(x)/2 for x in clusters.values()]
    rng = random.Random(18537)
    draws = sorted(100 * sum(rng.choices(means, k=len(means))) / len(means) for _ in range(10000))

    def percentile(q):
        index = (len(draws) - 1) * q
        left = int(index)
        return draws[left] + (index - left) * (draws[left+1] - draws[left])

    return {"evaluation_cases": len(labels), "metrics": totals,
            "accuracy_pct": {k: 100*v["correct"]/len(labels) for k, v in totals.items()},
            "reference_minus_native_accuracy_pp": 100*sum(means)/len(means),
            "descriptive_paired_cluster_bootstrap_95pct_pp": [percentile(.025), percentile(.975)],
            "reference_evaluation_prediction_calls": sum(r["reference"]["released_prediction_calls"] for r in decisions)}


def execute(archive, out, workers):
    if sha(PROTOCOL.read_bytes()) != PROTOCOL_SHA256:
        raise ValueError("Protocol differs from the frozen commit")
    spec = json.loads(PROTOCOL.read_bytes())
    out.mkdir(parents=True, exist_ok=True)
    identity = {"protocol_sha256": PROTOCOL_SHA256, "runner_sha256": sha(Path(__file__).read_bytes()),
                "python": platform.python_version()}
    with tempfile.TemporaryDirectory(prefix="eic-discovery-") as tmp:
        source = prepare_source(archive, Path(tmp), spec)
        with ProcessPoolExecutor(max_workers=workers, initializer=initialize, initargs=(Path(tmp),)) as pool:
            lo, hi = spec["calibration_null_seeds_inclusive"]
            calibration = list(pool.map(evaluate_case, [(s,False) for s in range(lo, hi+1)]))
            threshold = max(0.0, max(r["reference"]["score"] for r, _ in calibration))
            cal_hash = write(out / "calibration.json", {
                **identity, "source": source, "threshold": threshold, "reference_fitted_parameter_count": 1,
                "reference_prediction_calls": sum(r["reference"]["released_prediction_calls"] for r, _ in calibration),
                "decisions_before_threshold": [r for r,_ in calibration], "scoring_labels": [l for _,l in calibration]})
            # Calibration is saved before any evaluation fixture is generated.
            lo, hi = spec["evaluation_seeds_inclusive"]
            evaluated = list(pool.map(evaluate_case, [(s,h) for s in range(lo, hi+1) for h in (True, False)]))
    decisions, labels = map(list, zip(*evaluated))
    for row in decisions:
        row["reference"]["pair"] = classify(row["reference"], threshold)
    write(out / "results.json", {**identity, "source": source, "calibration_sha256": cal_hash,
                                "threshold": threshold, "summary": quantify(decisions, labels),
                                "decisions": decisions, "scoring_labels": labels, "failed_executions": []})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--replay", action="store_true", help="Run two complete independent processes and compare bytes")
    args = parser.parse_args()
    if not args.replay:
        execute(args.archive, args.output, args.workers)
        return
    with tempfile.TemporaryDirectory(prefix="eic-second-") as tmp:
        elapsed = []
        for target in (args.output, Path(tmp)):
            start = time.monotonic()
            subprocess.run([sys.executable, "-B", str(HERE / "runner.py"), str(args.archive),
                            str(target), "--workers", str(args.workers)], check=True)
            elapsed.append(round(time.monotonic() - start, 3))
        entries = {}
        for name in ("calibration.json", "results.json"):
            first = sha((args.output / name).read_bytes())
            second = sha((Path(tmp) / name).read_bytes())
            entries[name] = {"first_sha256": first, "second_sha256": second, "identical": first == second}
        write(args.output / "replay_receipt.json", {"separate_processes": 2, "workers_per_execution": args.workers,
              "wall_seconds": elapsed, "outputs": entries})
        if not all(record["identical"] for record in entries.values()):
            raise SystemExit("Independent deterministic replay mismatch")


if __name__ == "__main__":
    main()
