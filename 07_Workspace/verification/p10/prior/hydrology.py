"""Independently fitted conventional and published controls for addendum D."""
from fit_controls import *
from witness import D, localcontext


def inverse_d(t):
    """Monotone physical-branch bisection. Avoid subtracting nearly equal terms."""
    t=np.asarray(t,dtype=np.float64)
    a=t.copy()
    b=t+np.sqrt(2*t)
    for _ in range(58):
        f=(a+b)*.5
        u=f/(2+f)
        # f-log1p(f)=f*u - 2*(atanh(u)-u)
        q=u*u
        v=np.zeros_like(u)
        for k in range(19,1,-2):
            v=(v+1/k)*q
        residual=np.where(f<.25,u*(f-2*v)-t,(f-t)-np.log1p(f))
        up=residual<0
        a=np.where(up,f,a)
        b=np.where(up,b,f)
    return (a+b)*.5


def high_d(z):
    with localcontext() as ctx:
        ctx.prec=90
        t=D(float(z))
        a,b=t,t+1+(2*t).sqrt()
        for _ in range(250):
            f=(a+b)/2
            if f-(1+f).ln()<t:
                a=f
            else:
                b=f
        return (a+b)/2


def cases():
    t=np.unique(np.r_[np.geomspace(1.e-6,1.e3,131073),np.linspace(1.e-6,1.e3,65537),
                      np.logspace(-6,3,10),np.nextafter(1.e-6,1),np.nextafter(1.e3,1)])
    y=inverse_d(t)
    t32=np.unique(t.astype(np.float32)).astype(float)
    return (t,y,t32,inverse_d(t32))


def cost_d(dag):
    c=cost(dag,"A")
    c["cost_ok"]=c["ops"]<=26 and c["constants"]<=12 and c["unary"]<=3 and c["divisions"]<=3
    return c


def newton(t,f):
    b=1+f
    return ((t+b.unary("log"))*b)/f-1


def halley(t,f):
    a=1+f
    h=(f-t)-a.unary("log")
    return f-f*a*h/(f*f-.5*h)


def public_d():
    t=Expr("x")
    sigma=(2*t).unary("sqrt")
    first=t+sigma/(1+sigma*(1/6.3))
    one=newton(t,first)
    two=newton(t,one)
    p=t+(1+(2/3)*t+sigma).unary("log")
    unadjusted=t+(1+t+sigma).unary("log")
    return {name:node.dag() for name,node in {
        "Barry_Raven_first":first,"Barry_Raven_N2":one,"Barry_Raven_N3":two,
        "Selker_Assouline":p,"Unadjusted_gravity":unadjusted,
        "Barry_start_Halley":halley(t,first)}.items()}


def score_d(dag, data, refine=False):
    t,y,x,u=data
    row=cost_d(dag)
    with np.errstate(all="ignore"):
        z=evaluate(dag,t)
        z32=evaluate(dag,x,np.float32)
        lt=np.geomspace(1.e-6,1.e3,65537)
        fl=evaluate(dag,lt)
        ok=np.all(np.isfinite(z)) and np.all(z>t) and np.all(np.diff(fl)>0)
        row["grid_shape_ok"]=bool(ok)
        for kind,a,b,c in [("64",t,y,z),("32",x,u,z32)]:
            errors={"rel":abs((c-b)/b),"flux":abs((c-b)/(c*(1+b))),
                    "increment":abs((c-b)/(b-a))}
            for name,ee in errors.items():
                i=int(np.argmax(ee))
                mx=float(ee[i])
                arg=float(a[i])
                if refine and kind=="64" and name in ("rel","flux") and ok:
                    loc=np.where((ee[1:-1]>ee[:-2]) & (ee[1:-1]>=ee[2:]))[0]+1
                    inds=loc[np.argsort(ee[loc])[-8:]]
                    for j in inds:
                        def neg(v):
                            actual=float(inverse_d(v))
                            est=float(evaluate(dag,v))
                            den=actual if name=="rel" else est*(1+actual)
                            return -abs((est-actual)/den)
                        opt=so.minimize_scalar(neg,method="bounded",bounds=(a[j-1],a[j+1]),
                                               options={"xatol":1.e-16})
                        if -opt.fun>mx:
                            mx,arg=float(-opt.fun),float(opt.x)
                row[name+kind]=float(mx) if np.isfinite(mx) else None
                row["at_"+name+kind]=arg
    return row


