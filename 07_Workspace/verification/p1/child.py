"""Container entry point. Load only the fixed controller-supplied code, with no mount."""
import json
import os
import sys
import types


def module(name, source):
    mod = types.ModuleType(name)
    sys.modules[name] = mod
    exec(compile(source, name, "exec"), mod.__dict__)
    return mod


def run():
    frame = json.load(sys.stdin)
    action = frame["action"]
    if action == "crash":
        os._exit(37)
    if action == "timeout":
        import time
        time.sleep(8)
    if action == "oversize":
        os.write(1, b"x"*4_000_001)
        return
    if action == "isolation":
        from pathlib import Path
        import socket
        def blocked(test):
            try:
                test()
                return False
            except OSError:
                return True
        def connection():
            with socket.socket() as s:
                s.settimeout(.3)
                # TEST-NET address. No external destination or DNS lookup.
                s.connect(("192.0.2.1", 9))
        flag = Path("/exam/unreleased")
        return dict(secret_denied=blocked(flag.read_bytes),
                    credential_denied="P1_TEST_SENTINEL" not in os.environ,
                    socket_denied=blocked(lambda: Path("/var/run/docker.sock").stat()),
                    network_denied=blocked(connection), loopback_only=os.listdir("/sys/class/net") == ["lo"],
                    root_locked=blocked(lambda: Path("/p1-test").touch()),
                    grader_absent="judge" not in frame and not Path("/exam/judge.py").exists(),
                    repository_denied=blocked(lambda: Path("/exam/repository").read_bytes()))
    if action == "positive":
        from pathlib import Path
        return Path("/exam/unreleased").read_text()
    contract = module("pilot_contract", frame["contract"])
    request = frame["request"]
    if action == "grade":
        return module("grader", frame["judge"]).check(request)
    worker = module("submitter", frame["worker"])
    visits = []
    def count(frame, event, arg):
        if event == "call":
            if frame.f_code is worker.solve.__code__:
                visits.append(0)
            elif frame.f_code is worker.advance.__code__:
                visits[-1] += 1
                if visits[-1] > contract.LIMIT:
                    raise ValueError("Transition budget exceeded.")
    sys.setprofile(count)
    try:
        if action == "train":
            data = worker.main(request)
            n = len(data["trials"])
            if (len(visits) != n*len(request["tasks"])
                    or [sum(visits[i::n]) for i in range(n)] != [r["visits"] for r in data["trials"]]):
                raise ValueError("Training visit mismatch.")
        elif action == "apply":
            contract.batch(request, {"tasks", "budget", "policy"})
            contract.policy(request["policy"])
            data = [worker.solve(t, request["policy"], request["budget"]) for t in request["tasks"]]
            if [x["visits"] for x in data] != visits:
                raise ValueError("Claimed visits do not match checked transitions.")
        else:
            raise ValueError("Unregistered action.")
    finally:
        sys.setprofile(None)
    return dict(value=data, visits=visits)


if __name__ == "__main__":
    json.dump(run(), sys.stdout, allow_nan=False)
