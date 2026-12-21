"""Finite integer expression interpreter. No host evaluation of submitted text."""
import operator

BINARY = {"+":operator.add, "-":operator.sub, "*":operator.mul, "min":min, "max":max,
          "//":operator.floordiv, "%":operator.mod, "<":operator.lt, "==":operator.eq}
OPS = [*BINARY,"abs","if"]
LIMIT = 10**8


def integer(v):
    if type(v) is not int or abs(v)>LIMIT:
        raise ValueError("Expected a bounded integer.")
    return v


def validate(data):
    if type(data) is not dict or set(data)!={"train","test"}:
        raise ValueError("Only input and output tables are allowed.")
    train,test = data["train"],data["test"]
    if type(train) is not list or type(test) is not list or not 4<=len(train)<=64 or not 1<=len(test)<=32:
        raise ValueError("Use 4 to 64 examples and 1 to 32 query rows.")
    if any(type(r) is not list for r in train+test):
        raise ValueError("Expected lists of integers.")
    width=len(test[0])
    if not 1<=width<=5 or any(len(r)!=width+1 for r in train) or any(len(r)!=width for r in test):
        raise ValueError("Check feature count and training target.")
    for row in train+test:
        for value in row:
            integer(value)
    return width


def run(expr,x):
    remaining=128
    def visit(e,depth):
        nonlocal remaining
        remaining-=1
        if remaining<0 or depth>24:
            raise ValueError("Expression budget exceeded.")
        if type(e) is int and -4<=e<=4:
            return e
        if type(e) is str and e in ("x0","x1","x2","x3","x4") and int(e[1])<len(x):
            return integer(x[int(e[1])])
        if type(e) not in (tuple,list) or not e or type(e[0]) is not str:
            raise ValueError("Unknown operand.")
        op=e[0]
        n=1 if op=="abs" else 3 if op=="if" else 2 if op in BINARY else 0
        if not n or len(e)!=n+1:
            raise ValueError("Invalid instruction.")
        v=[visit(child,depth+1) for child in e[1:]]
        if op=="abs":
            return abs(v[0])
        if op=="if":
            return v[1] if v[0] else v[2]
        return integer(int(BINARY[op](*v)))
    return visit(expr,1)


def examine(expr,data):
    """The worker sees only training outcomes, then executes its program on unlabelled queries."""
    try:
        errors=[]
        for i,r in enumerate(data["train"]):
            y=run(expr,r[:-1])
            if y!=r[-1]:
                errors.append(dict(index=i,got=y,expected=r[-1]))
        if errors:
            return None,dict(failures=len(errors),witness=errors[0])
        predictions=[run(expr,q) for q in data["test"]]
        return dict(program=expr,predictions=predictions),dict(failures=0)
    except (ValueError,ArithmeticError,TypeError,RecursionError) as exc:
        return None,dict(error=str(exc))
