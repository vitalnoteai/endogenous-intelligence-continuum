"""Accounting, effect-modification and counterexample tests on recorded outcomes."""

import csv
import gzip
import hashlib
import io
import json
import math


def test(proposition, observed, expected, tolerance):
    if observed is None or expected is None or not math.isfinite(observed) or not math.isfinite(expected):
        decision="UNKNOWN"
    else:
        decision="TRUE" if abs(observed-expected)<=tolerance else "FALSE"
    return {"proposition":proposition,"observed":observed,"expected":expected,"absolute_tolerance":tolerance,"truth":decision}


def resource_account(a,b,net,first,second,unit,tol):
    change=lambda k:b[k]-a[k]
    return test(f"The change in {net} equals the change in {first} minus the change in {second} ({unit}).",
                change(net),change(first)-change(second),tol)


def energy_partition(a,b):
    return test("The increase in unserved energy equals the reduction in delivered energy (kWh).",
                b["unserved_kwh"]-a["unserved_kwh"],a["delivered_kwh"]-b["delivered_kwh"],1e-8)


def interaction(arms):
    needed=("reference","evaporation_only","storage_only","both")
    if any(k not in arms for k in needed):
        return {"interaction":None,"truth":"UNKNOWN","balance_residuals":[]}
    spill=[];balances=[]
    for low,high in (("evaporation_only","reference"),("both","storage_only")):
        delta=lambda k:arms[low][k]-arms[high][k]
        spill.append(delta("spill"))
        balances.append(math.fsum((-delta("evaporation"),-delta("spill"),-delta("gross_fresh_draw"),
                                   -delta("terminal_reservoir"),delta("initial_reservoir"))))
    diff=spill[1]-spill[0]
    return {"interaction":diff,"spill_change_by_capacity":spill,"balance_residuals":balances,
            "truth":"UNKNOWN" if any(abs(v)>1e-7 for v in balances) else "TRUE" if abs(diff)>1e-7 else "FALSE"}


def checked_source(path,root):
    return {"file":path.relative_to(root.parent).as_posix(),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}


