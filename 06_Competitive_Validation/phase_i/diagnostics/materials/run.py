"""Exhaustive two-resource audit of recipes already measured in D06."""

import argparse
import contextlib
import csv
from decimal import Decimal
import gzip
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
import math
from pathlib import Path, PurePosixPath
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
P = json.loads((HERE / "protocol.json").read_bytes())
KINDS = ("candidate_dominates", "incumbent_dominates", "equal_cost_and_gwp", "lower_cost_higher_gwp", "higher_cost_lower_gwp")
SCR = P["eligibility"]["native_physical_gates"]
LIMITS = (("water_binder_ratio","water_binder_ratio_min_inclusive",">="),
          ("water_binder_ratio","water_binder_ratio_max_inclusive","<="),
          ("scm_share","scm_share_max_inclusive","<="),
          ("binder_kg_m3","binder_kg_m3_min_inclusive",">="),
          ("absolute_volume_proxy_m3","absolute_volume_proxy_m3_min_inclusive",">="),
          ("absolute_volume_proxy_m3","absolute_volume_proxy_m3_max_inclusive","<="))
REVIEW_FIELDS = ("water_binder_ratio", "scm_share", "binder_kg_m3", "absolute_volume_proxy_m3")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


@contextlib.contextmanager
def native_input(owner):
    s = P["source"]
    with owner.open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == s["bundle_sha256"], "Wrong owner bundle")
    with ZipFile(owner) as outer:
        names = [x for x in outer.namelist() if PurePosixPath(x).name == s["archive"]]
        require(len(names) == 1, "Missing or ambiguous original archive")
        raw = outer.read(names[0])
    require(digest(raw) == s["archive_sha256"], "Wrong inner archive")
    with tempfile.TemporaryDirectory(prefix="eic-measured-materials-") as tmp:
        with ZipFile(io.BytesIO(raw)) as inner:
            for key in ("kernel", "published", "default_bank"):
                name = s[key]
                require(inner.namelist().count(name) == 1, "Ambiguous archive member")
                content = inner.read(name)
                require(digest(content) == s[key + "_sha256"], "Member digest mismatch")
                target = Path(tmp) / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(content)
        spec = spec_from_file_location("d06_measured_materials", Path(tmp) / s["kernel"])
        native = module_from_spec(spec)
        sys.modules[spec.name] = native
        try:
            spec.loader.exec_module(native)
            yield native, Path(tmp) / s["published"], Path(tmp) / s["default_bank"]
        finally:
            sys.modules.pop(spec.name, None)


def load_csv(path, names, expected_n):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        require(set(reader.fieldnames) == set(names) | {"source_28day_row","strength_mpa"}, "Unexpected measurement fields")
        data = {}
        for rec in reader:
            rid = int(rec["source_28day_row"])
            require(rid not in data, "Repeated source row identifier")
            vals = tuple(Decimal(rec[col]) for col in names)
            strength = Decimal(rec["strength_mpa"])
            require(all(v.is_finite() for v in (*vals,strength)), "Non-finite input")
            data[rid] = (vals, strength)
    require(len(data) == expected_n, "Native table size differs")
    return data


def characterize(m, full):
    coefficients = {k: tuple(Decimal(str(float(v))) for v in a) for k,a in (("cost",m.PRICES),("gwp",m.GWPS))}
    ids = list(full)
    recipes = m.np.array([tuple(map(float,full[i][0])) for i in ids])
    screens = m.physical_gates(recipes)
    native = m.metrics(recipes).to_dict(orient="records")
    keys = m.exact_recipe_key(recipes)
    result, variants = {}, {}
    errors = dict(cost=0.0,gwp=0.0)
    for rid, screen, metrics, key in zip(ids, screens, native, keys, strict=True):
        ingredients, strength = full[rid]
        exact = {name: sum(v*c for v,c in zip(ingredients,coeffs,strict=True)) for name,coeffs in coefficients.items()}
        for name,col in (("cost","cost_proxy_usd_m3"),("gwp","gwp_proxy_kgco2e_m3")):
            err = abs(float(exact[name]) - float(metrics[col]))
            require(math.isfinite(err) and err <= 1e-9, "Native/exact linear proxy mismatch")
            errors[name] = max(errors[name], err)
        failed = [bound for col,bound,op in LIMITS
                  if not (metrics[col] >= SCR[bound] if op == ">=" else metrics[col] <= SCR[bound])]
        require(bool(screen) == (len(failed) == 0), "Native physical screen differs")
        variants.setdefault(key,set()).add(ingredients)
        result[rid] = {"strength": strength, "water": ingredients[m.FEATURES.index("water_kg_m3")],
                       "cost": exact["cost"], "gwp": exact["gwp"], "key": key, "failed": failed,
                       "native_float_cost":float(metrics["cost_proxy_usd_m3"]), "native_float_gwp":float(metrics["gwp_proxy_kgco2e_m3"]),
                       "gates": {k:float(metrics[k]) for k in REVIEW_FIELDS}}
    collisions = {k for k,v in variants.items() if len(v)>1}
    return result, errors, collisions


