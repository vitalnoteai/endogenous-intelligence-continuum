"""Runtime bundles: install, fingerprint, verify and run one job in an isolated worker."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from .home import OperatorError, canon, read_json, root, sha

BUNDLED = Path(__file__).resolve().parent / "bundled"
WORKER = Path(__file__).resolve().parent / "worker.py"


def files(folder):
    folder = Path(folder)
    return sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts)


def fingerprint(folder):
    folder = Path(folder)
    manifest = {p.relative_to(folder).as_posix(): sha(p.read_bytes()) for p in files(folder)}
    meta = read_json(folder / "runtime.json")
    return dict(digest=sha(canon(manifest)), policy_digest=sha(canon(meta["policy"])),
                engine=meta["engine"], label=meta.get("label", ""), files=len(manifest))


def check_bundle(folder):
    folder = Path(folder)
    if not (folder / "runtime.json").is_file() or not (folder / "finite" / "__init__.py").is_file():
        raise OperatorError(f"{folder} is not a runtime bundle (needs runtime.json and finite/).")
    meta = read_json(folder / "runtime.json")
    if not isinstance(meta.get("policy"), list) or ":" not in str(meta.get("engine", "")):
        raise OperatorError("runtime.json needs 'engine' (module:Class) and 'policy'.")


def install(source, rid, st):
    if not rid.replace("-", "").replace("_", "").isalnum():
        raise OperatorError("Runtime ids use letters, digits, '-' and '_'.")
    if rid in st["runtimes"]:
        raise OperatorError(f"Runtime id {rid} already exists. Versions are never overwritten.")
    check_bundle(source)
    target = root() / "runtimes" / rid
    shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
    info = fingerprint(target)
    st["runtimes"][rid] = dict(info, status="candidate", source=str(Path(source).resolve()))
    return info


def verify(rid, st):
    if rid not in st["runtimes"]:
        raise OperatorError(f"Unknown runtime {rid}.")
    now = fingerprint(root() / "runtimes" / rid)
    if now["digest"] != st["runtimes"][rid]["digest"]:
        raise OperatorError(f"Runtime {rid} changed on disk since install. See INCIDENTS.md (tampered runtime).")
    return now


def run_job(rid, project, change=None, timeout=600, selftest_network=False):
    folder = root() / "runtimes" / rid
    env = {k: os.environ[k] for k in ("PATH", "SYSTEMROOT", "TEMP", "TMP") if k in os.environ}
    job = dict(project=project, change=change, cpu_seconds=timeout, selftest_network=selftest_network)
    try:
        p = subprocess.run([sys.executable, "-I", str(WORKER), str(folder)], input=json.dumps(job),
                           capture_output=True, text=True, timeout=timeout + 30, env=env, cwd=str(folder))
    except subprocess.TimeoutExpired:
        return dict(status="declined", reason=f"timeout after {timeout} s")
    if p.returncode != 0 or not p.stdout.strip():
        return dict(status="declined", reason=f"worker exit {p.returncode}: {p.stderr.strip()[-300:]}")
    return json.loads(p.stdout.strip().splitlines()[-1])
