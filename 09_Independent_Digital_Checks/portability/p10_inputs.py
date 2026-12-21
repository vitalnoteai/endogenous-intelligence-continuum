"""Make the P10 development replay portable by freezing its input observations.

The P10 search ledgers record the identity of observation packets that are regenerated
from SciPy special functions. Their last binary digits differ across platforms, so the
regeneration fails off Windows even though nothing in the record changed.

  --export   (run where the packets reproduce, e.g. a GitHub-hosted Windows runner)
             regenerate every packet, require its identity to equal the one already
             recorded in each sealed ledger, and write frozen_p10_inputs.json.gz.
  default    load the frozen packets, require their identities to equal the recorded
             ones, then run the full P10 replay (including ledger regeneration) with
             the frozen packets substituted for the platform-dependent generator.

No recorded P10 file is modified. The frozen file adds data; it cannot change a result,
because every packet must hash to the identity sealed in the ledgers beforehand.
"""
import argparse, gzip, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WS = ROOT / "07_Workspace"
sys.path.insert(0, str(WS))
FROZEN = Path(__file__).resolve().parent / "frozen_p10_inputs.json.gz"
RUNS = ("A", "B", "C", "A2", "B-screen", "D-base", "E")
SIZES = [(241, 0.), (1109, .2), (16381, .37)]


def recorded():
    out = {}
    for name in RUNS:
        ledger = json.loads(gzip.decompress((WS / "verification/p10/development" / name / "search.json.gz").read_bytes()))
        out.setdefault(name[0], ledger["inputs"])
        if out[name[0]] != ledger["inputs"]:
            raise SystemExit(f"ledgers disagree on inputs for instrument {name[0]}")
    return out


def export():
    from verification.p10.instruments import observations
    from bridge.continuum.discovery.graph import identity
    rec, frozen = recorded(), {}
    for key, ids in rec.items():
        packets = [observations(key, n, s) for n, s in SIZES]
        got = [identity(p) for p in packets]
        if got != ids:
            raise SystemExit(f"instrument {key}: regenerated packets do not match the sealed ledger on this platform")
        frozen[key] = packets
        print("instrument", key, "matches sealed identities", flush=True)
    FROZEN.write_bytes(gzip.compress(json.dumps(frozen, sort_keys=True).encode(), mtime=0))
    print("wrote", FROZEN.name)


def portable_replay(quick):
    from bridge.continuum.discovery.graph import identity
    frozen = json.loads(gzip.decompress(FROZEN.read_bytes()))
    rec = recorded()
    for key, ids in rec.items():
        if [identity(p) for p in frozen[key]] != ids:
            raise SystemExit(f"frozen packets for {key} do not match the sealed ledger identities")
    print("frozen inputs match all sealed ledger identities", flush=True)
    lookup = {(k, n, s): p for k, ps in frozen.items() for (n, s), p in zip(SIZES, ps)}

    def observations(key, size, shift=0.):
        return json.loads(json.dumps(lookup[(key, size, shift)]))

    import verification.p10.instruments as instruments
    import verification.p10.nominate as nominate
    import verification.p10.development as development
    instruments.observations = nominate.observations = development.observations = observations
    sys.argv = [str(WS / "verification/p10/replay.py")] + (["--quick"] if quick else [])
    import runpy
    runpy.run_path(str(WS / "verification/p10/replay.py"), run_name="__main__")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    export() if a.export else portable_replay(a.quick)
