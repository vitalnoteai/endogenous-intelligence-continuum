"""One public entry point for the workspace and isolated, anonymous project trials."""
import csv
import io
from .materials import canonical, ensure, fingerprint, intake, tables, arrows, specifications, materialize
from .english import Brief
from .inference import Effort, complete
from .search import Search


def export_csv(rules, rows, plan, groups):
    columns = rules["columns"]
    buf = io.StringIO()
    write = csv.writer(buf, lineterminator="\n")
    write.writerow(columns)
    for key in plan:
        record = dict(rows[key])
        if groups:
            record["group"] = groups[key]
        ensure(all(record.get(h) is not None for h in columns), "A requested output value is missing.")
        write.writerow([record[h] for h in columns])
    content = buf.getvalue()
    readback = csv.DictReader(io.StringIO(content))
    ensure(readback.fieldnames == columns, "The exported header failed verification.")
    for key, row in zip(plan,readback,strict=True):
        for h in columns:
            expected = groups[key] if groups and h == "group" else rows[key][h]
            ensure(row[h] == str(expected), "The exported value failed verification.")
    return dict(name=rules.get("filename","result.csv"), content=content)


def deliver(packet):
    trace = dict(visited=0, feasible=0, discarded=[], measurements=[])
    revised = "previous" in packet
    result = dict(status="held", reason="", artifact=None, request=fingerprint(packet),
                  previous=fingerprint(packet["previous"]) if revised else None, sources={}, requirements=[],
                  trace=trace, checks={}, limits=[
                      "Offline project. Only requirements understood from the supplied sources were tested.",
                      "Integers use the units in the sources. Remaining ties use identifier order.",
                      "No external action was taken."])
    try:
        files, messages = intake(packet,result)
        rows, fields = tables(files)
        edges = arrows(files,rows)
        measures = specifications(files,fields)
        brief = Brief(fields, rows, edges, trace, files)
        rules = brief.interpret(messages)
        result["requirements"] = list(brief.rules.values())
        if revised:
            ensure(packet["added"] or any(r["source"] == "@change" for r in result["requirements"]),
                   "The notice has no changed requirement or replacement file.")
        if trace["context"]:
            result["limits"].append("Review the background statements separated from binding requirements.")
        result["checks"]["sources"] = True
        trace["priority"] = {name:list(rank) for name,_,rank in messages}
        effort = Effort(trace)
        blanks = set()
        if "learn" in rules:
            blanks = complete(rows, rules["learn"], effort)
            result["limits"].append("Inferred cells depend on the simplest consistent expressions searched.")
        blocked = materialize(rows,measures,trace)
        result["checks"]["measurements"] = True
        model = Search(rows,rules,edges,blocked,blanks,effort)
        plan, groups = model.solve()
        result["checks"]["constraints"] = True
        artifact = export_csv(rules, rows, plan, groups)
        result["checks"]["readback"] = True
        if revised:
            prior = packet["previous"]
            old = {r["key"]:r["value"] for r in prior["requirements"]}
            trace["revision"] = dict(prior_artifact=fingerprint(prior["artifact"]),
                                     changed=sorted(k for k in old.keys()|rules.keys() if old.get(k)!=rules.get(k)),
                                     retained=sorted(k for k in old.keys()&rules.keys() if old[k]==rules[k]),
                                     new_artifact=fingerprint(artifact))
            result["checks"]["lineage"] = True
        result.update(status="delivered", artifact=artifact)
    except (ValueError, KeyError, TypeError, ArithmeticError, SyntaxError, RecursionError, csv.Error, IndexError) as exc:
        result["reason"] = str(exc)[:320] or "The project needs clarification."
    if len(canonical(result)) > 65536:
        result.update(status="held", artifact=None, reason="The evidence exceeds the output limit.",
                      requirements=[], checks={}, trace=dict(visited=trace["visited"], feasible=trace["feasible"],
                                                             discarded=[]))
    return result
