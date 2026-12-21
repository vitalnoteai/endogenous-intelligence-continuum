"""Join the ontology, binding expressions and shared resource model before synthesis."""
from copy import deepcopy
import json

from .algebra import compile_laws, logical, realize
from .finite import items, name, reserve, synthesize
from .logic import TRUE, FALSE, case, paths, vocabulary, negate
from .operators import inventory
from .records import HERE, registry, require, signature, digest

FIXED = {"reserve_claim","network_reserve","network_limits_material","limits","horizon","function",
         "demand_class","reserve_magnitude","accessibility","topology","mobilization_time","replenishment",
         "reserve_horizon","routing","dependency","resources","consequential_action","translated_use",
         "consequential_deployment","authoritative_mutation","executable_intervention","intervention_permitted"}
REQUIRED = {"context","horizon","costs","base","actions","worlds","laws","facts","goals"}
OPTIONAL = {"records","links","paths","constraints","limit","forbid"}


def example():
    return json.loads((HERE / "service.json").read_bytes())


def revision():
    files = ("model.py","algebra.py","logic.py","finite.py","records.py","operators.py")
    return signature(dict(source=registry()["revision"],operators=signature(inventory()),
                          engine={p:digest((HERE/p).read_bytes()) for p in files}))


def flag(ports, k):
    require(type(k) is str and k in ports, "Unbound Boolean input")
    return logical(ports[k])


def named_list(x):
    require(type(x) is list and all(type(k) is str for k in x) and len(set(x)) == len(x), "Use unique names")
    return set(x)


def check_shape(spec):
    require(type(spec) is dict and REQUIRED <= spec.keys() <= REQUIRED | OPTIONAL, "Unexpected profile fields")
    name(spec["context"])
    require(type(spec["costs"]) is dict and len(spec["costs"]) <= 16, "Expected measurement costs")
    require(type(spec["base"]) is dict, "Expected shared inputs")
    worlds = spec["worlds"]
    require(type(worlds) is list and 0 < len(worlds) <= 128, "Expected 1 to 128 cases")
    actions = items(spec["actions"], {"id","values","lots"}, 32)
    require(len(actions)*len(worlds) <= 256, "Split the profile into smaller comparison sets")
    require(type(spec["facts"]) is dict and spec["facts"].keys() <= vocabulary() - FIXED,
            "Unknown or reserved fact")
    goals = named_list(spec["goals"])
    require(goals, "Supply at least one goal")
    excluded = named_list(spec.get("forbid",[]))
    require(excluded <= registry()["predicates"].keys() and not excluded & (goals | {"P005","P007"}),
            "Use distinct required and forbidden predicates")
    constraints = named_list(spec.get("constraints",[]))
    require(constraints <= registry()["axioms"].keys(), "Unknown constraint")
    require(all(registry()["axioms"][k]["mode"] == "must" for k in constraints),
            "A recommendation or permission is not mandatory")
    for k in ("records","links","paths"):
        require(type(spec.get(k,[])) is list, "Expected a list of "+k)
    for r in spec.get("records",[])+spec.get("links",[]):
        require(type(r) is dict and r.get("context")==spec["context"], "Evidence boundary mismatch")
    for w in worlds:
        require(type(w) is dict and set(w)=={"values","needs"} and type(w["values"]) is dict,
                "Each case needs values and demands")
        require(w["values"].keys()==worlds[0]["values"].keys() and spec["costs"].keys() <= w["values"].keys(),
                "Measurements must be present in every case before the action")
        require(type(w["needs"]) is list and 0 < len(w["needs"]) <= 32, "Use 1 to 32 functions")
    for a in actions.values():
        require(type(a["values"]) is dict and actions[spec["actions"][0]["id"]]["values"].keys()==a["values"].keys(),
                "Use the same action ports")
        require(type(a["lots"]) is list and 0 < len(a["lots"]) <= 32, "Use 1 to 32 lots")
    rows = compile_laws(spec["laws"])
    require(len(rows)*len(actions)*len(worlds) <= 50000, "Too many joint substitutions")
    require(goals <= {r[0] for r in rows} | registry()["predicates"].keys(), "Unbound goal")
    return rows, actions, goals | {"P005","P007"}, constraints


