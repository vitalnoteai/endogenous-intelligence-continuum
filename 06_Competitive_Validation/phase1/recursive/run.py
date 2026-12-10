"""Execute the frozen incumbent search and exhaustive reference, entirely offline."""

import argparse
import copy
import hashlib
import itertools
import json
from pathlib import Path
import platform
import statistics
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
PUBLIC_PROTOCOL = HERE.parents[1] / "results/recursive/upgrade/protocol.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def extract_verified_sources(archive, target, protocol):
    if digest(archive.read_bytes()) != protocol["archive_sha256"]:
        raise ValueError("Owner archive does not match the frozen v1.2 release")
    registered = json.loads(PUBLIC_PROTOCOL.read_bytes())["source_sha256"]
    with ZipFile(archive) as source:
        for name, expected in registered.items():
            member = name.removeprefix("source/")
            output = target / member
            data = source.read(member)
            if digest(data) != expected:
                raise ValueError(f"Source hash mismatch at {member}")
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(data)
    return len(registered)


def run(src, protocol):
    sys.path.insert(0, str(src))
    import numpy
    import structural_inventor as native

    domain = protocol["domain"]
    base = native.BASE[domain]
    sel = protocol["selection"]
    if native.SPLITS[domain]["train"] != sel["train"] or native.SPLITS[domain]["gate"] != sel["gate"]:
        raise ValueError("Native split mismatch")

    def scored_cases(engine, arm, config):
        rows = []
        for seed, scenario in itertools.product(protocol["evaluation"]["seeds"], protocol["evaluation"]["scenarios"]):
            baseline = engine.measure(domain, base, scenario, seed)
            result = engine.measure(domain, config, scenario, seed)
            delta = native.Lab.delta(domain, baseline, result)
            rows.append({
                "arm": arm, "seed": seed, "scenario": scenario,
                "score": delta["score"], "risk": delta["risk"], "service": delta["service"],
                "valid": bool(delta["risk"] <= 1),
                "simulation_outputs": {k: result[k] for k in protocol["secondary"][:-1]},
            })
        return rows

    engine = native.StructuralInventor()
    boundary = {}
    for name in ["field_catalogue", "mutate"]:
        try:
            getattr(engine, name)("beam_sizing")
        except KeyError as exc:
            boundary[name] = {"result": "KeyError", "missing_key": exc.args[0]}
        else:
            raise ValueError(f"Unexpected previously unsupported domain acceptance via {name}")

    keys = list(protocol["grid"])
    grid_rows = []
    best = copy.deepcopy(base)
    best_score = 0.0
    for coords in itertools.product(*[protocol["grid"][k] for k in keys]):
        design = native.accounted_design(domain, dict(base, **dict(zip(keys, coords))))
        train = engine.score(domain, design, sel["train"], sel["train_seed"])
        gate = engine.score(domain, design, sel["gate"], sel["gate_seed"])
        value = min(train["score"], gate["score"])
        grid_rows.append({"coordinates": coords, "train": train, "gate": gate})
        if train["valid"] and gate["valid"] and value > best_score:
            best_score, best = value, design
    grid_search_sims = engine.nsim
    eval_engine = native.StructuralInventor()
    grid_holds = scored_cases(eval_engine, "exhaustive_grid", best)

    class LoggedInventor(native.StructuralInventor):
        def __init__(self, seed):
            super().__init__(seed)
            self.proposals = []
            self.scores = []

        def mutate(self, domain, parent=None, mode="random"):
            design, edits = super().mutate(domain, parent, mode)
            self.proposals.append({"hash": self.key(domain, design), "design": design, "edits": edits})
            return design, edits

        def score(self, domain, cfg, scenarios, seed):
            result = super().score(domain, cfg, scenarios, seed)
            self.scores.append({"hash": self.key(domain, cfg), "scenarios": scenarios, "seed": seed, "result": result})
            return result

    lineages = []
    for seed in protocol["incumbent_search_seeds"]:
        incumbent = LoggedInventor(seed)
        selected = incumbent.search_domain(domain, policy="learned", budget=protocol["proposals_per_search"])
        config = selected["winner"] or base
        lineages.append({
            "seed": seed, "selected": selected, "proposals": incumbent.proposals,
            "scored": incumbent.scores, "native_simulations_including_builtin_holdout": incumbent.nsim,
            "additional_holdout": scored_cases(eval_engine, seed, config),
        })
    contrasts = []
    for index, obs in enumerate(grid_holds):
        paired = [lineage["additional_holdout"][index]["score"] - obs["score"] for lineage in lineages]
        contrasts.append({"seed": obs["seed"], "scenario": obs["scenario"],
                          "differences_in_incumbent_seed_order": paired, "mean": statistics.mean(paired)})
    return {
        "release_source_count": 24, "numpy": numpy.__version__, "python": platform.python_version(),
        "offline_inventor_registry": sorted(native.BASE), "unseen_beam_sizing_probe": boundary,
        "reference_grid": {"search_simulations": grid_search_sims, "rows": grid_rows,
                           "selected_config": best, "selection_score": best_score, "additional_holdout": grid_holds},
        "incumbent_lineages": lineages,
        "additional_holdout_distinct_simulations_including_baseline": eval_engine.nsim,
        "contrasts": contrasts,
        "summary": {
            "incumbent_minus_grid_mean_native_score": statistics.mean(c["mean"] for c in contrasts),
            "incumbent_risk_failures_out_of_32": sum(not r["valid"] for l in lineages for r in l["additional_holdout"]),
            "grid_risk_failures_out_of_8": sum(not r["valid"] for r in grid_holds),
            "scope": protocol["scope"],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    seal = json.loads((HERE / "seal.json").read_bytes())
    for name, expected in seal["sha256"].items():
        if digest((HERE / name).read_bytes()) != expected:
            raise ValueError(f"Protocol or runner changed since freeze: {name}")
    protocol = json.loads((HERE / "protocol.json").read_bytes())
    if not __debug__:
        raise RuntimeError("The incumbent uses Python assertions. Run without -O.")
    with TemporaryDirectory() as tmp:
        target = Path(tmp)
        count = extract_verified_sources(args.archive, target, protocol)
        if count != 24:
            raise ValueError("Incomplete v1.2 source map")
        result = run(target / "src", protocol)
    result["inputs"] = {"archive_sha256": protocol["archive_sha256"],
                        "protocol_and_runner": seal["sha256"],
                        "historical_protocol_sha256": digest(PUBLIC_PROTOCOL.read_bytes())}
    json.dump(result, sys.stdout, indent=2, allow_nan=False)
    print()


if __name__ == "__main__":
    main()
