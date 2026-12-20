"""Independent P5 public API tests on the public B planning draw only."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from conventional import library, read, encode, solve

PILOT_SHA = "ddd1092a7e62ddfa0d75802972ce1060912300f4503197088c7e2ebfdff97289"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(",", ":"),
                                     allow_nan=False).encode()).hexdigest()


def blocked(command):
    try:
        command()
    except ValueError:
        return True
    return False


def bindings(mapping, cases):
    p = mapping.profile()
    expected = dict(roles=[dict(name="route", kind="selector", unit="bank-index", order=0),
                           dict(name="reader", kind="reader", unit="world-index", order=1)],
                    edge=["route","reader"], scope="offline", version=1)
    require(encode(expected) == encode(p), "unregistered profile")
    bodies = library()
    checks = {}
    called = 0

    def probe(name, should, profile, rows, candidates=bodies, adapt=True, source=None):
        nonlocal called
        called += 1
        try:
            decision = mapping.bind(deepcopy(profile), deepcopy(rows), deepcopy(candidates), adapt=adapt)
            trusted = decision.get("trusted")
            checks[name] = (trusted is should and (not should or decision.get("programs") == source))
        except ValueError:
            checks[name] = not should

    valid = []
    for i, case in enumerate(cases):
        correct, _ = solve(case["calibration"], case["tests"], case["losses"], bodies)
        source, flip = correct["programs"], correct["flip"]
        rows = case["calibration"]
        valid.append((rows, source, flip))
        probe(f"valid_{i}", True, p, rows, source=source)
        renamed = deepcopy(p)
        renamed["edge"] = [f"left_{i}", f"right_{i}"]
        for role, new in zip(renamed["roles"], renamed["edge"]):
            role["name"] = new
        probe(f"renamed_{i}", True, renamed, rows, source=source)
        probe(f"direct_{i}", not any(flip), p, rows, adapt=False, source=source)
    rows, source, flip = valid[0]
    for label, changes in [
        ("wrong_units", {"unit": "kg"}), ("wrong_semantics", {"kind": "reader"}),
        ("reversed_order", {"order": 1}), ("duplicate_identity", {"name": "reader"}),
        ("literal_boolean", {"order": False})]:
        altered = deepcopy(p)
        altered["roles"][0].update(changes)
        probe(label, False, altered, rows)
    for label, change in [
        ("reversed_edge", {"edge": p["edge"][::-1]}), ("wrong_scope", {"scope":"live"}),
        ("wrong_revision", {"version":2}), ("version_boolean", {"version":True}),
        ("edge_to_absent", {"edge":["route","other"]}), ("disconnected", {"edge":[]}),
        ("loop", {"edge":["route","route"]})]:
        probe(label, False, dict(p, **change), rows)
    probe("confidence_only", False, dict(confidence=1), [], [])
    probe("no_evidence", False, p, [])
    probe("no_library", False, p, rows, [])
    probe("missing_stage", False, p, [rows[0]])
    probe("same_method_twice", False, p, [rows[0], rows[0]])
    probe("missing_validation", False, p, [s[:12] for s in rows])
    incomplete = deepcopy(rows)
    incomplete[0][2]["graph"]["links"][1][0] = -1
    probe("invalid_graph", False, p, incomplete)
    boolean = deepcopy(rows)
    boolean[0][4]["label"] = bool(boolean[0][4]["label"])
    probe("boolean_label", False, p, boolean)
    corrupt = deepcopy(bodies)
    corrupt[0]["hop"] = True
    probe("malformed_candidate", False, p, rows, corrupt)
    repeated = deepcopy(bodies)
    repeated[-1] = repeated[0]
    probe("duplicated_source", False, p, rows, repeated)
    # Opposite labels forced on the same training graph cannot define a function.
    conflict = deepcopy(rows)
    j = next(i for i in range(1, 12) if conflict[0][i]["label"] != conflict[0][0]["label"])
    conflict[0][j]["graph"] = deepcopy(conflict[0][0]["graph"])
    probe("conflicting_outcomes", False, p, conflict)
    for s in (0, 1):
        for lo, hi in ((0, 12), (12, 16)):
            decoy = deepcopy(rows)
            for target in (0, 1):
                index = next(i for i in range(lo, hi) if rows[s][i]["label"] == target)
                decoy[s][index]["label"] ^= 1
            probe(f"wrong_response_{s}_{lo}", False, p, decoy)
    # Find two distinct rules that match every row of a balanced fresh challenge.
    from p4_interpreter import interpret
    candidates = [[] for _ in range(2)]
    for a, b in ((0, 1), (2, 3), (4, 5)):
        candidates = [[], []]
        for c in cases:
            for stage in c["calibration"]:
                for obs in stage:
                    g = obs["graph"]
                    first = interpret(bodies[a], g)["label"]
                    if first is not None and first == interpret(bodies[b], g)["label"]:
                        candidates[first].append(dict(graph=g, label=first))
            if all(len(v) >= 8 for v in candidates):
                break
        if all(len(v) >= 8 for v in candidates):
            break
    require(all(len(v) >= 8 for v in candidates), "ambiguous case unavailable")
    ambiguous = [candidates[i%2][i//2] for i in range(16)]
    probe("ambiguous_fit", False, p, [ambiguous, rows[1]])
    require(called == len(checks), "lost test")
    return checks


def ledger_phase(mapping, methods, db, state, case, phase):
    calibration = case["calibration"]
    bodies = library()
    store = methods.Ledger(db)
    checks = {}
    try:
        if phase == 0:
            bound = mapping.bind(mapping.profile(), calibration, bodies)
            require(bound["trusted"] is True, "pilot binding failed")
            s = {}
            initial = store.version()
            for i in range(2):
                s[f"source{i}"], _ = store.commit(store.version(), "source", bound["programs"][i])
            checks["stale_write"] = blocked(lambda: store.commit(initial, "target", calibration))
            s["cal"], _ = store.commit(store.version(), "target", calibration)
            parents = [s[k] for k in ("source0", "source1", "cal")]
            s["mapping"], _ = store.commit(store.version(), "mapping", bound, parents)
            s["use"], _ = store.commit(store.version(), "predictions", [0, 1, 1, 0], [s["mapping"]])
            s["body"] = bound
            s["version"] = store.version()
            checks["initial_use"] = all(store.get(s[k], True)["active"] is True
                                        for k in ("source0", "source1", "cal", "mapping", "use"))
        else:
            s = read(state)

        def live(k):
            return store.get(s[k], True)["active"] is True

        def inactive(k):
            if live(k):
                return False
            try:
                return store.get(s[k]) is None
            except ValueError:
                return True

        def withdraw(k):
            return store.commit(store.version(), "withdrawal", {}, withdraw=[s[k]], reason="exam withdrawal")

        def proof(k):
            return dict(record=s[k], evidence=digest(s["body"]), replay=True)

        if phase == 1:
            checks["reopen_preserves_version"] = store.version() == s["version"]
            _, invalidated = withdraw("mapping")
            checks["closure"] = inactive("mapping") and inactive("use") and s["use"] in invalidated
            checks["parents_preserved"] = all(live(k) for k in ("source0", "source1", "cal"))
            checks["withdrawn_cannot_parent"] = blocked(lambda: store.commit(
                store.version(), "predictions", [1,1,0,0], [s["mapping"]]))
            checks["stale_after_withdrawal"] = blocked(lambda: store.commit(
                s["version"], "predictions", [], [s["source0"]]))
        elif phase == 2:
            checks["persistent_withdrawal"] = inactive("mapping") and inactive("use")
            for name, change in (("false_proof", dict(replay=False)), ("bad_record", dict(record=s["use"])),
                                 ("bad_evidence", dict(evidence="0"*64))):
                checks[name] = blocked(lambda: store.restore(store.version(), s["mapping"],
                                                             dict(proof("mapping"), **change)))
            restored = store.restore(store.version(), s["mapping"], proof("mapping"))
            s["new"] = restored[0] if isinstance(restored, (tuple, list)) else restored
            checks["fresh_restoration"] = live("new") and s["new"] != s["mapping"] and inactive("mapping")
            s["new_use"], _ = store.commit(store.version(), "predictions", [1,0], [s["new"]])
            checks["old_use_stays_dead"] = inactive("use") and live("new_use")
        elif phase == 3:
            checks["restoration_persists"] = live("new") and live("new_use") and inactive("mapping")
            withdraw("source0")
            checks["ancestor_closure"] = all(inactive(k) for k in ("source0", "new", "new_use"))
            checks["other_sources_live"] = live("source1") and live("cal")
        elif phase == 4:
            checks["ancestry_persists"] = all(inactive(k) for k in ("mapping", "new", "new_use", "source0"))
            checks["no_revoked_restore"] = blocked(lambda: store.restore(store.version(), s["new"], proof("new")))
            checks["no_reparenting"] = blocked(lambda: store.commit(
                store.version(), "mapping", s["body"], [s["source0"], s["source1"], s["cal"]]))
        state.write_bytes(encode(s))
        return checks
    finally:
        store.close()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("workspace", type=Path)
    ap.add_argument("pilot", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--phase", type=int)
    ap.add_argument("--scratch", type=Path)
    args = ap.parse_args()
    require(hashlib.sha256(args.pilot.read_bytes()).hexdigest() == PILOT_SHA, "wrong pilot draw")
    cases = read(args.pilot)
    sys.path.insert(0, str(args.workspace.resolve()))
    from bridge.continuum import mapping, methods
    if args.phase is not None:
        checks = ledger_phase(mapping, methods, args.scratch/"ledger.db",
                              args.scratch/"state.json", cases[0], args.phase)
        print(json.dumps(checks, sort_keys=True))
        return
    report = {"T51": bindings(mapping, cases), "T52": {}}
    with tempfile.TemporaryDirectory() as temp:
        for phase in range(5):
            output = subprocess.check_output([sys.executable, "-I", "-B", str(Path(__file__).resolve()),
                                               str(args.workspace), str(args.pilot), str(args.out),
                                               "--phase", str(phase), "--scratch", temp])
            report["T52"].update(json.loads(output))
    report["failed"] = [k for section in ("T51","T52") for k, ok in report[section].items() if not ok]
    args.out.write_bytes(encode(report))
    print(json.dumps(dict(failed=report["failed"], T51=len(report["T51"]), T52=len(report["T52"]))))
    if report["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
