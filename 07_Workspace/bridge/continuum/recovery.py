"""Search for a missing compatible body when a released mapping cannot explain new observations."""
from ..kit.engine import need, digest
from .mapping import profile, bind, match_stage, transfer_apply
from .procedures import primitives


def widen(rows, proposals):
    compatible, used, attempts = [],0,[]
    for start in range(0,len(proposals),12):
        segment = match_stage(rows,proposals[start:start+12],True)
        used += segment["tests"]
        attempts.extend(segment["attempts"])
        compatible.extend(t for t in segment["attempts"] if not t["checks"])
    return dict(eligible=compatible,tests=used,attempts=digest(attempts),
                rejected=[t["checks"][0] if t["checks"] else None for t in attempts])


def reassess(job):
    rows,pool,original=job["calibration"],job["proposals"],job["original"]
    need(0<len(pool)<=540 and len({digest(x) for x in pool})==len(pool),"Repeated or excessive proposals.")
    current=bind(profile(),rows,original)
    stages=current["stages"]
    if current["trusted"]:
        return dict(change=False,programs=current["programs"],flip=current["flip"],trusted=True,
                    reason="Current mapping remains valid.",tests=0)
    found=[widen(r,pool) for r in rows]
    matches=[s["eligible"][0] if len(s["eligible"])==1 else None for s in found]
    programs=[x["body"] if x else None for x in matches]
    trusted=all(matches) and programs[0]!=programs[1]
    return dict(change=trusted, programs=programs,flip=[x["flip"] if x else None for x in matches],
                trusted=trusted,tests=sum(s["tests"] for s in found),diagnosis="memory" if trusted else "unresolved",
                reason="No compatible retained binding. Test a wider retrieval." if trusted else "No unique repair.",
                previous=[s["exact"] for s in stages],evidence=digest(rows),policy=digest(pool),
                findings=found,scope="this calibration only",restores=digest(original),predicate="P018")


def deploy(job):
    need(digest(job["mapping"])==job["seal"],"Changed intervention.")
    return transfer_apply(dict(mapping=job["mapping"],tentative=False,tests=job["tests"],losses=job["losses"]))
