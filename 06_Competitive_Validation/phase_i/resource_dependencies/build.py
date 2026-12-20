"""Build or verify resource-meter slices from the authenticated private bundle."""

import argparse
import ast
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

from slice_model import DEF, EMPTY, Engine, Value, digest, span, union


HERE=Path(__file__).resolve().parent
PHASE=HERE.parent
CENSUS=PHASE/"source_inventory/kernel_index"
sys.path.insert(0,str(CENSUS))
from index import sources, encode, sha
sys.path.insert(0,str(PHASE/"resource_accounting"))
from meters import METERS


def reachable(edges,roots):
    found=set(roots)
    todo=list(found)
    while todo:
        current=todo.pop()
        extra={d for d,_ in edges[current]}-found
        found.update(extra)
        todo.extend(extra)
    return found


def native_path(expr):
    if isinstance(expr,ast.Name):
        return (expr.id,)
    if isinstance(expr,ast.Attribute):
        base=native_path(expr.value)
        return (*base,expr.attr) if base else ()
    if isinstance(expr,ast.Subscript) and isinstance(expr.slice,ast.Constant):
        base=native_path(expr.value)
        return (*base,str(expr.slice.value)) if base else ()
    return ()


def in_scope(fn):
    def unpack(n):
        yield n
        if isinstance(n,(*DEF,ast.Lambda)) and n is not fn:
            return
        for c in ast.iter_child_nodes(n):
            yield from unpack(c)
    return list(unpack(fn))


def select(engine, token, tree_nodes):
    op,sep,path=token.partition(":")
    p=(path if sep else token).split(".")
    first=p.pop(0)
    kind=("returned" if first=="out" else "global" if first=="global" or first not in engine.locals else
          "input" if first in engine.args else "local")
    if first=="global":
        first=p.pop(0)
    flags=set()
    source_reads=set()
    expected=tuple([first,*p])
    if kind!="returned":
        for source in tree_nodes:
            if isinstance(source,(ast.Name,ast.Attribute,ast.Subscript)) and isinstance(source.ctx,ast.Load) and native_path(source)==expected:
                source_reads.add(span(source))
    roots=set()
    for r,(state,ret,guard) in engine.returns.items():
        if kind=="returned":
            possible=[]
            for ident in ret.objects:
                obj=engine.nodes[ident]
                if obj[1]=="container" and engine.container_kinds.get(obj[2])=="Tuple":
                    possible.append(engine.get_field(Value(ret.defs,frozenset([ident])),0,state,r,"terminal-tuple-first"))
                else:
                    if obj[1]!="container":
                        flags.add("return-container-or-tuple-shape-unresolved")
                    possible.append(Value(ret.defs,frozenset([ident])))
            v=union(*possible) if possible else ret
        elif kind=="global":
            v=engine.global_value(first,r)
        else:
            v=state.get(("n",first),EMPTY)
            if not v.defs:
                flags.add("absent-at-possible-return")
                v=engine.make(r,"opaque.missing-frame-value",first,own=True)
        for k in p:
            v=engine.get_field(v,k,state,r,"terminal-projection")
        if sep:
            v=engine.make(r,"terminal-reduce."+op,first,union(v,engine.contents(v,state)))
            flags.add("input-extent-or-element-contents-require-runtime")
        root=engine.make(r,"terminal-observation",token,v,guard)
        roots.update(root.defs)
    return dict(storage=kind,nested=bool(p),reducer=op if sep else None,terminals=sorted(roots),
                matching_native_read_spans=[list(s) for s in sorted(source_reads)],flags=sorted(flags))


def frontiers(engine,roots):
    """First native read or definition on each backwards data edge, independently."""
    parts={}
    for label,kinds in [("first_native_reads",{"read-name","read-attribute","read-index","mapping-get"}),
                        ("first_native_definitions",{"assign","field-write","field-definition","global-definition",
                            "formal-input","literal","external-or-declaration","opaque.cross-call"})]:
        found=set()
        visited=set()
        pending=list(roots)
        while pending:
            i=pending.pop()
            if i in visited:
                continue
            visited.add(i)
            if engine.nodes[i][1] in kinds:
                found.add(i)
            else:
                pending.extend(j for j,role in engine.edges[i] if role=="data")
        parts[label]=sorted(found)
    return parts


