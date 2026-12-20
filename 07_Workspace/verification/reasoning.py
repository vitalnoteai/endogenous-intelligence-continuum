"""Regenerate the 30-domain audit in disposable project memory. No grading data enter the worker."""
import argparse
from collections import defaultdict
from contextlib import closing
import itertools
import json
import os
from pathlib import Path
import random
import sys
import tempfile
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from bridge.continuum.journal import Journal
from bridge.continuum.reasoning import engine, evidence, execution, induction
from bridge.kit.engine import digest, need

OUTPUT = Path(__file__).parent / "continuum" / "reasoning.json"


def independent_search(study, training, held, scenes):
    # Give the standalone search all discovery labels, without the lesson selection
    # or the library. Score once at the ordinary limit and once at twice that limit.
    data = evidence.packet(study, training, engine.BUDGET)
    encoded = [induction.structure(s) for s in data["structures"]]
    scores = {}
    for limit in (engine.BUDGET, 2 * engine.BUDGET):
        graphs = []
        for i in range(len(study.goals)):
            examples = [(encoded[j], induction.mask(start), induction.mask(answers[i]))
                        for j, start, answers in data["examples"]]
            graphs.append(induction.fit(examples, [], limit)["graph"])
        results = execution.evaluate(study, graphs, held, scenes)
        scores[str(limit)] = sum(r["matches"] for r in results)
    return scores


def scrambled(study, training, seed):
    # Shuffle only the labels, within equal-sized sets. Keep the original
    # discovery facts and apply the same coordinate augmentation afterwards.
    rng = random.Random(seed)
    by_width = defaultdict(list)
    for case in training:
        by_width[case.scene[0]].append(case.answers)
    for labels in by_width.values():
        rng.shuffle(labels)
    examples = [evidence.Example("", "", "", row.scene, row.start, by_width[row.scene[0]].pop(), {})
                for row in training]
    proposals = engine.search(evidence.packet(study, examples, engine.BUDGET))
    return all(p[p["preferred"]]["exact"] for p in proposals)


def exchangeable(studies, report):
    matches = 0
    for name, study in studies.items():
        reversed_scenes = {}
        for row in study.rows:
            n, facts, edges = row.scene
            if id(row.scene) not in reversed_scenes:
                raw = [n, [[n - i - 1 for i in field] for field in facts],
                       [[[n - i - 1, n - j - 1] for i, j in reversed(links)] for links in edges]]
                reversed_scenes[id(row.scene)] = execution.Scene(raw)
            scene = reversed_scenes[id(row.scene)]
            fold = report["folds"][report["split"][row.group]]
            for graph, expected in zip(fold["code"][name], row.answers, strict=True):
                values = scene.run(graph, [n - i - 1 for i in row.start])
                matches += {n - i - 1 for i in values} == set(expected)
    return matches


def new_comparisons(report):
    """Independent sign convention for a finite synthetic challenge, after sealing."""
    matches = total = 0
    states = list(itertools.product((-1, 0, 1), ("higher", "lower")))
    for size in range(1, 5):
        for settings in itertools.product(states, repeat=size):
            measures = [dict(reference=0, probe=change, direction=goal) for change, goal in settings]
            scene = execution.Scene(evidence.measured(measures))
            utility = [change if goal == "higher" else -change for change, goal in settings]
            expected = [{i for i, v in enumerate(utility) if v == sign} for sign in (1, -1, 0)]
            expected.append(set(range(size)) if min(utility) < 0 < max(utility) else set())
            total += 1
            matches += all([scene.run(g, []) for g in f["code"]["outcomes"]] == expected for f in report["folds"])
    return dict(panels=total, all_folds_correct=matches)


def audit():
    with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, EIC_STATE_DIR=tmp):
        with closing(Journal("audit")) as journal:
            result, recalled = engine.study_project(journal, "")
            need(not recalled, "Expected a new run.")
            events = journal.explain(result["run"])["events"]
    before = [event["seq"] for event in events if event["kind"] == "sealed"]
    after = [event["seq"] for event in events if event["kind"] == "checked"]
    need(len(before) == len(after) == 4 and max(before) < min(after), "Invalid sealing order.")
    studies, catalog, sources = evidence.receipts()
    split = result["split"]
    controls = defaultdict(int)
    shuffled_passes, fold_records = 0, []
    for fold in result["folds"]:
        index = fold["number"] - 1
        experiments = {}
        for name, study in studies.items():
            train = [r for r in study.rows if split[r.group] != index]
            held = [r for r in study.rows if split[r.group] == index]
            need(not set(r.group for r in train).intersection(r.group for r in held), "Shared graph.")
            scenes = {}
            for row in held:
                if id(row.scene) not in scenes:
                    scenes[id(row.scene)] = execution.Scene(row.scene)
            for limit, matches in independent_search(study, train, held, scenes).items():
                controls[limit] += matches
            if name == "outcomes":
                shuffled_passes += scrambled(study, train, 71 + index)
            goals = []
            for m in fold["tests"][name]:
                selected = m[m["preferred"]]
                goals.append(dict(goal=m["goal"], order=m["order"], method=selected["expression"],
                                  initial=m["initial"]["matches"], final=m["selected"]["matches"],
                                  total=m["selected"]["n"], without_reuse=m["cold_test"]["matches"],
                                  search=m["preferred"], visits=selected["visits"]))
            experiments[name] = dict(goals=goals, rounds=[
                {k: step[k] for k in ("examples", "tested", "misses", "visits", "input_hash")}
                for step in fold["rounds"][name]])
        fold_records.append(dict(fold=index + 1, experiments=experiments, graph_hash=fold["hash"]))
    return dict(schema=1, sources_hash=digest(sources), engine_hash=result["version"],
                kernels=len(split), domains=len(catalog), meters=sum(c["meters"] for c in catalog.values()),
                state=result["state"], score=result["score"], relabeled_matches=exchangeable(studies, result),
                shuffled_outcomes=dict(exact_development_fits=shuffled_passes, attempts=len(fold_records)),
                full_development_without_reuse=controls, synthetic_comparisons=new_comparisons(result),
                domain_checks=result["domains"], folds=fold_records)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Replace the recorded audit after review")
    args = parser.parse_args()
    report = audit()
    text = json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    if args.write:
        OUTPUT.write_text(text, encoding="utf-8", newline="\n")
    else:
        need(OUTPUT.read_bytes() == text.encode(), "Audit differs from the recorded evidence.")
    print(json.dumps({k: v for k, v in report.items() if k not in ("folds", "domain_checks")}, indent=2))
