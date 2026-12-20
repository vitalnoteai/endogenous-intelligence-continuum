"""Check the stored projection commitments and exercise the observer on synthetic streams."""

from dataclasses import dataclass, make_dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from types import SimpleNamespace
from unittest.mock import patch

import observe


HERE = Path(__file__).resolve().parent
PHASE = HERE.parent
EXPECTED = {
    "D06": "historical_bank",
    "D13": "bus_demand supply_availability ac_outages dc_outages",
    "D14": "server_demand wet_bulb events dry_bulb",
    "D16": "exogenous_scenario_panel",
    "D17": "arrivals stage_durations intrinsic_quality",
    "D18": "hourly_crew_and_environment_conditions",
    "D19": "fleet_exogenous_panel",
    "D20": "passenger_offer_matrix offered_work_by_mode",
    "D21": "offered_train_manifest",
    "D24": "hourly_influent_flow_quality_and_conditions",
    "D27": "exogenous_profile",
    "D28": "offered_tower_rates radio_capacities",
    "D30": "offered_payment_instructions",
}
DIFFERING = {("D13","bus_demand"), ("D14","dry_bulb"), ("D21","offered_train_manifest")}
COLLECTION_SHA = "00f68a4baac70f15c4d680e6552b1452ef0c46b41e980af8d03de5cab7695f13"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_bytes())


def guard_stream(result, count, different, where):
    keys={"samples_per_arm","positions_differing","reference_sha256","probe_sha256"}
    require(set(result)==keys, where+" field set")
    require(type(result["samples_per_arm"]) is int and result["samples_per_arm"]==count, where+" sample count")
    n=result["positions_differing"]
    require(type(n) is int and n==different and 0<=n<=count, where+" difference count")
    a,b=result["reference_sha256"],result["probe_sha256"]
    require(all(isinstance(x,str) and re.fullmatch("[0-9a-f]{64}",x) for x in (a,b)), where+" digest format")
    require((a==b)==(n==0), where+" digest/count mismatch")


def check_records():
    directory=HERE/"records"
    files={p.stem:p for p in directory.glob("*.json")}
    require(set(files)==set(EXPECTED)==set(observe.PROJECTIONS),"Domain inventory differs")
    registry=read(PHASE.parent/"phase1/source/source_map.json")["rows"]
    sources={r["domain_id"]:r for r in registry}
    checkpoint={r["domain"]:r for r in read(PHASE/"checkpoint.json")["domains"]}
    reports={}
    streams=positions=changed=0
    for domain,names in EXPECTED.items():
        report=read(files[domain])
        reports[domain]=report
        require(set(report)=={"domain","kernel_sha256","source_fixture","observation_function","streams"},
                domain+" record fields")
        require(report["domain"]==domain,domain+" report identity")
        path=checkpoint[domain]["native_case_receipt"]
        require(report["source_fixture"]==path,domain+" historic fixture path")
        fixture=read(PHASE/path)
        kernel=fixture.get("source_kernel_sha256",fixture.get("kernel_sha256"))
        require(report["kernel_sha256"]==kernel==sources[domain]["registered_kernel_sha256"],domain+" kernel identity")
        function,selectors=observe.PROJECTIONS[domain]
        require(report["observation_function"]==function,domain+" observation function")
        require(set(names.split())==set(selectors)==set(report["streams"]),domain+" stream inventory")
        for name,values in report["streams"].items():
            count=48 if domain in ("D18","D24") else 1
            different=int((domain,name) in DIFFERING)
            guard_stream(values,count,different,domain+"/"+name)
            streams+=1
            positions+=count
            changed+=different
    require((streams,positions,changed)==(23,117,3),"Unexpected panel totals")
    payload=json.dumps(reports,sort_keys=True,separators=(",",":")).encode()
    require(sha256(payload).hexdigest()==COLLECTION_SHA,"Captured collection content changed")
    return len(reports),streams,positions,changed


def encoded(value):
    return observe.dump(observe.encode(value))


