"""Replay the frozen 2022 Blue Plains and Lake Mead field records with the standard library."""
import argparse
import calendar
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.request import urlopen
import zipfile


HERE = Path(__file__).resolve().parent
MGD_TO_M3_D = Decimal("3785.411784")
FT_TO_M = Decimal("0.3048")
EPA_ZIPS = {
    2022: ("2ec5d9106265ca9f348abd107b450fe2dad6b8e062036fcf8f211ffa83042021",
           "Thu, 26 Nov 2026 06:14:49 GMT"),
    2023: ("e49acdd5a6311ae01935b96bedf8a1430d6b35464d082a81301327d74eb4537f",
           "Sun, 06 Dec 2026 08:28:00 GMT"),
}
USBR_TABLE_SHA = "7812ddaab2219a32d7108e976f5f9f6bbb20747e6298c3661b90c21045130851"
DOCS = json.loads((HERE / "official_documents.json").read_bytes())
BELOW, ABOVE, UNKNOWN = "AT_OR_BELOW", "EXCEEDS", "UNKNOWN"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked(data, expected):
    if sha(data) != expected:
        raise ValueError(f"Source changed: expected {expected}, got {sha(data)}")
    return data


def number(value):
    try:
        x = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return None
    return x if x.is_finite() else None


def upper_bound(raw, qualifier, no_data, unit, expected_unit, limit):
    """Resolve only inequalities determined by the entire observed interval."""
    value = number(raw)
    if no_data or unit != expected_unit or value is None:
        return UNKNOWN
    if qualifier == "=":
        return BELOW if value <= limit else ABOVE
    if qualifier in ("<", "<=") and value <= limit:
        return BELOW
    if qualifier == ">" and value >= limit:
        return ABOVE
    if qualifier == ">=" and value > limit:
        return ABOVE
    return UNKNOWN


def month_end(month):
    return date(2022, month, calendar.monthrange(2022, month)[1])


def complete_daily_tss(year, month, records):
    """Convert validated site daily composites to the complete-calendar engineering endpoint."""
    expected_days = calendar.monthrange(year, month)[1]
    expected = {date(year, month, d).isoformat() for d in range(1, expected_days + 1)}
    values = {}
    for row in records:
        day = row.get("date")
        required = {"permit": "DC0021199", "outfall": "002", "parameter": "00530",
                    "basis": "validated_daily_24h_composite", "unit": "mg/L", "qualifier": "=", "no_data": ""}
        if any(row.get(k) != v for k, v in required.items()) or day not in expected or day in values:
            return None
        value = number(row.get("value"))
        if value is None or value < 0:
            return None
        values[day] = value
    if values.keys() != expected:
        return None
    return sum(values.values()) / expected_days


def epadate(text):
    return datetime.strptime(text, "%m/%d/%Y").date()


def relevant(row):
    return (row["EXTERNAL_PERMIT_NMBR"] == "DC0021199" and row["PERM_FEATURE_NMBR"] == "002"
            and row["PARAMETER_CODE"] in ("00530", "00310", "50050", "80082"))