def sign(value):
    return int(value>0) - int(value<0)


def kind(cost, gwp):
    if cost == gwp == 0:
        return "equal_cost_and_gwp"
    if cost <= 0 and gwp <= 0:
        return "candidate_dominates"
    if cost >= 0 and gwp >= 0:
        return "incumbent_dominates"
    return "lower_cost_higher_gwp" if cost < 0 else "higher_cost_lower_gwp"


def details(rid, row, selected):
    quantities = {"cost":"cost_proxy_usd_m3", "gwp":"gwp_proxy_kgco2e_m3", "strength":"measured_strength_mpa","water":"water_kg_m3"}
    return {"source_28day_row":rid, "recipe_key_sha256":digest(row["key"].encode()),
            "values": {col:float(row[k]) for k,col in quantities.items()},
            "candidate_minus_incumbent": {col:float(row[k]-selected[k]) for k,col in quantities.items()},
            "native_screen_values":row["gates"], "failed_native_gate_bounds":row["failed"],
            "laboratory_workability_and_durability_qualification":"UNKNOWN"}


def analyze(native, rows, default_ids, target):
    rec = native.recommend(target)
    require(rec["status"] == "LAB_REVIEW_REQUIRED", "Native recommendation abstained or changed")
    chosen = int(rec["row"])
    selected = rows[chosen]
    minimum = Decimal(target+3)
    require(chosen in default_ids and not selected["failed"] and selected["strength"] >= minimum, "Ineligible native incumbent")
    require(float(selected["strength"]) == float(rec["historic_strength_mpa"]), "Native measured strength mismatch")
    require(rec["estimated_cost_proxy_usd_m3"] == round(selected["native_float_cost"],2) and
            rec["estimated_gwp_proxy_kgco2e_m3"] == round(selected["native_float_gwp"],2), "Rounded native resource mismatch")
    classified = []
    for rid,row in sorted(rows.items()):
        ds = {k:sign(row[k]-selected[k]) for k in ("cost","gwp","strength","water")}
        identical = row["key"] == selected["key"]
        meets = row["strength"] >= minimum
        eligible = not identical and meets and not row["failed"]
        resource_class = kind(ds["cost"],ds["gwp"])
        classified.append({"target_mpa":target, "row":rid, "in_default_bank":rid in default_ids,
                           "identical_native_recipe":identical, "physical_gate_passed":not row["failed"],
                           "failed_gate_bounds":"|".join(row["failed"]), "native_target_margin_met":meets,
                           "measured_strength_retained":ds["strength"]>=0, "cost_change_sign":ds["cost"],
                           "gwp_change_sign":ds["gwp"], "strength_change_sign":ds["strength"],
                           "water_change_sign":ds["water"], "resource_class":resource_class,
                           "target_policy_eligible":eligible,"retained_strength_policy_eligible":eligible and ds["strength"]>=0})
    cases = []
    for scope, limit in (("253_default_recommendation_bank",True),("425_full_native_historical_matrix",False)):
        population = [r for r in classified if not limit or r["in_default_bank"]]
        for policy in ("target_policy","retained_strength_policy"):
            valid = [r for r in population if r[policy+"_eligible"]]
            groups = {k:[r["row"] for r in valid if r["resource_class"]==k] for k in KINDS}
            require(sum(map(len,groups.values())) == len(valid), "Comparison classes fail to partition eligibility")
            examples = {k:details(g[0],rows[g[0]],selected) if g else None for k,g in groups.items()}
            improves = groups["candidate_dominates"]
            water_ok = [rid for rid in improves if rows[rid]["water"]<=selected["water"]]
            cases.append({"scope":scope,"policy":policy,"source_rows":len(population),
                          "eligible_different_rows":len(valid), "eligible_distinct_native_recipes":len({rows[r["row"]]["key"] for r in valid}),
                          "same_recipe_rows_in_scope":sum(r["identical_native_recipe"] for r in population),
                          "failed_any_physical_limit":sum(not r["physical_gate_passed"] for r in population),
                          "below_target_plus_margin":sum(not r["native_target_margin_met"] for r in population),
                          "below_incumbent_measured_strength":sum(not r["measured_strength_retained"] for r in population),
                          "row_counts":{k:len(g) for k,g in groups.items()},
                          "distinct_recipe_counts":{k:len({rows[i]["key"] for i in g}) for k,g in groups.items()},
                          "all_simultaneous_improvement_ids":improves, "no_more_water_improvement_ids":water_ok,
                          "smallest_source_id_witness_by_class":examples,
                          "no_more_water_improvement_witness":details(water_ok[0],rows[water_ok[0]],selected) if water_ok else None,
                          "simultaneous_proxy_improvement_exists":bool(improves),
                          "field_qualification":"UNKNOWN"})
    return {"target_mpa":target,"minimum_historical_strength_mpa":int(minimum),
            "incumbent":details(chosen,selected,selected),"native_status":rec["status"],
            "native_qualification":rec["qualification"],"cases":cases}, classified


