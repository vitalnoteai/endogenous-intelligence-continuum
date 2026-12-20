"""Paired four-arm diagnostic on the pinned historical D05 native model."""

import argparse
import contextlib
from dataclasses import asdict
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import io
import json
import math
from pathlib import Path, PurePosixPath
import sys
import tempfile
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE / "protocol.json").read_bytes())
OUT = HERE / "results.json"
ARMS = {"reference": (1.0, 0.0), "evaporation_only": (0.8, 0.0),
        "storage_only": (1.0, 100.0), "both": (0.8, 100.0)}
FLOWS = PROTOCOL["endpoints"]["flows_summed_per_period"]
OTHER = PROTOCOL["endpoints"]["other_sums"]
STATE = ("reservoir", "reclaimed", "flex_backlog", "burden")
NONNEGATIVE = set(FLOWS + OTHER).union(STATE)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return sha256(data).hexdigest()


@contextlib.contextmanager
def load_native(path):
    from hashlib import file_digest
    source = PROTOCOL["source"]
    with path.open("rb") as f:
        require(file_digest(f, "sha256").hexdigest() == source["owner_bundle_sha256"], "Owner bundle mismatch")
    with ZipFile(path) as z:
        names = [n for n in z.namelist() if PurePosixPath(n).name == source["archive"]]
        require(len(names) == 1, "Archive missing or ambiguous")
        compressed = z.read(names[0])
    require(digest(compressed) == source["archive_sha256"], "Native archive mismatch")
    with tempfile.TemporaryDirectory(prefix="eic-d05-headroom-") as t:
        with ZipFile(io.BytesIO(compressed)) as z:
            for field in ("kernel", "archived_inflow_member"):
                name = source[field]
                require(z.namelist().count(name) == 1, "Expected unique native member")
                raw = z.read(name)
                pin = source["kernel_sha256" if field == "kernel" else "archived_inflow_sha256"]
                require(digest(raw) == pin, "Native member hash mismatch")
                dst = Path(t) / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(raw)
        spec = spec_from_file_location("d05_native_headroom", Path(t) / source["kernel"])
        native = module_from_spec(spec)
        sys.modules[spec.name] = native
        try:
            spec.loader.exec_module(native)
            yield native
        finally:
            sys.modules.pop(spec.name, None)


def state_dict(state):
    return {k: float(v) for k, v in asdict(state).items()}


def transitions(native, design, years, inflows, quality):
    state = native.State(**PROTOCOL["state_and_inputs"]["initial_state"])
    steps = []
    for year, inflow, q in zip(years, inflows, quality, strict=True):
        initial = state_dict(state)
        state, row = native.step(state, float(inflow), design, 0.0, float(q), stress=None)
        terminal = state_dict(state)
        residual = math.fsum((initial["reservoir"], float(row["inflow"]), -float(row["evaporation"]),
                              -float(row["gross_fresh_draw"]), -float(row["spill"]), -terminal["reservoir"]))
        steps.append({"year": int(year), "initial": initial, "terminal": terminal, "residual": residual,
                      "row": {k: float(v) for k, v in row.items()}})
    return steps


def summary(steps, cost, budget):
    values = {key: math.fsum(s["row"][key] for s in steps) for key in FLOWS + OTHER}
    for key in STATE:
        values["initial_" + key] = steps[0]["initial"][key]
        values["terminal_" + key] = steps[-1]["terminal"][key]
    for key in ("flex_backlog", "burden"):
        values["maximum_" + key] = max(steps[0]["initial"][key], *(s["terminal"][key] for s in steps))
    values.update(years_with_critical_deficit=sum(s["row"]["human_deficit"] + s["row"]["eco_deficit"] > 1e-7 for s in steps),
                  years_with_spill=sum(s["row"]["spill"] > 1e-7 for s in steps),
                  max_native_mass_residual=max(abs(s["row"]["mass_residual"]) for s in steps),
                  max_annual_fresh_residual=max(abs(s["residual"]) for s in steps),
                  signed_fresh_residual=math.fsum(s["residual"] for s in steps),
                  design_cost=cost, budget_limit=budget, unspent_budget=budget - cost, budget_fraction_spent=cost / budget)
    return values


