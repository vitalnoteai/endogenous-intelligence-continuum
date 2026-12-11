"""Controlled falsifiers of scope, provenance, conservation and causal interpretation."""

import json
from pathlib import Path
import sys
import tempfile

sys.dont_write_bytecode=True
from evaluate import T,F,U,authenticate,compare,decision,file_report,registered,sha,unpack
from pathways import energy_partition,interaction,resource_account,test

HERE=Path(__file__).resolve().parent


def run():
    passed=[]
    def check(name,condition):
        if not condition:raise ValueError(name)
        passed.append(name)
    spec=("set synthetic factor",("delivered","up","test units"),("cost","equal","test currency"),"")
    a={"delivered":2.,"cost":3.};b={"delivered":4.,"cost":3.}
    d=decision(spec,a,b,"shared",T,False)
    check("Controlled observed increase is locally identifiable",d["BCSOR:024"]==T and d["BCSOR:049"]==T)
    check("A missing common-workload witness blocks causal promotion",decision(spec,a,b,None,T,False)["BCSOR:024"]==U)
    check("A missing two-arm replay blocks causal promotion",decision(spec,a,b,"shared",U,False)["BCSOR:024"]==U)
    v=decision(spec,a,a,"shared",T,False)
    check("Equal observed response falsifies a strict change prediction and reopens the differential",v["BCSOR:049"]==F and v["P017_local_differential_reopened"]==T and v["BCSOR:067"]==T)
    check("Exact duplicate is not a causal intervention",decision(spec,a,a,"shared",T,True)["BCSOR:024"]==U)
    v=decision(spec,{},b,"shared",T,False)
    check("Unknown is retained for missing measurements",v["P006_numeric_reanalysis"]==U and v["primary"]["claim"]==U)
    check("Nonfinite measurement cannot pass",compare({"x":float("nan")},{"x":1},("x","up","test"))["claim"]==U)
    check("Tiny roundoff does not establish change",compare({"x":10.},{"x":10.+1e-13},("x","up","test"))["claim"]==F)
    check("Missing expected quantity is not zero",test("test",1.,None,1e-9)["truth"]==U)
    check("Observed loss is detected in a service balance",energy_partition({"delivered_kwh":8,"unserved_kwh":2},{"delivered_kwh":7,"unserved_kwh":2})["truth"]==F)
    check("Accounting discrepancy larger than rounding cannot pass",resource_account({"net":0,"income":0,"expense":0},{"net":3,"income":4,"expense":2},"net","income","expense","test",.02)["truth"]==F)
    def arm(evap,spill,draw):
        return {"evaporation":evap,"spill":spill,"gross_fresh_draw":draw,"initial_reservoir":1,"terminal_reservoir":1}
    arms={"reference":arm(5,0,5),"evaporation_only":arm(3,1,6),"storage_only":arm(5,0,5),"both":arm(3,2,5)}
    check("Four cells and closed water balances identify a finite interaction",interaction(arms)["truth"]==T)
    check("Three cells leave effect modification unknown",interaction({k:v for k,v in arms.items() if k!="both"})["truth"]==U)
    check("Water-balance failure prevents an apparent interaction from becoming identified",interaction({**arms,"both":arm(3,2,9)})["truth"]==U)
    check("Parallel closed effects falsify nonzero modification",interaction({**arms,"both":arms["evaporation_only"]})["truth"]==F)
    rec={"failures":[],"arms":[{"arm":"reference","metrics":a,"common_workload_sha256":"a"},{"arm":"probe","metrics":b,"common_workload_sha256":"b"}]}
    try:unpack(rec)
    except ValueError:passed.append("Mismatched workload digests rejected")
    else:raise ValueError("Workload mismatch accepted")
    reg=registered()["D05"]
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/"protocol.json";p.write_text("{}",encoding="ascii")
        rec={"domain":"D05","inner_archive_sha256":reg["archive_sha256"],"kernel_sha256":"0"*64,"protocol_sha256":sha(p.read_bytes())}
        try:authenticate("D05",reg,rec,p)
        except ValueError:passed.append("Substituted kernel digest rejected")
        else:raise ValueError("Kernel substitution accepted")
    return {"evidence_kind":"Synthetic controlled checks of the binding implementation; zero additional native runs and zero external validations.",
            "tests_passed":len(passed),"checks":passed}


if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");args=p.parse_args()
    report=run();file_report(HERE/"controlled_falsifiers.json",report,args.write)
    print(json.dumps({"checks":report["tests_passed"]}))
