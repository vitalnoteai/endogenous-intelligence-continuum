"""Independent numerical adjudication for three compact approximation benchmarks.
Standard signals and verifier only. Never consumes hidden replication observations.
"""
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"

from collections import Counter
import json
import math
import numpy as np
from scipy import optimize as so, special as sp


class Expr:
    def __init__(self, op, *args):
        self.op = op
        self.args = args

    @staticmethod
    def build(op, *args):
        return Expr(op, *(i if isinstance(i, Expr) else Expr("c", float(i)) for i in args))

    def __add__(self, v): return self.build("+", self, v)
    def __sub__(self, v): return self.build("-", self, v)
    def __mul__(self, v): return self.build("*", self, v)
    def __truediv__(self, v): return self.build("/", self, v)
    def __radd__(self, v): return self.build("+", v, self)
    def __rsub__(self, v): return self.build("-", v, self)
    def __rmul__(self, v): return self.build("*", v, self)
    def __rtruediv__(self, v): return self.build("/", v, self)
    def sq(self): return self * self
    def unary(self, op): return self.build(op, self)

    def dag(self):
        out = []

        def index(e):
            if e.op in ("x", "c"):
                node = [e.op, *e.args]
            else:
                node = [e.op, *(index(i) for i in e.args)]
            if node not in out:
                out.append(node)
            return out.index(node)
        assert index(self) == len(out) - 1
        return {"nodes": out}


def horner(z, c):
    c = [float(a) for a in c]
    u = c.pop()
    while c:
        u = (z if isinstance(u, float) and u == 1.0 else z*u) + c.pop()
    return u


def evaluate(dag, x, dtype=np.float64):
    ops = {"+": np.add, "-": np.subtract, "*": np.multiply, "/": np.divide,
           "sqrt": np.sqrt, "exp": np.exp, "log": np.log}
    n = []
    for op, *args in dag["nodes"]:
        if op == "c":
            n.append(dtype(args[0]))
        elif op == "x":
            n.append(np.asarray(x, dtype=dtype))
        else:
            n.append(ops[op](*(n[j] for j in args)))
    return np.asarray(n[-1], dtype=np.float64)


def cost(dag, task):
    ops = Counter(e[0] for e in dag["nodes"])
    literals = {e[1] for e in dag["nodes"] if e[0] == "c"}
    num = sum(ops[o] for o in ("+", "-", "*", "/", "sqrt", "exp", "log"))
    unaries = ops["sqrt"] + ops["exp"] + ops["log"]
    if task == "A":
        ok = num <= 26 and unaries <= 2 and len(literals) <= 12
    else:
        ok = num <= 22 and unaries == ops["sqrt"] <= 1 and len(literals) <= 10
        ok = ok and ops["/"] <= (2 if task == "B" else 1)
    return dict(ops=num, constants=len(literals), divisions=ops["/"], unary=unaries, cost_ok=ok)


def public_roster():
    x = Expr("x")
    t = 1/x
    a = (1.8073182821237496e-4, 3.7026973571904255e-5, -0.09149183119702775,
         2.6248718397705195, -0.9727511612512357, 94.78011643586419, -0.006044236674273689)
    ciotti = 2*x-1/3+t*(4/405+t*(46/25515))
    saga = ciotti + ((a[0]/(x+x.unary("exp"))+a[1])/(a[2]-x).sq()) * (
        (x.unary("log")+(a[3]*x+a[4])/(t.sq().sq()+a[5]))/(x+a[6]))
    s = 2*x
    # Lyon 2026, section 9, last displayed B approximation. Fold each scale power.
    g = (s*(1/.285173)+s.sq()*s*(1/.180493**3)+s.sq().sq()*(1/.196530**4)) / (
        1+s*(1/6.40642)+s.sq()*(1/.142651**2)+s.sq()*s*(1/.200966**3)+s.sq().sq()*(1/.196530**4))
    e = math.exp(-np.euler_gamma)
    l = math.log(2)
    lyon = (e+(l-e)*g)/((l/s).unary("exp")-1)
    cohen = x*(3-x.sq())/(1-x.sq())
    kroeger = 3*x/((1-x.sq())*(1+0.5*x.sq()))
    jedynak = x*horner(x.sq(), [3, -773/768, -1300/1351, 501/340, -678/1385])/(
        (1-x)*(1+(866/853)*x))
    jad15 = x*horner(x, [3, -15/4, 173/124])/((1-x)*(1-(11/31)*x))
    z = x.sq().unary("sqrt")
    a27 = [1, .278393, .230389, .000972, .078108]
    a28 = [1, .0705230784, .0422820123, .0092705272, .0001520143, .0002765672, .0000430638]

    def hastings(coeff, e):
        s = horner(z, [v/(2.0**(j/2)) for j,v in enumerate(coeff)])
        for _ in range(e):
            s = s.sq()
        return .5*((x+z)-z/s)

    wies = .5*x*(1+x/(.544790+x.sq()).unary("sqrt"))
    return {
        "A": {"Asali_A3": saga.dag(), "Lyon_B5": lyon.dag(), "Ciotti_truncated": ciotti.dag()},
        "B": {"Cohen": cohen.dag(), "Kroeger_011": kroeger.dag(),
              "Jedynak2017_rounded": jedynak.dag(), "Jedynak2015": jad15.dag()},
        "C": {"AS_7_1_27": hastings(a27, 2).dag(), "AS_7_1_28": hastings(a28, 4).dag(),
              "Wiesenekker": wies.dag()},
    }


_ZETA = np.array([2*(-1)**(j+1)*sp.zeta(2*j)/np.pi**(2*j) for j in range(1, 17)])


