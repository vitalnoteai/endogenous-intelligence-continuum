"""Observe executed Python instruction positions in the registered resource-meter functions."""
import argparse
import dis
import gzip
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[1]
sys.path.insert(0, str(PHASE / "resource_accounting"))
import capture


def instrument(domain, module, invoke, snapshots, observed):
    target = module
    for part in capture.METERS[domain][0].split("."):
        target = getattr(target, part)
    code = target.__code__
    if Path(code.co_filename).resolve() != Path(module.__file__).resolve():
        raise ValueError("Instruction observer outside the authenticated kernel")
    instructions = {ins.offset: ins for ins in dis.get_instructions(code, adaptive=False)}
    monitor = sys.monitoring
    slot = 4
    hits = set()

    def instruction(current, offset):
        hits.add(offset)
        return monitor.DISABLE

    def finish(current, offset, result):
        frame = sys._getframe(1)
        if frame.f_code is not code:
            raise ValueError("Wrong frame at terminal observation")
        snapshots.append({key: capture.value_at(key, frame, result) for key in capture.METERS[domain][1]})
        sites = set()
        for ip in hits:
            ins = instructions[ip]
            pos = ins.positions
            if None not in pos:
                sites.add((pos.lineno, pos.col_offset, pos.end_lineno, pos.end_col_offset, ins.opname))
        observed.append(sorted(sites))
        hits.clear()
        # Each domain runs in its own worker. The second arm must see previously hit positions.
        monitor.restart_events()

    monitor.use_tool_id(slot, "resource-positions")
    try:
        monitor.register_callback(slot, monitor.events.INSTRUCTION, instruction)
        monitor.register_callback(slot, monitor.events.PY_RETURN, finish)
        monitor.set_local_events(slot, code, monitor.events.INSTRUCTION | monitor.events.PY_RETURN)
        return invoke()
    finally:
        monitor.set_local_events(slot, code, 0)
        monitor.register_callback(slot, monitor.events.INSTRUCTION, None)
        monitor.register_callback(slot, monitor.events.PY_RETURN, None)
        monitor.free_tool_id(slot)


def trace(bundle, domain, arm):
    sites = []
    reading_path = PHASE / "resource_accounting/readings" / (domain + ".json")
    reading = capture.read(reading_path)

    def watched(d, module, invoke, snapshots):
        return instrument(d, module, invoke, snapshots, sites)

    with patch.object(capture, "observe", watched):
        if domain in capture.run_native.P["cases"]:
            baseline = capture.read(PHASE / "models/observations" / (domain + ".json"))
            with tempfile.TemporaryDirectory() as scratch, ZipFile(bundle) as outer:
                archive = capture.run_native.DOMAINS[domain]["archive"]
                member, = [m for m in outer.namelist() if Path(m).name == archive]
                inner = Path(scratch) / "inner.zip"
                inner.write_bytes(outer.read(member))
                for prior in baseline["arms"]:
                    label = prior["arm"]
                    if arm != label:
                        continue
                    output = Path(scratch) / (label + ".json")
                    capture.arm(inner, domain, label, output)
                    actual = capture.read(output)
                    if (actual["metrics"] != prior["metrics"] or actual["common"] != prior["common_workload_sha256"]
                            or actual["snapshots"] != [reading[label]]):
                        raise ValueError(domain + " native scalar, input or meter mismatch")
        elif capture.capture_domain(bundle, domain) != reading:
            raise ValueError(domain + " native meter receipt mismatch")
    labels = ["reference", "probe"] if arm == "both" else [arm]
    if len(sites) != len(labels) or not all(sites):
        raise ValueError(f"{domain} expected {labels}, observed site counts {[len(s) for s in sites]}")
    return dict(zip(labels, sites, strict=True))


def run(bundle, worker=__file__):
    with bundle.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != capture.run_native.P["owner_archive_sha256"]:
            raise ValueError("Owner bundle mismatch")
    rows = []
    env = dict(os.environ, PYTHONHASHSEED="0", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    with tempfile.TemporaryDirectory() as scratch:
        for d in capture.METERS:
            path = PHASE / "resource_accounting/readings" / (d + ".json")
            row = {"domain": d, "kernel_sha256": capture.read(path)["kernel_sha256"],
                   "reading_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
            arms = ["reference", "probe"] if d in capture.run_native.P["cases"] else ["both"]
            for arm in arms:
                out = Path(scratch) / (d + arm + ".json")
                subprocess.run([sys.executable, "-B", worker, str(bundle), "--worker", d, arm, str(out)],
                               check=True, env=env, timeout=600)
                row.update(capture.read(out))
            rows.append(row)
            print(d, len(rows[-1]["reference"]), len(rows[-1]["probe"]), flush=True)
    return {"python": sys.version.split()[0], "domains": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--worker", nargs=3, help=argparse.SUPPRESS)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.worker:
        domain, arm, dest = args.worker
        capture.save_new(Path(dest), trace(args.archive.resolve(), domain, arm))
    else:
        record = run(args.archive.resolve())
        dest = HERE / "positions.json.gz"
        data = json.dumps(record, sort_keys=True, separators=(",", ":")).encode()
        if args.write:
            staged = dest.with_suffix(".tmp")
            staged.write_bytes(gzip.compress(data, mtime=0))
            staged.replace(dest)
        if data != gzip.decompress(dest.read_bytes()):
            raise ValueError("Instruction positions differ from the recorded replay")
