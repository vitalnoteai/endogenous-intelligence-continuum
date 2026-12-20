"""Recompute and verify the official Sayers outlet on a disposable Windows installation."""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import statistics
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
SPEC = json.loads((HERE / "protocol.json").read_text())
PACKAGE = "HEC-ResSim-4.1.2/"
EXAMPLES = PACKAGE + "Examples/ExampleWatersheds.zip"
WATERSHED = "BaldEagle_v4.1.2/"
EVENT = WATERSHED + "rss/1993_Nov_Event"


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def replay(archive, work):
    if os.name != "nt" or digest(archive) != SPEC["release_sha256"]:
        raise ValueError("Expected the pinned Windows x86-64 release")
    with ZipFile(archive) as release:
        for name in release.namelist():
            if name.startswith(tuple(PACKAGE + part for part in ("jar/", "lib/", "config/", "java/"))) or name == PACKAGE + "HEC-ResSim.config":
                release.extract(name, work)
        raw = release.read(EXAMPLES)
    with ZipFile(io.BytesIO(raw)) as models:
        for name in models.namelist():
            if name.startswith(WATERSHED):
                models.extract(name, work)
    p = work / PACKAGE
    event = work / EVENT
    dss = event / "simulation.dss"
    original_hash = digest(dss)
    profile = work / "profile"
    profile.mkdir()
    env = os.environ.copy()
    for name in ("TEMP", "TMP", "APPDATA", "LOCALAPPDATA"):
        env[name] = str(profile)
    env["PATH"] = str(p / "lib") + os.pathsep + env["PATH"]
    vm = ["-Djava.awt.headless=true", "-Duser.home=" + str(profile), "-Djava.io.tmpdir=" + str(profile)]
    paths = []
    for line in (p / "HEC-ResSim.config").read_text().splitlines():
        if line.startswith("vmparam "):
            arg = line[8:].strip().replace("$APPDATA", str(profile)).replace("$TMP", str(profile))
            vm.append("-Xmx512m" if arg == "-mx4000M" else arg)
        if line.startswith("addjars "):
            paths.append(str(p / line[8:].strip() / "*"))
    java = [str(p / "java/bin/java.exe"), *vm, "-cp", os.pathsep.join(paths)]
    steps = []

    def execute(label, entry, *args):
        child = subprocess.run([*java, str(HERE / entry), *map(str, args)], cwd=p, env=env,
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        log = child.stdout.decode(errors="replace").replace(str(work), "$WORK").replace(work.as_posix(), "$WORK")
        markers = ("BASE_RSS_LOAD", "WORKSPACE_READ", "RUN_READ", "ALTERNATIVE_READ", "NETWORK_READ",
                   "MANAGER_COUNT", "Computing Regulated Flow", "Saving output", "COMPUTE_STATUS", "Exception in thread", "ERROR ")
        steps.append({"step": label, "process_exit": child.returncode,
                      "raw_log_sha256": hashlib.sha256(child.stdout).hexdigest(),
                      "engine_diagnostics": [line[line.index(mark):] for line in log.splitlines()
                                             for mark in markers if mark in line]})
        if child.returncode:
            raise RuntimeError(str(steps[-1]))
        return log

    def records(label, action):
        file = work / (label + ".tsv")
        execute(label, "OutletRecords.java", action, dss, file)
        count = None
        points = {}
        for line in file.read_text().splitlines():
            key, value, *rest = line.split("\t")
            if key == "RECORD_COUNT":
                count = int(value)
            elif key == "POINT":
                minute = int(value)
                if minute in points:
                    raise ValueError("Duplicate timestamp")
                points[minute] = float.fromhex(rest[0])
            elif key == "ERASE_STATUS":
                steps[-1]["dss_erase_status"] = int(value)
        steps[-1].update(dss_block_count=count, observations=len(points))
        return count, points

    blocks, original = records("original_published_outlet", "read")
    if (blocks, len(original)) != (2, SPEC["expected_observations"]):
        raise ValueError("Original DSS sample differs from protocol")
    records("erase_outlet", "erase")
    if records("independent_absence_check", "read") != (0, {}):
        raise ValueError("Archived outlet is still present before compute")
    empty_hash = digest(dss)
    log = execute("compute_original_alternative", "WatershedReplay.java", event)
    if "COMPUTE_STATUS 0" not in log:
        raise ValueError("Engine did not report a successful solve")
    blocks, fresh = records("independent_fresh_outlet", "read")
    minutes = sorted(original)
    if blocks != 2 or set(fresh) != set(minutes) or any(b - a != 60 for a, b in zip(minutes, minutes[1:])):
        raise ValueError("Fresh hourly time grid differs")
    differences = [abs(original[t] - fresh[t]) for t in minutes]
    return {"protocol": SPEC["id"], "archive_sha256": SPEC["release_sha256"],
            "examples_sha256": hashlib.sha256(raw).hexdigest(), "source_files_sha256": {
                filename: digest(HERE / filename) for filename in ("WatershedReplay.java", "OutletRecords.java", "protocol.json", "replay.py")},
            "original_dss_sha256": original_hash, "depleted_dss_sha256": empty_hash, "regenerated_dss_sha256": digest(dss),
            "steps": steps, "timestamps_matched": len(minutes), "binary_equal_flow_values": differences.count(0),
            "max_absolute_error_cfs": max(differences), "mean_absolute_error_cfs": statistics.mean(differences),
            "original_min_mean_max_cfs": [min(original.values()), statistics.mean(original.values()), max(original.values())],
            "fresh_min_mean_max_cfs": [min(fresh.values()), statistics.mean(fresh.values()), max(fresh.values())],
            "columns": ["HEC_minute", "archived_flow_cfs", "fresh_flow_cfs"],
            "points": [[t, original[t], fresh[t]] for t in minutes],
            "paid_compute": False, "native_D05_paired": False, "superiority": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--scratch", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory(dir=args.scratch) as scratch:
        receipt = replay(args.release, Path(scratch).resolve())
    args.receipt.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
