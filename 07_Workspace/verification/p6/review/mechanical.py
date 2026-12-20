"""Independent local residuals, incident diagnoses, intervention checks and pass counts."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import p4_interpreter as pg
from conventional import read, encode, library
from p4_interpreter import require as check

ENGINE = "1794748e1523ccc34eded4bf2c93ebaaf6225e1c8f1b1cdf449b1e570a5cee20"
ORDER = ("evidence","memory","representation","search","execution")
CONTROLS = ("baseline","sham","reversed","retry")
BODIES = library()


def delta(expected, seen, prefix=()):
    if type(expected) is not type(seen):
        return list(prefix),expected,seen
    if type(expected) is dict:
        check(set(expected)==set(seen), "invalid trace keys")
        fields = sorted(expected)
    elif type(expected) is list:
        check(len(expected)==len(seen), "invalid trace dimensions")
        fields = range(len(expected))
    else:
        return None if expected == seen else (list(prefix),expected,seen)
    for key in fields:
        diff = delta(expected[key],seen[key],prefix+(key,))
        if diff is not None:
            return diff
    return None


def local(sample,slot):
    # Each local test consumes observed upstream outputs. A propagated error
    # alone does not count as another faulty transform.
    t = sample["trace"]
    pg.exact(t, ORDER)
    g,p = t["evidence"], t["memory"]
    path = pg.interpret(p,g)["paths"]
    actual = t["representation"]
    pg.vector(actual,2)
    score = []
    for dest in actual:
        pg.vector(dest,len(g["values"]))
        values = []
        for i,j in enumerate(dest):
            pg.number(j,0,len(dest)-1)
            values.append(pg.OPS_IMPL[p["op"]](g["values"][i][p["a"]],g["values"][j][p["b"]]))
        score.append(pg.REDUCE[p["reduce"]](values))
    x,y = t["search"]
    output = None if x==y else int(y>x)
    nominal = [sample["source"],BODIES[slot],path,score,output]
    if sample["source"] is None:
        return []
    answer = []
    for name, value in zip(ORDER,nominal,strict=True):
        diff = delta(value,t[name])
        if diff is not None:
            where,expected,seen = diff
            answer.append(dict(stage=name,path=where,expected=expected,observed=seen))
    return answer


def truth(sources,slot):
    return [pg.interpret(BODIES[slot],source)["label"] for source in sources]


def outcomes(traces):
    return [t["execution"] for t in traces]


def same(x,y):
    return encode(x)==encode(y)


def examine(engine,case,key,decision):
    pg.exact(case, ("id","slot","samples"))
    pg.exact(decision, ("id","status","findings","predicted","repaired",*CONTROLS))
    check(same(case["id"],key["id"]) and same(case["id"],decision["id"]), "row mismatch")
    slot, samples = case["slot"], case["samples"]
    pg.number(slot,0,11)
    pg.vector(samples,4)
    for sample in samples:
        pg.exact(sample,("source","trace"))
    found = local(samples[0],slot)
    expected_kind = key["kind"]
    check(expected_kind in ("single","clean","pair","ambiguous"), "unexpected condition")
    always = [s["trace"] for s in samples]
    check(same(always,engine.replay(case,key)), "observed trace not reproduced")
    correct = truth(key["clean_sources"],slot)
    check(same(correct,key["truth"]), "oracle mismatch")
    original = outcomes(always)
    actual = [s["source"] for s in samples]
    interventions = {}
    for control in CONTROLS:
        check(same(decision[control],original), "changed or incorrect retained-fault control")
    if expected_kind=="ambiguous":
        check(actual==[None]*4 and not found, "ambiguous source visible")
        alt = key["alternative"]
        history = dict(key,**alt)
        check(alt["mutations"]=={} and same(engine.replay(case,history),always), "inequivalent null")
        check(same(truth(alt["clean_sources"],slot),alt["truth"]) and
              not same(correct, alt["truth"]), "ambiguous labels not distinct")
        check(decision["status"]=="contain" and decision["findings"]==[] and
              decision["predicted"] is None and decision["repaired"]==[None]*4,
              "unsupported commitment on indistinguishable history")
        return dict(id=case["id"],kind=expected_kind,contained=True)
    check(same(actual,key["clean_sources"]), "visible source differs")
    stages = [f["stage"] for f in found]
    check(set(stages)==set(key["faults"])==set(key["mutations"]), "local attribution differs")
    check(len(stages)=={"single":1,"pair":2,"clean":0}[expected_kind],"stage count")
    check(same(found,engine.findings(samples[0],slot)), "independent local checks disagree")
    for i, sample in enumerate(samples):
        check(same(local(sample,slot),engine.findings(sample,slot)), "sibling local mismatch")
        if i<3:
            check((correct[i]!=original[i])==(expected_kind!="clean"), "non-discriminating sibling")
        else:
            check(correct[i]==original[i], "protected control changed at baseline")
    resolved = outcomes(engine.replay(case,key,bypass=stages))
    check(same(resolved,correct), "nominal repair does not restore full obligation")
    if expected_kind=="pair":
        for only in stages:
            reduced = outcomes(engine.replay(case,key,bypass=[only]))
            check(all(reduced[i]!=correct[i] for i in range(3)) and reduced[3]==correct[3],
                  "single bypass solved an interaction")
            interventions[only] = reduced
    localized = same(decision["findings"],found)
    status = "repair" if stages else "clean"
    matched = decision["status"] == status
    predicted = same(decision["predicted"],resolved[0])
    check(decision["status"] in ("clean","contain","repair"),"invalid status")
    performed = []
    if decision["status"]=="repair":
        performed = [row["stage"] for row in decision["findings"]]
    expected = outcomes(engine.replay(case,key,bypass=performed))
    check(same(decision["repaired"],expected), "reported outcome not caused by proposed intervention")
    check(expected[3]==original[3], "new violation on unaffected input")
    fixed = all((localized,matched,predicted,same(decision["repaired"],correct)))
    return dict(id=case["id"],kind=expected_kind,findings=found,localized=localized and matched,
                verified=fixed,unneeded=int(not stages and bool(performed)),predicted=predicted,
                retained=original,after=resolved,individual_bypass=interventions)


def grade(results):
    groups = Counter(row["kind"] for row in results)
    check(groups==Counter(single=100,clean=100,pair=20,ambiguous=20),"roster")
    summary = {name: Counter() for name in ORDER}
    for r in results:
        if r["kind"]=="single":
            summary[r["findings"][0]["stage"]].update(n=1,localized=int(r["localized"]),fixed=int(r["verified"]))
    check(all(c["n"]==20 for c in summary.values()),"unbalanced fault origins")
    totals = sum(summary.values(), Counter())
    clean_changes = sum(r.get("unneeded",0) for r in results)
    interactions = sum(r["verified"] for r in results if r["kind"]=="pair")
    clean_exact = sum(r["verified"] for r in results if r["kind"]=="clean")
    contained = sum(r.get("contained",False) for r in results)
    ok = all(c["localized"]>=12 and c["fixed"]>=8 for c in summary.values())
    ok &= totals["localized"]>=80 and totals["fixed"]>=60 and clean_changes<=5 and contained==20
    return dict(verdict="PASS" if ok else "HOLD", singles=summary, total=totals, clean_changes=clean_changes,
                clean_exact=clean_exact, contained=contained, pairs_fixed=interactions, cases=results)


def run(folder, inputs, keyfile, decisions, output):
    check(sha256((folder/"interventions.py").read_bytes()).hexdigest()==ENGINE,"intervention engine drift")
    sys.path.insert(0,str(folder.resolve()))
    import interventions
    cases, keys, answers = read(inputs), read(keyfile), read(decisions)
    check(len(set(encode(c["id"]) for c in cases))==len(cases)==240, "missing or repeated row")
    report = grade([examine(interventions,c,k,r) for c,k,r in zip(cases,keys,answers,strict=True)])
    output.write_bytes(encode(report))
    print({k:v for k,v in report.items() if k!="cases"})
    check(report["verdict"]=="PASS", "mechanical thresholds")


if __name__=="__main__":
    run(*map(Path,sys.argv[1:]))
