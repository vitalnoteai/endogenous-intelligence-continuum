"""Extract restricted 2022 EIA data cells and confirm explicitly identified PDF table rows."""
import argparse
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import re
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
RECORDS = HERE / "official_records.json"
GENERATION = "EIA923_Schedules_2_3_4_5_M_12_2022_Final_Revision.xlsx"
DISPOSITION = "EIA923_Schedules_6_7_NU_SourceNDisposition_2022_Final_Revision.xlsx"
NET_COLUMNS = "CB CC CD CE CF CG CH CI CJ CK CL CM".split()


def require(value, detail):
    if not value:
        raise ValueError(detail)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(book):
    """Typed reader for non-formula numeric and shared-string cells of the two 2022 schedules."""
    strings = ["".join(x.itertext()) for x in ET.fromstring(book.read("xl/sharedStrings.xml"))]
    with book.open("xl/worksheets/sheet1.xml") as raw:
        for _, row in ET.iterparse(raw, events=["end"]):
            if not row.tag.endswith("}row"):
                continue
            values = {}
            for cell in row:
                value = cell.findtext("{*}v")
                if value is None:
                    continue
                col = re.sub(r"[0-9]+", "", cell.attrib["r"])
                kind = cell.get("t","n")
                require(kind in ("n","s"), "Unexpected workbook cell type")
                require(cell.find("{*}f") is None, "Cached formula encountered")
                values[col] = strings[int(value)] if kind=="s" else Decimal(value)
            yield int(row.attrib["r"]), values
            row.clear()


def extract_eia(raw):
    sheets = []
    with ZipFile(io.BytesIO(raw)) as outer:
        for name in (GENERATION,DISPOSITION):
            source = outer.read(name)
            generation = name == GENERATION
            wanted = ("A B D E F G N O R".split() + NET_COLUMNS + ["CR","CS"] if generation
                      else list("ABCDEFGHIJKLMNOPQRSTUV"))
            with ZipFile(io.BytesIO(source)) as book:
                title = ET.fromstring(book.read("xl/workbook.xml")).find(".//{*}sheet").attrib["name"]
                data = {"workbook":name,"workbook_sha256":sha(source),"sheet":title,"rows":[]}
                for row_number, row in rows(book):
                    if row_number == (6 if generation else 5):
                        data["header"] = {k:" ".join(row[k].split()) for k in wanted}
                        continue
                    identity_cols = ("D","E") if generation else ("C","G")
                    if not any(re.search(r"Hoover Dam|DC Water|District of Columbia Water|Blue Plains|Bailey Bioenergy",
                                         str(row.get(k, "")), re.I) for k in identity_cols):
                        continue
                    cells = {k:str(row[k]) if isinstance(row.get(k),Decimal) else row.get(k) for k in wanted}
                    data["rows"].append({"row":row_number,"cells":cells,
                                         "numeric_columns":[k for k in wanted if isinstance(row.get(k),Decimal)]})
                sheets.append(data)
    return sheets


def tables(raw, key):
    """Compare the publication's original printed columns against the pinned transcription."""
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(raw))
    def page(n):
        raw_text = reader.pages[n-1].extract_text(extraction_mode="layout")
        return [" ".join(line.split()) for line in raw_text.splitlines() if line.strip()]

    if key == "dc":
        lines = page(16)
        require("DEPARTMENT: Wastewater Treatment Operations" in lines, "Unexpected department")
        require(any("FY 2021 FY 2022 FY 2023 FY 2024" in v for v in lines), "Unexpected fiscal years")
        require(any("Actual Actual Revised Approved" in v for v in lines), "Unexpected column order")
        labels = ["Personnel Services","Supplies","Chemicals","Utilities and Rent","Contractual Services",
                  "Water Purchases","Biosolid","Small Equipment","Non Personnel Services ALL",
                  "Department Total","Capital Equipment"]
        rows_2022 = {}
        for label in labels:
            matching = [line for line in lines if line.startswith(label+" ")]
            require(len(matching)==1, f"Ambiguous fiscal row for {label}")
            fields = matching[0][len(label):].replace("$","").split()
            rows_2022[label] = fields[1]
        return {"PDF_page":16,"printed_page":224,"unit":"thousand nominal USD","FY2022_actual":rows_2022}
    if key == "overview":
        lines = " ".join(page(16))
        require("Historical Wastewater Treatment vs. Capacity" in lines and "301 286 298" in lines,
                "Review FY2022 chart labels")
        require("October 1 Fiscal Year Begins" in " ".join(page(15)), "Fiscal year start differs")
        return {"PDF_page":16,"printed_page":44,"series":"FY2022 wastewater treated",
                "million_US_gallons_per_day":286,"method":"visually verified FY2022 bar label and adjacent labels"}
    page_no = 2 if key == "charge" else 9
    lines = " ".join(page(page_no))
    values = {}
    for name, label in (("base_charge_USD","Base Charge ($)"),("composite_mills_kWh","Composite Rate (mills/kWh)"),
                        ("energy_mills_kWh","Energy Rate (mills/kWh)"),("capacity_USD_kW_month","Capacity Rate ($/kW-Mo)")):
        number_pair = re.search(re.escape(label)+r"\s+\$?([0-9,.]+)\s+\$?([0-9,.]+)",lines)
        require(number_pair, f"Missing {name} on page {page_no}")
        values[name] = number_pair[2].replace(",","")
    fy = 2022 if key=="charge" else 2023
    return {"FY":fy,"PDF_page":page_no,"effective_from":f"{fy-1}-10-01","through":f"{fy}-09-30",
            "schedule":"BCP-F10" if fy==2022 else "BCP-F11","comparative_rates_and_charge":values}


def verify_sources(directory=None):
    evidence = json.loads(RECORDS.read_bytes())
    for key, doc in evidence["documents"].items():
        if directory:
            raw = (directory/doc["local_name"]).read_bytes()
        else:
            with urlopen(doc["url"],timeout=45) as reply:
                raw = reply.read()
        require(sha(raw)==doc["sha256"] and len(raw)==doc["bytes"], f"{key} source revision differs")
        if key=="eia":
            require(extract_eia(raw)==evidence["eia_sheets"],"EIA extraction changed")
        elif key in ("dc","overview","charge","charge23"):
            require(tables(raw,key)==evidence["tables"][key],f"{key} table changed")
    print("Original federal and operator files, selected rows and regulatory amounts reproduced.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",type=Path,help="verified offline cache instead of fetching source URLs")
    verify_sources(parser.parse_args().source_dir)
