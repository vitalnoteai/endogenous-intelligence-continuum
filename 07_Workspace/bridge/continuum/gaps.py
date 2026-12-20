"""Contrast verified consequences under a frozen observation interface."""
from ..kit.engine import digest
from .representations import graph_check, project_stream


def diagnose(rows):
    if type(rows) is not list or not 4 <= len(rows) <= 64:
        return dict(status="invalid", reason="Need four to 64 observations.")
    raw, projected, conflicts = {}, {}, []
    for i, r in enumerate(rows):
        if (type(r) is not dict or set(r) != {"graph","label"} or
                type(r["label"]) is not int or r["label"] not in (0,1)):
            return dict(status="invalid", reason="Bad observation.", row=i)
        g, y = r["graph"], r["label"]
        try:
            graph_check(g)
        except ValueError as error:
            return dict(status="invalid", reason=str(error), row=i)
        key = digest(g)
        if key in raw:
            if rows[raw[key]]["label"] != y:
                return dict(status="unresolved", reason="Same permitted evidence, incompatible outcomes.",
                            rows=[raw[key],i], alternatives=["unobserved cause","measurement error"])
            return dict(status="invalid", reason="Duplicate observation.", row=i)
        raw[key] = i
        signature = digest(project_stream(g))
        if signature in projected:
            j = projected[signature]
            if rows[j]["label"] != y:
                differences = [[k,t] for k in range(2) for t,(a,b) in enumerate(
                    zip(g["links"][k], rows[j]["graph"]["links"][k])) if a != b]
                conflicts.append(dict(rows=[j,i], changes=differences, projected=signature))
        else:
            projected[signature] = i
    if not conflicts:
        return dict(status="ordinary", reason="No conflicting choices under the current projection.")
    if len({x["projected"] for x in conflicts}) < 2:
        return dict(status="unresolved", reason="Seek a second independent contrast.")
    pair = min(conflicts, key=lambda c:len(c["changes"]))
    fields = sorted({k for k,_ in pair["changes"]})
    return dict(status="gap", witness=pair, evidence=digest(rows), count=len(conflicts),
                need="BCSO:0843", decision="BCSO:0118", inquiry="BCSO:0838", differential="BCSO:0115",
                question=f"Which change in observed mappings {fields} explains the opposite choices in "
                         f"records {pair['rows']} with identical endpoint histories?",
                alternatives=["no stable effect","measurement error","different reachable observations"])
