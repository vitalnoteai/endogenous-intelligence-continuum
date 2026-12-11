"""Independently enumerate source spans and verify public structural counters."""

import ast
from collections import Counter
import gzip
import json
import re
from pathlib import Path


HERE=Path(__file__).resolve().parent


def independent_spans(data):
    out=Counter()

    def add(kind, n, end=None):
        end=n if end is None else end
        out[kind,n.lineno,n.col_offset,end.end_lineno,end.end_col_offset]+=1

    fields={"If":("test","test"),"IfExp":("test","test"),"Assert":("test","test"),
            "While":("test","test"),"For":("iter","iter"),"AsyncFor":("iter","iter"),
            "Match":("subject","subject")}
    for n in ast.walk(ast.parse(data)):
        name=n.__class__.__name__
        if name in {"FunctionDef","AsyncFunctionDef","Lambda","ClassDef"}:
            add("declaration."+name,n)
        if name in {"Name","Attribute"}:
            add("variable."+name+"."+n.ctx.__class__.__name__,n)
        if name=="arg":
            add("variable.arg",n)
        if name in {"Import","ImportFrom"}:
            add("import."+name,n)
        if name=="alias":
            add("import.alias",n)
            if n.name!="*":
                add("import.binding",n)
        if name=="Call":
            add("call."+n.func.__class__.__name__,n)
        if name in fields:
            field,label=fields[name]
            add(f"guard.{name}.{label}",getattr(n,field))
        if name=="comprehension":
            add("guard.comprehension."+("iter","async_iter")[n.is_async],n.iter)
            for test in n.ifs:
                add("guard.comprehension.if",test)
        if name=="match_case":
            add("guard.match_case.pattern",n.pattern)
            if n.guard is not None:
                add("guard.match_case.if",n.guard)
        if name=="ExceptHandler":
            if n.type is None:
                add("guard.ExceptHandler.bare",n)
            else:
                add("guard.ExceptHandler.type",n.type)
        if name=="BoolOp":
            # An operand controls evaluation of its immediate successor.
            for previous,_ in zip(n.values,n.values[1:]):
                add("guard.BoolOp."+n.op.__class__.__name__,previous)
        if name=="Compare":
            add("predicate.Compare",n)
            operands=[n.left,*n.comparators]
            for left,right in zip(operands,operands[1:-1]):
                add("guard.Compare.intermediate",left,right)
    return out


def require(value, message):
    if not value:
        raise ValueError(message)


def validate(obj, short):
    from index import BUNDLE_SHA, REGISTRY, encode, registered, sha, summary

    require(obj["schema"]==1 and obj["bundle_sha256"]==BUNDLE_SHA
            and obj["registry_sha256"]==sha(REGISTRY.read_bytes()),"Source registry or schema changed")
    expected={k:v[2] for k,v in registered().items()}
    observed={(k["archive_sha256"],k["kernel_sha256"]):k["domains"] for k in obj["kernels"]}
    require(expected==observed and len(obj["kernels"])==28,"Kernel/source crosswalk differs")
    for k in obj["kernels"]:
        contexts=k["contexts"]
        symbols=k["symbols"]
        require(contexts[0]==[-1,"Module",sha(encode([k["kernel_sha256"],"Module"])),0,0,0,0],"Root scope")
        for i,(parent,typ,token,*loc) in enumerate(contexts[1:],1):
            require(0<=parent<i and len(loc)==4
                    and token==sha(encode([k["kernel_sha256"],contexts[parent][2],typ,loc])),"Scope identity")
        counts=Counter()
        kinds=Counter()
        for kind,scope,symbol,line,col,last,stop in k["occurrences"]:
            require(0<=scope<len(contexts) and line>=1 and col>=0 and stop>=0
                    and (line,col)<=(last,stop),"Invalid occurrence span or scope")
            require(kind.startswith(("variable.","call.","import.","declaration.","guard.","predicate.")),
                    "Unknown syntax grouping")
            kinds[kind]+=1
            if symbol!=-1:
                require(0<=symbol<len(symbols) and symbols[symbol][0]==scope,"Symbol scope mismatch")
                counts[symbol]+=1
        require(dict(kinds)==k["kind_counts"],"Per-kernel kind counts differ")
        for i,(scope,token,count) in enumerate(symbols):
            require(0<=scope<len(contexts) and re.fullmatch("[0-9a-f]{64}",token)
                    and count==counts[i] and count>0,"Scoped symbol count mismatch")
        require(len(set(s[1] for s in symbols))==len(symbols),"Duplicate scoped symbol digest")
    require(summary(obj)==short,"Receipt totals or uncompressed digest differs")


def fixture():
    from index import Occurrences, sha

    data=b"""from math import sqrt as root
class Box:
    async def values(self, stream, pred=lambda x: x):
        async for v in stream:
            if pred(v) and 0 < v < 5:
                yield self.value(v)
        return
def records(data):
    assert data
    while data:
        match data.pop():
            case x if x:
                return [y if y else 0 for y in data if y]
    try:
        return 0
    except ValueError:
        return 1
"""
    visitor=Occurrences(sha(data))
    visitor.visit(ast.parse(data))
    span_counts=Counter((r[0],*r[3:]) for r in visitor.rows)
    reference=independent_spans(data)
    require(span_counts==reference,"Independent synthetic coverage check failed")
    get=lambda kind: sum(n for key,n in reference.items() if key[0]==kind)
    require(get("guard.Compare.intermediate")==1 and get("guard.AsyncFor.iter")==1
            and get("guard.match_case.if")==1 and get("guard.comprehension.if")==1
            and get("declaration.Lambda")==1,"Known fixture obligations missing")
    key=next(iter(span_counts))
    span_counts[key]-=1
    require(span_counts!=reference,"Omitted occurrence accepted")


if __name__=="__main__":
    payload=gzip.decompress((HERE/"receipt/index.json.gz").read_bytes())
    short=json.loads((HERE/"receipt/summary.json").read_bytes())
    from index import sha
    require(sha(payload)==short["uncompressed_index_sha256"],"Uncompressed byte digest mismatch")
    validate(json.loads(payload),short)
    fixture()
    print("Verified public index, 30 domain bindings, 28 kernel counts and synthetic scope/guard checks")
