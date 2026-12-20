"""Witness dynamic call targets and the concrete extraction path at each native return."""
import argparse
from collections import Counter
import dis
import gzip
import hashlib
import json
from pathlib import Path
import sys
from types import FunctionType, MethodType
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "runtime"))
import run
from run import capture


def type_name(value):
    cls = type(value)
    return cls.__module__ + "." + cls.__qualname__


def path_witness(token, frame, result):
    prefix, sep, name = token.partition(":")
    parts = (name if sep else token).split(".")
    first = parts.pop(0)
    if first == "out":
        value = result
        basis = "return"
        if isinstance(result, tuple):
            value = result[0]
            basis = "return[0]"
    elif first == "global":
        value = frame.f_globals
        basis = "module"
    elif first in frame.f_locals:
        value = frame.f_locals[first]
        basis = "frame"
    else:
        value = frame.f_globals[first]
        basis = "module_name"
    path = [type_name(value)]
    for component in parts:
        if isinstance(value, dict):
            value = value[component]
            access = "key"
        else:
            value = getattr(value, component)
            access = "attribute"
        path.append([access, component, type_name(value)])
    record = {"basis": basis, "path": path}
    if sep:
        record["cardinality"] = len(value)
        if prefix == "sum":
            record["summands"] = [capture.scalar(x) for x in value]
        elif prefix != "len":
            raise ValueError("Unknown terminal reducer")
    return record


def identity(fn, kernel):
    if isinstance(fn, MethodType):
        fn = fn.__func__
    module = getattr(fn, "__module__", None)
    owner = getattr(fn, "__objclass__", None)
    if module is None and owner is not None:
        module = getattr(owner, "__module__", None)
    label = getattr(fn, "__qualname__", None)
    if not label:
        return "instance:" + type_name(fn)
    if isinstance(fn, FunctionType) and fn.__code__.co_filename == kernel:
        return f"kernel:{label}@{fn.__code__.co_firstlineno}"
    if module:
        return f"{module}:{label}"
    receiver = getattr(fn, "__self__", None)
    return (type_name(receiver) if receiver is not None else type_name(fn)) + ":" + label


def monitor(domain, module, invoke, snapshots, observed):
    target, meters = capture.METERS[domain]
    obj = module
    for part in target.split("."):
        obj = getattr(obj, part)
    code = obj.__code__
    if Path(code.co_filename).resolve() != Path(module.__file__).resolve():
        raise ValueError("Unexpected resource monitor source")
    instructions = {i.offset: i for i in dis.get_instructions(code, adaptive=False)}
    calls = Counter()
    api = sys.monitoring
    slot = 4

    def call(current, offset, function, first_arg):
        calls[offset, identity(function, code.co_filename)] += 1

    def finish(current, offset, result):
        frame = sys._getframe(1)
        if frame.f_code is not code:
            raise ValueError("Wrong extraction frame")
        snapshots.append({key: capture.value_at(key, frame, result) for key in meters})
        witnessed = {key: path_witness(key, frame, result) for key in meters}
        sites = []
        for (ip, name), count in sorted(calls.items()):
            pos = instructions[ip].positions
            sites.append([ip, [pos.lineno, pos.col_offset, pos.end_lineno, pos.end_col_offset], name, count])
        observed.append({"meters": witnessed, "calls": sites, "return_type": type_name(result)})
        calls.clear()

    api.use_tool_id(slot, "resource-call-targets")
    try:
        api.register_callback(slot, api.events.CALL, call)
        api.register_callback(slot, api.events.PY_RETURN, finish)
        api.set_local_events(slot, code, api.events.CALL | api.events.PY_RETURN)
        return invoke()
    finally:
        api.set_local_events(slot, code, 0)
        api.register_callback(slot, api.events.CALL, None)
        api.register_callback(slot, api.events.PY_RETURN, None)
        api.free_tool_id(slot)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--worker", nargs=3, help=argparse.SUPPRESS)
    parser.add_argument("--capture", type=Path)
    args = parser.parse_args()
    if args.worker:
        domain, arm, output = args.worker
        with patch.object(run, "instrument", monitor):
            capture.save_new(Path(output), run.trace(args.archive.resolve(), domain, arm))
    else:
        record = run.run(args.archive.resolve(), worker=__file__)
        payload = json.dumps(record, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
        if args.capture:
            with args.capture.open("xb") as f:
                f.write(gzip.compress(payload, mtime=0))
        elif payload != gzip.decompress((HERE / "observations.json.gz").read_bytes()):
            raise ValueError("Observed target, call count or terminal extraction differs")
        print(hashlib.sha256(payload).hexdigest())