def compare_native(native, design, flows, quality, rows, aggregate):
    native_aggregate, source_rows = native.simulate(flows, design, reserve=0.0, quality=quality, stress=None, rows=True)
    require(len(rows) == len(source_rows), "Native simulate returned a different horizon")
    mismatched_schema = any(s["row"].keys() != nr.keys() for s, nr in zip(rows, source_rows))
    errors = [abs(s["row"][k] - float(nr[k])) for s, nr in zip(rows, source_rows) for k in s["row"].keys() & nr.keys()]
    keys = {"human_service": "total_human_service", "ecological_service": "total_eco_service",
            "flexible_service": "total_flex_service", "spill": "spill", "evaporation": "evaporation",
            "gross_fresh_draw": "gross_fresh_draw", "design_cost": "model_cost", "terminal_reservoir": "ending_storage"}
    endpoint_errors = {k: abs(aggregate[k] - float(native_aggregate[n])) for k,n in keys.items()}
    return {"annual_row_schema_equal": not mismatched_schema, "annual_numeric_comparisons": len(errors),
            "max_annual_absolute_difference": max(errors), "aggregate_absolute_differences": endpoint_errors,
            "passed": not mismatched_schema and max(errors) <= 1e-9 and max(endpoint_errors.values()) <= 1e-7}


def difference(a, b):
    require(a.keys() == b.keys(), "Endpoint mismatch")
    return {k: a[k] - b[k] for k in a}


def partition(delta):
    avoided = -delta["evaporation"]
    terms = {"change_in_spill": delta["spill"], "change_in_gross_fresh_draw": delta["gross_fresh_draw"],
             "change_in_terminal_reservoir": delta["terminal_reservoir"], "change_in_initial_reservoir": delta["initial_reservoir"]}
    residual = math.fsum((avoided, -terms["change_in_spill"], -terms["change_in_gross_fresh_draw"],
                          -terms["change_in_terminal_reservoir"], terms["change_in_initial_reservoir"]))
    return {"avoided_evaporation": avoided, **terms, "partition_residual": residual,
            "conservation_passed": abs(residual) <= 1e-7}


def contrasts(a):
    evap_low = difference(a["evaporation_only"], a["reference"])
    evap_high = difference(a["both"], a["storage_only"])
    return {"evaporation_change_at_base_capacity": evap_low,
            "evaporation_change_at_expanded_capacity": evap_high,
            "capacity_change_at_reference_evaporation": difference(a["storage_only"], a["reference"]),
            "capacity_change_at_lower_evaporation": difference(a["both"], a["evaporation_only"]),
            "interaction": difference(evap_high, evap_low),
            "water_partition": {"base_capacity": partition(evap_low), "expanded_capacity": partition(evap_high)}}


