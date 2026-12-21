"""Conventional challenge controls, independent of submitted data and all hidden draws.
Run with python fit_controls.py to generate reviewer controls, including failed splits.
"""
from audit_core import *
from numpy.polynomial import Chebyshev, Polynomial
from scipy.linalg import null_space
from pathlib import Path
import sys


def basis(z, deg):
    lo, hi = z.min(), z.max()
    d = (lo,hi)
    def convert(c):
        return Chebyshev(c, domain=d).convert(kind=Polynomial).coef
    return np.polynomial.chebyshev.chebvander((z-lo)*(2/(hi-lo))-1,deg), convert


def fit_ratio(a,b,y,w,m,n,endpoint=None):
    """Constrained Sanathanan-Koerner least squares, then Lawson reweighting.
    q normalized by Chebyshev mean except for the specified endpoints.
    """
    P, unP = basis(a,m)
    Q, unQ = basis(b,n)
    A = np.column_stack([P,-y[:,None]*Q])
    if endpoint is None:
        C = np.eye(m+n+2)[m+1:m+2]
        d = np.array([1.])
    else:
        C = np.array([np.r_[P[0],0*Q[0]],np.r_[0*P[0],Q[0]],np.r_[P[-1],-endpoint*Q[-1]]])
        d = np.array([3.,1.,0.])
    part = np.linalg.lstsq(C,d,rcond=None)[0]
    null = null_space(C)
    AA = A@null
    rhs = -(A@part)
    imp = np.ones_like(y)
    den = np.ones_like(y)
    best = np.inf
    out = None
    for k in range(72):
        weight = w*np.sqrt(imp)/np.maximum(np.abs(den), 1.e-10)
        M = AA*weight[:,None]
        scales = np.linalg.norm(M,axis=0)
        c = np.linalg.lstsq(M/scales,rhs*weight,rcond=1.e-15)[0]/scales
        coeff = part+null@c
        p,q = coeff[:m+1],coeff[m+1:]
        den = Q@q
        if not np.all(den>0): continue
        with np.errstate(all="ignore"):
            u,v = unP(p), unQ(q)
            if endpoint is None:
                u = u/v[-1]
                v = v/v[-1]
            else:
                u[0] = 3.0
                v[0] = 1.0
                if len(u)>1:
                    u[-1] = endpoint*math.fsum(v)-math.fsum(u[:-1])
                else:
                    v[-1] = math.fsum(u)/endpoint-math.fsum(v[:-1])
            pn = np.polynomial.polynomial.polyval(a,u)
            qn = np.polynomial.polynomial.polyval(b,v)
            err = np.abs(w*(pn/qn-y))
            mx = float(err.max())
            if not np.isfinite(mx) or mx <= 0: continue
        if mx < best:
            best,out = mx, (u.copy(),v.copy(),k)
        if k > 4:
            imp *= np.maximum(err/mx, 1.e-5)**.85
            imp /= imp.max()
            imp = np.maximum(imp,1.e-12)
    if out is None:
        raise ArithmeticError("No positive denominator on fit grid")
    return out