def checked_monthly_tss(row, schedules):
    """Match the signed permit, ICIS limit schedule, and reported observation."""
    end = epadate(row["MONITORING_PERIOD_END_DATE"])
    needed = {
        "EXTERNAL_PERMIT_NMBR": "DC0021199", "PERM_FEATURE_NMBR": "002", "PARAMETER_CODE": "00530",
        "MONITORING_LOCATION_CODE": "1", "LIMIT_SET_DESIGNATOR": "A", "LIMIT_VALUE_TYPE_CODE": "C2",
        "STATISTICAL_BASE_CODE": "MK", "STATISTICAL_BASE_TYPE_CODE": "AVG",
        "LIMIT_VALUE_QUALIFIER_CODE": "<=", "LIMIT_UNIT_DESC": "mg/L", "LIMIT_TYPE_CODE": "ENF",
        "LIMIT_SAMPLE_TYPE_CODE": "24", "LIMIT_FREQ_OF_ANALYSIS_CODE": "01/01",
        "STAY_TYPE_CODE": "", "STAY_VALUE_NMBR": "",
    }
    if end.year != 2022 or end != month_end(end.month):
        return UNKNOWN
    if any(row.get(k) != v for k, v in needed.items()):
        return UNKNOWN
    if len(schedules) != 1 or number(row["LIMIT_VALUE_NMBR"]) != Decimal("6.1"):
        return UNKNOWN
    limit = schedules[0]
    for k in [*needed, "LIMIT_ID", "LIMIT_VALUE_ID", "LIMIT_SET_ID", "LIMIT_SET_SCHEDULE_ID",
              "VERSION_NMBR", "LIMIT_VALUE_NMBR", "LIMIT_BEGIN_DATE", "LIMIT_END_DATE"]:
        if limit.get(k) != row[k]:
            return UNKNOWN
    if not (epadate(limit["LIMIT_BEGIN_DATE"]) <= end <= epadate(limit["LIMIT_END_DATE"])):
        return UNKNOWN
    if (limit[calendar.month_abbr[end.month].upper()] != "Y" or limit["LIMIT_SET_STATUS_FLAG"] != "A"
            or row["VALUE_TYPE_CODE"] != "C2" or row["DMR_SAMPLE_TYPE_CODE"] != "24"
            or row["DMR_FREQ_OF_ANALYSIS_CODE"] != "01/01"):
        return UNKNOWN
    return upper_bound(row["DMR_VALUE_NMBR"], row["DMR_VALUE_QUALIFIER_CODE"], row["NODI_CODE"],
                       row["DMR_UNIT_DESC"], "mg/L", Decimal("6.1"))


def classify(row):
    code = row["PARAMETER_CODE"]
    if code == "80082":
        return "carbonaceous_BOD5_distinct_analyte"
    if code == "00310":
        return "conventional_BOD5_candidate"
    if code == "50050":
        return "monthly_discharge_flow" if row["STATISTICAL_BASE_CODE"] == "MK" else "other_flow_statistic"
    if row["LIMIT_UNIT_DESC"] != "mg/L":
        return "TSS_mass_separate_endpoint"
    if row["STATISTICAL_BASE_CODE"] != "MK":
        return "TSS_other_averaging_window"
    return "monthly_TSS"