def make_kernel(raw, kernel, domains, archive, old):
    fn,fields=METERS[domains[0]]
    tree=ast.parse(raw)
    n=tree
    for name in fn.split("."):
        n=next(st for st in n.body if isinstance(st,DEF) and st.name==name)
    engine=Engine(tree,n,kernel)
    nodes=in_scope(n)
    engine.container_kinds={span(a):type(a).__name__ for a in ast.walk(tree) if isinstance(a,(ast.Dict,ast.Tuple,ast.List,ast.Call,ast.Set))}
    spec={token:select(engine,token,nodes) for token in fields}
    all_nodes=set()
    for token,record in spec.items():
        walk=reachable(engine.edges,record["terminals"])
        all_nodes.update(walk)
        record["closure"]=sorted(walk)
        record.update(frontiers(engine,record["terminals"]))
        record["flags"]=sorted(set(record["flags"])|{engine.nodes[i][1] for i in walk if engine.nodes[i][1].startswith("opaque.")})
    census_spans={tuple(x[3:]) for x in old["occurrences"]}
    native_spans={span(x) for x in ast.walk(ast.parse(raw)) if getattr(x,"end_lineno",None) is not None}
    remap={v:k for k,v in enumerate(sorted(all_nodes))}
    published=[]
    for i in sorted(all_nodes):
        scope,role,loc,sym=engine.nodes[i]
        if loc not in native_spans:
            raise ValueError("Node outside the independently parsed source")
        edges=sorted([remap[t],kind] for t,kind in engine.edges[i] if t!=i)
        published.append([scope,role,list(loc),digest([kernel,scope,sym]) if sym else None,loc in census_spans,edges])
    for rec in spec.values():
        for field in ("closure","terminals","first_native_reads","first_native_definitions"):
            rec[field]=[remap[i] for i in rec[field]]
    return dict(kernel_sha256=kernel,archive_sha256=archive,domains=domains,scope_span=list(span(n)),
                scope_flags=sorted(engine.scope_gaps),nodes=published,meters=spec)


def build(bundle):
    earlier=CENSUS/"receipt/index.json.gz"
    raw=gzip.decompress(earlier.read_bytes())
    old=json.loads(raw)
    census={k["kernel_sha256"]:k for k in old["kernels"]}
    kernels=[]
    bindings={}
    for domains,archive,kernel,source in sources(bundle):
        for d in domains:
            r=json.loads((PHASE/"resource_accounting/readings"/(d+".json")).read_bytes())
            target,fields=METERS[d]
            if r["kernel_sha256"]!=kernel or target!=r["function"] or fields!=r["units"] or set(fields)!=set(METERS[domains[0]][1]):
                raise ValueError("Public capture disagrees with registered meter or source")
            bindings[d]=dict(kernel_sha256=kernel,reading_sha256=sha((PHASE/"resource_accounting/readings"/(d+".json")).read_bytes()),
                             meters=sorted(fields))
        kernels.append(make_kernel(source,kernel,domains,archive,census[kernel]))
        print(",".join(domains),len(kernels[-1]["nodes"]),"source nodes",flush=True)
    return dict(schema=1,owner_bundle_sha256=old["bundle_sha256"],census_payload_sha256=sha(raw),
                meter_spec_sha256=sha((PHASE/"resource_accounting/meters.py").read_bytes()),domains=bindings,kernels=kernels)


def summary(index):
    kernels={k["kernel_sha256"]:k for k in index["kernels"]}
    meters=[kernels[r["kernel_sha256"]]["meters"][m] for r in index["domains"].values() for m in r["meters"]]
    return dict(payload_sha256=sha(encode(index)),domains=len(index["domains"]),native_kernels=len(kernels),
                domain_meter_bindings=len(meters),distinct_function_meter_slices=sum(len(k["meters"]) for k in kernels.values()),
                nodes=sum(len(k["nodes"]) for k in kernels.values()),
                edges=sum(len(row[5]) for k in kernels.values() for row in k["nodes"]),
                domain_meters_by_source=dict(Counter(m["storage"] for m in meters)),
                nested_domain_meters=sum(m["nested"] for m in meters),reducers=dict(Counter(m["reducer"] for m in meters if m["reducer"])),
                meters_with_opaque_or_runtime_flags=sum(bool(m["flags"]) for m in meters),
                meters_with_native_read_frontiers=sum(bool(m["first_native_reads"]) for m in meters),
                meters_with_native_definition_frontiers=sum(bool(m["first_native_definitions"]) for m in meters))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle",type=Path)
    parser.add_argument("--write-new",action="store_true")
    parser.add_argument("--output",type=Path,default=HERE)
    args=parser.parse_args()
    obj=build(args.bundle)
    raw=encode(obj)
    info=summary(obj)
    receipt=args.output/"dependencies.json.gz"
    s=args.output/"summary.json"
    if args.write_new:
        if receipt.exists() or s.exists():
            raise ValueError("Output exists")
        receipt.write_bytes(gzip.compress(raw,mtime=0))
        s.write_bytes((json.dumps(info,sort_keys=True,indent=2)+"\n").encode())
    elif raw!=gzip.decompress(receipt.read_bytes()) or info!=json.loads(s.read_bytes()):
        raise ValueError("Dependency replay differs")
    print(json.dumps(info,sort_keys=True))
