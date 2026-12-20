"""Separate observable facts from reference judgments before partitioning."""
import csv
from dataclasses import dataclass
import gzip
import hashlib
import io
import json
import math

from ... import research
from ...kit.engine import digest, need


@dataclass
class Example:
    group: str
    domain: str
    key: str
    scene: list
    start: list
    answers: list
    detail: dict


@dataclass
class Study:
    fields: list
    relations: list
    goals: list
    rows: list
    mirror: tuple = ()

    @property
    def signature(self):
        return dict(fields=self.fields, relations=self.relations, goals=self.goals)


def measured(scene):
    """Only local order and preference are exposed. No cross-unit aggregation."""
    facts = [[] for _ in range(5)]
    for i, row in enumerate(scene):
        a, b = row["reference"], row["probe"]
        need(type(a) in (bool, int, float) and type(b) in (bool, int, float) and
             math.isfinite(a) and math.isfinite(b), "Missing or nonfinite measurement.")
        need(row["direction"] in ("higher", "lower"), "Missing objective direction.")
        index = 2 if math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12) else int(a > b)
        facts[index].append(i)
        facts[3 + int(row["direction"] == "lower")].append(i)
    return [len(scene), facts, []]


def receipts():
    """Verify the fixed research assets once per request and bind each native pair."""
    root = research.ROOT
    inventory = json.loads((root / "FILE_MANIFEST.json").read_bytes())
    hashes = {v["path"]: v["sha256"] for v in inventory["files"]}
    sources = {}

    def read(path, expected=None):
        target = (root / path).resolve()
        need(target.is_relative_to(root) and path in hashes, "Unregistered research file.")
        content = target.read_bytes()
        found = hashlib.sha256(content).hexdigest()
        need(found == hashes[path] and (expected is None or expected == found), f"Source changed: {path}")
        sources[path] = found
        return content

    phase = research.PHASE + "/"
    atlas = {r["domain_id"]: r["domain"] for r in
             csv.DictReader(io.StringIO(read(research.ATLAS).decode("utf-8-sig")))}
    checkpoint = json.loads(read(phase + "checkpoint.json"))
    graph = json.loads(gzip.decompress(read(phase + "resource_dependencies/dependencies.json.gz")))
    kernels = {d: k for k in graph["kernels"] for d in k["domains"]}
    domains = {d["domain"]: d for d in checkpoint["domains"]}
    need(len(atlas) == len(domains) == 30 and set(atlas) == set(domains) == set(kernels)
         and graph["owner_bundle_sha256"] == checkpoint["bundle_sha256"], "Incomplete domain panel.")
    vocabulary = sorted({node[1] for k in graph["kernels"] for node in k["nodes"]})
    edges = sorted({kind for k in graph["kernels"] for node in k["nodes"] for _, kind in node[5]})
    indices = {v: i for i, v in enumerate(vocabulary)}
    scenes, meters, pairs, catalog = {}, [], [], {}
    for d, name in atlas.items():
        meta, k = domains[d], kernels[d]
        group = k["kernel_sha256"]
        pair_path = phase + meta["native_case_receipt"]
        meter_path = phase + f"resource_accounting/readings/{d}.json"
        pair = json.loads(read(pair_path, meta["native_case_receipt_sha256"]))
        measurement = json.loads(read(meter_path, graph["domains"][d]["reading_sha256"]))
        need(pair["domain"] == measurement["domain"] == d and
             pair.get("kernel_sha256", pair.get("source_kernel_sha256")) == group ==
             meta["kernel_sha256"] == measurement["kernel_sha256"] == graph["domains"][d]["kernel_sha256"]
             and k["archive_sha256"] == meta["archive_sha256"], "Inconsistent native identities.")
        if "arms" in pair:
            arms = {arm["arm"]: arm["metrics"] for arm in pair["arms"]}
            before, after = arms["reference"], arms["probe"]
        else:
            before, after = pair["reference"], pair["contrast"]
        diagnostic = meta["mechanism_diagnostic"]
        measures, labels = [], []
        for obs in diagnostic["directionally_interpreted_observations"]:
            label = obs["endpoint"]
            need(before[label] == obs["reference"] and after[label] == obs["probe"], "Stale pair.")
            measures.append(dict(endpoint=label, reference=before[label], probe=after[label],
                                 direction=obs["direction"]))
            labels.append(obs["observed_direction"])
        need(measures and set(labels) <= {"favorable", "adverse", "unchanged"}, "Invalid comparison.")
        expected = [[i for i, label in enumerate(labels) if label == key]
                    for key in ("favorable", "adverse", "unchanged")]
        expected.append(list(range(len(labels))) if diagnostic["opposing_directions_in_this_pair"] else [])
        pairs.append(Example(group, d, d, measured(measures), [], expected, dict(measures=measures)))
        nodes = k["nodes"]
        if group not in scenes:
            facts = [[] for _ in vocabulary]
            links = [[] for _ in edges]
            for i, node in enumerate(nodes):
                facts[indices[node[1]]].append(i)
                for j, kind in node[5]:
                    need(0 <= j < len(nodes), "Dangling evidence link.")
                    links[edges.index(kind)].append([i, j])
            scenes[group] = [len(nodes), facts, links]
        need(set(measurement["reference"]) == set(measurement["probe"]) ==
             set(measurement["units"]) == set(k["meters"]), "Missing resource reading.")
        for key, meter in k["meters"].items():
            answers = [meter[t] for t in ("closure", "first_native_reads", "first_native_definitions")]
            detail = dict(unit=measurement["units"][key], reference=measurement["reference"][key],
                          probe=measurement["probe"][key], nodes=nodes)
            meters.append(Example(group, d, key, scenes[group], meter["terminals"], answers, detail))
        catalog[d] = dict(name=name, kernel=group, pair=pair_path, reading=meter_path,
                          meters=len(k["meters"]), measures=len(labels))
    outcomes = Study(["rose", "fell", "stable", "prefer higher", "prefer lower"], [],
                     ["gains", "losses", "ties", "tradeoff"], pairs,
                     # Reversing the coordinate axis changes both order and preference.
                     # This is an explicit invariance prior for signed measurements.
                     (1, 0, 2, 4, 3))
    lineage = Study(vocabulary, edges, ["dependencies", "first reads", "first definitions"], meters)
    return {"outcomes": outcomes, "lineage": lineage}, catalog, sources


def packet(study, selected, budget, library=()):
    """Build a compact worker message. Symbol names and held groups stay here."""
    structures, indices, examples = [], {}, []
    for row in selected:
        key = id(row.scene)
        if key not in indices:
            indices[key] = len(structures)
            structures.append(row.scene)
        examples.append([indices[key], row.start, row.answers])
        if study.mirror:
            n, sets, edges = row.scene
            examples.append([len(structures), row.start, row.answers])
            structures.append([n, [sets[i] for i in study.mirror], edges])
    return dict(structures=structures, examples=examples, budget=budget, library=library)


def folds(catalog):
    # Group all aliases, especially D02–D04, before assigning any role.
    groups = sorted({r["kernel"] for r in catalog.values()}, key=digest)
    return {g: i % 4 for i, g in enumerate(groups)}