def families():
    t=np.geomspace(1.e-6,1.e3,2401)
    f=inverse_d(t)
    s=np.sqrt(t)
    u=np.log1p(s)
    # Standard direct rational, dominant linear component, logarithmic correction
    # and the simplest analytic inversion steps, with matched costs.
    for label,var,y,w in [
        ("root",s,f/s,s/f),("root_inc",s,(f-t)/s,s/f),
        ("log_inc",u,(f-t)/u,u/f),("log1_root",s,f/s,s/(f*(1+f))),
        ("log1_root_inc",s,(f-t)/s,s/(f*(1+f)))]:
        for step in ("plain","Newton","Newton2","Halley"):
            for total in range(11,3,-1):
                if step=="plain" and total<9: continue
                if step=="Newton" and (total>9 or total<6): continue
                if step in ("Newton2","Halley") and (total>6 or total<4): continue
                for m in range(total+1):
                    n=total-m
                    key=f"D_{label}_{step}_{m}_{n}"
                    dummy=program(label,step,np.arange(2,m+3),np.r_[np.arange(2,n+2),1.])
                    if not cost_d(dummy)["cost_ok"]: continue
                    yield key,label,step,var,y,w,m,n


def program(form,step,a,b):
    t=Expr("x")
    s=t.unary("sqrt")
    v=(1+s).unary("log") if form=="log_inc" else s
    p=horner(v,a)
    q=horner(v,b)
    r=v*p/q if len(b)>1 else v*p
    if form.endswith("inc"):
        r=t+r
    if form.startswith("log1_"):
        r=t+(1+r).unary("log")
    if step=="Newton": r=newton(t,r)
    if step=="Newton2": r=newton(t,newton(t,r))
    if step=="Halley": r=halley(t,r)
    return r.dag()


def generate():
    data=cases()
    pub=public_d()
    trace, valid={},{}
    save("D_published.json",pub)
    for k,g in pub.items():
        row=score_d(g,data)
        print(k,row)
        trace[k]=row
        if row["cost_ok"] and row["grid_shape_ok"]:
            valid[k]=g
    # A smaller deterministic grid suffices to screen all attempted setups.
    small=tuple(a[::6] for a in data)
    for key,label,step,var,y,w,m,n in families():
        try:
            a,b,it=fit_ratio(var,var,y,w,m,n)
            g=program(label,step,a,b)
            row=score_d(g,small)
            row["step"]=it
            if row["cost_ok"] and row["grid_shape_ok"] and row["rel64"] is not None:
                valid[key]=g
        except (ArithmeticError,ValueError,np.linalg.LinAlgError) as exc:
            row={"reject":str(exc)}
        trace[key]=row
    keys=sorted(valid,key=lambda k:trace[k]["rel64"])
    print(len(keys),len(trace),[(k,trace[k]["rel64"]) for k in keys[:10]])
    save("D_attempts.json",trace)
    save("D_valid_controls.json",valid)
    # Recheck the best candidates in every fit family on the whole deterministic grid.
    finalists={}
    for key in keys[:8]:
        finalists[key]=valid[key]
    for label in ("_plain_","_Newton_","_Newton2_","_Halley_"):
        top=next((k for k in keys if label in k),None)
        if top is not None: finalists[top]=valid[top]
    finalists.update(pub)
    rows={k:score_d(g,data,True) for k,g in finalists.items()}
    core=sorted((k for k in finalists if rows[k]["cost_ok"] and rows[k]["grid_shape_ok"]),
                key=lambda k:rows[k]["rel64"])
    print([(k,rows[k]["rel64"]) for k in core])
    save("D_finalist_scores.json",rows)
    selected={k:finalists[k] for k in core[:2]}
    for label in ("_plain_","_Newton_","_Newton2_","_Halley_"):
        top=next((k for k in core if label in k),None)
        if top is not None: selected[top]=finalists[top]
    selected.update(pub)
    save("D_controls.json",selected)


if __name__=="__main__":
    generate()
