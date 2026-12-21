"""Public and conventional low-cost direct algebraic wave dispersion controls."""
from fit_controls import *
from witness import D, localcontext


def invert(x):
    h=np.sqrt(x)
    lo=np.maximum(x,h)
    hi=x+h
    for _ in range(56):
        y=(lo+hi)*.5
        go=y*np.tanh(y)<x
        lo=np.where(go,y,lo)
        hi=np.where(go,hi,y)
    return (lo+hi)*.5


def high_e(t):
    with localcontext() as ctx:
        ctx.prec=90
        x=D(float(t))
        a,b=D(0),x+1+x.sqrt()
        for _ in range(250):
            y=(a+b)/2
            u=(2*y).exp()
            if y*(u-1)/(u+1)<x: a=y
            else: b=y
        return (a+b)/2


def grid_e(n=65537):
    x=np.unique(np.r_[np.geomspace(1.e-4,2*np.pi,n), np.linspace(1.e-4,2*np.pi,n)])
    u=np.unique(x.astype(np.float32)).astype(float)
    return x,invert(x),u,invert(u)


def contextual(x):
    root=np.sqrt(np.tanh(x))
    B=x/root*(1+x**1.09*np.exp(-1.55-1.30*x-.216*x*x))
    V=(x+x*x*np.exp(-3.2-x**1.65))/root + x*(1-np.exp(-x**.132))**(5.0532+2.1584*x**1.505)
    V2=(x+x*x*np.exp(-1.835-1.225*x**1.35))/root
    return {"Beji":B,"Vatankhah1":V,"Vatankhah2":V2}


def public_e():
    x=Expr("x")
    h=[1,.6666666667,.3555,.16084,.0632,.02174,.00654,.00171,.00039,.00011]
    p4=[.999996682596798,-.0889915717930786,.147076211695128,.0123471280480147,.00866458140843225,.00204463718201973]
    q4=[1,-.255723982020183,.159493904911975,-.0106101311382749,.00784491418150148,.000184273251439305]
    p3=[1.00006668638419,.322645945302282,.0860384450810725,.051143347041175,.0153420957423937]
    q3=[1,.157166943736625,.0245168267924732,.0462567432956417,.00175392506101448]
    return {"Hunt9":(x.sq()+x/horner(x,h)).unary("sqrt").dag(),
            "Carvalho4":(x.unary("sqrt")*horner(x,p4)/horner(x,q4)).dag(),
            "Carvalho3":(x.unary("sqrt")*horner(x,p3)/horner(x,q3)).dag()}


def cost_e(g):
    c=cost(g,"A")
    c["cost_ok"]=c["ops"]<=23 and c["divisions"]<=1 and c["unary"]<=1 and c["constants"]<=12
    return c


def score_e(g,data,refine=False):
    x,y,u,v=data
    row=cost_e(g)
    with np.errstate(all="ignore"):
        z=evaluate(g,x)
        f=evaluate(g,u,np.float32)
        lin=np.linspace(1.e-4,2*np.pi,65537)
        ok=np.all(np.isfinite(z)) and np.all(z>x) and np.all(np.diff(evaluate(g,lin))>0)
        row["grid_shape_ok"]=bool(ok)
        for suffix,xx,yy,zz in [("64",x,y,z),("32",u,v,f)]:
            er=abs((zz-yy)/yy)
            i=int(np.argmax(er))
            m=float(er[i])
            a=float(xx[i])
            if refine and ok and suffix=="64":
                loc=np.where((er[1:-1]>er[:-2]) & (er[1:-1]>=er[2:]))[0]+1
                for j in loc[np.argsort(er[loc])[-10:]]:
                    def neg(q):
                        yr=float(invert(q))
                        return -abs((float(evaluate(g,q))-yr)/yr)
                    opt=so.minimize_scalar(neg,method="bounded",bounds=(xx[j-1],xx[j+1]),
                                           options={"xatol":1.e-15})
                    if -opt.fun>m: a,m=float(opt.x),float(-opt.fun)
            row["rel"+suffix]=m if math.isfinite(m) else None
            row["at_rel"+suffix]=a
            phase=float(np.max(np.abs((yy-zz)/zz)))
            row["speed"+suffix]=phase if math.isfinite(phase) else None
    return row


def ordinary_e(label,a,b):
    x=Expr("x")
    z=x.unary("sqrt") if label=="rootvar" else x
    p,q=horner(z,a),horner(z,b)
    r=p/q if len(b)>1 else p
    if label in ("Carvalho","rootvar"): out=x.unary("sqrt")*r
    if label=="squared": out=(x*r).unary("sqrt")
    if label=="Hunt": out=(x.sq()+x*r).unary("sqrt")
    return out.dag()


def generate_e():
    x=np.unique(np.r_[np.linspace(.0001,2*np.pi,1201),np.geomspace(.0001,2*np.pi,1201)])
    y=invert(x)
    data=grid_e()
    small=tuple(a[::6] for a in data)
    roster=public_e()
    trace={k:score_e(g,data) for k,g in roster.items()}
    valid={**roster}
    xx,yy=data[:2]
    context={k:float(np.max(np.abs(v-yy)/yy)) for k,v in contextual(xx).items()}
    save("E_context.json",context)
    print(context)
    print(trace)
    for name,var,target,w in [
        ("Carvalho",x,y/np.sqrt(x),np.sqrt(x)/y),
        ("rootvar",np.sqrt(x),y/np.sqrt(x),np.sqrt(x)/y),
        ("squared",x,y*y/x,x/(2*y*y)),
        ("Hunt",x,(y*y-x*x)/x,x/(2*y*y))]:
        for total in range(8,12):
            for m in range(total+1):
                n=total-m
                key=f"E_{name}_{m}_{n}"
                try:
                    a,b,step=fit_ratio(var,var,target,w,m,n)
                    g=ordinary_e(name,a,b)
                    row=score_e(g,small)
                    row["step"]=step
                    if row["cost_ok"] and row["grid_shape_ok"] and row["rel64"] is not None:
                        valid[key]=g
                except (ArithmeticError, ValueError,np.linalg.LinAlgError) as exc:
                    row={"reject":str(exc)}
                trace[key]=row
    save("E_attempts.json",trace)
    save("E_valid_controls.json",valid)
    order=sorted(valid,key=lambda k:trace[k]["rel64"])
    print(len(order),len(trace),[(k,trace[k]["rel64"],trace[k]["ops"]) for k in order[:8]])
    for family in ("_Carvalho_","_rootvar_","_squared_","_Hunt_"):
        k=next((k for k in order if family in k),None)
        if k: roster[k]=valid[k]
    save("E_controls.json",roster)
    save("E_scores.json",{k:score_e(g,data,True) for k,g in roster.items()})


if __name__=="__main__":
    generate_e()
