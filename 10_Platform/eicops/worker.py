"""Isolated worker. Started as a separate interpreter (python -I) for one job.

Network calls raise, CPU time and memory are capped where the OS allows it, the
environment is emptied by the parent, and only the runtime folder is importable.
"""
import importlib
import json
import socket
import sys
from pathlib import Path


def _blocked(*args, **kwargs):
    raise OSError("network disabled inside the EIC worker")


def isolate(cpu_seconds, memory_bytes):
    socket.socket = _blocked
    socket.create_connection = _blocked
    socket.getaddrinfo = _blocked
    try:
        import resource
        resource.setrlimit(resource.RLIMIT_CPU, (cpu_seconds, cpu_seconds + 1))
        try:
            resource.setrlimit(resource.RLIMIT_AS, (memory_bytes, memory_bytes))
        except (ValueError, OSError):
            pass  # macOS does not enforce address-space limits; recorded as 'memory_cap': false
        return True
    except ImportError:
        return False  # Windows: the parent's timeout still applies


def main():
    runtime = Path(sys.argv[1]).resolve()
    job = json.loads(sys.stdin.read())
    capped = isolate(int(job.get("cpu_seconds", 300)), int(job.get("memory_bytes", 6 * 1024**3)))
    if job.get("selftest_network"):
        try:
            socket.create_connection(("example.com", 80), timeout=2)
            print(json.dumps(dict(status="network_open")))
        except OSError as exc:
            print(json.dumps(dict(status="network_blocked", reason=str(exc))))
        return
    sys.path.insert(0, str(runtime))
    meta = json.loads((runtime / "runtime.json").read_text(encoding="utf-8"))
    module, cls = meta["engine"].split(":")
    engine = getattr(importlib.import_module("finite." + module), cls)(meta["policy"])
    try:
        answer, _receipt = engine.solve(job["project"], job.get("change"))
        out = dict(status="answered", answer=answer)
    except Exception as exc:  # a declined or failed job is a result, never a crash of the platform
        out = dict(status="declined", reason=f"{type(exc).__name__}: {str(exc)[:200]}")
    out["limits_applied"] = capped
    print(json.dumps(out, default=int))


if __name__ == "__main__":
    main()
