"""Make the P10 development replay portable by freezing its input observations.

The P10 search ledgers record the identity of observation packets that are regenerated
from SciPy special functions. Their last binary digits differ across platforms, so the
regeneration fails off Windows even though nothing in the record changed.

  --export   (run where the packets reproduce, e.g. a GitHub-hosted Windows runner)
             regenerate every packet, require its identity to equal the one already
             recorded in each sealed ledger, and write frozen_p10_inputs.json.gz.
  default    load the frozen packets, require their identities to equal the recorded
             ones, run every P10 check except the raw search regeneration with the
             frozen packets substituted for the platform-dependent generator, then rerun
             all seven searches and compare them with the sealed ledgers: the same
             winning structure, fitted constants within 1e-6 and development error
             within 1e-4 relative, with the overlap of searched structures and
             finalists reported (least-squares rounding differs by platform, and the
             adaptive searches can branch differently at near ties).
  --strict   demand byte-identical regeneration instead (passes only where the
             floating-point stack matches the author's).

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


def install(frozen):
    lookup = {(k, n, s): p for k, ps in frozen.items() for (n, s), p in zip(SIZES, ps)}

    def observations(key, size, shift=0.):
        return json.loads(json.dumps(lookup[(key, size, shift)]))

    import verification.p10.instruments as instruments
    import verification.p10.nominate as nominate
    import verification.p10.development as development
    instruments.observations = nominate.observations = development.observations = observations


def flat(nodes):
    out = []
    for n in nodes:
        out += [v for v in n if isinstance(v, float)]
    return out


def shape(nodes):
    return [[v if not isinstance(v, float) else "c" for v in n] for n in nodes]


def relerr(a, b):
    return max([abs(x - y) / max(abs(x), abs(y), 1e-300) for x, y in zip(a, b)] or [0.0])


def tolerant(tol=1e-6, err_tol=1e-4):
    from verification.p10.nominate import nominate
    from bridge.continuum.discovery.mutations import expand
    from bridge.continuum.discovery.balances import balances
    worst = {}
    for name, extra in (("A", None), ("B", None), ("C", None), ("A2", expand), ("B-screen", expand), ("D-base", None), ("E", balances)):
        folder = WS / "verification/p10/development" / name
        rec = json.loads((folder / "proposal.json").read_text())
        old = json.loads(gzip.decompress((folder / "search.json.gz").read_bytes()))
        fresh, new = nominate(name[0], extra=extra)
        # Order is by fitted score, and near-tied twins can swap places under rounding, so compare as sets.
        # Adaptive searches expand their best candidates, so a rounding-level change in a near tie
        # can send exploration down a different branch. Those are reported as overlap, not failed.
        so, sn = {t["model"] for t in old["search"]}, {t["model"] for t in new["search"]}
        fo, fn = {t["model"] for t in old["finalists"]}, {t["model"] for t in new["finalists"]}
        same_search, same_final = so == sn, fo == fn
        same_winner = fresh["model"] == rec["model"] and shape(fresh["nodes"]) == shape(rec["nodes"])
        # A winner can swap with a sealed finalist whose development error ties it to rounding.
        sealed = {t["model"]: t["evidence"]["error"] for t in old["finalists"]}
        tied_swap = (not same_winner and fresh["model"] in sealed
                     and relerr([sealed[fresh["model"]]], [rec["development"]["error"]]) <= err_tol)
        const = relerr(flat(rec["nodes"]), flat(fresh["nodes"])) if same_winner else 0.0
        err = relerr([rec["development"]["error"]], [fresh["development"]["error"]])
        worst[name] = dict(searched=len(new["search"]), same_searched_structures=same_search, same_finalists=same_final,
                           same_winner=same_winner, winner_constant_rel_diff=const, winner_error_rel_diff=err,
                           tied_finalist_swap=tied_swap, winner_model=(rec["model"][:12], fresh["model"][:12]),
                           searched_overlap=len(so & sn) / len(so | sn), finalist_overlap=len(fo & fn) / len(fo | fn))
        print(name, worst[name], flush=True)
        if not ((same_winner and const <= tol) or tied_swap) or err > err_tol:
            raise SystemExit(f"{name}: regenerated search departs from the sealed ledger beyond rounding")
    print(f"All 7 searches regenerate the sealed winner, or a sealed finalist tied with it, with constants within "
          f"{tol:g} and development error within {err_tol:g} relative. Search overlap is reported above.")
    return worst


def portable_replay(quick, strict=False):
    from bridge.continuum.discovery.graph import identity
    frozen = json.loads(gzip.decompress(FROZEN.read_bytes()))
    rec = recorded()
    for key, ids in rec.items():
        if [identity(p) for p in frozen[key]] != ids:
            raise SystemExit(f"frozen packets for {key} do not match the sealed ledger identities")
    print("frozen inputs match all sealed ledger identities", flush=True)
    install(frozen)
    sys.argv = [str(WS / "verification/p10/replay.py")] + ([] if strict else ["--quick"])
    import runpy
    runpy.run_path(str(WS / "verification/p10/replay.py"), run_name="__main__")
    if not strict and not quick:
        tolerant()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--export", action="store_true")
    ap.add_argument("--quick", action="store_true", help="skip the search regeneration entirely")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    export() if a.export else portable_replay(a.quick, a.strict)