def run(native):
    years, flows = native.inflows()
    require(list(years) == list(range(1871,1971)), "Historical inflow sequence differs")
    quality = native.quality_series(100, seed=314159)
    inputs = [[int(y), float(f), float(q)] for y, f, q in zip(years, flows, quality, strict=True)]
    workload = digest(json.dumps(inputs, separators=(",", ":"), allow_nan=False).encode())
    source_choices = [native.Design(evap_factor=e, storage_plus=s) for e,s in ARMS.values()]
    menus = set()
    for choice in native.make_designs():
        for name, design in zip(ARMS, source_choices):
            if choice == design:
                menus.add(name)
        if len(menus) == len(ARMS):
            break
    design_info = {}
    full = {}
    decades = {f"{year}-{year+9}": {} for year in range(1871,1971,10)}
    for (name,(e,s)), design in zip(ARMS.items(), source_choices):
        steps = transitions(native, design, years, flows, quality)
        total = summary(steps, float(design.cost), float(native.BUDGET))
        full[name] = total
        for i, group in enumerate(decades.values()):
            group[name] = summary(steps[10*i:10*i+10], float(design.cost), float(native.BUDGET))
        native_parity = compare_native(native, design, flows, quality, steps, total) if s == 0 else None
        all_numeric = [v for item in steps for field in ("initial", "terminal", "row") for v in item[field].values()]
        minimum_nonnegative = min(v for item in steps for field in ("initial","terminal","row")
                                  for k,v in item[field].items() if k in NONNEGATIVE)
        budget = float(native.BUDGET)
        cap = float(native.K0 + s)
        checks = {"finite": all(math.isfinite(x) for x in all_numeric + list(total.values())),
                  "nonnegative_within_tolerance": minimum_nonnegative >= -1e-9,
                  "installed_storage_respected": all(step["terminal"]["reservoir"] <= cap + 1e-9 for step in steps),
                  "native_feasible": bool(design.feasible()), "native_menu_member": name in menus,
                  "shared_budget_gate": budget == 8 and design.cost <= budget + 1e-8,
                  "specialized_cost_formula": abs(design.cost - (0.4*(1-e)/0.2 + 1.5*s/100)) <= 1e-12,
                  "annual_native_mass": total["max_native_mass_residual"] <= 1e-8,
                  "annual_independent_mass": total["max_annual_fresh_residual"] <= 1e-8,
                  "period_closure": all(abs(group[name]["signed_fresh_residual"]) <= 1e-7 for group in [full,*decades.values()])}
        if native_parity is not None:
            checks["native_simulate_parity"] = native_parity["passed"]
        design_info[name] = {"evap_factor": e, "storage_plus": s, "installed_capacity": cap,
                             "starting_water": steps[0]["initial"]["reservoir"], "initial_free_space": cap - steps[0]["initial"]["reservoir"],
                             "cost": total["design_cost"], "budget": budget, "checks": checks, "native_simulate_parity": native_parity}
    full_effects = contrasts(full)
    decadal = {name: {"arms": a, "contrasts": contrasts(a)} for name,a in decades.items()}
    ranges = {}
    for endpoint in ("spill","evaporation","gross_fresh_draw","terminal_reservoir","human_service","ecological_service","flexible_service"):
        values = [x["contrasts"]["interaction"][endpoint] for x in decadal.values()]
        ranges[endpoint] = {"minimum": min(values), "maximum": max(values), "negative": sum(v < -1e-7 for v in values),
                            "positive": sum(v > 1e-7 for v in values), "numerically_null": sum(abs(v)<=1e-7 for v in values)}
    passed = all(all(d["checks"].values()) for d in design_info.values())
    for effect in [full_effects, *(item["contrasts"] for item in decadal.values())]:
        passed = passed and all(x["conservation_passed"] for x in effect["water_partition"].values())
    return {"protocol_sha256": digest((HERE/"protocol.json").read_bytes().replace(b"\r\n",b"\n")),
            "evidence_kind": "Unmodified modeled transitions under historical inflows and one synthetic quality trajectory; no independently observed operation or monetary price is supplied.",
            "source": PROTOCOL["source"], "paired_year_inflow_quality_sha256": workload,
            "years": [1871,1970], "designs": design_info, "full_period": {"arms": full,"contrasts": full_effects},
            "decades_from_continuous_runs": decadal, "decade_interaction_ranges": ranges,
            "all_diagnostic_checks_passed": passed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    with load_native(args.archive) as native:
        report = run(native)
    data = (json.dumps(report, indent=2, allow_nan=False) + "\n").encode()
    if args.write:
        path = None
        try:
            with tempfile.NamedTemporaryFile(dir=HERE, suffix=".tmp", delete=False) as f:
                path = Path(f.name)
                f.write(data)
            require(path.read_bytes() == data, "Truncated receipt staging")
            path.replace(OUT)
        finally:
            if path is not None:
                path.unlink(missing_ok=True)
    else:
        require(OUT.read_bytes().replace(b"\r\n",b"\n") == data, "Receipt replay mismatch")
    print(json.dumps({"all_diagnostic_checks_passed": report["all_diagnostic_checks_passed"],
                      "modeled_transitions": 400, "native_parity_transitions": 200, "receipt_sha256": digest(data)}))
    return 0 if report["all_diagnostic_checks_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
