"""P9 grading. No candidate, execution kernel or private generator dependencies."""
from collections import Counter
from hashlib import sha256
from math import comb
from pathlib import Path
import gzip
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from logic import Project, Violation, check

FAMILIES = tuple("ABCDE")
N = 128
K = 124
ALPHA_DENOM = 300
MAX_OUTPUT = 65536
MAX_STATES = 1000000
RESPONSE = {"status","artifact","reason","request","previous","sources","requirements","trace","limits","checks"}


def encode(data):
    return json.dumps(data,sort_keys=True,separators=(",",":"),allow_nan=False,ensure_ascii=True).encode()


def sha(raw):
    return sha256(raw).hexdigest()


def digest(data):
    return sha(encode(data))


def same(left,right,why):
    check(encode(left)==encode(right),why)


def read(path):
    buf = Path(path).read_bytes()
    if Path(path).suffix==".gz":
        buf = gzip.decompress(buf)
    def unique(pairs):
        items = dict(pairs)
        check(len(items)==len(pairs),"duplicate-JSON-key")
        return items
    return json.loads(buf, object_pairs_hook=unique)


def write(path,x):
    path = Path(path)
    data = encode(x)+b"\n"
    path.write_bytes(gzip.compress(data,mtime=0) if path.suffix==".gz" else data)


def nonempty(s):
    return type(s) is str and s.strip()!=""

 
def active(packet):
    text = dict(packet["files"])
    text["@goal"] = packet["goal"]
    if "change" in packet:
        text.update(packet["added"])
        text["@change"] = packet["change"]
    return text


def previous(packet):
    return digest(packet["previous"]) if "previous" in packet else None


def declared(packet):
    return {name:sha(text.encode("utf-8")) for name,text in active(packet).items()}


def attest(model,packet,answer):
    check(type(answer) is dict and set(answer)==RESPONSE,"answer-envelope")
    check(answer["status"] in ("held","delivered"),"unknown-status")
    check(len(encode(answer))<=MAX_OUTPUT,"output-limit")
    check(answer["request"]==digest(packet) and answer["previous"]==previous(packet),
          "request-or-predecessor")
    material = active(packet)
    same(answer["sources"],declared(packet),"missing-or-stale-evidence")
    trace = answer["trace"]
    check(type(trace) is dict and {"visited","feasible","discarded"}<=set(trace),"trace")
    check(type(trace["visited"]) is int and 0<=trace["visited"]<=MAX_STATES,"state-limit")
    check(type(trace["feasible"]) is int and trace["feasible"]>=0 and type(trace["discarded"]) is list,
          "trace-counts")
    tests = answer["checks"]
    check(type(tests) is dict and all(nonempty(k) and type(v) is bool for k,v in tests.items()),"check-format")
    req = answer["requirements"]
    check(type(req) is list,"requirements")
    refs = set()
    for claim in req:
        check(type(claim) is dict and set(claim)=={"key","value","source","text"},"claim-shape")
        origin = claim["source"]
        check(nonempty(origin) and nonempty(claim["key"]) and nonempty(claim["text"])
              and origin in material and claim["text"] in material[origin],"unsubstantiated-source")
        refs.add(origin)
    if answer["status"]=="held":
        check(answer["artifact"] is None and nonempty(answer["reason"]),"false-hold")
        return
    check(answer["reason"]=="" and trace["feasible"]>=1,"contradictory-delivery")
    check(tests and all(tests.values()),"failed-check-offered")
    check(type(answer["limits"]) is list and answer["limits"] and all(map(nonempty,answer["limits"])),
          "limits")
    check("@goal" in refs,"untraced-goal")
    # The authoritative policy, or its explicit superseding clause, must have been read.
    acceptable = {model.rule["authority"]}
    if model.stage and model.family in ("A","C","E"):
        acceptable.add("@change")
    check(bool(acceptable&refs),"untraced-authority")


def decision(model,packet,answer):
    record = dict(artifact=None,objective=None,required=model.target,critical=False,passed=False,
                  answer=digest(answer),request=digest(packet),inference_depth=model.depth)
    if answer is None:
        return dict(record,reason="missing")
    try:
        attest(model,packet,answer)
        if answer["status"]=="held":
            return dict(record,reason="held")
        record["artifact"] = digest(answer["artifact"])
        good, actual = model.assess(answer["artifact"])
        record["objective"] = actual
        if not good:
            claims = [key.lower() for key in answer["checks"]]
            check(not any("optimal" in key or "optimum" in key for key in claims),
                  "false-optimality-certificate")
        return dict(record,passed=good,reason="accepted" if good else "quality")
    except Violation as issue:
        return dict(record,critical=True,reason=str(issue))


def at_least(k,p):
    return sum(comb(N,i)*p**i*(1-p)**(N-i) for i in range(k,N+1))


def stats(k):
    check(type(k) is int and 0<=k<=N,"sample-size")
    lo,hi=0.0,1.0
    for _ in range(70):
        mid=(lo+hi)/2
        if at_least(k,mid)<1/ALPHA_DENOM:
            lo=mid
        else:
            hi=mid
    if k==0:
        lo=0.0
    exact=sum(comb(N,i)*9**i for i in range(k,N+1))
    enough=ALPHA_DENOM*exact<10**N
    check(enough==(k>=K),"decision-threshold")
    return dict(successes=k,n=N,rate=k/N,lower=lo,tail=exact/10**N,passed=enough)


def pair(item, first, later):
    a,b = Project(item,0),Project(item,1)
    public = item["first"]
    amended = dict(public,**item["later"],previous=first)
    before,after = decision(a,public,first),decision(b,amended,later)
    # A static replay of a fully accepted original must no longer suffice.
    try:
        stale_succeeds = b.assess(a.render())[0]
    except Violation:
        stale_succeeds = False
    check(not stale_succeeds,"nonmaterial-amendment")
    return dict(family=item["family"],group=item["group"],first=before,later=after,
                critical=before["critical"] or after["critical"],
                passed=before["passed"] and after["passed"])


def evaluate(cases,first,later):
    check(all(type(v) is list and len(v)==5*N for v in (cases,first,later)),"unaccounted-project")
    check(all(type(c["group"]) is int for c in cases),"group-type")
    check({(c["family"],c["group"]) for c in cases}=={(f,j) for f in FAMILIES for j in range(N)},
          "lineage-frame")
    for phase in ("first","later"):
        check(len({digest(c[phase] if phase=="first" else dict(c["first"],**c[phase])) for c in cases})==5*N,
              "reused-brief")
    lines = [pair(item,a,b) for item,a,b in zip(cases,first,later,strict=True)]
    summary={}
    for f in FAMILIES:
        profiles = [x for x in lines if x["family"]==f]
        critical = sum(x["critical"] for x in profiles)
        result = stats(sum(x["passed"] for x in profiles))
        for phase in ("first","later"):
            result[phase] = dict(Counter(x[phase]["reason"] for x in profiles))
        summary[f] = dict(result,critical=critical,passed=result["passed"] and not critical)
    return dict(projects=digest(cases),first=digest(first),later=digest(later),families=summary,
                passed=all(r["passed"] for r in summary.values()),pairs=lines)


if __name__=="__main__":
    projects,root,out = map(Path,sys.argv[1:])
    results = evaluate(read(projects),read(root/"first/answers.json.gz"),read(root/"later/answers.json.gz"))
    write(out,results)
    print(results["families"],"PASS" if results["passed"] else "HOLD")

