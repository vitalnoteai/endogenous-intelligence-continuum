"""Supplemental checks for publicly described approximation families.
The original controls stay mandatory. No private replication data or candidate used.
"""
from fit_controls import *


def published_scales():
    x = np.unique(np.r_[np.geomspace(.1,10,1201),np.linspace(.1,10,801)])
    y = truth("A",x)
    t = Expr("x")
    h = math.log(2)/2
    c = (.5*math.log(2)-1/3)*math.log(2)/4
    e = (h/t).unary("exp")
    results, valid = {}, {}
    data=inputs("A")
    # The forms below adapt Lyon section 3 to the *bounded* interval.
    # We drop the all-positive-shape extrapolation requirement. Fit free numerator functions.
    for name,D,V,R,cap in [
            ("A_free",np.exp(h/x),e,False,10),
            ("A_residual",np.exp(h/x),e,True,10),
            ("B_free",np.expm1(h/x),e-1,False,9),
            ("C_free",np.expm1(h/x)-c/(x*x),e-1-c/t.sq(),False,8)]:
        for objective,w in [("rel",1/(D*y)),("radius",x/(D*y))]:
            target = y*D-2*x if R else y*D
            for total in (cap-1,cap):
                for m in range(total+1):
                    n=total-m
                    key=f"A_Lyon_{name}_{objective}_{m}_{n}"
                    try:
                        a,b,step=fit_ratio(x,x,target,w,m,n)
                        p,q=horner(t,a),horner(t,b)
                        r=p/q if n else p
                        # x+x avoids storing the literal 2.
                        graph=((r+(t+t))/V if R else r/V).dag()
                        row=score("A",graph,data,False)
                        row["step"]=step
                        if row["cost_ok"] and row["grid_shape_ok"]:
                            valid[key]=graph
                    except (ArithmeticError,np.linalg.LinAlgError,ValueError) as exc:
                        row={"reject":str(exc)}
                    results[key]=row
    save("A_extra_attempts.json",results)
    save("A_extra_valid.json",valid)
    selected={}
    for metric in ("rel64","radius64"):
        best=sorted(valid,key=lambda k:results[k][metric])
        print(metric,len(valid),len(results),[(k,results[k][metric]) for k in best[:4]])
        selected[best[0]]=valid[best[0]]
    save("A_extra.json",selected)
    save("A_extra_scores.json",{k:score("A",v,data) for k,v in selected.items()})


def informal_rechecks():
    # The pilot also tried degree sums 8,9 on the two raw scale variants.
    x=np.unique(np.r_[np.geomspace(.1,10,1201),np.linspace(.1,10,801)])
    y=truth("A",x)
    pilot={}
    for family,h in [("B",np.expm1(math.log(2)/(x*2))),("A",np.exp(math.log(2)/(x*2)))]:
        target=h*y
        for name,weight in [("rel",1/target),("radius",x/target)]:
            for total in [8,9]:
                for m in range(total+1):
                    key=f"{family}_{name}_{m}_{total-m}"
                    try:
                        a,b,_=fit_ratio(x,x,target,weight,m,total-m)
                        z=np.polynomial.polynomial.polyval(x,a)/np.polynomial.polynomial.polyval(x,b)
                        pilot[key]=float(max(abs((z-target)*weight)))
                    except ArithmeticError as exc:
                        pilot[key]=str(exc)
    z=np.linspace(0,8,2401)
    target=sp.erfc(z/np.sqrt(2))
    for k,d in [(3,7),(5,6),(6,6),(7,6),(9,6),(10,6),(12,6),(15,5),(18,5),(20,5),(24,5),(40,5),(48,5)]:
        p,s=hfit(z,target,math.log2(k),d)
        w=np.polynomial.polynomial.polyval(z,p)
        pilot[f"C_Hastings_power_{k}_{d}"]=float(np.max(np.abs(z*.5*(w**(-k)-target))))
    save("supplemental_pilots.json",pilot)


if __name__=="__main__":
    published_scales()
    informal_rechecks()
