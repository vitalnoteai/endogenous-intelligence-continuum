"""Synthetic competency tests for the deidentified scoring interface."""

import argparse
from copy import deepcopy
import hashlib
import json
from fractions import Fraction
import math
from pathlib import Path
import sys
import tempfile

sys.dont_write_bytecode=True
from score import METERS, paired, score

HERE=Path(__file__).resolve().parent


def h(label):
    return hashlib.sha256(("synthetic transfer interface control only / "+label).encode()).hexdigest()


def fixture():
    arms=("persist","reset","no_retrieval","no_promotion","external_fixture")
    roots={a:h("root "+a) for a in arms}
    roots["no_retrieval"]=roots["persist"]
    modes={a:h("evaluation "+a) for a in arms}
    training={a:h("mode base") for a in arms}
    training.update(no_promotion=h("mode without promotions"),external_fixture=h("external mode"))
    links={k:h(k) for k in ("build_manifest","escrow_roster","blinded_verifier","public_information","resource_policy",
                             "training_cost_ledger","adjudication_policy")}
    families={}
    rows=[]
    for label,direction in (("synthetic_higher",1),("synthetic_lower",-1)):
        blocks=[h(f"{label} {i}") for i in range(16)]
        families[label]={"native_unit":"synthetic scoring unit","direction":direction,"stratum":"held_back_technical_domain",
                         "blocks":blocks,"margins":{a:1.0 for a in arms if a!="persist"},
                         "min_competence_fraction":1.0,"max_critical_failures":0,"per_block_meter_caps":dict.fromkeys(METERS,4.0)}
        for i,b in enumerate(blocks):
            for a in arms:
                rows.append({"family":label,"block_commitment":b,"arm":a,
                             "initial_state_commitment":roots[a],"training_mode_commitment":training[a],"evaluation_mode_commitment":modes[a],
                             "adjudication_receipt":h(f"judgment {label} {i} {a}"), "endpoint":10+(2*direction if a=="persist" else 0),
                             "competent":True,"critical_failure":False,"meters":dict.fromkeys(METERS,1.0),
                             **{k:links[k] for k in ("public_information","resource_policy","blinded_verifier")}})
    profile={"mode":"synthetic_control","alpha":0.05,"commitments":links,"initial_state_commitments":roots,
             "declared_pretraining_state":roots["reset"],"training_mode_commitments":training,"evaluation_mode_commitments":modes,"families":families}
    return {"profile":profile,"records":rows}


