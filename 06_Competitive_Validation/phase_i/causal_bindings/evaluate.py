"""Authenticate the canonical vocabulary and evaluate explicit, bounded probe propositions."""

import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

sys.dont_write_bytecode = True
from profiles import PROFILES
from pathways import evaluate_pathways

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V=BASE.parent
T,F,U="TRUE","FALSE","UNKNOWN"
CANON="97a7d2e6c281f72383aee5110b48cb4c1f207703a03b1a3471217f84c1b465f1"
CANON_VIEW="bd53fc0aedaf80d65343e53a20ea2441c10d038876a96449e628a13a7c606295"
BUNDLE="74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
RELATIONS=("019","020","024","026","027","029","030","031","035","036","046","047","049","066","067","075","085","086")
PREDS=("P005","P006","P008","P009","P012","P013","P017","P018")


def require(ok, message):
    if not ok:raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def obj(path):
    return json.loads(path.read_bytes())


def registered():
    with (V/"provenance/domain_smoke/execution_registry.csv").open(encoding="utf-8-sig") as f:
        return {r["domain_id"]:r for r in csv.DictReader(f)}


def canonical(owner, registry):
    archive=registry["D17"]
    with owner.open("rb") as f:
        require(hashlib.file_digest(f,"sha256").hexdigest()==BUNDLE,"Owner bundle differs")
    outer_member="competitive_validation/domain_archives/"+archive["archive"]
    inner_member="BCSO_UBSRL_Autonomous_Manufacturing_v1_Executed/source/BCSO_UBSRL_RC_2.2_semantic_payload.jcs.json"
    with ZipFile(owner) as z:
        require(z.namelist().count(outer_member)==1,"Expected unique package")
        raw=z.read(outer_member)
    require(sha(raw)==archive["archive_sha256"],"Registered D17 archive differs")
    with ZipFile(io.BytesIO(raw)) as z:
        require(z.namelist().count(inner_member)==1,"Expected unique canonical source")
        payload=z.read(inner_member)
    require(sha(payload)==CANON,"Canonical bytes differ")
    c=json.loads(payload)
    wanted={f"BCSOR:{i}" for i in RELATIONS}|set(PREDS)
    actual={}
    for group,text,lab in (("predicates","definition","name"),("relations","semantics","label")):
        for term in c[group]:
            if term["id"] in wanted:
                actual[term["id"]]={"label":term[lab],"definition":term[text]}
    require(set(actual)==wanted and c["object_id"]=="BCSO-UBSRL-RC-2.2","Canonical lookup missing")
    return {"release":c["object_id"],"owner_bundle_sha256":BUNDLE,"package_member":outer_member,
            "package_sha256":archive["archive_sha256"],"payload_member":inner_member,"payload_sha256":CANON,"definitions":dict(sorted(actual.items()))}


def trit(condition):
    return U if condition is None else T if condition else F


def numeric(v):
    return type(v) in (int,float,bool) and math.isfinite(v)


def compare(a,b,claim):
    metric,direction,unit=claim
    l,r=a.get(metric),b.get(metric)
    if not numeric(l) or not numeric(r):
        return {"metric":metric,"direction":direction,"unit":unit,"reference":l if numeric(l) else None,"probe":r if numeric(r) else None,
                "delta":None,"tolerance":None,"observed_change":U,"claim":U}
    tol=0 if unit in {"Boolean","integer","flights","goods","admissions","transactions"} else max(1e-9,1e-12*max(abs(l),abs(r)))
    delta=r-l
    require(direction in {"up","down","equal"},"Invalid direction")
    return {"metric":metric,"direction":direction,"unit":unit,"reference":l,"probe":r,"delta":delta,"tolerance":tol,
            "observed_change":trit(abs(delta)>tol),"claim":trit(delta>tol if direction=="up" else delta < -tol if direction=="down" else abs(delta)<=tol)}


def evidence(path):
    return {"file":path.relative_to(V).as_posix(),"sha256":sha(path.read_bytes())}


def unpack(r):
    labels=[a["arm"] for a in r["arms"]]
    require(labels==["reference","probe"] and not r["failures"],"Unpaired or failed probe receipt")
    first,second=r["arms"]
    h1,h2=first.get("common_workload_sha256"),second.get("common_workload_sha256")
    require(h1==h2,"Mismatched exogenous workload")
    return first["metrics"],second["metrics"],h1


def authenticate(d,reg,record,proto):
    require(record.get("domain")==d,"Domain mismatch")
    for key,alt in (("inner_archive_sha256","source_archive_sha256"),("kernel_sha256","source_kernel_sha256")):
        value=record[key] if key in record else record[alt]
        require(value==reg["archive_sha256" if key=="inner_archive_sha256" else "kernel_sha256"],"Native identity mismatch")
    require(record["protocol_sha256"]==sha(proto.read_bytes()),"Protocol mismatch")


