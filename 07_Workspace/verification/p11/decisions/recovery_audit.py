"""Reproduce the separate capacity test and apply its fixed preservation rule."""
from .common import HERE,WORK,need,read,sha,seal,encode
from .audit import verify_package,same,pin
from .assemble import case_binding
from .capacity import replay,ARMS

FROZEN_RETRY="9176dd824da6a38d208e4c721163331904a7c19c"
LOCKS={"alpha":"d9fefbe482e4b5e7694fa21456592b2cfc121fdcc679b873a1cb479d13d6932d",
       "beta":"2e877a673370278cff06d72cac435a30da595e91b28a9e08a58cb609796d338b"}


def grade(tag,folder,records,reviews):
    labels=read(folder/"labels.json")
    keys={f"{tag}{i:02d}" for i in range(1,8 if tag in "AB" else 9)}
    need(sorted(labels.values())==sorted(ARMS),"Changed retry roster")
    left,right=reviews
    need(set(left)==set(right)==set(labels),"Missing score set")
    rows={key:dict(id=key,suite=tag,passes={},stages={},used=[],errors=[],withheld=[]) for key in sorted(keys)}
    for slot,arm in labels.items():
        need(set(left[slot])==set(right[slot])==keys,"Changed retry tasks")
        for key in sorted(keys):
            a,b=left[slot][key],right[slot][key]
            for field in ("pass","initial","change"):
                need(type(a[field]) is bool and a[field] is b[field],"Unresolved retry decision "+key)
            need(a["pass"]==(a["initial"] and a["change"]),"Invalid retry aggregation")
            row=rows[key]
            row["passes"][arm]=a["pass"]
            row["stages"][arm]=[a["initial"],a["change"]]
            for stage in ("initial","change"):
                item=records[arm][stage][key]
                if item["answer"] is None:
                    need(a[stage] is False,"Credited refusal")
                    row["withheld"].append([arm,stage])
                elif not a[stage]:
                    row["errors"].append([arm,stage])
                if arm!="adaptive":
                    continue
                before=records["dense"][stage][key]
                strategy=item["trace"]["strategy"]
                if strategy=="sparse":
                    need(before["trace"].get("strategy")=="capacity","Unauthorized retry")
                    row["used"].append(stage)
                if before["answer"] is not None:
                    need(same(before["answer"],item["answer"]),"Replaced a working delivery")
    return list(rows.values())


def review(rows):
    require_ids={f"{s}{i:02d}" for s in "ABCD" for i in range(1,8 if s in "AB" else 9)}
    need(len(rows)==len(require_ids) and {r["id"] for r in rows}==require_ids,"Incomplete project roster")
    gains=[r["id"] for r in rows if r["passes"]["adaptive"] and not r["passes"]["dense"]]
    losses=[r["id"] for r in rows if r["passes"]["dense"] and not r["passes"]["adaptive"]]
    added_errors=[r["id"] for r in rows if any(a=="adaptive" and s in r["used"] for a,s in r["errors"])]
    original=[r["id"] for r in rows if r["suite"] in "AB" and not r["passes"]["dense"]]
    fresh_gains=[k for k in gains if k[0] in "CD"]
    retained=bool(original and all(k in gains for k in original) and fresh_gains and not losses and not added_errors)
    def count(items):
        return dict(total=len(items),**{arm:sum(r["passes"][arm] for r in items) for arm in ARMS})
    return dict(gains=gains,losses=losses,added_errors=added_errors,fresh_gains=fresh_gains,retained=retained,
                regression=count([r for r in rows if r["suite"] in "AB"]),
                variants=count([r for r in rows if r["suite"] in "CD" and not r["id"].endswith("08")]),
                stress=count([r for r in rows if r["suite"] in "CD" and r["id"].endswith("08")]))


def check(manifests,write=False):
    for path in (HERE/"CAPACITY.md",HERE/"capacity.py",WORK/"bridge"/"continuum"/"finite"/"sparse.py"):
        pin(FROZEN_RETRY,path)
    packages={name:HERE/name/"transfer" for name in ("alpha","beta")}
    for name,folder in packages.items():
        verify_package(name,HERE/name/"transfer-lock",LOCKS[name])
        verify_package(name,folder,manifests[name])
    fresh=read(HERE/"fresh.json")
    rows=[]
    for tag in "ABCD":
        folder=HERE/"runs"/("retry"+tag)
        if tag in "CD":
            info=fresh[tag]
            case_binding(packages[info["reviewer"]],info,folder)
        else:
            for stage in ("initial","change"):
                need(sha(folder/(stage+".json"))==sha(HERE/"runs"/tag/(stage+".json")),"Changed regression input")
        for package in packages.values():
            for file in ("answers.json","seal.json"):
                need(sha(folder/file)==sha(package/"submissions"/tag/file),"Unbound retry answers")
        records=replay(tag,folder)
        if tag in "AB":
            for stage in ("initial","change"):
                original=read(HERE/"runs"/tag/(stage+"_outputs.json"))["outputs"]["reuse"]["delivery"]
                need(same(original,{k:v["answer"] for k,v in records["dense"][stage].items()}),"Dense baseline diverged")
        reviews=[]
        for name,p in packages.items():
            original_grades=read(HERE/name/"transfer-lock"/(tag+".json"))
            need(same(read(p/"blind"/(tag+".json")),original_grades),"Unblinded retry grades changed")
            reviews.append(original_grades)
        rows+=grade(tag,folder,records,reviews)
    result=dict(review(rows),rows=rows,manifests=manifests,freeze=FROZEN_RETRY)
    path=HERE/"capacity_result.json"
    if write:
        seal(path,result)
    need(path.read_bytes()==encode(result),"Stored capacity assessment diverged")
    return result
