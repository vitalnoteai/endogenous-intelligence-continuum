"""Compare two native input files with hash-pinned public measurement series."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import urllib.request
from zipfile import ZipFile

import xlrd

PUBLIC = {
    "rdatasets": ("https://raw.githubusercontent.com/vincentarelbundock/Rdatasets/cc03c29690889dbe83089f5206e2422db8c3f71f/csv/datasets/Nile.csv",
                  "d0452bea38c61e796a4eeb950bf91d20fb5c7f13d5822eadf5990fe54f9c8d07"),
    "statsmodels": ("https://raw.githubusercontent.com/statsmodels/statsmodels/64d50197fbdde6d093552bd6450ad1af024e3099/statsmodels/datasets/nile/nile.csv",
                    "88e97bea7249e5832a85e41aec6ce4b8f7b1b14aae930c8363da7f193286b598"),
    "uci": ("https://archive.ics.uci.edu/static/public/165/concrete+compressive+strength.zip",
            "dad85d14de8aee4e07479daa774e6b569a313715b71a3b92c95a07cf91c2c9a7"),
}
INNER = {
    "D05": ("BCSO_UBSRL_Aquatic_Architecture_v6_Executed.zip", "data/nile_1871_1970.csv"),
    "D06": ("BCSO_UBSRL_Materials_Design_v7_Executed.zip", "data/uci_concrete_28d.csv"),
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def comparison(bundle):
    contents = {}
    for key, (url, expected) in PUBLIC.items():
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
        if sha(data) != expected:
            raise ValueError("Changed upstream artifact: " + key)
        contents[key] = data
    native = {}
    with ZipFile(bundle) as archive:
        for key, (filename, member) in INNER.items():
            (outer,) = [n for n in archive.namelist() if Path(n).name == filename]
            with ZipFile(io.BytesIO(archive.read(outer))) as source:
                (path,) = [n for n in source.namelist() if n.endswith("/" + member)]
                native[key] = source.read(path)
    hydrology = [(int(r["year"]), float(r["discharge_1e8_m3"])) for r in rows(native["D05"])]
    series = {
        "rdatasets": [(int(r["time"]), float(r["value"])) for r in rows(contents["rdatasets"])],
        "statsmodels": [(int(r["year"]), float(r["volume"])) for r in rows(contents["statsmodels"])]
    }
    with ZipFile(io.BytesIO(contents["uci"])) as z:
        source = xlrd.open_workbook(file_contents=z.read("Concrete_Data.xls")).sheet_by_index(0)
    lab = [tuple(map(float, row[:7] + row[8:9])) for row in (source.row_values(i) for i in range(1, source.nrows))
           if row[7] == 28]
    frozen = rows(native["D06"])
    keys = ["cement_kg_m3", "slag_kg_m3", "flyash_kg_m3", "water_kg_m3",
            "superplasticizer_kg_m3", "coarse_kg_m3", "fine_kg_m3", "strength_mpa"]
    measurements = [tuple(float(r[k]) for k in keys) for r in frozen]
    if [int(r["source_28day_row"]) for r in frozen] != list(range(len(measurements))) or len(measurements) != len(lab):
        raise ValueError("Row identity or count differs")
    differences = [max(abs(r[i]-s[i]) for r, s in zip(measurements, lab, strict=True)) for i in range(8)]
    half_steps = [0.05] * 7 + [0.005]
    within_resolution = sum(all(abs(a-b) <= limit+1e-10 for a, b, limit in zip(r, s, half_steps))
                            for r, s in zip(measurements, lab, strict=True))
    return {"source_urls_and_sha256": PUBLIC, "source_reader": "xlrd " + xlrd.__version__,
            "native_member_sha256": {k: sha(v) for k, v in native.items()},
            "D05": {"rows": len(hydrology), "years": [hydrology[0][0], hydrology[-1][0]], "unit": "100 million m3/year",
                    "complete_pairs_match": {k: v == hydrology for k, v in series.items()},
                    "documentation": "https://stat.ethz.ch/R-manual/R-devel/library/datasets/html/Nile.html"},
            "D06": {"all_uci_rows": source.nrows-1, "uci_28_day_rows": len(lab), "owner_28_day_rows": len(measurements),
                    "exact_row_order_matches": sum(a == b for a, b in zip(lab, measurements, strict=True)),
                    "exact_multiset_matches": sum((Counter(measurements) & Counter(lab)).values()),
                    "rows_within_half_display_unit_after_row_alignment": within_resolution,
                    "classification_changes_at_native_probe_targets_mpa": {
                        str(target): sum((a[-1] >= target) != (b[-1] >= target)
                                         for a, b in zip(lab, measurements, strict=True)) for target in [35, 40]},
                    "column_max_absolute_differences_in_published_order": dict(zip(keys, differences)),
                    "uci_doi": "https://doi.org/10.24432/C5PK67"},
            "scope": "Historical physical observations used as inputs. This audit measures source agreement."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    obj = comparison(args.bundle)
    with args.output.open("x", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, allow_nan=False)
        f.write("\n")
    print(obj["D05"], obj["D06"])
