"""Bind explicit equation headings to registered package hashes, without distributing source prose."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
PHASE=HERE.parent
MARK=re.compile(rb"^(?:\*\*|### )(E\d{2,3}|HNS-\d{3})(?=[. :])",re.M)
ALL=[f"E{i:02}" for i in range(1,211)]+[f"HNS-{i:03}" for i in range(1,25)]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(p):
    return json.loads(p.read_bytes())


def require(ok):
    if not ok:
        raise ValueError("Equation source mismatch")


def collect(bundle,handoff,hospital):
    visited=set()
    other={}
    docs={}
    found={}
    def walk(raw):
        key=sha(raw)
        if key in visited:
            return
        visited.add(key)
        with ZipFile(io.BytesIO(raw)) as z:
            for name in z.namelist():
                if name.lower().endswith(".zip"):
                    walk(z.read(name))
                if not name.lower().endswith(".md"):
                    continue
                text=z.read(name)
                marks=list(MARK.finditer(text))
                if not marks:
                    continue
                role={"ENGINEERING_REPORT.md":"aviation instantiation",
                      "PROSPECTIVE_LAW_DISCOVERY_MASTER_PROTOCOL.md":"experiment labels"}.get(Path(name).name)
                if role:
                    other[sha(text)]=dict(role=role,labels=[m.group(1).decode() for m in marks])
                    continue
                doc=docs.setdefault(sha(text),dict(parents=[],sections=[]))
                doc["parents"].append(key)
                if doc["sections"]:
                    continue
                for i,m in enumerate(marks):
                    label=m.group(1).decode()
                    end=marks[i+1].start() if i+1<len(marks) else len(text)
                    require(label in ALL and label not in found)
                    found[label]=sha(text)
                    doc["sections"].append(dict(id=label,start=m.start(),stop=end,sha256=sha(text[m.start():end])))
    raw=bundle.read_bytes()
    require(sha(raw)==read(PHASE/"models/probes.json")["owner_archive_sha256"])
    walk(raw)
    with ZipFile(handoff) as z:
        manifest=json.loads(z.read("SHA256_FILE_MANIFEST.json"))
        for row in manifest["files"]:
            content=z.read(row["path"])
            require(sha(content)==row["sha256"] and len(content)==row["size"])
        runtime=z.read(manifest["active_runtime"])
        frozen=z.read("02_RESEARCH_FOUNDATION/FROZEN_C1_0_SOURCE.md")
        require(all(b"### "+k+b". " in frozen for k in [b"S",b"B",b"R"]))
        with ZipFile(io.BytesIO(runtime)) as source:
            pins=read(PHASE.parent/"results/recursive/upgrade/protocol.json")["source_sha256"]
            for name,digest in pins.items():
                require(sha(source.read(name.removeprefix("source/")))==digest)
    with ZipFile(hospital) as z:
        kernel=sha(z.read("Hospital_Operating_Model_v4/legacy_v1_2/hospital_ns/model.py"))
        hospital_math=[sha(z.read(n)) for n in z.namelist() if "/legacy_v1_2/docs/" in n and
                       n.endswith(".md") and MARK.search(z.read(n))]
        require(len(hospital_math)==3 and set(hospital_math)<=docs.keys())
    return dict(bundle_sha256=sha(raw),handoff_sha256=sha(handoff.read_bytes()),
                hospital_source_sha256=sha(hospital.read_bytes()),hospital_legacy_kernel=kernel,
                hospital_math=sorted(hospital_math),runtime_sha256=sha(runtime),runtime_files_checked=len(pins),
                distinct_namespaces=other,
                canonical_rc22=manifest["canonical_rc22_semantic_sha256"],handoff_members_verified=len(manifest["files"]),
                frozen_C10_sha256=sha(frozen),documents=docs,missing_explicit_definitions=[k for k in ALL if k not in found])


def verify(data):
    census=json.loads(gzip.decompress((PHASE/"package_inventory/catalog.json.gz").read_bytes()))
    require(census["bundle_sha256"]==data["bundle_sha256"])
    members={k:{m["sha256"]:m["bytes"] for m in v["members"]} for k,v in census["packages"].items()}
    require(data["hospital_legacy_kernel"]==read(PHASE/"models/observations/D07.json")["kernel_sha256"])
    require(data["runtime_sha256"]==read(PHASE.parent/"phase1/recursive/protocol.json")["archive_sha256"])
    require(data["canonical_rc22"]=="97a7d2e6c281f72383aee5110b48cb4c1f207703a03b1a3471217f84c1b465f1")
    labels=[]
    for h,doc in data["documents"].items():
        require(all(members[k][h]==doc["sections"][-1]["stop"] for k in doc["parents"]))
        for item in doc["sections"]:
            require(0<=item["start"]<item["stop"] and len(item["sha256"])==64)
            labels.append(item["id"])
    require(len(labels)==len(set(labels)) and set(labels)<=set(ALL)
            and [k for k in ALL if k not in labels]==data["missing_explicit_definitions"])
    print(len(labels),"definitions including",sum(k.startswith("HNS") for k in labels),"hospital entries")


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--sources",nargs=3,type=Path,metavar=("BUNDLE","HANDOFF","HOSPITAL"))
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    path=HERE/"lineage.json"
    if args.sources:
        evidence=collect(*args.sources)
        verify(evidence)
        if args.write:
            path.write_bytes((json.dumps(evidence,indent=2)+"\n").encode())
        require(read(path)==evidence)
    verify(read(path))
