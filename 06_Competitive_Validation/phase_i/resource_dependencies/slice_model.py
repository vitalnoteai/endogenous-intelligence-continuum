"""Bounded source-level reaching definitions, object aliases and dependency edges."""

import ast
from collections import defaultdict, namedtuple
import hashlib
import json


Value = namedtuple("Value", "defs objects", defaults=(frozenset(), frozenset()))
EMPTY = Value()
DEF = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
WILD = None


def digest(v):
    return hashlib.sha256(json.dumps(v, separators=(",", ":")).encode()).hexdigest()


def union(*values):
    if not values:
        return EMPTY
    if len(values)==1 or all(v==values[0] for v in values[1:]):
        return values[0]
    return Value(frozenset().union(*(v.defs for v in values)), frozenset().union(*(v.objects for v in values)))


def merge(*states):
    result={}
    for s in states:
        if s is not None:
            for k,v in s.items():
                result[k]=union(result[k],v) if k in result else v
    return result if any(s is not None for s in states) else None


def span(n):
    return (n.lineno,n.col_offset,n.end_lineno,n.end_col_offset)


def key(n):
    return n.value if isinstance(n,ast.Constant) and isinstance(n.value,(int,str)) else WILD


class Engine:
    def __init__(self, tree, target, kernel):
        self.kernel=kernel
        self.target=target
        self.scope="module"
        self.nodes=[]
        self.ids={}
        self.edges=defaultdict(set)
        self.returns={}
        self.dict_sites=set()
        self.breaks=[]
        self.continues=[]
        self.scope_gaps=set()
        self.global_state={}
        self.globals={}
        self.global_busy=set()
        for st in tree.body:
            if isinstance(st,(ast.Assign,ast.AnnAssign)):
                for t in st.targets if isinstance(st,ast.Assign) else [st.target]:
                    if isinstance(t,ast.Name):
                        self.globals.setdefault(t.id,[]).append((t,st.value))
            elif isinstance(st,(ast.Import,ast.ImportFrom)):
                for a in st.names:
                    self.globals.setdefault(a.asname or a.name.split(".")[0],[]).append((a,None))
            elif isinstance(st,DEF):
                self.globals.setdefault(st.name,[]).append((st,None))
            elif isinstance(st,(ast.If,ast.Try,ast.For,ast.With)):
                self.scope_gaps.add("module-compound-initialization-unresolved")
        self.scope="terminal"
        args=target.args
        self.args={a.arg:a for a in [*args.posonlyargs,*args.args,*args.kwonlyargs,args.vararg,args.kwarg] if a}
        self.locals=set(self.args)
        def names(n):
            if isinstance(n,DEF):
                self.locals.add(n.name)
                return
            if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store):
                self.locals.add(n.id)
            for c in ast.iter_child_nodes(n):
                names(c)
        for st in target.body:
            names(st)
        state={}
        for name,node in self.args.items():
            state["n",name]=self.make(node,"formal-input",name,own=True)
        self.block(target.body,state,EMPTY)

    def make(self,n,role,symbol="",deps=EMPTY,guard=EMPTY,objects=(),own=False):
        ident=(self.scope,role,span(n),symbol)
        if ident not in self.ids:
            self.ids[ident]=len(self.nodes)
            self.nodes.append(ident)
        i=self.ids[ident]
        self.edges[i].update((d,"data") for d in deps.defs if d!=i)
        self.edges[i].update((d,"control") for d in guard.defs if d!=i)
        return Value(frozenset([i]),frozenset([i] if own else objects))

    def global_value(self,name,at):
        if ("n",name) in self.global_state:
            return self.global_state["n",name]
        old=self.scope
        self.scope="module"
        if name in self.global_busy:
            v=self.make(at,"opaque.global-cycle",name,own=True)
        else:
            self.global_busy.add(name)
            v=EMPTY
            for t,rhs in self.globals.get(name,[]):
                if rhs is None:
                    v=self.make(t,"external-or-declaration",name,own=True)
                else:
                    x=self.expr(rhs,self.global_state)
                    v=self.make(t,"global-definition",name,x,objects=x.objects)
            if not v.defs:
                v=self.make(at,"opaque.external-name",name,own=True)
            self.global_busy.remove(name)
        self.scope=old
        self.global_state["n",name]=v
        return v

    def get_field(self,base,k,s,n,role,selector=EMPTY):
        hits=[]
        unknown=False
        for o in base.objects:
            if ("escaped",o) in s:
                hits.append(s["escaped",o])
            if k is WILD:
                hits.extend(v for tag,v in s.items() if tag[:2]==("f",o))
                unknown=True
            else:
                exact=s.get(("f",o,k),self.global_state.get(("f",o,k)))
                if exact:
                    hits.append(exact)
                else:
                    unknown=True
                wildcard=s.get(("f",o,WILD))
                if wildcard:
                    hits.append(wildcard)
        if unknown or not base.objects:
            hits.append(self.make(n,"opaque.dynamic-key" if k is WILD else "opaque.field-source",
                                  str(k),union(base,selector),own=True))
        content=union(*hits)
        return self.make(n,role,str(k),union(base,selector,content),objects=content.objects)

    def set_field(self,base,k,value,s,weak=False):
        for o in base.objects:
            slot=("f",o,k)
            if weak or k is WILD or len(base.objects)!=1:
                s[slot]=union(s.get(slot,EMPTY),value)
            else:
                s[slot]=value

    def escape(self,base,s,site):
        for o in base.objects:
            slot=("escaped",o)
            s[slot]=union(s.get(slot,EMPTY),site)

    def expr(self,n,s):
        if n is None:
            return EMPTY
        if isinstance(n,ast.Name):
            x=s.get(("n",n.id))
            if x is None:
                x=(self.make(n,"opaque.unbound-local",n.id,own=True) if self.scope=="terminal" and n.id in self.locals
                   else self.global_value(n.id,n))
            return self.make(n,"read-name",n.id,x,objects=x.objects)
        if isinstance(n,ast.Constant):
            return self.make(n,"literal")
        if isinstance(n,ast.Attribute):
            return self.get_field(self.expr(n.value,s),n.attr,s,n,"read-attribute")
        if isinstance(n,ast.Subscript):
            return self.get_field(self.expr(n.value,s),key(n.slice),s,n,"read-index",self.expr(n.slice,s))
        if isinstance(n,(ast.Dict,ast.List,ast.Tuple,ast.Set)) or (isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=="dict"):
            ref=self.make(n,"container",own=True)
            if isinstance(n,ast.Dict):
                self.dict_sites.update(ref.objects)
                entries=[(key(k),v,self.expr(k,s)) for k,v in zip(n.keys,n.values)]
            elif isinstance(n,ast.Call):
                self.dict_sites.update(ref.objects)
                entries=[(WILD,v,EMPTY) for v in n.args]+[(kw.arg,kw.value,EMPTY) for kw in n.keywords]
            else:
                entries=[(i,v,EMPTY) for i,v in enumerate(n.elts)]
            for k,v,sel in entries:
                x=self.expr(v,s)
                if k is WILD:
                    x=union(x,self.contents(x,s))
                    self.scope_gaps.add("dictionary-expansion-or-variable-key")
                f=self.make(v,"field-definition",str(k),union(x,sel),objects=x.objects)
                self.set_field(ref,k,f,s)
            return ref
        if isinstance(n,ast.IfExp):
            g=self.make(n.test,"guard",deps=self.expr(n.test,s))
            sides=[self.expr(side,s) for side in (n.body,n.orelse)]
            v=union(*sides)
            return self.make(n,"conditional-expression",deps=v,guard=g,objects=v.objects)
        if isinstance(n,ast.Call):
            desc=n.func.attr if isinstance(n.func,ast.Attribute) else n.func.id if isinstance(n.func,ast.Name) else ""
            receiver=self.expr(n.func.value,s) if isinstance(n.func,ast.Attribute) else EMPTY
            args=[self.expr(a,s) for a in [*n.args,*(v.value for v in n.keywords)]]
            if isinstance(n.func,ast.Attribute) and desc=="get" and n.args:
                v=self.get_field(receiver,key(n.args[0]),s,n,"mapping-get",args[0])
                e=union(v,*args[1:])
                return self.make(n,"possibly-overridden-get",desc,e,objects=e.objects)
            if (isinstance(n.func,ast.Attribute) and desc=="update" and receiver.objects
                    and receiver.objects<=self.dict_sites and len(n.args)==1 and not n.keywords
                    and isinstance(n.args[0],ast.Dict) and all(key(k) is not WILD for k in n.args[0].keys)):
                for k in n.args[0].keys:
                    field=key(k)
                    content=self.get_field(args[0],field,s,n,"literal-update-source")
                    v=self.make(n,"field-write",str(field),union(receiver,content),objects=content.objects)
                    self.set_field(receiver,field,v,s)
                return self.make(n,"literal-update-return")
            dep=union(self.expr(n.func,s),*args,*(self.contents(a,s) for a in [receiver,*args]))
            x=self.make(n,"opaque.cross-call",desc,dep,own=True)
            if receiver.objects and desc in {"append","extend","add","update","pop","remove","clear","insert","sort","setdefault","discard","appendleft","popleft"}:
                self.set_field(receiver,WILD,x,s,weak=True)
            elif receiver.objects or args:
                self.scope_gaps.add("cross-call-mutation-or-external-state")
                pure_builtin=isinstance(n.func,ast.Name) and desc not in self.globals and desc not in self.locals and desc in {
                    "abs","all","any","bool","enumerate","float","int","len","list","max","min","range","round","sorted","str","sum","tuple","zip"}
                if not pure_builtin:
                    for arg in [receiver,*args]:
                        self.escape(arg,s,x)
            return x
        if isinstance(n,(ast.ListComp,ast.SetComp,ast.GeneratorExp,ast.DictComp,ast.Lambda)):
            # Own lexical scope. Free reads are candidates; local comprehension bindings are unresolved.
            self.scope_gaps.add("comprehension-or-lambda-scope")
            free=union(*(self.expr(x,s) for x in ast.walk(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)))
            return self.make(n,"opaque.expression-scope",deps=free,own=True)
        if isinstance(n,ast.NamedExpr):
            v=self.expr(n.value,s)
            self.store(n.target,v,s,EMPTY)
            return v
        parts=union(*(self.expr(c,s) for c in ast.iter_child_nodes(n) if isinstance(c,ast.expr)))
        return self.make(n,"evaluate."+type(n).__name__,deps=parts,own=True)

    def contents(self,base,s):
        return union(*(v for slot,v in s.items() if slot[0] in {"f","escaped"} and slot[1] in base.objects))

    def store(self,t,x,s,g):
        if isinstance(t,ast.Name):
            s["n",t.id]=self.make(t,"assign",t.id,x,g,objects=x.objects)
        elif isinstance(t,(ast.Tuple,ast.List)):
            for i,e in enumerate(t.elts):
                self.store(e,self.get_field(x,i,s,e,"unpack"),s,g)
        elif isinstance(t,(ast.Attribute,ast.Subscript)):
            base=self.expr(t.value,s)
            field=t.attr if isinstance(t,ast.Attribute) else key(t.slice)
            selector=EMPTY if isinstance(t,ast.Attribute) else self.expr(t.slice,s)
            v=self.make(t,"field-write",str(field),union(x,base,selector),g,objects=x.objects)
            self.set_field(base,field,v,s)
        elif isinstance(t,ast.Starred):
            self.store(t.value,x,s,g)

    def block(self,stmts,s,g):
        for st in stmts:
            if s is None:
                break
            if isinstance(st,(ast.Assign,ast.AnnAssign,ast.AugAssign)):
                v=self.expr(st.value,s)
                for t in st.targets if isinstance(st,ast.Assign) else [st.target]:
                    if isinstance(st,ast.AugAssign):
                        v=self.make(st,"augmented",deps=union(self.expr(t,s),v),guard=g,own=True)
                    self.store(t,v,s,g)
            elif isinstance(st,ast.If):
                v=self.make(st.test,"guard",deps=self.expr(st.test,s),guard=g)
                yes=self.block(st.body,s.copy(),v)
                no=self.block(st.orelse,s.copy(),v)
                s=merge(yes,no)
                if s is not None and (yes is None or no is None):
                    g=union(g,v)
            elif isinstance(st,(ast.For,ast.While)):
                s=self.loop(st,s,g)
            elif isinstance(st,ast.Return):
                v=self.expr(st.value,s)
                prev=self.returns.get(st)
                self.returns[st]=(merge(prev[0],s) if prev else s.copy(),union(prev[1],v) if prev else v,union(prev[2],g) if prev else g)
                s=None
            elif isinstance(st,(ast.Break,ast.Continue)):
                (self.breaks if isinstance(st,ast.Break) else self.continues)[-1].append(s)
                s=None
            elif isinstance(st,ast.Expr):
                before=s.copy() if g.defs else None
                self.expr(st.value,s)
                if before is not None:
                    for slot,value in list(s.items()):
                        if slot[0] in ("f","escaped") and before.get(slot)!=value:
                            s[slot]=self.make(st,"guarded-side-effect",repr(slot),value,g,objects=value.objects)
            elif isinstance(st,DEF):
                s["n",st.name]=self.make(st,"opaque.nested-declaration",st.name,guard=g,own=True)
                self.scope_gaps.add("cross-scope-or-callback-effects")
            elif isinstance(st,ast.Raise):
                s=None
            elif isinstance(st,ast.Assert):
                test=self.expr(st.test,s)
                g=union(g,self.make(st.test,"assert-guard",deps=test,guard=g))
                self.scope_gaps.add("assertion-enabled-dependent")
            elif isinstance(st,ast.Try):
                self.scope_gaps.add("exception-path-approximation")
                start=s.copy()
                normal=self.block(st.body,s.copy(),g)
                normal=self.block(st.orelse,normal,g)
                paths=[normal]
                for h in st.handlers:
                    x=self.make(h,"opaque.exception-dispatch",deps=self.expr(h.type,start),guard=g)
                    paths.append(self.block(h.body,merge(start,normal),x))
                s=self.block(st.finalbody,merge(*paths),g)
            elif isinstance(st,(ast.With,ast.Delete,ast.Match,ast.Global,ast.Nonlocal,ast.Import,ast.ImportFrom)):
                self.scope_gaps.add("unsupported-statement."+type(st).__name__)
                if isinstance(st,ast.With):
                    s=self.block(st.body,s,g)
            elif not isinstance(st,ast.Pass):
                self.scope_gaps.add("unsupported-statement."+type(st).__name__)
        return s

    def loop(self,st,start,g):
        head=start.copy()
        self.breaks.append([])
        self.continues.append([])
        for _ in range(40):
            inside=head.copy()
            cond=st.iter if isinstance(st,ast.For) else st.test
            z=self.expr(cond,inside)
            gate=self.make(cond,"loop-guard",deps=union(z,self.contents(z,inside)),guard=g)
            if isinstance(st,ast.For):
                self.store(st.target,self.get_field(z,WILD,inside,cond,"iteration-element"),inside,gate)
            normal=self.block(st.body,inside,gate)
            updated=merge(head,normal,*self.continues[-1])
            self.continues[-1].clear()
            if updated==head:
                break
            head=updated
        else:
            self.scope_gaps.add("loop-fixed-point-limit")
        self.continues.pop()
        return merge(self.block(st.orelse,head,g),*self.breaks.pop())
