"""Replay scoped semantic bindings against the public historical observations."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
from zipfile import ZipFile

sys.dont_write_bytecode = True
from domain_obligations import ROWS
from predicates import (EVIDENCE, RECOVERY, T, F, U, apparent_recovery, conjunction, evidence_sufficient,
                        obligations_resolved, persistent_window, recovered, reserve_adequate)

HERE = Path(__file__).resolve().parent
VALIDATION = HERE.parents[1]
SERVICE = VALIDATION / "phase1/service_availability"
INVENTORY = VALIDATION / "phase_i/source_inventory/inventory.json"
REGISTRY = VALIDATION / "provenance/domain_smoke/execution_registry.csv"
CANON = "97a7d2e6c281f72383aee5110b48cb4c1f207703a03b1a3471217f84c1b465f1"
INDEX = "15b9de4dae0af504065c145c4908bdd041637397bd490a29fe7278692acbacf2"
FILES = {"protocol.json": "050899a1972ce10b83e27be848ed5d612f8480aea76a8639ea0ccfb7dcecc940",
         "results/environment.json": "3e0cab693d76aefeae136ae802baa3578cf40f1fa908fefae6140da2bbb05b72",
         "results/hours.csv.gz": "2bdf7548f722b629716d14f2bde98aa8b886f965d1b695a479cbb80668d90896",
         "results/runs.csv": "0cd3216cf02334ef276c3eb9a38e675200d57a4e9ea1868292eb02f41bd34127",
         "run.py": "db88447785e991047fe8546d3d831a35a2fb7c8baa84d7c87e404ff583d17afa"}
INVENTORY_SHA = "d961c57d2c1f995374137cc7a1caac183162f3f6def573f8746c52c7c8395b46"
REGISTRY_SHA = "552e6d4c958d1032262ccf7c31dc3d03d8bf2afa81f4511f979b2ac55463d942"
EPS = Decimal("1e-12")
FLOOR = Decimal("0.99")


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_json(path):
    return json.loads(path.read_bytes())


def write_receipt(path, obj):
    data = (json.dumps(obj, indent=2, ensure_ascii=True) + "\n").encode()
    staged = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.stem + "-", suffix=".tmp", delete=False) as file:
            staged = Path(file.name)
            file.write(data)
        require(staged.read_bytes() == data, "Incomplete staged receipt")
        staged.replace(path)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)


def native_service():
    for name, expected in FILES.items():
        require(sha((SERVICE / name).read_bytes()) == expected, f"Source drift at {name}")
    require(sha(REGISTRY.read_bytes()) == REGISTRY_SHA, "Source registry changed")
    with REGISTRY.open(encoding="utf-8-sig") as f:
        registration = next(r for r in csv.DictReader(f) if r["domain_id"] == "D29")
    protocol = read_json(SERVICE / "protocol.json")
    require(protocol["archive_sha256"] == registration["archive_sha256"], "D29 source identity mismatch")
    require(read_json(SERVICE / "results/environment.json")["protocol_sha256"] == FILES["protocol.json"], "Environment/protocol mismatch")
    designs = protocol["designs"]
    expected_keys = {(seed, load, design) for seed in protocol["seeds"] for load in map(str, protocol["loads"]) for design in range(len(designs))}
    by_key = defaultdict(dict)
    with gzip.open(SERVICE / "results/hours.csv.gz", "rt", newline="") as f:
        for row in csv.DictReader(f):
            if row["profile"] != "hardware_outage":
                continue
            key = int(row["seed"]), row["load"], designs.index(row["design"])
            hour = int(row["hour"])
            value = Decimal(row["availability"])
            require(value.is_finite() and 0 <= value <= 1, "Invalid fraction")
            require(hour not in by_key[key], "Duplicate hour")
            by_key[key][hour] = value
    published = {}
    with (SERVICE / "results/runs.csv").open(newline="") as f:
        for row in csv.DictReader(f):
            if row["profile"] == "hardware_outage":
                key = int(row["seed"]), row["load"], designs.index(row["design"])
                require(key not in published, "Duplicate aggregate")
                published[key] = int(row["restore_evidence_h"]) if row["restore_evidence_h"] else None
    require(set(by_key) == expected_keys == set(published) and len(by_key) == 80, "Incomplete fixture matrix")
    results = []
    for (seed, load, design), series in sorted(by_key.items()):
        require(set(series) == set(range(protocol["hours"])) and protocol["hours"] == 336, "Incomplete native series")
        prior = persistent_window(series, start=0, horizon=112)[0]
        loss = T if min(series[t] for t in range(112, 143)) < FLOOR else F
        gate, begin, end = persistent_window(series)
        elapsed = None if end is None else end - 143
        require(elapsed == published[seed, load, design], "Independent recalculation differs from archived summary")
        closest = min(abs(series[t] - FLOOR) for t in range(167))
        # For exact archived-fixture reanalysis, matching the fixed revision satisfies
        # freshness. The same-origin trace and summary are explicitly permitted here.
        local_evidence = {k: T for k in EVIDENCE}
        local_evidence["uncertainty_policy"] = T if closest > EPS else U
        strong_evidence = dict(local_evidence, scope=F, dependence_policy=F, uncertainty_policy=U)
        obligations = obligations_resolved([], U, 167)
        prerequisites = dict.fromkeys(RECOVERY, U)
        prerequisites.update(recovery_criterion=gate, reserve_adequate=reserve_adequate({}), obligations_resolved=obligations)
        recovery = recovered(prerequisites)
        visible = conjunction([prior, loss, gate])
        results.append({"seed": seed, "offered_load_factor": load, "design_index": design,
                        "prior_sustained_availability": prior, "during_outage_below_floor": loss,
                        "first_qualifying_interval_hours_half_open": [begin, end] if begin is not None else None,
                        "elapsed_hours_after_hardware_restoration": elapsed, "service_criterion": gate,
                        "minimum_absolute_distance_from_availability_floor": str(closest),
                        "P005": prerequisites["reserve_adequate"], "P006_archived_recalculation": evidence_sufficient(local_evidence),
                        "P006_independent_physical_use": evidence_sufficient(strong_evidence),
                        "P008": obligations, "P009_scoped": recovery, "P010_scoped": apparent_recovery(visible, recovery)})
    return {
        "domain": "D29", "archive_sha256": registration["archive_sha256"], "kernel_sha256": registration["kernel_sha256"],
        "evidence_files_sha256": FILES, "series_count": len(results), "native_hourly_observations": 336 * len(results),
        "assessment_profile": {
            "unit": "unitless service availability fraction",
            "timing": "Hour bins [t,t+1). Prior window [0,112), hardware disturbance [112,143), decision window [143,167).",
            "criterion": "The frozen diagnostic gate requires six consecutive hours >= 0.99 completed within 24 hours of restoration. This criterion is mandatory for the local P009 application.",
            "visible_normalization": "A qualifying run in the prior period, at least one below-floor disturbance hour and a qualifying post-restoration run.",
            "P005": "Hourly service and aggregate energy/cost do not establish accessible reserve magnitude, topology, mobilization, replenishment or adequacy through the horizon.",
            "P006_archived_recalculation": "Use is replay of an immutable modeled fixture. Freshness means exact pinned revision. Scope is the full registered hardware fixture grid. Integrity and provenance are checked by hash and registry linkage. Same-origin trace and summary are allowed for arithmetic checking. Complete finite fractions must reproduce the published window; a <=1e-12 threshold margin makes numerical certainty unknown.",
            "P006_independent_physical_use": "This proposed use requires independently obtained physical observations and validated external uncertainty. These records are simulator outputs from a single source, so scope and dependence requirements fail for that use.",
            "P008": "Hourly queues lack a closed register of all critical triggers, deadlines, authorized cancellations, supersessions and escalation events.",
            "P009": "Whole-profile viability, compensation, burden, residual deficit, safety and robustness remain unknown. Failure of the mandatory scoped service criterion falsifies the conjunction. Passing it leaves the conjunction unknown.",
            "P010": "Apply the normative explicit FALSE-or-UNKNOWN alternative for P009 only when visible normalization is established under the declared profile."},
        "counts_by_predicate": {key: dict(sorted(Counter(r[key] for r in results).items())) for key in
                                ("prior_sustained_availability", "during_outage_below_floor", "service_criterion", "P005",
                                 "P006_archived_recalculation", "P006_independent_physical_use", "P008", "P009_scoped", "P010_scoped")},
        "series": results}


def domain_map():
    require(sha(INVENTORY.read_bytes()) == INVENTORY_SHA, "Verified source inventory changed")
    sources = {r["domain_id"]: r for r in read_json(INVENTORY)["domains"]}
    require({r[0] for r in ROWS} == set(sources) and len(ROWS) == 30, "Domain coverage mismatch")
    rows = []
    for domain, symbol, reserve, safety, ledger in ROWS:
        src = sources[domain]
        witness = next(q for q in src["quantities"] if q["identifier"] == symbol)
        row = {"domain_id": domain, "domain": src["domain"], "kernel_sha256": src["kernel_sha256"],
               "observable_in_native_schema": witness, "reserve_profile_evidence_needed": reserve,
               "safety_evidence_needed": safety, "critical_obligation_evidence_needed": ledger,
               "P005_whole_system": U, "P006_whole_system": U, "P008_whole_system": U, "P009_whole_system": U,
               "status_basis": "Schema witness and source identity only for this map. Complete whole-system profiles and their validated observations have not been established."}
        if domain == "D29":
            row["separate_native_observation_binding"] = "service_assessment.json binds the native service_availability field to the archived availability column for 80 modeled hardware fixtures, with a narrower profile and use."
        rows.append(row)
    return {"inventory_sha256": INVENTORY_SHA, "scope": "One exact source witness and outstanding evidence requests per domain. The evidence requests are proposed domain-specific engineering questions. Other native simulations can report additional quantities.", "rows": rows}


RELATIONS = {
    "BCSOR:029": "The 80 computed windows provide evidence for each truth value of the narrow service criterion.",
    "BCSOR:031": "Each assessment links the native trace, aggregate, adapter, environment and frozen protocol by digest.",
    "BCSOR:050": "The 32 qualifying trajectories meet the bounded service persistence criterion; each has a recorded interval.",
    "BCSOR:069": "Every qualifying service interval has explicit inclusive start and exclusive end hour boundaries.",
    "BCSOR:070": "Each qualifying trajectory witnesses six consecutive observed hours at the required service level.",
    "BCSOR:078": "Each hour contributes a recorded finite scalar representing modeled availability.",
    "BCSOR:079": "The availability value and floor use the same dimensionless fraction. The time axis uses hour bins."}
CONSTRAINTS = {
    "A02": "Each native observation is joined to its case and hour.",
    "A03": "The observed availability field enters the service criterion. Latent viability and safety remain separately unknown.",
    "A06": "P005 requires five profile-specific pieces of reserve evidence and remains unknown for D29.",
    "A08": "P009 does not follow from an output-only recovery gate.",
    "A12": "Unknown prerequisites propagate and the reported threshold margin is evaluated for the archived numerical use.",
    "A13": "Native input, source-registration and ontology digests are checked.",
    "A22": "The case profile requires a complete six-hour window. Missing evidence cannot be silently treated as success.",
    "A23": "The burden prerequisite appears in P009 and is unknown in the service fixture.",
    "A43": "The explicit threshold check uses fractions on both sides. Input outside [0,1] is rejected.",
    "A46": "The fixed service specification, observed trajectory and assessed criterion are distinct records.",
    "A47": "Local elapsed-time evidence, apparent recovery and recovered-state truth are distinct outputs.",
    "A55": "P005 explicitly retains the topology/accessibility and mobilization-time obligations."}
PREDICATES = {"P005": "ReserveAdequate", "P006": "EvidenceSufficient", "P008": "ObligationsResolved",
              "P009": "Recovered", "P010": "ApparentRecovery"}


def canonical_index(path):
    with ZipFile(path) as archive:
        names = [n for n in archive.namelist() if n.endswith("BCSO_UBSRL_RC_2.2_semantic_payload.jcs.json")]
        require(len(names) == 1, "Expected one canonical semantic payload")
        data = archive.read(names[0])
    require(sha(data) == CANON, "Wrong canonical semantic payload")
    canon = json.loads(data)
    output = {"canonical_payload_sha256": CANON, "object_id": canon["object_id"],
              "coverage_scope": "Bindings and checks apply only to this adapter and its declared materialized evidence. Unassessed records have no established use here. This inventory is not a release-wide conformance test."}
    for group, ids, active in (("relations", {f"BCSOR:{i:03}" for i in range(1,101)}, RELATIONS),
                               ("constraints", {f"A{i:02}" for i in range(1,61)}, CONSTRAINTS),
                               ("predicates", {f"P{i:03}" for i in range(1,19)}, PREDICATES)):
        rows = canon[group]
        require({r["id"] for r in rows} == ids and len(rows) == len(ids) and active.keys() <= ids, f"{group} ID mismatch")
        output[group] = []
        for r in rows:
            key = r["id"]
            if group == "predicates" and key in active:
                require(r["name"] == active[key], "Normative predicate name mismatch")
            label = r.get("label", r.get("name"))
            status = "unassessed"
            basis = "No instance or conformance check is asserted by this bounded adapter."
            if key in active:
                status = {"relations": "witnessed_in_D29_fixture", "constraints": "partially_exercised_in_adapter",
                          "predicates": "scoped_executable_binding"}[group]
                basis = active[key] if group != "predicates" else "See predicates.py and service_assessment.json for required inputs, proposed use and truth."
            record_sha = sha(json.dumps(r, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
            output[group].append({"id": key, "label": label, "canonical_record_sha256_sorted_json": record_sha,
                                  "status": status, "basis": basis})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ontology", type=Path, help="Owner-supplied frozen RC-2.2 ZIP")
    parser.add_argument("--write", action="store_true", help="Write the three receipts after validation")
    args = parser.parse_args()
    require(not args.write or args.ontology is not None, "Regeneration requires canonical source")
    outputs = {"service_assessment.json": native_service(), "domain_obligations.json": domain_map()}
    if args.ontology:
        outputs["canonical_coverage.json"] = canonical_index(args.ontology)
    else:
        require(sha((HERE / "canonical_coverage.json").read_bytes().replace(b"\r\n", b"\n")) == INDEX, "Public canonical coverage index changed")
        canon = read_json(HERE / "canonical_coverage.json")
        require(canon["canonical_payload_sha256"] == CANON and [len(canon[k]) for k in ("relations","constraints","predicates")] == [100,60,18], "Public index identity/count mismatch")
    for name, report in outputs.items():
        path = HERE / name
        if args.write:
            write_receipt(path, report)
        else:
            require(report == read_json(path), f"Saved receipt differs: {name}")
    print(json.dumps(outputs["service_assessment.json"]["counts_by_predicate"], sort_keys=True))


if __name__ == "__main__":
    main()
