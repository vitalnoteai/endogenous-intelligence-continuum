"""Operator home: state, locking, hash-chained audit log and approver signatures."""
import getpass
import hashlib
import hmac
import json
import os
import platform
import secrets
import sys
import time
from contextlib import contextmanager
from pathlib import Path

from . import PLATFORM_VERSION


class OperatorError(RuntimeError):
    """An operation was refused. The message says why and what to do."""


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), default=int).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def root():
    return Path(os.environ.get("EIC_HOME", Path.home() / ".eic")).resolve()


def operator():
    return os.environ.get("EIC_OPERATOR") or getpass.getuser()


def atomic_write(path, data):
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp-" + secrets.token_hex(4))
    with open(tmp, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode())
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, obj):
    atomic_write(path, json.dumps(obj, indent=2, sort_keys=True, default=int) + "\n")


def require_init():
    if not (root() / "state.json").exists():
        raise OperatorError(f"No EIC installation at {root()}. Run: eic init")


def state():
    require_init()
    return read_json(root() / "state.json")


def save_state(st):
    write_json(root() / "state.json", st)


@contextmanager
def lock():
    path = root() / "lock"
    for _ in range(300):
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, str(os.getpid()).encode())
            os.close(fd)
            break
        except FileExistsError:
            try:
                pid = int(path.read_text() or 0)
            except (OSError, ValueError):
                pid = 0
            if pid and not _alive(pid):
                path.unlink(missing_ok=True)  # holder died: stale lock
                continue
            time.sleep(0.1)
    else:
        raise OperatorError("Another eic command holds the lock. Wait, or see INCIDENTS.md (stuck lock).")
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def _alive(pid):
    if pid == os.getpid():
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except (PermissionError, OSError):
        return True
    return True


def versions(st=None):
    st = st or (read_json(root() / "state.json") if (root() / "state.json").exists() else {})
    active = st.get("active")
    rt = st.get("runtimes", {}).get(active, {}) if active else {}
    return dict(platform=PLATFORM_VERSION, runtime=active, runtime_digest=rt.get("digest"),
                policy_digest=rt.get("policy_digest"), operator=operator(),
                python=sys.version.split()[0], system=f"{platform.system()} {platform.machine()}")


def audit(action, **details):
    path = root() / "audit.jsonl"
    prev = "0" * 64
    seq = 0
    if path.exists():
        lines = path.read_text(encoding="utf-8").splitlines()
        if lines:
            last = json.loads(lines[-1])
            prev, seq = last["hash"], last["seq"] + 1
    entry = dict(seq=seq, time=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), action=action,
                 versions=versions(), details=details, prev=prev)
    entry["hash"] = sha(canon(entry))
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, sort_keys=True, default=int) + "\n")
        f.flush()
        os.fsync(f.fileno())
    return entry


def verify_audit():
    path = root() / "audit.jsonl"
    prev, n = "0" * 64, 0
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines()):
        e = json.loads(line)
        h = e.pop("hash")
        if e["seq"] != i or e["prev"] != prev or sha(canon(e)) != h:
            raise OperatorError(f"Audit log broken at entry {i}. See INCIDENTS.md (audit chain).")
        prev, n = h, i + 1
    return n, prev


def key_path():
    return root() / "keys" / "approver.key"


def signature(key_file, *fields):
    key = Path(key_file).read_bytes().strip()
    return hmac.new(key, ":".join(map(str, fields)).encode(), "sha256").hexdigest()


def check_signature(key_file, *fields):
    """The presented key must produce the same signature as the installation's approver key."""
    try:
        given = signature(key_file, *fields)
    except OSError as exc:
        raise OperatorError(f"Cannot read approver key: {exc}") from None
    if not hmac.compare_digest(given, signature(key_path(), *fields)):
        raise OperatorError("Approver key rejected. Promotion and unfreeze need the installation's approver key.")
    return given
