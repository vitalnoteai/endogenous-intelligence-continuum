"""Compute the decision from both reviewers' signed records. Reject altered or missing evidence."""
import argparse
import hashlib
import json
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE=Path(__file__).resolve().parent
PUBLIC="658bf49752f4dca225f948d8ef63fd05c97c37cf7be6cfcded298f8f2bf4b2ef"
PREFIX=b"EIC/P10/REPLICATION/Ed25519-1\n"
TITLES={"A":"Galaxy photometry","B":"Polymer mechanics","C":"GELU inference","E":"Coastal waves"}
MEASURES={"A":{"relative":"Sérsic constant","radius":"Half-light radius"},
          "B":{"relative":"Relative force"},"C":{"absolute":"Absolute output"},
          "E":{"relative":"Relative wavenumber"}}
SCOPE={"A":"Sérsic index from 0.1 to 10. Use double precision. Single-precision radius error increased.",
       "B":"Normalized extension from zero to one, excluding one.",
       "C":"GELU from −8 to 8. Absolute forward error only. Relative accuracy degrades in the negative tail.",
       "E":"Dimensionless frequency from 0.0001 to 2π. Use double precision. Single-precision error increased."}


def require(test,reason):
    if not test:
        raise ValueError(reason)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def prior_decisions(root):
    prior = root/"prior"
    pem = prior/"reviewer.pem"
    pins = read(root/"controls.json")
    require(digest(pem)==pins["public_key"],"Prior reviewer key changed")
    public = serialization.load_pem_public_key(pem.read_bytes())
    sums = (prior/"SHA256SUMS.txt").read_bytes()
    public.verify((prior/"signature.bin").read_bytes(),sums,padding.PKCS1v15(),hashes.SHA256())
    expected = {}
    for row in sums.decode("utf8").splitlines():
        sha,name = row.split("  ",1)
        path = prior/name
        require(path.resolve().is_relative_to(prior.resolve()) and name not in expected and digest(path)==sha,
                "Prior review package changed")
        expected[name] = sha
    require("decisions.json" in expected,"Missing signed prior decisions")
    require(set([pins["protocol"],pins["A"],pins["B"],pins["C"],*read(root/"extensions.json").values(),
                 *read(root/"supplemental.json").values()])<=set(expected.values()),"Prior commitments changed")
    data = read(prior/"decisions.json")
    require(data["reviewer"]=="prior_lab","Wrong examiner")
    decisions = {r["field"]+str(r["attempt"]):r for r in data["decisions"]}
    require(len(decisions)==len(data["decisions"]),"Repeated prior verdict")
    return decisions


def signed(base,name,stage):
    envelope = read(base/(name+"-"+stage+".json"))
    payload = envelope["payload"]
    require(envelope["public"]==PUBLIC and payload["examiner"]=="replication_lab"
            and payload["task"]==name and payload["stage"]==stage,"Reviewer identity mismatch")
    message = json.dumps(payload,sort_keys=True,allow_nan=False,separators=(",",":")).encode("ascii")
    Ed25519PublicKey.from_public_bytes(bytes.fromhex(PUBLIC)).verify(
        bytes.fromhex(envelope["signature"]),PREFIX+message)
    for path,expected in payload["files"].items():
        require(Path(path).name==path and digest(base/path)==expected,"Changed replication file "+path)
    return payload


def evaluate(key,prior,decision,results,hypothesis):
    require(results["cases"]["draw"]==2048,"Incomplete draw")
    metrics = []
    for metric,label in MEASURES[key].items():
        primary = results["binary64"]
        size = primary["candidate"][metric]["error"]
        rival = results["strongest"] if key=="E" else results["criteria"][metric]["rival"]
        best = primary[rival][metric]["error"]
        metrics.append(dict(measure=label,peak=size,best=best,rival=rival,
                            factor=(best-1e-12)/(size+1e-12)))
    # For n >= 1 and radius error <= r < 1, concavity of the nth
    # root bounds n times the relative b error by r/(1-r).
    bound = max(m["peak"] for m in metrics)
    if key=="A":
        radius = primary["candidate"]["radius"]["error"]
        bound = max(bound,radius/(1-radius)) if radius<1 else float("inf")
    prediction = bound<=hypothesis["predicted_upper"]
    accept = (prior["verdict"]==decision["verdict"]=="approve"
              and decision["originality_confirmed"] and decision["shape_confirmed"]
              and results["numerical_pass"] and prediction and min(m["factor"] for m in metrics)>=2)
    if accept:
        reason = SCOPE[key]
    elif not results["numerical_pass"]:
        reason = "Insufficient improvement against the strongest eligible comparison."
    elif not prediction:
        reason = "The observed error exceeded the prediction."
    else:
        reason = prior["reason"] if prior["verdict"]!="approve" else decision["basis"]
    return dict(title=TITLES[key],status="accepted" if accept else "rejected",metrics=metrics,
                prediction_held=prediction,reason=reason,points=results["cases"]["combined64"])


def compute(root=HERE):
    reps = root/"replication"
    prior = prior_decisions(root)
    stops = signed(reps,"D","feasibility")
    require(stops["opened_draws"]==stops["nominations"]==0 and stops["verdict"]=="feasibility_stop"
            and prior.pop("D0")["verdict"]=="feasibility_veto","D did not stop at feasibility")
    trials,accepted,attempts = [],set(),{}
    for row in read(root/"nominations.json"):
        key = row["field"]
        n = row["attempt"]
        short = key+str(n)
        name = "wave-"+short if key=="E" else short
        require(key not in accepted and n==attempts.get(key,0)+1 and 1<=n<=3,"Invalid attempt sequence")
        attempts[key] = n
        first = prior.pop(short)
        freeze = signed(reps,name,"freeze")
        verdict = signed(reps,name,"decision")
        source = root/row["proposal"]
        require(source==root/"development"/(key if n==1 else short)/"proposal.json","Unexpected proposal path")
        require(first["sha256"]==freeze["candidate_sha256"]==row["sha256"]==digest(source)
                ==digest(reps/(name+"-candidate.json")),"Proposal changed")
        result_files = [f for f in (name+"-results.json",name+"-expanded.json") if f in verdict["files"]]
        require(result_files and result_files[0]==name+"-results.json","Missing signed test result")
        panels = [evaluate(key,first,verdict,read(reps/f),read(source)) for f in result_files]
        chosen = panels[-1]
        if any(s["status"]!="accepted" for s in panels):
            chosen = next(s for s in panels if s["status"]!="accepted")
        else:
            accepted.add(key)
        trials.append(dict(id=short,source=row["sha256"],**chosen))
    require(not prior and set(attempts)==set(TITLES),"Missing submission")
    return dict(trials=trials,accepted_fields=sorted(accepted),feasibility_stops=["D"],
                applications=len(attempts)+1,qualified=len(accepted)>=3)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    answer = compute()
    if args.write:
        (HERE/"report.json").write_bytes((json.dumps(answer,ensure_ascii=False,indent=2)+"\n").encode())
    require(read(HERE/"report.json")==answer,"Published decision changed")
    print("Verified decisions",answer["accepted_fields"],"from",len(answer["trials"]),"submissions")
