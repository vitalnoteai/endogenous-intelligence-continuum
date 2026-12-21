"""Prospective B control for attempts after B1 only.
Known additive pole decomposition of Rickaby and Scott Eq. (3.7).
Uses no observed candidate coefficients or held data. Historical trigger is documented.
"""
from audit_core import *
from algebra_checks import check


def fit(z,y,w,m,n):
    # P(0)=Q(0)=1. Powers are in z. Both offsets are fixed exactly.
    p = np.polynomial.polynomial.polyvander(z,m)[:,1:]
    q = np.polynomial.polynomial.polyvander(z,n)[:,1:]
    design=np.column_stack((p,-y[:,None]*q))
    den=np.ones_like(z)
    law=np.ones_like(z)
    best=np.inf
    solution=None
    for it in range(90):
        weights=w*np.sqrt(law)/np.maximum(abs(den),1.e-9)
        a=np.linalg.lstsq(weights[:,None]*design,weights*(y-1.),rcond=1.e-15)[0]
        den=1+q@a[m:]
        if np.min(den)<=0: continue
        err=abs(w*(((1+p@a[:m])/den)-y))
        mx=np.max(err)
        if mx<best:
            solution=(np.r_[1.,a[:m]],np.r_[1.,a[m:]],it)
            best=mx
        if it>5:
            law *= np.maximum(err/mx,1.e-9)**.85
            law = np.maximum(law/law.max(),1.e-12)
    if solution is None: raise ArithmeticError("no positive denominator on fitting grid")
    return solution


def run():
    x=np.linspace(0,1,4097)
    z=x*x
    reduced=np.r_[3.,truth("B",x[1:-1])/x[1:-1]]
    y=np.r_[reduced-2/(1-z[:-1]),0.5]
    w=np.r_[1/reduced,0.]
    data=inputs("B")
    attempts, valid={},{}
    u=Expr("x")
    v=u.sq()
    for t in (7,8):
        for m in range(t+1):
            n=t-m
            key=f"B_Rickaby_Scott_{m}_{n}"
            try:
                a,b,it=fit(z,y,w,m,n)
                top=horner(v,a)
                bottom=horner(v,b)
                r=top/bottom if n else top
                graph=(u*(2/(1-v)+r)).dag()
                row=score("B",graph,data,False)
                row["step"]=it
                row["shape"]=check(graph,"B")
                if row["cost_ok"] and row["grid_shape_ok"] and row["shape"].get("verified"):
                    valid[key]=graph
            except (ArithmeticError, ValueError, np.linalg.LinAlgError) as exc:
                row={"reject":str(exc)}
            attempts[key]=row
    order=sorted(valid,key=lambda k:attempts[k]["rel64"])
    print([(k,attempts[k]["rel64"]) for k in order[:4]])
    lead={order[0]:valid[order[0]]}
    save("B_later_attempts.json",attempts)
    save("B_later_valid.json",valid)
    save("B_later.json",lead)
    save("B_later_scores.json",{k:score("B",v,data) for k,v in lead.items()})


if __name__=="__main__":
    run()
