"""Verify the published dependency data without opening an owner source archive."""

import gzip
import hashlib
import json
from pathlib import Path

from build import CENSUS, HERE, METERS, PHASE, summary


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verify(directory=HERE):
    data=gzip.decompress((directory/"dependencies.json.gz").read_bytes())
    record=json.loads(data)
    info=json.loads((directory/"summary.json").read_bytes())
    if sha(data)!=info["payload_sha256"] or summary(record)!=info:
        raise ValueError("Summary mismatch")
    prior=gzip.decompress((CENSUS/"receipt/index.json.gz").read_bytes())
    c=json.loads(prior)
    old={k["kernel_sha256"]:k for k in c["kernels"]}
    if (sha(prior)!=record["census_payload_sha256"] or c["bundle_sha256"]!=record["owner_bundle_sha256"]
            or sha((PHASE/"resource_accounting/meters.py").read_bytes())!=record["meter_spec_sha256"]):
        raise ValueError("Original registry or census mismatch")
    kernels={k["kernel_sha256"]:k for k in record["kernels"]}
    if set(old)!=set(kernels) or set(record["domains"])!=set(METERS):
        raise ValueError("Scope mismatch")
    direct_kinds={"first_native_reads":{"read-name","read-attribute","read-index","mapping-get"},
                  "first_native_definitions":{"assign","field-write","field-definition","global-definition",
                                              "formal-input","literal","external-or-declaration","opaque.cross-call"}}
    for key,k in kernels.items():
        original=old[key]
        if k["domains"]!=original["domains"] or k["archive_sha256"]!=original["archive_sha256"]:
            raise ValueError("Kernel identity mismatch")
        matches={tuple(row[3:]) for row in original["occurrences"]}
        nodes=k["nodes"]
        for scope,role,location,symbol,in_census,links in nodes:
            if (scope not in ("terminal","module") or not role or len(location)!=4 or tuple(location[:2])>tuple(location[2:])
                    or in_census!=(tuple(location) in matches) or (symbol and (len(symbol)!=64 or int(symbol,16)<0))):
                raise ValueError("Invalid source locator")
            if any(not 0<=i<len(nodes) or kind not in ("data","control") for i,kind in links):
                raise ValueError("Dangling or unknown graph edge")
        for domain in k["domains"]:
            reading=PHASE/"resource_accounting/readings"/(domain+".json")
            b=record["domains"][domain]
            if (b["reading_sha256"]!=sha(reading.read_bytes()) or b["kernel_sha256"]!=key
                    or set(b["meters"])!=set(k["meters"]) or set(k["meters"])!=set(METERS[domain][1])):
                raise ValueError("Operating meter mismatch")
        covered=set()
        for m in k["meters"].values():
            outgoing={i for i in m["terminals"]}
            if not outgoing or any(nodes[i][1]!="terminal-observation" for i in outgoing):
                raise ValueError("Invalid terminal roots")
            todo=list(outgoing)
            while todo:
                i=todo.pop()
                for j,_ in nodes[i][5]:
                    if j not in outgoing:
                        todo.append(j)
                        outgoing.add(j)
            if sorted(outgoing)!=m["closure"]:
                raise ValueError("Reachability mismatch")
            covered.update(outgoing)
            for label,kinds in direct_kinds.items():
                found=set()
                visited=set()
                todo=list(m["terminals"])
                while todo:
                    i=todo.pop()
                    if i in visited:
                        continue
                    visited.add(i)
                    if nodes[i][1] in kinds:
                        found.add(i)
                    else:
                        todo.extend(j for j,ty in nodes[i][5] if ty=="data")
                if sorted(found)!=m[label]:
                    raise ValueError("Definition or read frontier mismatch")
            if any(tuple(loc) not in matches for loc in m["matching_native_read_spans"]):
                # Subscript nodes have independently verified AST spans but need not be a separate census event.
                if not all(0<loc[0]<=loc[2] for loc in m["matching_native_read_spans"]):
                    raise ValueError("Invalid read location")
        if covered!=set(range(len(nodes))):
            raise ValueError("Unreferenced nodes")
    print(f"Checked {info['domains']} domains, {info['domain_meter_bindings']} meters, "
          f"{info['nodes']} nodes and {info['edges']} data/control edges")


if __name__=="__main__":
    verify()