def run(m, full_path, bank_path):
    full = load_csv(full_path, m.FEATURES, 425)
    bank = load_csv(bank_path, m.FEATURES, 253)
    require(all(rid in full and full[rid] == recipe for rid,recipe in bank.items()), "Default bank values differ from their full source rows")
    rows, errors, duplicate_keys = characterize(m,full)
    results, all_rows = [], []
    for target in (35,40):
        res, detail = analyze(m,rows,set(bank),target)
        results.append(res)
        all_rows.extend(detail)
    stream = io.StringIO(newline="")
    w = csv.DictWriter(stream,fieldnames=list(all_rows[0]),lineterminator="\n")
    w.writeheader()
    w.writerows(all_rows)
    classification = stream.getvalue().encode()
    report = {"protocol_sha256":digest((HERE/"protocol.json").read_bytes().replace(b"\r\n",b"\n")),
              "source":P["source"],"native_default_rows":len(bank),"native_complete_rows":len(full),
              "distinct_native_recipe_keys":len({r["key"] for r in rows.values()}),
              "native_key_rounding_collision_count":len(duplicate_keys),
              "max_exact_minus_native_absolute_errors":errors,"row_classifications_sha256_uncompressed":digest(classification),
              "scope":"Native laboratory measurement and source-linear price/GWP proxies. Values, comparisons and step bounds retain their own units. No external evaluation data, field mix, or new material design is included.",
              "native_physical_gate_limits":SCR,"targets":results}
    return report, classification


def save_or_compare(path, data, write):
    if not write:
        require(path.read_bytes() == data, f"Replay mismatch for {path.name}")
        return
    staged = None
    try:
        with tempfile.NamedTemporaryFile(dir=HERE, suffix=".tmp", delete=False) as f:
            staged = Path(f.name)
            f.write(data)
        require(staged.read_bytes()==data,"Incomplete staged output")
        staged.replace(path)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--write",action="store_true")
    args = p.parse_args()
    with native_input(args.archive) as (m,full,bank):
        report, classification = run(m,full,bank)
    # Fixed header metadata keeps independently produced archives identical.
    buf = io.BytesIO()
    with gzip.GzipFile(filename="",mode="wb",fileobj=buf,mtime=0) as gz:
        gz.write(classification)
    save_or_compare(HERE/"row_classification.csv.gz",buf.getvalue(),args.write)
    data = (json.dumps(report,indent=2,allow_nan=False)+"\n").encode()
    save_or_compare(HERE/"results.json",data,args.write)
    print(json.dumps({"targets":len(report["targets"]),"cases":sum(len(t["cases"]) for t in report["targets"]),
                      "receipt_sha256":digest(data),"classification_sha256":digest(classification)}))


if __name__ == "__main__":
    main()