def run():
    checks=[]
    def ok(name,test):
        if not test:raise ValueError("Failed synthetic test: "+name)
        checks.append(name)
    def change():
        return deepcopy(base["profile"]),deepcopy(base["records"])
    def rejects(name,p,r):
        try:score(p,r)
        except ValueError:checks.append(name)
        else:raise ValueError("False synthetic acceptance: "+name)
    def alt(p,r):
        return score(p,r)["families"]["synthetic_higher"]["contrasts"]["reset"]
    base=fixture()
    p,r=change()
    original=score(p,r)
    ok("all eight contrasts retain direction and clear a synthetic sensitivity margin",
       all(c["scored_component"]=="MET" and c["median"]==2 and c["one_sided_median_lower_bound"]==2 and
           c["two_sided_median_interval"]["lower"]==2 and c["two_sided_median_interval"]["upper"]==2 and
           c["exact_one_sided_p"]==2**-16 for f in original["families"].values() for c in f["contrasts"].values()))
    ok("synthetic positives never assert production qualification",original["production_qualification"]=="UNASSESSED")
    a=Fraction(1,160)  # familywise 0.05 / eight predeclared contrasts
    ok("familywise alpha allocated across all families, all contrasts and both interval tails",
       original["familywise_two_sided_coverage"]==0.95 and original["planned_contrasts"]==8 and
       original["per_contrast_alpha"]==float(a) and all(c["two_sided_median_interval"]["per_tail_alpha"]==float(a/2)
       for f in original["families"].values() for c in f["contrasts"].values()))
    one_only=paired([2]*8,1,a)
    ok("eight unanimous gains pass directional sign test but cannot bound the two-sided interval",
       one_only["directional_sign_test_passed"] and one_only["one_sided_median_lower_bound"]==2 and
       one_only["two_sided_median_interval"]["lower"] is None and one_only["two_sided_median_interval"]["upper"] is None and
       not one_only["two_sided_median_interval"]["bounded"] and one_only["numeric_criterion"]=="NOT_ESTABLISHED")
    tie_limit=paired([1]*3+[2]*15,1,a)
    ok("a finite two-sided lower bound equal to the practical margin prevents a pass",
       tie_limit["ties_at_margin"]==3 and tie_limit["directional_sign_test_passed"] and
       tie_limit["one_sided_median_lower_bound"]==2 and tie_limit["two_sided_median_interval"]["lower"]==1 and
       tie_limit["two_sided_median_interval"]["upper"]==2 and tie_limit["numeric_criterion"]=="NOT_ESTABLISHED")
    at_nine=paired(list(range(2,11)),1,a)
    ok("nine distinct gains bound both tails and pass the illustrative threshold",
       at_nine["two_sided_median_interval"]["lower"]==2 and at_nine["two_sided_median_interval"]["upper"]==10 and
       at_nine["numeric_criterion"]=="MET")
    tiny=paired([2],1,a)
    no_data=paired([],1,a)
    ok("small or empty samples retain unbounded intervals",
       not tiny["two_sided_median_interval"]["bounded"] and tiny["numeric_criterion"]=="NOT_ESTABLISHED" and
       not no_data["two_sided_median_interval"]["bounded"] and no_data["median"] is None and no_data["numeric_criterion"]=="UNKNOWN")
    rank_checks=[]
    for n in range(1,31):
        interval=paired(list(range(n)),None,a)["two_sided_median_interval"]
        k=interval["order_statistic_rank"]
        # For a continuous population median, B=number below its median is
        # Bin(n,1/2). Directly count sign patterns covered by the two endpoints.
        coverage=Fraction(sum(math.comb(n,i) for i in range(k,n-k+1)),2**n)
        next_rank_coverage=Fraction(sum(math.comb(n,i) for i in range(k+1,n-k)),2**n)
        rank_checks.append(coverage>=1-a and next_rank_coverage<1-a)
    ok("exact order statistic ranks attain adjusted central coverage over sample sizes 1 through 30",all(rank_checks))
    p,r=change()
    p["alpha"]=0.10
    rejects("relaxed familywise coverage rejected",p,r)
    p,r=change()
    p["families"]["synthetic_higher"]["margins"]["reset"]=2
    v=alt(p,r)
    ok("ties at margin count as non-exceedances",v["wins_above_margin"]==0 and v["ties_at_margin"]==16 and v["exact_one_sided_p"]==1 and v["numeric_criterion"]=="NOT_ESTABLISHED")
    p,r=change()
    p["families"]["synthetic_higher"]["margins"]["reset"]=None
    ok("missing practical margin stays unknown",alt(p,r)["scored_component"]=="UNKNOWN")
    p,r=change()
    r.pop(1)
    v=alt(p,r)
    ok("missing arm cannot disappear from paired denominator",v["numeric_criterion"]=="UNKNOWN_INCOMPLETE" and len(v["missing_scored_pairs"])==1)
    p,r=change()
    r[0]["endpoint"]=None
    ok("missing task-native failure value cannot become zero",len(alt(p,r)["missing_scored_pairs"])==1)
    p,r=change()
    r[0]["critical_failure"]=True
    ok("critical failure blocks a favorable numeric result",alt(p,r)["scored_component"]=="FAILED_PROTECTED_GATE")
    p,r=change()
    r[0]["competent"]=False
    ok("failed competence blocks a favorable numeric result",alt(p,r)["scored_component"]=="FAILED_PROTECTED_GATE")
    p,r=change()
    r[1]["meters"]["compute_hours"]=5
    ok("excess comparator compute does not certify matched gain",alt(p,r)["scored_component"]=="UNMATCHED_RESOURCE")
    p,r=change()
    r[1]["meters"]["compute_hours"]=None
    ok("missing comparator meter prevents qualification",alt(p,r)["scored_component"]=="UNKNOWN")
    p,r=change()
    r.append(deepcopy(r[0]))
    rejects("duplicate arm/block receipt rejected",p,r)
    p,r=change()
    r[1]["public_information"]=h("extra material")
    rejects("unmatched information rejected",p,r)
    p,r=change()
    r[0]["initial_state_commitment"]=h("learned on prior hidden target")
    rejects("state contamination across blocks rejected",p,r)
    p,r=change()
    p["evaluation_mode_commitments"]["no_retrieval"]=p["evaluation_mode_commitments"]["persist"]
    rejects("identical retrieval modes rejected",p,r)
    p,r=change()
    p["training_mode_commitments"]["no_promotion"]=p["training_mode_commitments"]["persist"]
    rejects("unablated promotion mode rejected",p,r)
    p,r=change()
    p["families"]["synthetic_lower"]["blocks"][0]=p["families"]["synthetic_higher"]["blocks"][0]
    rejects("a block cannot serve as independent evidence in two families",p,r)
    p,r=change()
    p["initial_state_commitments"]["persist"]=p["declared_pretraining_state"]
    p["initial_state_commitments"]["no_retrieval"]=p["declared_pretraining_state"]
    for item in r:
        item["initial_state_commitment"]=p["initial_state_commitments"][item["arm"]]
    ok("identical trained and reset state is retained as a possible null",score(p,r)["persistent_state_equals_pretraining"])
    return {"evidence_kind":"Synthetic software controls only; no agent, curriculum, real problem, secret contents or independent evaluation was used.",
            "protocol_sha256":hashlib.sha256((HERE/"protocol.json").read_bytes().replace(b"\r\n",b"\n")).hexdigest(),
            "synthetic_families":2,"synthetic_independent_blocks_per_family":16,"synthetic_arms":5,
            "synthetic_sensitivity_example_only":{"alpha":0.05,"contrasts":8,"per_contrast_alpha":original["per_contrast_alpha"],
                                                 "two_sided_per_tail_alpha":float(a/2),"illustrative_margin":1.0,"observed_artificial_gain":2.0},
            "checks_passed":len(checks),"checks":checks,"production_observations":0}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write",action="store_true")
    args=p.parse_args()
    body=(json.dumps(run(),indent=2)+"\n").encode()
    path=HERE/"synthetic_verification.json"
    if args.write:
        staged=None
        try:
            with tempfile.NamedTemporaryFile(dir=HERE,delete=False) as file:
                staged=Path(file.name)
                file.write(body)
            if staged.read_bytes()!=body:
                raise ValueError("Incomplete synthetic receipt")
            staged.replace(path)
        finally:
            if staged is not None:staged.unlink(missing_ok=True)
    elif path.read_bytes().replace(b"\r\n",b"\n")!=body:
        raise SystemExit("Synthetic verification receipt differs")
    print(json.dumps({"synthetic_checks":json.loads(body)["checks_passed"],"real_agent_evaluations":0}))
