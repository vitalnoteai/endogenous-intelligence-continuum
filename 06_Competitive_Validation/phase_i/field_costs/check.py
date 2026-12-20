"""Reproduce annual operating exposure and costs from pinned public records without network access."""
import argparse
from calendar import monthrange
from datetime import date, datetime
from decimal import Decimal as D
import csv
import gzip
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

sys.dont_write_bytecode = True
from extract import HERE, NET_COLUMNS, RECORDS, require, sha

ANCHORS = HERE.parent / "field_anchors"
OUT = HERE / "results.json"
INPUTS_SHA = "506c96add51b1d0c54152f374d87fbea0237078dcfa397c4958c29f625f8b1b2"
PROTOCOL_SHA = "5701d78de394592799d6884082e84644de75995d33b45a673d4e8e597d9df9de"
M3_PER_MGAL = D("3785.411784")


def slots(start):
    return [date(start.year + (start.month+i-1)//12, (start.month+i-1)%12+1, 1) for i in range(12)]


def calendar_total(rows, start):
    months = slots(start)
    selected = [r for r in rows if date.fromisoformat(r["end"]).replace(day=1) in months]
    if len(selected)!=12 or len({r["end"][:7] for r in selected})!=12:
        return None
    if any(r["MGD"] is None for r in selected):
        return None
    total = sum(D(r["MGD"])*r["days"] for r in selected)
    days = sum(r["days"] for r in selected)
    return {"from":start.isoformat(),"through":max(r["end"] for r in selected),"days":days,
            "derived_million_US_gallons":str(total),"derived_m3":str(total*M3_PER_MGAL),
            "derived_daily_MGD":str(round(total/days,9))}


def epa_flows(anchors):
    all_rows = []
    for source in anchors["D24"]["sources"]:
        filename = source["url"].split("/")[-1]
        data = (ANCHORS / filename).read_bytes()
        require(sha(data)==source["sha256"],"EPA download changed")
        with ZipFile(io.BytesIO(data)) as z, z.open(filename.replace("_LIMITS.zip",".csv")) as member:
            for r in csv.DictReader(io.TextIOWrapper(member,encoding="utf-8-sig")):
                fields = {"EXTERNAL_PERMIT_NMBR":"DC0021199","PERM_FEATURE_NMBR":"002",
                    "PARAMETER_CODE":"50050","STATISTICAL_BASE_CODE":"MK","MONITORING_LOCATION_CODE":"1",
                    "LIMIT_SET_DESIGNATOR":"A"}
                if not all(r[k]==v for k,v in fields.items()):
                    continue
                end = datetime.strptime(r["MONITORING_PERIOD_END_DATE"],"%m/%d/%Y").date()
                if not date(2021,10,1)<=end<=date(2022,12,31):
                    continue
                good = (end.day==monthrange(end.year,end.month)[1] and r["DMR_SAMPLE_TYPE_CODE"]=="MS"
                        and r["DMR_FREQ_OF_ANALYSIS_CODE"]=="99/99" and r["DMR_VALUE_QUALIFIER_CODE"]=="="
                        and r["DMR_UNIT_DESC"]==r["LIMIT_UNIT_DESC"]=="MGD" and not r["NODI_CODE"]
                        and r["DMR_VALUE_NMBR"]!="")
                all_rows.append({"end":end.isoformat(),"days":end.day,"MGD":r["DMR_VALUE_NMBR"] if good else None,
                                 "DMR_value_id":r["DMR_VALUE_ID"],"source":filename})
    all_rows.sort(key=lambda r:r["end"])
    existing = {item["end"]:item for item in anchors["D24"]["monthly"]}
    for row in all_rows:
        if row["end"][:4]=="2022":
            old = existing[row["end"]]
            require(row["MGD"]==old["flow_MGD"] and row["DMR_value_id"]==old["flow_DMR_value_ID"],
                    "Original 2022 monitoring record differs")
    return all_rows


def normalized(numerator, numerator_window, denominator):
    if not denominator or numerator_window != (denominator["from"],denominator["through"]):
        return None
    volume = D(denominator["derived_m3"])
    if volume<=0:
        return None
    return str(round(D(numerator)/volume,9))


def generation(sheet):
    plant_rows = []
    for item in sheet["rows"]:
        row = item["cells"]
        require(set(NET_COLUMNS+["CR"]).issubset(item["numeric_columns"]),"Missing generation value")
        require(row["CS"]=="2022" and row["R"] in ("A","M"),"Unexpected year or reporting frequency")
        months = [D(row[c]) for c in NET_COLUMNS]
        annual = D(row["CR"])
        plant_rows.append({"id":row["A"],"name":row["D"],"operator":row["E"],"state":row["G"],
            "prime_mover":row["N"],"fuel":row["O"],"frequency":row["R"],"row":item["row"],
            "monthly_MWh":months,"annual_MWh":annual,"sum_minus_annual_MWh":str(sum(months)-annual)})
    return plant_rows


def grouped(rows, included):
    matching = [r for r in rows if (r["id"],r["state"],r["prime_mover"],r["fuel"]) in included]
    require(len(matching)==len(included) and len({(r["id"],r["fuel"]) for r in matching})==len(included),
            "Missing or duplicate generator row")
    require(all(r["frequency"]=="M" for r in matching),"Annual respondent cannot provide measured monthly records")
    months = [sum(r["monthly_MWh"][i] for r in matching) for i in range(12)]
    annual = sum(r["annual_MWh"] for r in matching)
    return {"reported_annual_MWh":str(round(annual,3)),
            "sum_months_minus_annual_MWh_unrounded":str(sum(months)-annual),
            "source_rows":[r["row"] for r in matching],"monthly_MWh":[str(round(m,3)) for m in months]}


def synthetic_controls(flow, fy, cy, source_rows):
    partial = [r for r in flow if r["end"]!="2022-09-30"]
    bad = [{**r,"MGD":None} if r["end"]=="2022-08-31" else r for r in flow]
    checks = {"missing_month":calendar_total(partial,date(2022,1,1)) is None,
              "duplicate_month":calendar_total(flow+[flow[-1]],date(2022,1,1)) is None,
              "unqualified_flow":calendar_total(bad,date(2022,1,1)) is None,
              "mismatched_FY_CY":normalized(1,(fy["from"],fy["through"]),cy) is None,
              "zero_exposure":normalized(1,(fy["from"],fy["through"]),{**fy,"derived_m3":"0"}) is None}
    control_row = next(r for r in source_rows if r["id"]=="154")
    key = {("154","NV","HY","WAT")}
    for name, changed in (("annual_only",[{**control_row,"frequency":"A"}]),("double_count",[control_row]*2)):
        try:
            grouped(changed,key)
        except ValueError:
            checks[name]=True
        else:
            checks[name]=False
    require(all(checks.values()),"A missingness, alignment or classification control failed")
    return checks


def assess():
    raw = RECORDS.read_bytes().replace(b"\r\n",b"\n")
    require(sha(raw)==INPUTS_SHA,"Source facts changed")
    require(sha((HERE/"protocol.json").read_bytes().replace(b"\r\n",b"\n"))==PROTOCOL_SHA,
            "Registered protocol differs")
    original = json.loads(raw)
    sources = original["tables"]
    panel = gzip.decompress((ANCHORS/"observations.json.gz").read_bytes())
    require(sha(panel)=="db68d695bc9ac002f7f8dea935307719f22a4c6c04472c150ba94756c54c8405",
            "Original site panel changed")
    anchors = json.loads(panel)
    flow = epa_flows(anchors)
    fy = calendar_total(flow,date(2021,10,1))
    cy = calendar_total(flow,date(2022,1,1))
    require(fy and cy and len(flow)==15,"Incomplete discharge coverage")
    exp = sources["dc"]["FY2022_actual"]
    costs = {k:(int(v.replace(",",""))*1000 if v!="-" else None) for k,v in exp.items()}
    component_sum = sum(v for k,v in costs.items() if v is not None and
                        k not in ("Department Total","Non Personnel Services ALL","Capital Equipment"))
    expense = costs["Department Total"]
    require(expense==costs["Non Personnel Services ALL"]+costs["Personnel Services"],
            "Department total differs from published subtotals")
    reported_daily = D(sources["overview"]["million_US_gallons_per_day"])
    operated = {"from":fy["from"],"through":fy["through"],"reported_MGD":str(reported_daily),
                "derived_m3":str(reported_daily*fy["days"]*M3_PER_MGAL)}
    cost_window = ("2021-10-01","2022-09-30")
    financial = {"basis":"DC Water Wastewater Treatment Operations, FY2022 actual nominal USD",
        "actual_USD":costs,"component_sum_minus_published_total_USD":component_sum-expense,
        "operator_treatment":operated,"cost_per_operator_treated_m3_USD":normalized(expense,cost_window,operated),
        "department_USD_per_outfall_002_m3_cross_boundary":normalized(expense,cost_window,fy),
        "reported_MGD_minus_reconstructed_outfall_MGD":str(reported_daily-D(fy["derived_daily_MGD"])),
        "electricity_only_cost_USD":None,"full_facility_lifecycle_cost_USD":None}
    source_rows = generation(original["eia_sheets"][0])
    dam = grouped(source_rows,{("154","NV","HY","WAT"),("8902","AZ","HY","WAT")})
    chp = grouped(source_rows,{("59012","DC","GT","OBG"),("59012","DC","GT","NG")})
    disposition = [item for item in original["eia_sheets"][1]["rows"] if item["cells"]["E"]=="59012"]
    require(len(disposition)==1,"Missing or multiple source and disposition records")
    s = disposition[0]["cells"]
    require(s["A"]=="2022" and s["C"]=="DC Water" and s["G"]=="Walt Bailey Bioenergy Facility",
            "CHP facility identity mismatch")
    gross, station, direct = (D(s[k]) for k in ("I","L","M"))
    require(gross+D(s["J"])==D(s["K"])==D(s["S"]) and station+direct==D(s["N"]),
            "Nonutility electricity source and disposition totals disagree")
    net = D(chp["reported_annual_MWh"])
    generation_window=("2022-01-01","2022-12-31")
    chp.update({"gross_MWh":str(gross),"station_use_MWh":str(station),"direct_use_MWh":str(direct),
        "gross_less_station_use_MWh":str(gross-station),
        "reported_net_minus_gross_less_station_use_MWh":str(net-(gross-station)),
        "calendar_generation_kWh_per_outfall_m3":normalized(1000*net,generation_window,cy),
        "alternative_gross_less_station_kWh_per_outfall_m3":normalized(1000*(gross-station),generation_window,cy),
        "cross_schedule_status":"UNRECONCILED" if net!=gross-station else "AGREE",
        "measured_total_Blue_Plains_consumption_kWh":None,
        "excluded":"DC Water Solar 63917 has another operator and reports annually. It is excluded from the DC Water CHP boundary."})
    paired = []
    for i,(water,elevation) in enumerate(zip(anchors["D24"]["monthly"],anchors["D05"]["observations"],strict=True)):
        require(elevation["end"]==water["end"]==flow[i+3]["end"],"2022 panel is misaligned")
        paired.append({"end":water["end"],"outfall_002_MGD":water["flow_MGD"],"TSS_mg_L":water["reported_TSS_mg_L"],
                       "CHP_net_MWh":chp["monthly_MWh"][i],"Hoover_net_MWh":dam["monthly_MWh"][i],
                       "Lake_Mead_month_end_ft":elevation["measured_ft"]})
    return {"protocol_sha256_LF":PROTOCOL_SHA,"official_records_sha256_LF":INPUTS_SHA,
        "existing_field_panel_SHA256_uncompressed":sha(panel),
        "D24":{"monthly_discharge_rows":flow,"FY2022_discharge":fy,"CY2022_discharge":cy,
               "FY2022_department":financial,"CY2022_DC_Water_CHP":chp},
        "D05":{"CY2022_conventional_hydro":dam,"annual_tariff_notices":[sources["charge"],sources["charge23"]],
               "billing_basis":"Each contractor pays an allocation-based share of the annual base charge. Published unit rates are comparative.",
               "actual_plant_operating_expense_USD":None},
        "calendar_2022":paired,
        "quality_controls":synthetic_controls(flow,fy,cy,source_rows),
        "competitive_margin":None,"native_model_or_competitor_equivalence":"UNKNOWN"}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="Write the reconstructed result")
    args=parser.parse_args()
    result=assess()
    rendered=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
    if args.write:
        OUT.write_bytes(rendered)
    require(OUT.read_bytes().replace(b"\r\n",b"\n")==rendered,"Stored result differs")
    print(f"15 discharge months, 12 calendar joins, 2 rate periods, {len(result['quality_controls'])} controls. "
          f"SHA-256 (LF) {sha(rendered)}")