def hfit(z, target, e, degree):
    # Conventional repeated-power Hastings form, no structural innovation.
    k = 2**e
    M = np.column_stack([(z/4)**j for j in range(1,degree+1)])
    c = np.linalg.lstsq(M[:len(z)//3],np.expm1(-np.log(target[:len(z)//3])/k),rcond=None)[0]
    imp = np.ones_like(z)
    best = np.inf
    out = None
    for it in range(42):
        w = np.sqrt(imp)*z/2
        def residual(q):
            den = 1+M@q
            return w*(np.maximum(den,.5)**(-k)-target)
        def jac(q):
            den = np.maximum(1+M@q,.5)
            return M*((-k*w)*den**(-k-1))[:,None]
        r = so.least_squares(residual,c,jac=jac,method="lm",max_nfev=50,
                             gtol=2.e-13,xtol=2.e-13,ftol=2.e-13)
        c = r.x
        den = 1+M@c
        if np.min(den)<=0: break
        err = np.abs(z*.5*(den**(-k)-target))
        mx = np.max(err)
        if mx < best:
            best,out = mx,(np.r_[1.,c/np.power(4.,np.arange(1,degree+1))],it)
        imp *= np.maximum(err/mx, 1.e-5)**.85
        imp /= imp.max()
        imp = np.maximum(imp,1.e-12)
    if out is None:
        raise ArithmeticError("Nonpositive fitted Hastings denominator")
    return out


def specifications(task):
    if task == "A":
        a = np.unique(np.r_[np.geomspace(.1,10,1201),np.linspace(.1,10,801)])
        y = truth("A",a)
        for name, z in (("direct",a),("sqrt",np.sqrt(a)),("log",np.log(a))):
            for loss, w in (("rel",1/y),("radius",a/y)):
                for total in (10,11):
                    for m in range(total+1):
                        n = total-m
                        yield f"A_{name}_{loss}_{m}_{n}", (z,z,y,w,m,n), name
    if task == "B":
        x = np.linspace(0,1,2001)
        f = np.r_[3., truth("B",x[1:-1])*(1-x[1:-1])/x[1:-1], 1.]
        for name in ("full","even_num","odd"):
            a = x if name == "full" else x*x
            b = x*x if name == "odd" else x
            y = f*(1+x) if name == "odd" else f
            for total in (7,8):
                for m in range(total+1):
                    n = total-m
                    yield f"B_{name}_{m}_{n}", (a,b,y,1/y,m,n,y[-1]), name
    if task == "C":
        z = np.linspace(0,8,2401)
        for name in ("even","tail"):
            a = z*z if name == "even" else z
            y = np.r_[1/np.sqrt(2*np.pi), sp.erf(z[1:]/np.sqrt(2))/(2*z[1:])] if name=="even" else sp.erfc(z/np.sqrt(2))
            w = z*z if name=="even" else z/2
            for total in (7,8):
                for m in range(total+1):
                    n = total-m
                    yield f"C_{name}_{m}_{n}",(a,a,y,w,m,n), name
        for e in range(1,10):
            d = (16-e)//2
            yield f"C_Hastings_{e}_{d}", (z,sp.erfc(z/np.sqrt(2)),e,d), "Hastings"


def materialize(task, values, family):
    x = Expr("x")
    if family=="Hastings":
        a,step = hfit(*values)
        z = x.sq().unary("sqrt")
        u = horner(z,a)
        for _ in range(values[2]):
            u = u.sq()
        return (.5*((x+z)-z/u)).dag(),step
    a,b,step = fit_ratio(*values)
    if task=="A":
        z = x if family=="direct" else x.unary(family)
        p = horner(z,a)
        q = horner(z,b)
        out = p/q if len(b)>1 else p
    if task=="B":
        r = x if family=="full" else x.sq()
        s = x.sq() if family=="odd" else x
        p = horner(r,a)
        q = horner(s,b)
        out = (x*p)/((1-s)*q)
    if task=="C":
        z = x.sq() if family=="even" else x.sq().unary("sqrt")
        p,q = horner(z,a),horner(z,b)
        u = z*p/q if len(b)>1 else z*p
        out = (.5*x+u) if family=="even" else .5*((x+z)-u)
    return out.dag(),step


def run(task):
    # The small fit grids differ from this deterministic screening grid.
    data = inputs(task)
    attempts, valid = {}, {}
    for label, params, family in specifications(task):
        record = {}
        try:
            dag,step = materialize(task,params,family)
            record.update(step=step)
            record.update(score(task,dag,data,False))
            if task=="B":
                record["grid_shape_ok"] = bool(record["grid_shape_ok"] and
                abs(record["slope_check"]-3) <= 1.e-12 and abs(record["pole_check"]-1) <= 1.e-12)
            if task=="C":
                record["grid_shape_ok"] = bool(record["grid_shape_ok"] and record["symmetry"] <=1.e-12)
            if record["cost_ok"] and record["grid_shape_ok"]:
                valid[label] = dag
        except (ArithmeticError, FloatingPointError, np.linalg.LinAlgError,ValueError) as e:
            record["reject"] = str(e)
        attempts[label]=record
    save(task+"_attempts.json", attempts)
    save(task+"_valid_controls.json", valid)
    selected = {}
    ranks = {"A": ["rel64","radius64"], "B":["rel64"],"C":["abs64","abs32"]}[task]
    for name in ranks:
        keys=sorted((k for k in valid if attempts[k][name]!=None),key=lambda k:attempts[k][name])
        print(task,name,len(attempts),"splits,",len(valid),"admissible by preliminary checks")
        for key in keys[:6]:
            print(key,attempts[key][name])
        for key in keys[:1]:
            selected[key] = valid[key]
        if task=="A":
            key=next(k for k in keys if "_direct_" in k)
            selected[key] = valid[key]
    save(task+"_controls.json", selected)
    save(task+"_control_scores.json", {k:score(task,d,data) for k,d in selected.items()})


if __name__ == "__main__":
    for task in sys.argv[1:] or ["A","B","C"]:
        run(task)