def probe(d,reg,spec):
    n=int(d[1:])
    selector=[q[0] for q in spec[1:3]]
    if n in range(13,19) or n in (28,30):
        central=n in range(13,19)
        root=BASE/"native_models"
        proto=root/("central/protocol.json" if central else "normal_protocol.json")
        path=root/("central/records" if central else "normal")/(d+".json")
        r=obj(path);authenticate(d,reg,r,proto)
        a,b=r["reference"],r["contrast"]
        if central:
            replay=root/"central/replay"/(d+".json")
            cert=obj(replay)
            repeat=trit(cert["comparison"]=="exact" and cert["scalar_record_sha256"]==sha(path.read_bytes()))
            sources=[path,proto,replay]
        else:
            repeat=U
            sources=[path,proto]
        workload=None
        repeated="published exact two-arm rerun of the named scalar receipt" if central else "archived reference check only; contrast rerun absent from this evidence set"
    else:
        root=BASE/"models";path=root/"observations"/(d+".json");proto=root/"probes.json";replay=root/"metered"/(d+".json")
        r=obj(path);s=obj(replay);authenticate(d,reg,r,proto);authenticate(d,reg,s,proto)
        a,b,workload=unpack(r);r1,r2,rh=unpack(s)
        repeat=trit(workload==rh and all(key in a and key in b and key in r1 and key in r2 and a[key]==r1[key] and b[key]==r2[key] for key in selector))
        repeated="selected scalar values checked against separately metered arms"
        sources=[path,proto,replay]
    return a,b,workload,repeat,repeated,[evidence(path) for path in sources]


def decision(spec,a,b,workload,repeat,negative_control):
    first,second=(compare(a,b,q) for q in spec[1:3])
    known=first["claim"]!=U and second["claim"]!=U
    mismatch=F in (first["claim"],second["claim"])
    reassess=T if mismatch else F if known else U
    causal=U
    if not negative_control and workload is not None and repeat==T and first["observed_change"]!=U:
        # Scoped to the named factor's instrumented comparison within this
        # deterministic simulator; no inference about individual mediators.
        causal=first["observed_change"]
    observed=[first["observed_change"],second["observed_change"]]
    responds=U if negative_control else T if T in observed else F if observed==[F,F] else U
    return {"primary":first,"secondary":second,"BCSOR:075":trit(known) if known else U,
            "BCSOR:020_response_on_either_selected_endpoint":responds,
            "BCSOR:019":F if negative_control else T,"BCSOR:047":U if negative_control else first["observed_change"],
            "BCSOR:049":first["claim"],"BCSOR:024":causal,
            "BCSOR:029":T if first["claim"]==T else F if first["claim"]==F else U,
            "BCSOR:030":T if first["claim"]==F else F if first["claim"]==T else U,
            "BCSOR:067":T if mismatch else U,
            "P006_numeric_reanalysis":T if known else U,"P013_selected_two_arm_native_replay":repeat,
            "P017_local_differential_reopened":reassess,"P018_native_execution":U}