def langevin_inverse(u):
    """Stable monotonic bisection. Use analytic low-y and high-y forms."""
    x = np.atleast_1d(u).astype(float)
    out = np.zeros_like(x)
    interior = (x > 1.e-8) & (x < .96)
    out[x <= 1.e-8] = 3*x[x <= 1.e-8]
    out[x >= .96] = 1/(1-x[x >= .96])
    a = x[interior]
    lo = a*0
    hi = np.minimum(1/(1-a), 4*a/(1-a))
    for _ in range(58):
        y = (lo+hi)*.5
        small = y < .65
        yt = y[small]
        delta = np.empty_like(y)
        delta[small] = yt*np.polynomial.polynomial.polyval(yt*yt, _ZETA)-a[small]
        yt = y[~small]
        delta[~small] = ((1-a[~small])-1/yt)+2/np.expm1(2*yt)
        up = delta < 0
        lo = np.where(up, y, lo)
        hi = np.where(up, hi, y)
    out[interior] = (lo+hi)*.5
    return out.reshape(np.shape(u))


def truth(task, x):
    if task == "A": return sp.gammaincinv(2*x, .5)
    if task == "B": return langevin_inverse(x)
    if task == "C": return x*sp.ndtr(x)
    raise ValueError(task)


def grid(task, n=65537):
    if task == "A":
        return np.unique(np.r_[np.geomspace(.1,10,n), np.linspace(.1,10,n), [.15,.27,.36,.5,1,4,8]])
    if task == "B":
        near = np.geomspace(2.**-53, .2, n//5)
        return np.unique(np.r_[np.linspace(0,1,n+1)[:-1], near, 1-near])
    if task == "C":
        return np.unique(np.r_[np.linspace(-8,8,n), np.geomspace(1.e-12, 1, n//4),
                               -np.geomspace(1.e-12, 1, n//4)])
    raise ValueError(task)


def inputs(task, n=65537):
    x = grid(task,n)
    y = truth(task,x)
    u = np.unique(x.astype(np.float32)).astype(np.float64)
    if task == "B": u = u[u < 1]
    return x,y,u,truth(task,u)


def error(task, x, y, z):
    if task == 'C':
        return {"abs": np.abs(z-y)}
    rel = np.abs(np.divide(z-y, y, out=np.zeros_like(y), where=y!=0))
    if task == "A":
        return {"rel": rel, "radius": np.abs(np.expm1(x*np.log(y/z)))}
    return {"rel": rel}


def score(task, dag, data, refine=True):
    x,y,u,v = data
    row = cost(dag,task)
    with np.errstate(all="ignore"):
        z = evaluate(dag, x)
        f = evaluate(dag, u, np.float32)
        ok = bool(np.all(np.isfinite(z)))
        if task in ("A","B"):
            ok = ok and bool(np.all(z[x>0]>0))
            # Ignore isolated machine-neighbor ties by using a separate slope grid.
            lin = np.linspace(.1,10,65537) if task=="A" else np.linspace(0,1,65538)[:-1]
            ok = ok and bool(np.all(np.diff(evaluate(dag,lin)) > 0.0))
        if task in ("B","C"): ok = ok and bool(evaluate(dag,0.) == 0)
        if task == "B":
            eps = 2.**-50
            row["slope_check"] = float(evaluate(dag,eps)/eps)
            row["pole_check"] = float(evaluate(dag,1.-eps)*eps)
            ok = ok and abs(row["slope_check"]-3)<1.e-10 and abs(row["pole_check"]-1)<1.e-10
        if task == "C":
            row["symmetry"] = float(np.max(np.abs(z-evaluate(dag,-x)-x)))
            ok = ok and row["symmetry"] < 1.e-11
        row["grid_shape_ok"] = ok
        for dtype, xx, yy, zz in (("64", x,y,z), ("32",u,v,f)):
            for name, er in error(task,xx,yy,zz).items():
                i = np.argmax(er)
                n = float(xx[i])
                mx = float(er[i])
                if refine and dtype=="64" and ok:
                    loc = np.where((er[1:-1]>er[:-2]) & (er[1:-1]>=er[2:]))[0]+1
                    # Check a small number of highest interior maxima.
                    for k in loc[np.argsort(er[loc])[-8:]]:
                        def neg(t):
                            a = np.array([t])
                            return -error(task,a,truth(task,a),evaluate(dag,a))[name][0]
                        opt = so.minimize_scalar(neg, bounds=(xx[k-1],xx[k+1]),
                                                 method="bounded",options={"xatol":1.e-14})
                        if -opt.fun>mx:
                            mx,n = float(-opt.fun),float(opt.x)
                row[name+dtype] = mx if np.isfinite(mx) else None
                row["at_"+name+dtype] = n
    return row


def save(name, obj):
    with open(name, "w", encoding="utf-8", newline="\n") as out:
        json.dump(obj,out,indent=2,sort_keys=True,allow_nan=False)
        out.write("\n")


if __name__ == "__main__":
    rivals = public_roster()
    scores = {}
    for task, roster in rivals.items():
        data = inputs(task)
        scores[task] = {}
        for key, dag in roster.items():
            r = score(task,dag,data)
            scores[task][key] = r
            print(key,r)
        if task == "C":
            x,ref = data[:2]
            s = .5*x*(1+np.tanh(np.sqrt(2/np.pi)*(x+.044715*x**3)))
            scores[task]["tanh_context_only"] = {"abs64":float(max(abs(s-ref))),"cost_ok":False}
    save("published.json", rivals)
    save("published_scores.json", scores)
