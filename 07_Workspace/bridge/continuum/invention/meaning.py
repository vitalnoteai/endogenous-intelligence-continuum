"""Minimal project-specific bindings for research evidence. No automatic transfer authority."""
import csv
import io

from ...kit.engine import digest, need
from ...research import _read

RELEASE = "08_BCSO_Class_Baseline/release/RC-3.0"
EDGES = (("BCSO:0115", "BCSOR:118", "BCSO:0114"),
         ("BCSO:0842", "BCSOR:101", "BCSO:0114"),
         ("BCSO:0821", "BCSOR:112", "BCSO:0114"),
         ("BCSO:0851", "BCSOR:053", "BCSO:0174"))


def load():
    def rows(name):
        data = _read(f"{RELEASE}/{name}_v3.0.csv")
        return {r["id"]: r for r in csv.DictReader(io.StringIO(data.decode("utf-8-sig")))}

    classes = rows("BCSO_classes")
    relations = rows("BCSOR_relations")
    constraints = rows("A_constraints")
    rules = rows("UBSRL_predicates")
    ids = {i for edge in EDGES for i in edge if i.startswith("BCSO:")}
    ids.update(["BCSO:0118", "BCSO:0843", "BCSO:0855", "BCSO:0212", "BCSO:0679"])
    records = {i: classes[i] for i in sorted(ids)}
    records.update({r: relations[r] for _, r, _ in EDGES})
    records.update({i: constraints[i] for i in ("A10", "A11", "A12", "A13", "A25", "A30", "A35")})
    records.update({i: rules[i] for i in ("P006", "P012", "P013", "P014", "P016", "P017")})
    return dict(release="RC-3.0", fingerprint=digest(records), edges=[list(e) for e in EDGES],
                terms={k: row.get("label", row.get("name")) for k, row in records.items()})


def require_edge(profile, subject, relation, obj):
    need((subject, relation, obj) in EDGES and [subject, relation, obj] in profile["edges"]
         and all(profile["terms"].get(key) for key in (subject, relation, obj)),
         "Outside this profile's directed relation contract.")


def assessment(profile, *, sealed, same_version, changed, results):
    """A narrow profile. A successful comparison permits only a recorded local trial."""
    need(all(k in profile["terms"] for k in ("P006", "P012", "P013", "P014", "P016", "P017")),
         "Missing evidence predicate.")
    require_edge(profile, "BCSO:0821", "BCSOR:112", "BCSO:0114")
    require_edge(profile, "BCSO:0851", "BCSOR:053", "BCSO:0174")
    complete = (isinstance(results, dict) and {"n", "parent", "child"} <= results.keys()
                and type(results["n"]) is int
                and all(type(v) is int and 0 <= v <= results["n"] for v in results.values()))
    replay = "supported" if sealed else "refuted"
    versions = "supported" if same_version else "refuted"
    enough = complete and sealed and same_version and results["n"] >= 16
    gap = results["child"] - results["parent"] if enough else None
    return dict(P013=replay, P014=versions, P006="supported" if enough else "unknown",
                P012="unknown", P016="supported",
                P017="supported" if changed and enough and gap <= 0 else "unknown",
                disposition="retain for local comparison" if changed and enough and gap > 0 else "hold",
                authority="Offline comparison only", promote=False)