def build():
    regs=registered()
    require(set(regs)==set(PROFILES) and len(regs)==30,"Domain mismatch")
    obligation_path=BASE/"ontology/domain_obligations.json"
    native_bounds={r["domain_id"]:r for r in obj(obligation_path)["rows"]}
    lineage_path=BASE/"ontology/native_lineage.json"
    lineage={r["domain"]:r for r in obj(lineage_path)["domains"]}
    rows=[];data={}
    for d,spec in PROFILES.items():
        a,b,common,repeat,definition,src=probe(d,regs[d],spec)
        measurement=decision(spec,a,b,common,repeat,d=="D26")
        data[d]=(a,b)
        gap=native_bounds[d]
        rows.append({"domain":d,"system":regs[d]["domain"],"intervention":spec[0],
                     "kernel_sha256":regs[d]["kernel_sha256"],"source_observations":src,"common_exogenous_input_sha256":common,
                     "replay_scope":definition,"profile":measurement,
                     "falsifier":f"A paired {spec[1][0]} change inconsistent with '{spec[1][1]}' within the recorded numerical tolerance refutes that response proposition on this fixture.",
                     "further_diagnosis":spec[3],"differential_action":"reopen the listed explanation and request the discriminating observations" if measurement["P017_local_differential_reopened"]==T else "retain existing differential; neither selected observation triggered reopening" if measurement["P017_local_differential_reopened"]==F else "await interpretable observations",
                     "BCSOR:031":"Registered archive, kernel, originating protocol and observation receipt linked by digest.",
                     "BCSOR:046":"Retrospective analyst response hypotheses stated in primary and secondary; the original native intervention protocol preceded its numerical outcomes.",
                     "BCSOR:066":"Only these settings, horizon, observed metrics and original modeled units. Numerical tolerance distinguishes reported values only.",
                     "BCSOR:085":"Paired probe minus reference on the named primary endpoint, conditional on this native fixture.",
                     "BCSOR:086":"Deterministic replay, fixed other settings, common exogenous inputs and comparable units are needed for a fixture-level causal interpretation.",
                     "BCSOR:026_mediation":U,"BCSOR:036_unique_causal_diagnosis":U,
                     "P005_full_reserve":U,"missing_reserve_evidence":gap["reserve_profile_evidence_needed"],
                     "P008_all_obligations":U,"missing_obligation_evidence":gap["critical_obligation_evidence_needed"],
                     "P009_holistic_recovery":U,"missing_safety_evidence":gap["safety_evidence_needed"],
                     "P012_external_mapping_entitled":U,"P018_generalized_mechanism_matched":U,
                     "canonical_payload_in_root_or_descendants":lineage[d]["exact_payload_present"]})
    deep=evaluate_pathways(BASE,data)
    for row in rows:
        row["pathway_evidence_ids"]=[x["id"] for x in deep if row["domain"] in x["domains"]]
    counts={key:dict(sorted(Counter(r["profile"][key] for r in rows).items()))
            for key in ("BCSOR:019","BCSOR:020_response_on_either_selected_endpoint","BCSOR:047","BCSOR:049","BCSOR:024","BCSOR:067","P006_numeric_reanalysis","P013_selected_two_arm_native_replay","P017_local_differential_reopened")}
    code={name:sha((HERE/name).read_bytes().replace(b"\r\n",b"\n")) for name in ("evaluate.py","profiles.py","pathways.py")}
    return {"canonical_payload_sha256":CANON,"binding_source_sha256_normalized_lf":code,"boundary_sources":[evidence(obligation_path),evidence(lineage_path)],
            "application_profiles":{
                "authority":"Retrospective engineering analysis of registered synthetic fixtures. Reproduction of this adapter does not authenticate a native ontology decision or grant field authority.",
                "P006_numeric_reanalysis":"Use is finite recorded-pair arithmetic. Freshness is identity with the recorded protocol revision; scope is these two finite fields. Source registration and protocol digests establish provenance; receipt digests and saved-report replay check integrity. Same-origin arms are explicitly allowed for this arithmetic use. The comparison uses the displayed precision with a declared tolerance; field measurement uncertainty or external causal evidence is outside this profile.",
                "P013_selected_two_arm_native_replay":"The material result is this bounded two-field normative assessment, under the frozen profiles, analysis authority, schema and logic pinned above. A separate execution must also reproduce both native scalar projections (or an exact two-arm replay must attest the primary receipt digest). An archived reference-arm match alone is insufficient.",
                "P017_local_differential_reopened":"A recorded failure of either of the two specified directional hypotheses opens the alternative explanation named in the domain row and requests the discriminating observation. With no such failure and complete data this particular trigger is false; all other possible reassessment triggers remain untested.",
                "BCSOR:024":"Proposition is narrowly that the named intervention caused a detectable difference on the primary recorded scalar in this deterministic fixture under the declared fixed-input construction. Require identical non-null workload digests and independently reproduced arm projections. Null here refers to the recorded numerical response, not absence of all mechanisms."},
            "interpretation":"Retrospective deterministic evaluations of the published simulator observations. TRUE, FALSE and UNKNOWN belong to the precise claim and profile. A one-case counterexample is sufficient to refute a universal response, but a matched pair alone does not identify a mediator or authorize external transport.",
            "domain_count":len(rows),"counts":counts,"domains":rows,"pathway_evaluations":deep}


def file_report(path, report, write):
    encoded=(json.dumps(report,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
    if not write:
        require(path.read_bytes().replace(b"\r\n",b"\n")==encoded,"Receipt mismatch: "+path.name);return
    staged=None
    try:
        with tempfile.NamedTemporaryFile(dir=HERE,delete=False) as f:
            staged=Path(f.name);f.write(encoded)
        require(staged.read_bytes()==encoded,"Truncated receipt")
        staged.replace(path)
    finally:
        if staged is not None:staged.unlink(missing_ok=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--owner",type=Path);p.add_argument("--write",action="store_true");args=p.parse_args()
    canon_path=HERE/"canonical_definitions.json"
    require(not args.write or args.owner,"Regeneration requires the registered owner bundle")
    if args.owner:file_report(canon_path,canonical(args.owner,registered()),args.write)
    else:require(obj(canon_path)["payload_sha256"]==CANON and sha(canon_path.read_bytes().replace(b"\r\n",b"\n"))==CANON_VIEW,"Wrong canonical witness")
    report=build()
    file_report(HERE/"results.json",report,args.write)
    print(json.dumps({"domains":len(report["domains"]),"pathway_evaluations":len(report["pathway_evaluations"]),"counts":report["counts"]}))


if __name__=="__main__":
    main()
