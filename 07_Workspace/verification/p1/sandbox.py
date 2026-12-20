"""Locked Docker invocation for a registered pilot or fixed qualification controls."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys
from tempfile import TemporaryDirectory
import time

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
sys.path.insert(0, str(WORK))
import pilot_contract as contract

IMAGE = "python@sha256:5e59aae31ff0e87511226be8e2b94d78c58f05216efda3b07dbbed938ec8583b"
CANDIDATE = WORK / "bridge" / "continuum" / "pilots" / "worker.py"
JUDGE = WORK / "verification" / "pilots" / "judge.py"
SUPERVISOR = HERE / "supervisor.py"
CHILD = HERE / "child.py"
CONTRACT = WORK / "pilot_contract.py"
PROBLEMS = CANDIDATE.with_name("problems.py")
require = contract.require


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(data):
    return sha(encode(data))


def invoke(action, request=None, *, fixture=None):
    require(action in {"train", "apply", "grade", "crash", "timeout", "oversize", "isolation", "positive"},
            "Unknown process.")
    name = "eic-p1-"+secrets.token_hex(12)
    frame = dict(action=action)
    if action in {"train", "apply", "grade"}:
        frame.update(request=request, contract=CONTRACT.read_text(encoding="utf-8"))
        if action == "grade":
            frame["judge"] = JUDGE.read_text(encoding="utf-8")
        else:
            frame["worker"] = CANDIDATE.read_text(encoding="utf-8")
    raw = encode(frame)
    require(len(raw) <= 4_000_000, "Oversized input.")
    start = time.monotonic()
    command = ["docker", "run", "-i", "--rm", "--name", name, "--pull=never", "--network=none",
               "--read-only", "--user=65534:65534", "--cap-drop=ALL", "--security-opt=no-new-privileges",
               "--ipc=none", "--pids-limit=8", "--cpus=1", "--memory=128m", "--memory-swap=128m",
               "--tmpfs=/tmp:rw,size=6m,noexec,nosuid,nodev,mode=1777", "--log-driver=none"]
    if action == "positive":
        require(fixture is not None, "Missing referee fixture.")
        command.extend(["--mount", "type=bind,src="+str(fixture.resolve())+",dst=/exam,readonly"])
    timeout = ".12" if action == "timeout" else "20"
    command.extend(["--entrypoint=python", IMAGE, "-ISB", "-c", SUPERVISOR.read_text(encoding="utf-8"),
                    CHILD.read_text(encoding="utf-8"), timeout])
    try:
        p = subprocess.run(command, input=raw, capture_output=True, timeout=45,
                           env=dict(os.environ, P1_TEST_SENTINEL="do-not-forward"),
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired as e:
        subprocess.run(["docker", "kill", name], timeout=10, capture_output=True)
        raise ValueError("Container wall limit. Attempt held.") from e
    if p.returncode:
        raise ValueError("Container unavailable or supervisor stopped. No local fallback. " +
                         p.stderr.decode(errors="replace")[:240])
    record = contract.loads(p.stdout)
    meter = record["meter"]
    meter.update(action=action, input_bytes=len(raw), response_bytes=len(p.stdout), wire=sha(raw),
                 host_us=round((time.monotonic()-start)*1e6))
    require(meter["memory_limit"] == 134217728 and meter["pids_limit"] == 8 and meter["uid"] == 65534
            and meter["cpu_max"] == "100000 100000", "Incorrect enforcement limits.")
    if meter["status"] == "ok":
        require(meter["wall_us"] <= 20_000_000 and meter["user_us"] + meter["system_us"] <= 10_000_000
                and meter["child_bytes"] <= 4_000_000 and meter["returncode"] == 0, "Resource overrun.")
    return record


def controls():
    receipts = []
    with TemporaryDirectory() as folder:
        target = Path(folder)
        token = secrets.token_hex(32)
        (target / "unreleased").write_text(token, encoding="ascii")
        (target / "repository").write_text("synthetic repository marker", encoding="ascii")
        for action in ("positive", "isolation", "crash", "timeout", "oversize"):
            r = invoke(action, fixture=target)
            meter = r["meter"]
            expected = "ok" if action in ("positive", "isolation") else action
            require(meter["status"] == expected, "Failed control "+action)
            if action == "positive":
                require(r["data"] == token, "Referee did not see its fixture.")
                meter["referee_read"] = True
            if action == "isolation":
                expected = {"secret_denied", "credential_denied", "socket_denied", "network_denied",
                            "loopback_only", "root_locked", "grader_absent", "repository_denied"}
                require(r["data"] == dict.fromkeys(expected, True), "Isolation control failed.")
                meter["controls"] = r["data"]
            receipts.append(meter)
    return receipts


if __name__ == "__main__":
    print(json.dumps(controls(), indent=2))
