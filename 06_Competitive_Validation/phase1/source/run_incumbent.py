"""Replay three incumbent domain panels from hash-verified owner-supplied sources."""

import argparse
import csv
import importlib.metadata
import io
import json
import os
import platform
import sys
import tempfile
import zipfile
from pathlib import Path

from audit_sources import HOSPITAL, HOSPITAL_MEMBER, REGISTRY, REPACK_HASH, digest, load_rows


SEEDS = (20261210, 20261211, 20261212)
FILES = {
    "D06": ["materials_engine.py", "data/uci_concrete_28d.csv"],
    "D07": ["hospital_ns/model.py", "hospital_ns/cdi.py", "hospital_ns/__init__.py",
            "results/BENCHMARK_RESULTS.json"],
    "D24": ["src/wastewater_engine.py", "results/chosen_specifications.csv"],
}


def stage(domain, path, temp):
    row = load_rows(REGISTRY)[domain]
    raw = path.read_bytes()
    envelope_hash = digest(raw)
    if domain == "D07" and path.name == HOSPITAL:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            raw = z.read(HOSPITAL_MEMBER)
    archive_hash = digest(raw)
    if archive_hash == row["archive_sha256"]:
        prefix = row["kernel"].removesuffix(FILES[domain][0])
    elif domain == "D24" and archive_hash == REPACK_HASH:
        prefix = "BCSO_UBSRL_Municipal_Wastewater_Executed_v1/primary_executed_engine/"
    else:
        raise ValueError(f"{domain}: unrecognized archive digest {archive_hash}")
    members = {}
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        for relative in FILES[domain]:
            name = prefix + relative
            if z.namelist().count(name) != 1:
                raise ValueError(f"Expected one copy of {name}")
            content = z.read(name)
            members[name] = digest(content)
            if relative == FILES[domain][0] and members[name] != row["kernel_sha256"]:
                raise ValueError(f"{domain}: registered kernel mismatch")
            local = temp / relative
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(content)
    return {"archive_sha256": archive_hash, "envelope_sha256": envelope_hash, "members_sha256": members}


def materials(temp):
    import materials_engine as engine

    data = engine.dataset()
    train, validation, test = engine.split_groups(data)
    model, name, candidates, margin = engine.fit_strength_models(data, train, validation)
    episodes = engine.comparative_trial(data, model, margin, test, episodes=120, seed=SEEDS[0])
    # Keep every episode, including abstentions. Python None represents missing numerical values.
    records = json.loads(episodes.to_json(orient="records", double_precision=15))
    return {"scope": "Grouped historical UCI recipe holdout, repeated decision pools; retrospective laboratory strengths and modeled cost/GWP.",
            "selection": name, "validation_mae_by_model": candidates, "margin_mpa": margin,
            "split_seed": 2031, "episode_seed": SEEDS[0],
            "train_validation_test_rows": [len(train), len(validation), len(test)]}, records


def hospital(temp):
    from hospital_ns.model import Design, environmental_sequence, simulate

    benchmark = json.loads((temp / "results/BENCHMARK_RESULTS.json").read_bytes())
    policies = benchmark["policies"]
    records = []
    for seed in SEEDS:
        for scenario in ["typical", "surge", "staffing", "compound"]:
            conditions = environmental_sequence(seed, 180, scenario)
            for policy, capabilities in policies.items():
                design = Design(frozenset(capabilities))
                records.append({"seed": seed, "scenario": scenario, "policy": policy,
                                "capability_budget": design.budget, **simulate(design, conditions)})
    return {"scope": "Aggregate synthetic digital twin. The source assigns the same chosen capabilities to its matched conventional label.",
            "seeds": SEEDS, "shifts": 180, "hours_per_shift": 8, "source_policies": policies}, records


def wastewater(temp):
    import pandas as pd
    from src.wastewater_engine import Plant, simulate, summarize

    plants = [Plant(**row) for row in pd.read_csv(temp / "results/chosen_specifications.csv").to_dict("records")]
    rows = []
    for seed in SEEDS:
        for scenario in ["nominal", "compound", "second_hit", "load_ramp"]:
            for plant in plants:
                output = simulate(plant, scenario, seed, days=14)
                rows.append({"seed": seed, **summarize(output, plant)})
    return {"scope": "Uncalibrated wastewater process simulation. Both native reference plants and all five archived selected specifications.",
            "seeds": SEEDS, "days": 14}, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("domain", choices=sorted(FILES))
    parser.add_argument("archive", type=Path)
    parser.add_argument("output_directory", type=Path)
    args = parser.parse_args()
    packages = {"D06": ["numpy", "pandas", "scipy", "scikit-learn"],
                "D07": [], "D24": ["numpy", "pandas", "scipy"]}[args.domain]
    for setting in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[setting] = "1"
    with tempfile.TemporaryDirectory(prefix="eic-inc-") as directory:
        temp = Path(directory)
        source = stage(args.domain, args.archive.resolve(), temp)
        sys.path.insert(0, directory)
        try:
            method = {"D06": materials, "D07": hospital, "D24": wastewater}[args.domain]
            panel, records = method(temp)
        finally:
            sys.path.remove(directory)
    args.output_directory.mkdir(parents=True, exist_ok=True)
    row_path = args.output_directory / (args.domain + ".csv")
    with row_path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    receipt = {"domain_id": args.domain, "panel": panel, "source": source, "row_count": len(records),
               "csv_sha256": digest(row_path.read_bytes()), "python": platform.python_version(),
               "platform": platform.platform(), "packages": {k: importlib.metadata.version(k) for k in packages},
               "external_competitor_executed": False}
    target = args.output_directory / (args.domain + ".json")
    target.write_text(json.dumps(receipt, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