def epa():
    by_period = defaultdict(lambda: defaultdict(list))
    candidate_audit = []
    sources = []
    for fy, (digest, last_modified) in EPA_ZIPS.items():
        stem = f"DC_FY{fy}_NPDES"
        filename = f"{stem}_DMRS_LIMITS.zip"
        raw = checked((HERE / filename).read_bytes(), digest)
        sources.append({"url": "https://echo.epa.gov/files/echodownloads/NPDES_by_state_year/" + filename,
                        "sha256": digest, "bytes": len(raw), "last_modified": last_modified,
                        "acquired_utc_date": "2026-12-11"})
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            limits = defaultdict(list)
            for kind in ("LIMITS", "DMRS"):
                with archive.open(f"{stem}_{kind}.csv") as member:
                    reader = csv.DictReader(io.TextIOWrapper(member, encoding="utf-8-sig"))
                    for row in filter(relevant, reader):
                        if kind == "LIMITS":
                            limits[row["LIMIT_VALUE_ID"]].append(row)
                            continue
                        end = epadate(row["MONITORING_PERIOD_END_DATE"])
                        if end.year != 2022:
                            continue
                        group = classify(row)
                        schedules = limits[row["LIMIT_VALUE_ID"]]
                        fields = (
                            "MONITORING_PERIOD_END_DATE PARAMETER_CODE MONITORING_LOCATION_CODE "
                            "STATISTICAL_BASE_CODE LIMIT_SET_DESIGNATOR LIMIT_ID LIMIT_VALUE_ID "
                            "LIMIT_VALUE_NMBR LIMIT_VALUE_QUALIFIER_CODE LIMIT_UNIT_DESC LIMIT_SET_SCHEDULE_ID "
                            "DMR_EVENT_ID DMR_FORM_VALUE_ID DMR_VALUE_ID VERSION_NMBR VALUE_RECEIVED_DATE "
                            "DMR_VALUE_NMBR DMR_UNIT_DESC DMR_VALUE_QUALIFIER_CODE NODI_CODE "
                            "DMR_SAMPLE_TYPE_CODE DMR_FREQ_OF_ANALYSIS_CODE REPORTED_EXCURSION_NMBR "
                            "VIOLATION_CODE NPDES_VIOLATION_ID"
                        ).split()
                        candidate_audit.append({"fy": fy, "group": group, "matched_schedule_count": len(schedules),
                                                **{k: row[k] for k in fields}})
                        by_period[end][group].append((row, schedules))
    monthly = []
    first_pair = None
    for m in range(1, 13):
        end = month_end(m)
        bucket = by_period[end]
        tss = bucket["monthly_TSS"]
        flow = bucket["monthly_discharge_flow"]
        record = {"end": end.isoformat(), "monthly_TSS_candidate_count": len(tss),
                  "monthly_flow_candidate_count": len(flow), "TSS_result": UNKNOWN,
                  "reported_TSS_mg_L": None, "applicable_upper_mg_L": None, "exact_headroom_mg_L": None,
                  "flow_MGD": None, "outfall_discharge_m3_d": None}
        if len(tss) == 1:
            row, schedules = tss[0]
            if first_pair is None:
                first_pair = (row, schedules)
            outcome = checked_monthly_tss(row, schedules)
            record["TSS_result"] = outcome
            record["TSS_DMR_value_ID"] = row["DMR_VALUE_ID"]
            if outcome != UNKNOWN:
                record["applicable_upper_mg_L"] = "6.1"
                value = number(row["DMR_VALUE_NMBR"])
                if row["DMR_VALUE_QUALIFIER_CODE"] == "=":
                    record["reported_TSS_mg_L"] = str(value)
                    record["exact_headroom_mg_L"] = str(Decimal("6.1") - value)
        if len(flow) == 1:
            row, _ = flow[0]
            d = number(row["DMR_VALUE_NMBR"])
            if (d is not None and row["DMR_VALUE_QUALIFIER_CODE"] == "=" and not row["NODI_CODE"]
                    and row["DMR_UNIT_DESC"] == row["LIMIT_UNIT_DESC"] == "MGD"
                    and row["DMR_SAMPLE_TYPE_CODE"] == "MS" and row["DMR_FREQ_OF_ANALYSIS_CODE"] == "99/99"
                    and row["MONITORING_LOCATION_CODE"] == "1" and row["LIMIT_SET_DESIGNATOR"] == "A"):
                record.update(flow_MGD=str(d), outfall_discharge_m3_d=str(d * MGD_TO_M3_D),
                              flow_DMR_value_ID=row["DMR_VALUE_ID"])
        monthly.append(record)
    data = {"facility": "DC0021199, DC Water Blue Plains", "outfall": "002 complete treatment",
            "sources": sources, "monthly": monthly,
            "candidate_count_by_reason": dict(sorted(Counter(x["group"] for x in candidate_audit).items())),
            "conventional_BOD5_months": sum(bool(g.get("conventional_BOD5_candidate")) for g in by_period.values()),
            "resolved_TSS": dict(sorted(Counter(x["TSS_result"] for x in monthly).items())),
            "unit_missing_with_numeric_value": dict(sorted(Counter(x["PARAMETER_CODE"] for x in candidate_audit
                    if not x["DMR_UNIT_DESC"] and number(x["DMR_VALUE_NMBR"]) is not None).items())),
            "candidate_rows": sorted(candidate_audit, key=lambda x: (epadate(x["MONITORING_PERIOD_END_DATE"]),
                                                                     x["PARAMETER_CODE"], x["LIMIT_VALUE_ID"]))}
    return data, first_pair


def mead_tier(value, kind, units, issued, target):
    value = number(value)
    if (kind, units, issued, target) != ("official_August_24_Month_Study","ft","2021-08","2022-01-01") or value is None:
        return UNKNOWN
    return "INSIDE_2_D_1_a" if Decimal(1050) <= value <= Decimal(1075) else "OUTSIDE_2_D_1_a"