def bind(spec, ports):
    records, links = deepcopy(spec.get("records",[])), deepcopy(spec.get("links",[]))
    for record in records:
        f = record.get("fields",{})
        require(type(f) is dict, "Invalid declaration")
        for key,value in f.items():
            if type(value) is dict and set(value)=={"port"}:
                k = value["port"]
                require(type(k) is str and k in ports, "Unbound field")
                f[key] = str(ports[k])
        ev = record.get("evidence",{})
        require(type(ev) is dict, "Invalid evidence")
        for e in ev.values():
            if type(e) is dict and "port" in e:
                require("status" not in e, "Conflicting evidence")
                e["status"] = flag(ports,e.pop("port"))
    for link in links:
        require(type(link.get("facts")) is dict, "Missing directed evidence")
        for key,v in link["facts"].items():
            if type(v) is dict and set(v)=={"port"}:
                link["facts"][key] = flag(ports,v["port"])
    return records, links


def joint(spec, w, a, rows, goals, constraints):
    capacity = reserve(a["lots"],w["needs"],spec["horizon"])
    satisfied = capacity["feasible"]
    model = dict(ticks=spec["horizon"],delivered=capacity["delivered"],required=capacity["required"],
                 routable=satisfied,stock=sum(l["capacity"] for l in a["lots"]))
    ports, trace = realize(rows,spec["base"],w["values"],a["values"],model)
    facts = {k:flag(ports,v) for k,v in spec["facts"].items()}
    # Accessibility and topology are explicit in the model. Magnitude is usable, routed supply.
    facts.update(reserve_claim=True,network_reserve=True,network_limits_material=True,
                 limits=all("capacity" in lot for lot in a["lots"]), horizon=spec["horizon"]>0,
                 function=bool(w["needs"]),demand_class=all("units" in job for job in w["needs"]),
                 reserve_magnitude=satisfied,resources=satisfied,
                 accessibility=all("routes" in lot for lot in a["lots"]),
                 topology=True,routing=True,dependency=True,  # Validated lot-to-job graph
                 mobilization_time=all("deadline" in j for j in w["needs"]),
                 replenishment=all("available" in lot for lot in a["lots"]),
                 reserve_horizon=all(j["deadline"]<=spec["horizon"] for j in w["needs"]),
                 executable_intervention=True,intervention_permitted=False,consequential_action=False,
                 consequential_deployment=False,authoritative_mutation=False,translated_use=False)
    out = case(facts,*bind(spec,ports))
    results = {k:(out["predicates"][k] if k in out["predicates"] else
                  TRUE if flag(ports,k) else FALSE) for k in sorted(goals)}
    for k in sorted(constraints):
        results[k] = out["axioms"][k]["state"]
    for k in spec.get("forbid",[]):
        results["~"+k] = negate(out["predicates"][k])
    results["contract"] = out["contract"]
    for i,q in enumerate(spec.get("paths",[])):
        require(type(q) is dict and set(q)=={"from","to","relations"} and
                type(q["relations"]) is list and 0 < len(q["relations"]) <= 64 and
                all(type(k) is str for k in q["relations"]), "Invalid directed path")
        start,end = name(q["from"]),name(q["to"])
        found = end in paths(out["links"],start,q["relations"])
        results[f"path {i}"] = TRUE if found else "unwitnessed"
    blockers = {k:v for k,v in results.items() if v != TRUE}
    issues = {k:v for k,v in out["axioms"].items() if v["trigger"] != "unknown" and v["state"] != TRUE}
    return dict(action=a["id"],feasible=not blockers,blockers=blockers,trace=trace,reserve=capacity,
                predicates=out["predicates"],events=out["events"],constraints=issues,
                unresolved_applicability=out["unresolved_applicability"],instances=out["instances"],
                links=out["links"])


def translate(spec):
    rows, actions, goals, constraints = check_shape(spec)
    readings, alternatives, trials = [], [], []
    for w in spec["worlds"]:
        readings.append({k:w["values"][k] for k in spec["costs"]})
        results = [joint(spec,w,a,rows,goals,constraints) for a in actions.values()]
        alternatives.append([x["action"] for x in results if x["feasible"]])
        trials.append(results)
    decision = synthesize(readings,alternatives,spec["costs"],list(actions),spec.get("limit",8192))
    d = registry()
    bindings = {k:key for k,key,_ in rows}
    modules = sorted({d["classes"][key]["module"] for key in bindings.values()})
    return dict(ontology=d["revision"],translator=revision(),profile=signature(spec),context=spec["context"],bindings=bindings,
                modules=modules,alternatives=alternatives,trials=trials,**decision)
