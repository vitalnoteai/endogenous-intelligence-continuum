"""One submission per committed draw. This process has no need for the hidden scoring key."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import zlib
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from isolated import invoke, encode, require, source, IMAGE, ENTRY
from arms import ARMS, configure
from bridge.continuum.investigation import costs, contract
from bridge.continuum.invention import meaning
from bridge.kit.engine import digest

OFFICIAL = {json.loads((HERE/name).read_bytes())["files"]["input.json"]
            for name in ["commitment.json","commitment-B.json","commitment-C.json"]}
PILOT = "fd1172789cbbd0af572123148a65e1ff90bf9d8bae71e1f854c1e0d72f4099aa"


def trial(blob, output, planning):
    batch_id = sha256(blob).hexdigest()
    require(batch_id in ({PILOT} if planning else OFFICIAL), "Unregistered input.")
    groups = contract.loads(blob)
    n = 96 if planning else 192
    require(len(groups) == len({(g["domain"],g["group"]) for g in groups}) == n, "Invalid groups.")
    require(all(len(g["tests"]) == 6 and len(g["sources"]) == 3 and
                all(len(rows) == 32 for rows in [*g["sources"],g["target"]]) for g in groups),
            "Inconsistent study.")
    output.mkdir(exist_ok=False)
    def emit(name, data):
        raw = encode(data)+b"\n"
        with (output/name).open("xb") as f:
            f.write(zlib.compress(raw,9) if name.endswith(".zlib") else raw)
        return sha256(raw).hexdigest()

    ledger = dict(shared=[])
    ont = meaning.load()
    pre = dict(draw=batch_id, image=IMAGE, kernel=sha256((source()+ENTRY).encode()).hexdigest(),
               ontology=ont["fingerprint"], arms=ARMS)
    emit("start.json", pre)
    losses = [costs(g["worlds"],g["plans"]) for g in groups]
    require(all(len(m) == 2 and all(len(row) == 2 and row[i] < row[1-i] for i,row in enumerate(m))
                for m in losses), "Service worlds do not conflict.")
    # Only the source observations are delivered on this cold start.
    history = invoke("prepare",[g["sources"] for g in groups],ledger["shared"])
    training = emit("training.zlib",history)
    identities = [dict(domain=g["domain"],group=g["group"]) for g in groups]
    emit("parents.json",[dict(k,programs=[s["program"] for s in h["support"]])
                         for k,h in zip(identities,history)])
    submissions = [dict(k,arms={}) for k in identities]
    proof = dict(training=training, arms={})
    for arm in ARMS:
        ledger[arm] = []
        jobs = [dict(rows=g["target"],spec=configure(arm,h)) for g,h in zip(groups,history)]
        fits = invoke("fit",jobs,ledger[arm])
        seal = emit(arm+"-fit.zlib",fits)
        # New process. Only the fitted policy, service matrix and fresh readings enter the test.
        cases = []
        for g,r,m in zip(groups,fits,losses):
            policy = dict(program=r["program"])
            rows = []
            if "distance" in r.get("spec",{}):
                policy["distance"] = r["spec"]["distance"]
                rows = g["target"]
            cases.append(dict(policy=policy,losses=m,tests=g["tests"],probe=g["probe"],rows=rows,
                              budget=int(arm != "withheld")))
        results = invoke("apply",cases,ledger[arm])
        proof["arms"][arm] = dict(fit=seal,application=emit(arm+"-apply.zlib",results))
        for k,res in zip(submissions,results,strict=True):
            k["arms"][arm] = res["decision"]
        print(arm, seal,flush=True)
    proof["decisions"] = emit("decisions.json",submissions)
    emit("ledger.json",ledger)
    emit("seal.json",proof)
    print("Sealed",proof["decisions"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--pilot",action="store_true")
    args = parser.parse_args()
    trial(args.input.read_bytes(), args.out,args.pilot)
