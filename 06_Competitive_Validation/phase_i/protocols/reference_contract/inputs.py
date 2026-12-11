"""Freeze ingredient-only evaluation groups. No external target values are parsed."""
import argparse
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import urllib.request
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())
NATIVE = ["cement_kg_m3", "slag_kg_m3", "flyash_kg_m3", "water_kg_m3",
          "superplasticizer_kg_m3", "coarse_kg_m3", "fine_kg_m3"]
EXTERNAL = ["Cement", "Slag", "Fly ash", "Water", "SP", "Coarse Aggr.", "Fine Aggr."]
RADIUS = Decimal("1.0")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fingerprint(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def need(test, message):
    if not test:
        raise ValueError(message)


def source_members(path):
    with path.open("rb") as stream:
        h = hashlib.file_digest(stream, "sha256").hexdigest()
    if h == P["owner_bundle_sha256"]:
        with ZipFile(path) as z:
            names = [n for n in z.namelist() if PurePosixPath(n).name == P["native_archive"]]
            need(len(names) == 1, "ambiguous inner archive")
            inner = z.read(names[0])
        need(sha(inner) == P["native_archive_sha256"], "inner archive mismatch")
        handle = io.BytesIO(inner)
    else:
        need(h == P["native_archive_sha256"], "unknown source archive")
        handle = path
    result = {}
    with ZipFile(handle) as z:
        for name, expected in P["native_members_sha256"].items():
            member = "BCSO_UBSRL_Materials_Design_v7/" + name
            need(z.namelist().count(member) == 1, "ambiguous native member")
            result[name] = z.read(member)
            need(sha(result[name]) == expected, "native member mismatch")
    return result


def external_data(path=None):
    if path:
        data = path.read_bytes()
    else:
        with urllib.request.urlopen(P["evaluation_url"], timeout=30) as response:
            data = response.read(3505)
    need(len(data) == 3504 and sha(data) == P["evaluation_archive_sha256"], "external ZIP mismatch")
    with ZipFile(io.BytesIO(data)) as z:
        blob = z.read("slump_test.data")
    need(sha(blob) == P["evaluation_member_sha256"], "external member mismatch")
    return blob


def feature_rows(raw, columns, id_key):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
    need(set([id_key, *columns]) <= set(reader.fieldnames), "missing feature")
    result = []
    for row in reader:
        features = tuple(Decimal(row[key]) for key in columns)
        need(all(x.is_finite() and x >= 0 for x in features), "invalid ingredient mass")
        result.append((int(row[id_key]), features))
    need(len({i for i, _ in result}) == len(result), "duplicate recipe ID")
    return result


def near(a, b):
    return all(abs(x-y) <= RADIUS for x, y in zip(a, b, strict=True))


def group_rows(historical, external):
    # A transitive chain of near duplicates stays in a single component.
    unseen = set(range(len(external)))
    groups, kept, exclusions = [], [], []
    while unseen:
        indexes = [min(unseen)]
        unseen.remove(indexes[0])
        for i in indexes:
            neighbors = sorted(j for j in unseen if near(external[i][1], external[j][1]))
            unseen.difference_update(neighbors)
            indexes.extend(neighbors)
        ids = sorted(external[i][0] for i in indexes)
        if any(near(external[i][1], old) for i in indexes for _, old in historical):
            exclusions.extend(ids)
            continue
        groups.append(ids)
        for i in indexes:
            row_id, x = external[i]
            kept.append({"id": row_id, "group": ids[0], "x": [str(v) for v in x]})
    return sorted(kept, key=lambda r: r["id"]), sorted(groups), sorted(exclusions)


def generate(members, external):
    historical = feature_rows(members["data/uci_concrete_28d.csv"], NATIVE, "source_28day_row")
    source = feature_rows(external, EXTERNAL, "No")
    kept, groups, excluded = group_rows(historical, source)
    need(len(source) == 103 and len(kept) > 1, "corpus changed or insufficient eligible records")
    return {"generator_version": 1, "historical_rows_checked": len(historical),
            "external_rows_checked": len(source), "groups": groups, "excluded_ids": excluded,
            "input_columns": NATIVE, "rows": kept}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("native_source", type=Path)
    ap.add_argument("--external-zip", type=Path)
    args = ap.parse_args()
    data = generate(source_members(args.native_source), external_data(args.external_zip))
    print(json.dumps({"workload_sha256": fingerprint(data), "retained_rows": len(data["rows"]),
                      "retained_groups": len(data["groups"]), "excluded_ids": data["excluded_ids"],
                      "historical_rows_checked": data["historical_rows_checked"]}, indent=2))
