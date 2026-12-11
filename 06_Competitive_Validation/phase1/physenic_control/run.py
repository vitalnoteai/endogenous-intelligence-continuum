"""Replay the published severe controller comparison using an owner-supplied ZIP."""

import argparse
import hashlib
import io
import itertools
import json
from pathlib import Path, PurePosixPath
import platform
import subprocess
import sys
import tempfile
import time
import zipfile


HERE = Path(__file__).resolve().parent
REFERENCE = HERE.parents[2] / "03_Data" / "EIC" / "unified_comparison.json"
SOURCE_SHA256 = "f6677cdbe9b520a5828c759f2d3e72ca09763085e74ded238b2ecc052b849be6"
REFERENCE_SHA256 = "d3d8d5f8c115fd6ae9c705f04406a3580316c57f3b083d514a9e903d07829fcd"
SEEDS = [1024, 31415, 20261112]
ARMS = ["integrated", "recursive_global", "reactive", "current_only", "observation_only"]
ID = {"profile", "mode", "seed"}
LAUNCH = (
    "import pathlib,runpy,sys;sys.path.insert(0,str(pathlib.Path.cwd()));"
    "runpy.run_module('examples.compare_unified',run_name='__main__',alter_sys=True)"
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_bytes(path):
    data = path.read_bytes()
    if digest(data) == SOURCE_SHA256:
        return data
    with zipfile.ZipFile(io.BytesIO(data)) as package:
        members = [m for m in package.infolist()
                   if PurePosixPath(m.filename).name == "Physenic_EIC_v0_3.zip"]
        if len(members) != 1 or members[0].file_size > 1024 * 1024:
            raise ValueError("Expected the pinned source archive or its manuscript package")
        data = package.read(members[0])
    if digest(data) != SOURCE_SHA256:
        raise ValueError("Source archive SHA-256 mismatch")
    return data


def reject_nonfinite(value):
    raise ValueError(f"Non-finite number {value}")


def index_rows(document):
    rows = document["rows"]
    indexed = {(r["profile"], r["mode"], r["seed"]): r for r in rows}
    if len(indexed) != len(rows):
        raise ValueError("Duplicate trial identifiers")
    return indexed


def compare(reference, measured):
    expected_keys = set(itertools.product(["severe"], ARMS, SEEDS))
    expected = index_rows(reference)
    observed = index_rows(measured)
    if set(expected) != expected_keys:
        raise ValueError("Unexpected reference cohort")
    missing = sorted(expected_keys - set(observed))
    extra = sorted(set(observed) - expected_keys)
    fields = sorted(set(next(iter(expected.values()))) - ID)
    mismatches = []
    equal_by_field = dict.fromkeys(fields, 0)
    max_abs_by_field = dict.fromkeys(fields, 0)
    for key in sorted(expected_keys & set(observed)):
        old, new = expected[key], observed[key]
        for name in sorted(set(old) | set(new)):
            if name in ID:
                continue
            a, b = old.get(name), new.get(name)
            if name in fields and type(a) in (float, int) and type(b) in (float, int):
                max_abs_by_field[name] = max(max_abs_by_field[name], abs(a - b))
                if a == b and type(a) is type(b):
                    equal_by_field[name] += 1
                    continue
            mismatches.append(dict(profile=key[0], mode=key[1], seed=key[2],
                                   field=name, expected=a, observed=b))
    return {
        "expected_trials": len(expected_keys),
        "observed_trials": len(observed),
        "missing_trials": missing,
        "extra_trials": extra,
        "equal_trial_cells_by_field": equal_by_field,
        "max_abs_difference_by_field": max_abs_by_field,
        "unequal_trial_cells": mismatches,
        "summary_rows": len(measured.get("summary", [])),
        "summary_equal": reference["summary"] == measured.get("summary"),
        "full_document_equal": reference == measured,
        "exact_replay": reference == measured and not (missing or extra or mismatches),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    reference_data = REFERENCE.read_bytes()
    if digest(reference_data) != REFERENCE_SHA256:
        raise ValueError("Reference JSON SHA-256 mismatch")
    data = source_bytes(args.archive)
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="controller-replay-") as directory:
        scratch = Path(directory)
        with zipfile.ZipFile(io.BytesIO(data)) as package:
            # Only these exact archive bytes may reach extraction or execution.
            for member in package.infolist():
                path = PurePosixPath(member.filename)
                if path.parts[1:] == ("assets", "frozen_rc22.zip"):
                    package.extract(member, scratch)
                    continue
                if path.suffix != ".py" or len(path.parts) < 3:
                    continue
                if (path.parts[1] in {"ocrir", "vendor"}
                    or path.parts[1:] in {("examples", "compare_unified.py"),
                                          ("examples", "stress_growth.py"),
                                          ("examples", "__init__.py")}):
                    package.extract(member, scratch)
        roots = [p for p in scratch.iterdir() if (p / "examples" / "compare_unified.py").is_file()]
        if len(roots) != 1:
            raise ValueError("Expected one controller comparison entry point")
        raw_path = scratch / "fresh.json"
        command = [sys.executable, "-I", "-B", "-S", "-c", LAUNCH, "--profiles", "severe",
                   "--seeds", *map(str, SEEDS), "--ticks", "30", "--output", str(raw_path)]
        started = time.perf_counter()
        subprocess.run(command, cwd=roots[0], stdout=subprocess.DEVNULL, check=True)
        elapsed = time.perf_counter() - started
        raw = raw_path.read_bytes()
    reference = json.loads(reference_data, parse_constant=reject_nonfinite)
    observed = json.loads(raw, parse_constant=reject_nonfinite)
    result = compare(reference, observed)
    receipt = {
        "source_archive_sha256": digest(data),
        "public_reference_sha256": digest(reference_data),
        "native_output_sha256": digest(raw),
        "native_bytes_identical_to_reference": raw == reference_data,
        "native_lf_normalized_sha256": digest(raw.replace(b"\r\n", b"\n")),
        "python": platform.python_version(),
        "os": platform.system(),
        "wall_seconds": round(elapsed, 6),
        "configuration": observed["configuration"],
        "comparison": result,
    }
    # Preserve original native bytes even when host line endings differ.
    (args.output / "native.json").write_bytes(raw)
    (args.output / "receipt.json").write_bytes(
        (json.dumps(receipt, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    print(json.dumps({"equal_trial_cells": sum(result["equal_trial_cells_by_field"].values()),
                      "exact_replay": result["exact_replay"], "wall_seconds": receipt["wall_seconds"]}))
    return 0 if result["exact_replay"] else 1


if __name__ == "__main__":
    sys.exit(main())