def reservoir():
    raw = checked(gzip.decompress((HERE / "usbr_mead_eom.html.gz").read_bytes()), USBR_TABLE_SHA)
    tables = [t for t in re.findall(rb"<TABLE\b[^>]*>(.*?)</TABLE>", raw, re.I | re.S) if b"<TH>2022</TH>" in t]
    if len(tables) != 1:
        raise ValueError("Ambiguous Lake Mead table")
    table = tables[0]
    header = re.search(rb"<TR>\s*<TH>Year</TH>(.*?)</TR>", table, re.I | re.S)
    wanted = [calendar.month_abbr[m].upper().encode() for m in range(1, 13)]
    if not header or re.findall(rb"<TH>\s*(\w+)\s*</TH>", header[1], re.I) != wanted:
        raise ValueError("Lake Mead month labels changed")
    rows = re.findall(rb"<TR>\s*<TH>2022</TH>(.*?)</TR>", table, re.I | re.S)
    if len(rows) != 1:
        raise ValueError("Ambiguous Lake Mead year row")
    vals = re.findall(rb"<TD>\s*([^<]*?)\s*</TD>", rows[0], re.I)
    if len(vals) != 12:
        raise ValueError("Lake Mead month-column count differs from the frozen table")
    dates = []
    for month, raw_value in enumerate(vals, start=1):
        value = number(raw_value.decode("ascii"))
        dates.append({"end": month_end(month).isoformat(), "measured_ft": str(value) if value is not None else None,
                      "converted_m": str(value * FT_TO_M) if value is not None else None})
    return {"facility": "Lake Mead at Hoover Dam", "source": {"url": "https://www.usbr.gov/lc/region/g4000/hourly/mead-elv.html",
            "sha256_uncompressed": USBR_TABLE_SHA, "bytes_uncompressed": len(raw),
            "last_modified":"Tue, 01 Dec 2026 23:11:00 GMT", "acquired_utc_date":"2026-12-11"},
            "observations": dates, "observed_quantity": "water-surface elevation, end of month, feet as published",
            "annual_decision": {"issuance": "August 2021 24-Month Study", "target": "2022-01-01",
            "forecast_ft": "1065.85", "lower_inclusive_ft": "1050", "upper_inclusive_ft": "1075",
            "band_test": mead_tier("1065.85", "official_August_24_Month_Study", "ft", "2021-08", "2022-01-01"),
            "recorded_decision": "2022 shortage, 2007 Interim Guidelines 2.D.1.a and 2019 Lower Basin DCP III.B.1.a and III.B.2.a",
            "annual_plan_pdf_pages": [27, 37], "guidelines_pdf_page":39}}


def native(domain, fields):
    path = HERE.parent / "models" / "observations" / (domain + ".json")
    raw = path.read_bytes()
    data = json.loads(raw)
    return {"observation_sha256": sha(raw), "kernel_sha256": data["kernel_sha256"], "seed": data["seed"],
            "result_against_field_rule": UNKNOWN, "arms": {a["arm"]: {k: a["metrics"][k] for k in fields}
            for a in data["arms"]}}


