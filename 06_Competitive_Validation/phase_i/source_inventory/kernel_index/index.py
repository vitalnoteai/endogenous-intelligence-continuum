"""Index static syntax in the authenticated primary kernels without importing them."""

import argparse
import ast
from collections import Counter
import gzip
import hashlib
import io
import json
from pathlib import Path
from zipfile import ZipFile


HERE = Path(__file__).resolve().parent
REGISTRY = HERE.parents[2]/"phase1/source/source_map.json"
BUNDLE_SHA = "74b1c9c19e1a2265e4ca54453982bb721131d1413297cdd6d581332a8c2890f3"
SCOPES = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda,
          ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",",":"), allow_nan=False)+"\n").encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def registered():
    result = {}
    rows = json.loads(REGISTRY.read_bytes())["rows"]
    for row in rows:
        key = (row["registered_archive_sha256"], row["registered_kernel_sha256"])
        values = result.setdefault(key, (row["registered_archive"], row["registered_kernel"], []))
        if values[:2] != (row["registered_archive"], row["registered_kernel"]):
            raise ValueError("Conflicting source paths for a shared digest")
        values[2].append(row["domain_id"])
    ids = [domain for _,_,domains in result.values() for domain in domains]
    reused = [d for _,_,d in result.values() if len(d)>1]
    if (len(result)!=28 or sorted(ids)!=[f"D{i:02d}" for i in range(1,31)]
            or reused!=[["D02","D03","D04"]] or len({k[1] for k in result})!=28):
        raise ValueError("Registered kernel scope differs")
    return result


def sources(bundle):
    with bundle.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=BUNDLE_SHA:
            raise ValueError("Unexpected owner bundle")
    with ZipFile(bundle) as outer:
        for (archive_sha,kernel_sha),(name,member,domains) in registered().items():
            candidates=[n for n in outer.namelist() if n.rsplit("/",1)[-1]==name]
            if len(candidates)!=1:
                raise ValueError("Nested archive identity is ambiguous")
            raw=outer.read(candidates[0])
            if sha(raw)!=archive_sha:
                raise ValueError("Nested archive SHA-256 differs")
            with ZipFile(io.BytesIO(raw)) as inner:
                if inner.namelist().count(member)!=1:
                    raise ValueError("Primary kernel identity is ambiguous")
                data=inner.read(member)
            if sha(data)!=kernel_sha:
                raise ValueError("Primary kernel SHA-256 differs")
            yield domains,archive_sha,kernel_sha,data
            del raw, data


def span(n):
    return [n.lineno,n.col_offset,n.end_lineno,n.end_col_offset]


class Occurrences(ast.NodeVisitor):
    def __init__(self, kernel_sha):
        self.kernel_sha=kernel_sha
        self.contexts=[[-1, "Module", sha(encode([kernel_sha,"Module"])), 0,0,0,0]]
        self.scope=0
        self.symbol_index={}
        self.symbols=[]
        self.rows=[]

    def add(self, kind, node, spelling=None, location=None):
        symbol=-1
        if spelling is not None:
            key=(self.scope,spelling)
            if key not in self.symbol_index:
                token=sha(encode([self.kernel_sha,self.contexts[self.scope][2],spelling]))
                self.symbol_index[key]=len(self.symbols)
                self.symbols.append([self.scope,token,0])
            symbol=self.symbol_index[key]
            self.symbols[symbol][2]+=1
        self.rows.append([kind,self.scope,symbol,*(span(node) if location is None else location)])

    def visit(self, node):
        typ=type(node).__name__
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            self.add("declaration."+typ,node,node.name)
        elif isinstance(node,ast.Lambda):
            self.add("declaration.Lambda",node)
        elif isinstance(node,(ast.Name,ast.Attribute)):
            spelling=node.id if isinstance(node,ast.Name) else node.attr
            self.add("variable."+typ+"."+type(node.ctx).__name__,node,spelling)
        elif isinstance(node,ast.arg):
            self.add("variable.arg",node,node.arg)
        elif isinstance(node,(ast.Import,ast.ImportFrom)):
            prefix=("."*node.level+(node.module or "")) if isinstance(node,ast.ImportFrom) else ""
            self.add("import."+typ,node,prefix or None)
            for a in node.names:
                self.add("import.alias",a,prefix+"/"+a.name)
                if a.name!="*":
                    bound=a.asname or (a.name if isinstance(node,ast.ImportFrom) else a.name.split(".")[0])
                    self.add("import.binding",a,bound)
        elif isinstance(node,ast.Call):
            fn=node.func
            label=fn.id if isinstance(fn,ast.Name) else fn.attr if isinstance(fn,ast.Attribute) else None
            self.add("call."+type(fn).__name__,node,label)
        elif isinstance(node,(ast.If,ast.IfExp,ast.Assert,ast.While)):
            self.add("guard."+typ+".test",node.test)
        elif isinstance(node,(ast.For,ast.AsyncFor)):
            self.add("guard."+typ+".iter",node.iter)
        elif isinstance(node,ast.comprehension):
            self.add("guard.comprehension."+("async_iter" if node.is_async else "iter"),node.iter)
            for expression in node.ifs:
                self.add("guard.comprehension.if",expression)
        elif isinstance(node,ast.Match):
            self.add("guard.Match.subject",node.subject)
        elif isinstance(node,ast.match_case):
            self.add("guard.match_case.pattern",node.pattern)
            if node.guard is not None:
                self.add("guard.match_case.if",node.guard)
        elif isinstance(node,ast.ExceptHandler):
            self.add("guard.ExceptHandler."+("type" if node.type else "bare"),node.type or node)
        elif isinstance(node,ast.BoolOp):
            for term in node.values[:-1]:
                self.add("guard.BoolOp."+type(node.op).__name__,term)
        elif isinstance(node,ast.Compare):
            self.add("predicate.Compare",node)
            for i,right in enumerate(node.comparators[:-1]):
                left=node.left if i==0 else node.comparators[i-1]
                self.add("guard.Compare.intermediate",node,location=span(left)[:2]+span(right)[2:])
        if isinstance(node,SCOPES):
            outer=self.scope
            self.scope=len(self.contexts)
            loc=span(node)
            token=sha(encode([self.kernel_sha,self.contexts[outer][2],typ,loc]))
            self.contexts.append([outer,typ,token,*loc])
            self.generic_visit(node)
            self.scope=outer
        else:
            self.generic_visit(node)