def fixture_sample(value):
    return value


def fixture_boundary(values):
    return [fixture_sample(v) for v in values]


def synthetic_observation(left,right):
    mod=SimpleNamespace(__file__=__file__,sample=fixture_sample,boundary=fixture_boundary)
    def invoke():
        return [fixture_boundary(values) for values in (left,right)],{}
    with patch.dict(observe.PROJECTIONS,{"fixture":("sample",{"value":"return"})}), \
            patch.dict(observe.BOUNDARIES,{"fixture":"boundary"}):
        return observe.fingerprint("fixture",mod,invoke)[2]["value"]


def expect_rejection(function,error):
    try:
        function()
    except error:
        return
    raise ValueError("Negative control failed to reject the test input")


def controls():
    # Independent expectations use the exact native wire bytes for elementary samples.
    def integer_stream_hash(values):
        hashes=[sha256(str(v).encode("ascii")).hexdigest() for v in values]
        return sha256(('["'+'","'.join(hashes)+'"]').encode("ascii")).hexdigest()
    a=[8,11,3,11]
    for b,n in [(a,0),([8,12,3,11],1),([11,8,3,11],2)]:
        result=synthetic_observation(a,b)
        guard_stream(result,len(a),n,"synthetic")
        require(result["reference_sha256"]==integer_stream_hash(a) and result["probe_sha256"]==integer_stream_hash(b),
                "Ordered nested SHA-256 commitment differs")
    expect_rejection(lambda:synthetic_observation(a,a[:-1]),ValueError)
    expect_rejection(lambda:synthetic_observation([],[]),ValueError)
    baseline=synthetic_observation([1],[2])
    for item in (dict(baseline,positions_differing=0),dict(baseline,probe_sha256=baseline["reference_sha256"]),
                 dict(baseline,samples_per_arm=True),dict(baseline,reference_sha256="invalid")):
        expect_rejection(lambda:guard_stream(item,1,1,"corruption"),ValueError)

    require(encoded({"x":{3,1},"y":2})==encoded({"y":2,"x":{1,3}}),"Unordered canonicalization")
    for a,b in [([1,2],[2,1]),([1,2],(1,2)),({1,2},frozenset({1,2})),({1:"v"},{"1":"v"}),
                (1,True),(1,1.0),("a","á")]:
        require(encoded(a)!=encoded(b),"Type, position or value collapsed")
    expect_rejection(lambda:encoded(float("nan")),ValueError)
    expect_rejection(lambda:encoded(object()),TypeError)

    @dataclass
    class Sample:
        v:int
    second=make_dataclass("Second",[("v",int)])
    require(encoded(Sample(1))!=encoded(second(1)) and encoded(Sample(1))!=encoded(Sample(2)),
            "Dataclass name or value collapsed")

    class Array:
        def __init__(self,dtype,shape,values):
            self.dtype,self.shape,self.values=dtype,shape,values
        def tolist(self):
            return self.values
    arr=Array("int32",(2,),[1,2])
    for other in (Array("int64",(2,),[1,2]),Array("int32",(1,2),[[1,2]]),Array("int32",(2,),[1,3])):
        require(encoded(arr)!=encoded(other),"Array type, shape or content collapsed")

    class Frame:
        def __init__(self,column,index):
            self.columns=[column]
            self.index=index
        def to_dict(self,orient):
            require(orient=="tight","Frame annotation missing")
            return dict(columns=self.columns,index=[self.index],data=[[5]],index_names=[None],column_names=[None])
    require(encoded(Frame("x",0))!=encoded(Frame("x",1)) and encoded(Frame("x",0))!=encoded(Frame("y",0)),
            "Frame axes collapsed")


if __name__=="__main__":
    domains,streams,positions,changed=check_records()
    controls()
    print(f"Verified {domains} domains and {streams} streams with {positions} positions per arm. "
          f"{changed} positions differed. Encoding, monitor and corruption controls passed.")