def controls(sample):
    row, schedules = sample
    tests = {}
    def eq(name, actual, expected):
        if actual != expected:
            raise ValueError(f"Control failed: {name}: {actual} vs {expected}")
        tests[name] = actual
    for name, field, value in [
        ("weekly_operator", "STATISTICAL_BASE_CODE", "WA"), ("wrong_unit", "DMR_UNIT_DESC", "lb/d"),
        ("no_data_indicator_with_numeric_value", "NODI_CODE", "9"), ("short_sampling", "DMR_SAMPLE_TYPE_CODE", "GR"),
        ("wrong_location", "MONITORING_LOCATION_CODE", "0"), ("missing_measurement", "DMR_VALUE_NMBR", ""),
        ("unmatched_permit", "EXTERNAL_PERMIT_NMBR", "OTHER"), ("wrong_year", "MONITORING_PERIOD_END_DATE", "01/31/2021"),
    ]:
        eq(name, checked_monthly_tss({**row, field: value}, schedules), UNKNOWN)
    for name, bound, qual, want in [
        ("at_cap", "6.1", "=", BELOW), ("above_cap", "6.2", "=", ABOVE),
        ("censored_below_cap", "6.1", "<", BELOW), ("censored_overlap", "7.0", "<", UNKNOWN),
        ("censored_strict_above", "6.1", ">", ABOVE), ("censored_inclusive_at_cap", "6.1", ">=", UNKNOWN),
    ]:
        eq(name, checked_monthly_tss({**row, "DMR_VALUE_NMBR": bound, "DMR_VALUE_QUALIFIER_CODE": qual}, schedules), want)
    eq("duplicate_schedule", checked_monthly_tss(row, schedules * 2), UNKNOWN)
    eq("missing_schedule", checked_monthly_tss(row, []), UNKNOWN)
    eq("conflicting_limit", checked_monthly_tss(row, [{**schedules[0], "LIMIT_VALUE_NMBR":"7"}]), UNKNOWN)
    daily = [{"date": date(2022, 2, day).isoformat(), "permit": "DC0021199", "outfall": "002",
              "parameter": "00530", "basis": "validated_daily_24h_composite", "unit": "mg/L", "qualifier":"=",
              "no_data": "", "value": str(day)} for day in range(1, 29)]
    eq("full_calendar_composites", str(complete_daily_tss(2022, 2, daily)), "14.5")
    eq("missing_daily_observation", complete_daily_tss(2022, 2, daily[1:]), None)
    eq("duplicate_daily_observation", complete_daily_tss(2022, 2, daily + [daily[0]]), None)
    eq("model_weighted_summary", complete_daily_tss(2022, 2, [{**r, "basis":"modeled_hourly"} for r in daily]), None)
    eq("censored_daily_interval", complete_daily_tss(2022, 2, [{**daily[0], "qualifier":"<"}] + daily[1:]), None)
    for val, typ, want in [("1050","official_August_24_Month_Study","INSIDE_2_D_1_a"),
                           ("1075","official_August_24_Month_Study","INSIDE_2_D_1_a"),
                           ("1049.99","official_August_24_Month_Study","OUTSIDE_2_D_1_a"),
                           ("1067.09","observed_end_of_month", UNKNOWN)]:
        eq("mead_" + val, mead_tier(val, typ, "ft", "2021-08", "2022-01-01"), want)
    return tests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="write the reconstructed expected receipt")
    parser.add_argument("--check-online-documents", action="store_true", help="also hash the publicly hosted rule documents")
    args = parser.parse_args()
    if args.check_online_documents:
        for rec in DOCS.values():
            with urlopen(rec["url"], timeout=40) as resp:
                checked(resp.read(), rec["sha256"])
    wastewater, sample = epa()
    receipt = {"registered_D24_sha256": sha((HERE / "protocol.json").read_bytes()),
               "registered_D05_sha256": sha((HERE / "reservoir_selection.json").read_bytes()),
               "rule_documents": DOCS, "D24": wastewater, "D05": reservoir(),
               "existing_native_simulations": {
                   "D24": native("D24", ("TSS_mg_l","BOD5_mg_l","throughput_m3_d","days")),
                   "D05": native("D05", ("ending_storage","spill","gross_fresh_draw","total_human_service"))},
               "synthetic_controls": controls(sample)}
    output = (json.dumps(receipt, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    destination = HERE / "observations.json.gz"
    if args.write:
        destination.write_bytes(gzip.compress(output, mtime=0))
    elif gzip.decompress(destination.read_bytes()) != output:
        raise ValueError("Stored field result differs from replay")
    print(f"{len(wastewater['candidate_rows'])} EPA records, {len(receipt['D05']['observations'])} USBR month-ends, "
          f"{len(receipt['synthetic_controls'])} controls, sha256(uncompressed result)={sha(output)}")


if __name__ == "__main__":
    main()