def evaluate_pathways(base, data):
    rows=[]
    def add(name,domains,claims,diagnosis,still_unknown,extra=()):
        for claim in claims:
            truth=claim.pop("truth")
            claim["proposition_truth"]=truth
            term=claim.get("canonical_relation",claim.get("canonical_predicate"))
            if term=="BCSOR:035":
                claim["canonical_assertion"]="This arithmetic test distinguishes satisfaction from failure of the stated functional prediction."
                claim["canonical_assertion_truth"]="TRUE" if truth!="UNKNOWN" else "UNKNOWN"
            elif term=="BCSOR:067":
                claim["canonical_assertion"]="A counterexample to the stated generalization is witnessed in the observations."
                claim["canonical_assertion_truth"]="TRUE" if truth=="FALSE" else "UNKNOWN"
            elif term=="P009":
                claim["canonical_assertion"]="Holistic recovery in the positive-service-gate cases."
                claim["canonical_assertion_truth"]="UNKNOWN"
            else:
                claim["canonical_assertion"]=claim.get("proposition",claim.get("use"))
                claim["canonical_assertion_truth"]=truth
        rows.append({"id":name,"domains":domains,"evaluations":claims,"interpretation":diagnosis,
                     "unresolved":still_unknown,"additional_artifacts":[checked_source(p,base) for p in extra]})

    # The shared executable does not make unlike units commensurate.
    response={d:data[d][1]["critical_missed"]-data[d][0]["critical_missed"] for d in ("D02","D03","D04")}
    claims=[{"canonical_relation":"BCSOR:067","proposition":"Halving the mobilization rating strictly increases missed critical service in every one of these three profiles.",
             "truth":"FALSE" if any(v<=1e-9 for v in response.values()) else "TRUE",
             "paired_deltas_in_profile_units":{d:{"value":v,"unit":u} for (d,v),u in zip(response.items(),("requests","MWh","m3"))}}]
    add("shared_kernel_context",["D02","D03","D04"],claims,
        "The queued service profile supplies a counterexample to universal strict worsening; the two instantaneous profiles show increases. Different units prohibit numerical pooling.",
        "The three profiles also differ in demand and parameters. This comparison alone cannot identify queue semantics as the causal moderator or transport effects between physical domains.")
    # Effect modification requires four cells and an independent stock-flow
    # identity. A difference in spill on its own would be inadequate.
    reservoir=base/"diagnostics/reservoir/results.json"
    d=json.loads(reservoir.read_bytes())
    arms=d["full_period"]["arms"]
    mod=interaction(arms)
    same_initial=all(arms[k]["initial_reservoir"]==375 for k in arms)
    valid=bool(d["all_diagnostic_checks_passed"] and same_initial and len(d["decades_from_continuous_runs"])==10)
    scope=mod["truth"] if valid else "UNKNOWN"
    add("storage_moderates_spill",["D05"],
        [{"canonical_relation":"BCSOR:027","proposition":"Installed capacity modifies the lower-evaporation spill response on this 100-year common-stock trajectory.",
          "truth":scope,**{k:v for k,v in mod.items() if k!="truth"},"unit":"1e8 m3"},
         {"canonical_predicate":"P018","use":"Accept the named storage/evaporation interaction for this source-backed accounting explanation.",
          "profile_threshold":"Four native menu cells, common initial water and forcing, passing native feasibility and mass-balance checks, a non-null spill interaction above 1e-7 units, plus reconciliation of additional spill, withdrawal and end stock at each capacity.",
          "truth":scope if scope=="TRUE" else "UNKNOWN"}],
        "The native capacity setting modifies the spill response. Both observed withdrawal and spill can absorb saved evaporation; the 100-year terminal-storage changes are essentially zero.",
        "Mediation of real water delivery, physical operating costs and transfer to another hydrologic history remain unknown.",[reservoir])

    materials=base/"diagnostics/materials"
    saved=json.loads((materials/"results.json").read_bytes())
    raw=gzip.decompress((materials/"row_classification.csv.gz").read_bytes())
    if hashlib.sha256(raw).hexdigest()!=saved["row_classifications_sha256_uncompressed"]:
        raise ValueError("Material classification hash mismatch")
    inventory=list(csv.DictReader(io.StringIO(raw.decode())))
    if len(inventory)!=850:raise ValueError("Incomplete material census")
    calcs=[]
    for target in (35,40):
        eligible=[r for r in inventory if int(r["target_mpa"])==target and r["retained_strength_policy_eligible"]=="True"]
        wins=sum(int(r["cost_change_sign"])<=0 and int(r["gwp_change_sign"])<=0 and
                 (int(r["cost_change_sign"])<0 or int(r["gwp_change_sign"])<0) for r in eligible)
        calcs.append({"canonical_relation":"BCSOR:035","proposition":"A different retained-strength eligible measured recipe jointly improves the two proxies.",
                      "target_MPa":target,"eligible_alternatives":len(eligible),"improving_rows":wins,"truth":"TRUE" if wins else "FALSE"})
    add("measured_candidate_set",["D06"],calcs,
        "A finite census discriminates between an already-recorded dominating option and absence of one under these original constraints.",
        "It does not identify an unavoidable material tradeoff, a new undiscovered recipe, actual prices or qualified durability.",
        [materials/"results.json",materials/"row_classification.csv.gz"])

    a,b=data["D07"]
    add("administrative_cash_identity",["D07"],[dict(resource_account(a,b,"net_contribution_usd","recognized_revenue_usd","operating_expenses_usd","USD",.025),canonical_relation="BCSOR:035"),
        dict(test("Admission count was unchanged on this pair.",b["admissions_count"]-a["admissions_count"],0,0),canonical_relation="BCSOR:049")],
        "The observed net change reconciles to recognized revenue less expense; an admission increase is unnecessary to explain the arithmetic.",
        "The identities alone do not identify every causal component of revenue or patient outcomes.")
    a,b=data["D12"]
    add("expense_scaling",["D12"],[dict(test("A 10% multiplier change scales the entire recorded expense total by 10%.",b["total_cost_usd"],a["total_cost_usd"]*1.1,1e-6),canonical_relation="BCSOR:067"),
        dict(test("The change in reported per-completion cost equals the total-cost change divided by unchanged completed services (USD/completion).",
                  b["cost_per_transplanted_usd"]-a["cost_per_transplanted_usd"],(b["total_cost_usd"]-a["total_cost_usd"])/a["transplanted"]
                  if a["transplanted"]==b["transplanted"] and a["transplanted"]>0 else None,1e-8),canonical_relation="BCSOR:035")],
        "Whole-total uniform scaling is falsified on this pair. Per-completion accounting is reproducible at fixed observed throughput.",
        "A fixed-plus-variable price model is a candidate. Its components require an itemized ledger or independent factor interventions.")
    a,b=data["D13"]
    add("grid_power_balance",["D13"],[dict(test(f"Generation less served power agrees with reported total losses in the {arm} dispatch (GW).",
         s["generation_GW"]-s["served_GW"],s["total_loss_GW"],1e-3),canonical_relation="BCSOR:049") for arm,s in (("reference",a),("probe",b))],
        "Both dispatch points can be checked directly against the aggregate loss ledger at 0.001 GW accounting resolution.",
        "This check does not certify operational grid safety, whole-network reserve or a causal bottleneck.")
    add("battery_service_ledger",["D15"],[dict(energy_partition(*data["D15"]),canonical_relation="BCSOR:035")],
        "The modeled reduction in energy delivered on this fixed request is accounted for by additional unserved energy.",
        "Neither reserve accessibility beyond the test interval nor lifecycle safety is established.")
    manufacturing=base/"diagnostics/manufacturing/results/report.json"
    m=json.loads(manufacturing.read_bytes())
    contrasts=m["contrasts"]
    delayed=sum(x["shift_shipped_delta"]!=0 for x in contrasts)
    permanent=sum(x["full_shipped_delta"]!=0 for x in contrasts)
    counter=sum(x["shift_shipped_delta"]!=0 and x["full_shipped_delta"]==0 for x in contrasts)
    add("shift_boundary_vs_completion",["D17"],[{"canonical_relation":"BCSOR:067","proposition":"Every changed cutoff shipment count persists after clearance.",
        "truth":"FALSE" if counter else "TRUE" if delayed else "UNKNOWN","native_seeds":len(contrasts),"cutoff_difference_cases":delayed,
        "post_clearance_difference_cases":permanent,"counterexample_count":counter,"matched_orders":m["matched_orders"]}],
        "Matched-order follow-up separates a time-window throughput effect from a lasting completion difference on the tested cohort.",
        "Ultimate real service, other demand conditions and downstream obligations remain unmeasured.",[manufacturing])
    a,b=data["D18"]
    add("finite_water_stock_offset",["D18"],[dict(test("Changing initial water by -35 kg translates the minimum observed potable inventory by -35 kg.",b["min_potable_kg"]-a["min_potable_kg"],-35,1e-8),canonical_relation="BCSOR:049")],
        "The finite two-day minimum reflects the stock offset under this fixture.",
        "Longer-run replenishment or accessibility cannot be inferred from this translation.")
    a,b=data["D21"]
    add("freight_denominator",["D21"],[dict(test(f"Completion percentage equals delivered divided by created in the {arm} run.",
        s["completion_pct"],100*s["delivered"]/s["created"],1e-8),canonical_relation="BCSOR:035") for arm,s in (("reference",a),("probe",b))],
        "More trains were delivered while the completion percentage fell. The larger created cohort explains the apparent disagreement between these endpoints.",
        "A particular bottleneck or an acceptable delivery deadline requires separately matched train histories.")
    a,b=data["D22"]
    add("tariff_vs_total_cost",["D22"],[dict(test("A 25% electricity tariff increase scales all port operating cost by 25% (million USD).",
        b["operating_cost_musd"],1.25*a["operating_cost_musd"],.002),canonical_relation="BCSOR:067")],
        "The total expense response is smaller than uniform tariff scaling in the paired model.",
        "The independent contribution of each cost category remains unknown without the detailed source/meter ledger.")
    availability=base/"ontology/service_assessment.json"
    panel=json.loads(availability.read_bytes())["series"]
    normal=sum(r["service_criterion"]=="TRUE" for r in panel)
    unclosed=sum(r["service_criterion"]=="TRUE" and r["P009_scoped"]=="UNKNOWN" for r in panel)
    add("availability_vs_holistic_recovery",["D29"],[{"canonical_predicate":"P009","proposition":"All recorded positive stability gates also establish holistic recovery.",
        "scope":"Entailment from this evidence only","truth":"FALSE" if unclosed else "UNKNOWN","native_series":len(panel),"service_gate_positive":normal,"positive_with_unresolved_holistic_recovery":unclosed}],
        "The passive availability series supplies evidence for service normalization. Positive service gates and unresolved holistic recovery coexist.",
        "The truth of holistic recovery in each such case remains unknown; the insufficiency of a proposed inference is demonstrable.",[availability])
    return rows
