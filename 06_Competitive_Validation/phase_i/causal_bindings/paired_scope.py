"""Retain the original ontology results and audit separately the narrower observed-input contrasts."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE = HERE.parent

# These changes alter offered work or the requested specification. D26 is an identity control.
EXCLUSIONS = {"D01":"different arithmetic request", "D06":"different requested strength",
              "D13":"different bus demand", "D21":"different train manifest",
              "D26":"no intervention", "D29":"different offered service"}
# Profiles name the exact controlled exogenous projections, excluding only declared interventions.
CONTROLS = {
    "D14":("server_demand","wet_bulb","events"),
    "D15":("planned_charge_window","scheduled_output_kw"),
    "D16":("exogenous_scenario_panel",),
    "D17":("arrivals","stage_durations","intrinsic_quality"),
    "D18":("hourly_crew_and_environment_conditions",),
    "D19":("fleet_exogenous_panel",),
    "D20":("passenger_offer_matrix","offered_work_by_mode"),
    "D23":("offered_demand_matrix",),
    "D24":("hourly_influent_flow_quality_and_conditions",),
    "D27":("exogenous_profile",),
    "D28":("offered_tower_rates","radio_capacities"),
    "D30":("offered_payment_instructions",),
}
SETTINGS = {"D14":"dry_bulb","D15":"reserve_fraction","D23":"requested_overload_multiplier"}


def read(file):
    return json.loads(file.read_bytes())


def need(ok, message):
    if not ok:
        raise ValueError(message)


def assess(d, streams, matched_replay, change):
    if d in EXCLUSIONS or not matched_replay:
        return "UNKNOWN"
    controls = CONTROLS[d]
    setting = SETTINGS.get(d)
    if set(streams) != set(controls) | ({setting} if setting else set()):
        return "UNKNOWN"
    for key,values in streams.items():
        left = values.get("reference_sha256") or values["reference"]["sha256"]
        right = values.get("probe_sha256") or values["probe"]["sha256"]
        if len(left)!=64 or len(right)!=64 or (left!=right)!=(key==setting):
            return "UNKNOWN"
    return change


def build():
    inputs = read(HERE/"results.json")["domains"]
    observed = read(PHASE/"resource_dependencies/observed/findings.json")["domains"]
    need([r["domain"] for r in inputs]==[r["domain"] for r in observed], "Incomplete return coverage")
    rows = []
    for r in inputs:
        d = r["domain"]
        meter = PHASE/"resource_accounting/readings"/(d+".json")
        reading = read(meter)
        need(r["kernel_sha256"]==reading["kernel_sha256"] and reading["domain"]==d, "Kernel differs")
        repeated = reading["original_scalar_endpoints_reproduced"] is True
        evidence = r["source_observations"][0]["file"]
        what = r["profile"]["primary"]
        effect = r["profile"]["BCSOR:024"]
        scope = "original common-input hash"
        if d in EXCLUSIONS or d in CONTROLS:
            file, = list((PHASE/"input_matches").glob("**/records/"+d+".json"))
            record = read(file)
            need(record["kernel_sha256"]==r["kernel_sha256"], "Input identity mismatch")
            effect = assess(d, record["streams"], repeated, what["observed_change"])
            scope = "ineligible for equal-offer effect" if d in EXCLUSIONS else "declared projections only"
            evidence = "phase_i/"+file.relative_to(PHASE).as_posix()
        else:
            need(r["common_exogenous_input_sha256"] and repeated, "Common input or replay absent")
        rows.append({"domain":d,"scope":scope,"evidence":evidence,
                     "input_evidence_sha256":hashlib.sha256((PHASE.parent/evidence).read_bytes()).hexdigest(),
                     "intervention":r["intervention"],"metric":what["metric"],
                     "primary_difference":what["delta"], "declared_controls":list(CONTROLS.get(d,())),
                     "exclusion":EXCLUSIONS.get(d), "BCSOR:024_original":r["profile"]["BCSOR:024"],
                     "BCSOR:024_conditional_model_contrast":effect,
                     "P013_scalar_replay_with_terminal_capture":"TRUE" if repeated else "UNKNOWN"})
    return {"proposition":"Changing the specified parameter changes the primary scalar above its original tolerance under the declared deterministic fixture and recorded exogenous controls.",
            "assumptions":"Original kernel and configuration, deterministic inputs outside the stated perturbation, identical selected workload projections and exact scalar replay. These controls establish a local model contrast only. Unrecorded conditions remain outside this profile.",
            "conditional_counts":dict(Counter(r["BCSOR:024_conditional_model_contrast"] for r in rows)),
            "domains":rows}


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    a,b="a"*64,"b"*64
    stream={"reference_sha256":a,"probe_sha256":a}
    changed=dict(stream,probe_sha256=b)
    need(assess("D30",{"offered_payment_instructions":changed},True,"TRUE")=="UNKNOWN","Changed offers")
    need(assess("D30",{"offered_payment_instructions":stream},False,"TRUE")=="UNKNOWN","Missing replay")
    need(assess("D14",{"dry_bulb":changed},True,"TRUE")=="UNKNOWN","Missing controls")
    need(assess("D21",{},True,"TRUE")=="UNKNOWN","Different request admitted")
    report=build()
    path=HERE/"paired_scope.json"
    if args.write:
        path.write_bytes((json.dumps(report,indent=2,allow_nan=False)+"\n").encode())
    need(read(path)==report,"Stored conditional profile differs")
    print(report["conditional_counts"])