def build(bundle):
    from check import independent_spans

    kernels=[]
    for domains,archive_sha,kernel_sha,data in sources(bundle):
        tree=ast.parse(data)
        sink=Occurrences(kernel_sha)
        sink.visit(tree)
        observed=Counter((row[0],*row[3:]) for row in sink.rows)
        # A new parse and breadth-first AST walk use separate role-selection logic.
        independent=independent_spans(data)
        if independent!=observed:
            raise ValueError(f"Independent spans and multiplicities differ for {domains}")
        kernels.append(dict(domains=domains,archive_sha256=archive_sha,kernel_sha256=kernel_sha,
                            source_bytes=len(data),ast_nodes=sum(1 for _ in ast.walk(tree)),
                            contexts=sink.contexts,symbols=sink.symbols,occurrences=sink.rows,
                            kind_counts=dict(Counter(r[0] for r in sink.rows))))
    return dict(schema=1,registry_sha256=sha(REGISTRY.read_bytes()),bundle_sha256=BUNDLE_SHA,kernels=kernels)


def summary(index):
    kernels=index["kernels"]
    kinds=Counter()
    for k in kernels:
        kinds.update(k["kind_counts"])
    return dict(bundle_sha256=index["bundle_sha256"],registry_sha256=index["registry_sha256"],
                uncompressed_index_sha256=sha(encode(index)),unique_kernels=len(kernels),
                domain_bindings=sum(len(k["domains"]) for k in kernels),source_bytes=sum(k["source_bytes"] for k in kernels),
                ast_nodes=sum(k["ast_nodes"] for k in kernels),contexts=sum(len(k["contexts"]) for k in kernels),
                scoped_symbols=sum(len(k["symbols"]) for k in kernels),indexed_occurrences=sum(kinds.values()),
                kind_counts=dict(kinds),independent_span_multisets_matched=len(kernels))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("owner_bundle",type=Path)
    parser.add_argument("--write-new",type=Path,help="Create a new receipt directory; default verifies the saved index")
    args=parser.parse_args()
    obj=build(args.owner_bundle)
    payload=encode(obj)
    short=summary(obj)
    if args.write_new:
        args.write_new.mkdir(parents=True,exist_ok=False)
        (args.write_new/"index.json.gz").write_bytes(gzip.compress(payload,mtime=0))
        (args.write_new/"summary.json").write_bytes((json.dumps(short,indent=2,sort_keys=True)+"\n").encode())
    else:
        if (gzip.decompress((HERE/"receipt/index.json.gz").read_bytes())!=payload
                or json.loads((HERE/"receipt/summary.json").read_bytes())!=short):
            raise ValueError("Source traversal differs from saved receipt")
    print(short["unique_kernels"],"kernels,",short["indexed_occurrences"],"structural occurrences")
