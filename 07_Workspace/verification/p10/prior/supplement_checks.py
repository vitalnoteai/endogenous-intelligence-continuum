"""Independent registered D feasibility and E wave checks."""
import math
import json
from pathlib import Path
from decimal import Decimal, localcontext
import numpy as np
from audit_core import evaluate, save
from hydrology import cases, score_d, public_d, high_d, inverse_d
from coast import grid_e, invert, high_e, score_e, contextual


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def lower(x): return math.nextafter(x,-math.inf)
def upper(x): return math.nextafter(x, math.inf)


class Interval:
    """Binary interval enclosure. Each endpoint calculation is widened one representable step."""
    __slots__=("lo","hi")
    def __init__(self,lo,hi=None):
        self.lo=lo
        self.hi=lo if hi is None else hi
    def __add__(self,y):
        return Interval(lower(self.lo+y.lo),upper(self.hi+y.hi))
    def __sub__(self,y):
        return Interval(lower(self.lo-y.hi),upper(self.hi-y.lo))
    def __mul__(self,y):
        v=(self.lo*y.lo,self.lo*y.hi,self.hi*y.lo,self.hi*y.hi)
        return Interval(lower(min(v)),upper(max(v)))
    def __truediv__(self,y):
        if y.lo<=0<=y.hi: raise ArithmeticError
        return self*Interval(lower(1/y.hi),upper(1/y.lo))
    def root(self):
        if self.lo<=0: raise ArithmeticError
        return Interval(lower(math.sqrt(self.lo)),upper(math.sqrt(self.hi)))
    def log(self):
        if self.lo<=0: raise ArithmeticError
        with localcontext() as ctx:
            ctx.prec=48
            return Interval(lower(float(Decimal(self.lo).ln())),upper(float(Decimal(self.hi).ln())))


def slopes(g,domain):
    stack=[]
    for op,*a in g["nodes"]:
        if op=="x":
            stack.append((domain,Interval(1.)))
        elif op=="c":
            stack.append((Interval(float(a[0])),Interval(0.)))
        elif op=="sqrt":
            u,v=stack[a[0]]
            s=u.root()
            stack.append((s,v/(s+s)))
        elif op=="log":
            u,v=stack[a[0]]
            stack.append((u.log(),v/u))
        else:
            u,v=stack[a[0]]
            w,z=stack[a[1]]
            if op=="+": out=(u+w,v+z)
            elif op=="-": out=(u-w,v-z)
            elif op=="*": out=(u*w,v*w+u*z)
            elif op=="/": out=(u/w,((v*w)-(u*z))/(w*w))
            else: raise ValueError(op)
            stack.append(out)
    return stack[-1]


def verify_above(g,lo,hi,limit=50000):
    # Outward domain expansion includes exact decimal limits and 2*pi.
    to_do=[(lower(lo),upper(hi),0)]
    count=0
    min_slope=math.inf
    min_gap=math.inf
    while to_do:
        a,b,d=to_do.pop()
        mid=(a+b)/2
        if count>limit or d>46:
            return {"resolved":False,"reason":"subdivision limit"}
        try:
            y,dy=slopes(g,Interval(a,b))
            gap=lower(y.lo-b)
            if dy.lo>0 and gap<=0:
                ym,_=slopes(g,Interval(mid))
                diff=(dy-Interval(1.))*(Interval(a,b)-Interval(mid))
                gap=(ym-Interval(mid)+diff).lo
            if dy.lo>0 and gap>0:
                count+=1
                min_slope=min(min_slope,dy.lo)
                min_gap=min(min_gap,gap)
                continue
        except ArithmeticError:
            pass
        to_do.extend([(a,mid,d+1),(mid,b,d+1)])
    return dict(resolved=True,leaves=count,slope_lower_bound=min_slope,gap_lower_bound=min_gap)


def check_d():
    data=cases()
    controls=load("D_controls.json")
    assert all(controls[k]==v for k,v in public_d().items())
    rows={}
    for k,g in controls.items():
        row=score_d(g,data,False)
        x=row["at_rel64"]
        actual=high_d(x)
        value=Decimal(float(evaluate(g,x)))
        row["witness"]={"input":x,"reference":format(actual,".36g"),
            "error":float(abs(value/actual-1)),
            "oracle_delta":float(abs(Decimal(float(inverse_d(x)))/actual-1))}
        assert row["witness"]["oracle_delta"]<1.e-12
        rows[k]=row
    chosen=rows["Barry_Raven_N3"]
    assert chosen["cost_ok"] and chosen["grid_shape_ok"] and chosen["rel64"]<3.e-12
    return {"status":"feasibility_veto","observed_control_only":True,
        "binary64_sample_size":len(data[0]),"binary32_sample_size":len(data[2]),
        "guard_obstruction":2.e-12>chosen["rel64"]-1.e-12,
        "rows":rows}


def check_e(trial,candidate,previous):
    data=grid_e()
    controls=load("E_controls.json")|previous
    key=f"trial_{trial}_E"
    results={}
    for k,g in (controls|{key:candidate}).items():
        row=score_e(g,data,True)
        row["algebra"]=verify_above(g,1.e-4,2*math.pi)
        x=row["at_rel64"]
        actual=high_e(x)
        value=Decimal(float(evaluate(g,x)))
        row["witness"]={"input":x,"reference":format(actual,".36g"),
            "error":float(abs(value/actual-1)),
            "oracle_delta":float(abs(Decimal(float(invert(x)))/actual-1))}
        row["phase_radians_1000"]=2*math.pi*1000*row["rel64"]
        assert row["witness"]["oracle_delta"]<1.e-12
        results[k]=row
    best,leader=min((results[k]["rel64"],k) for k in controls
                    if results[k]["cost_ok"] and results[k]["grid_shape_ok"] and results[k]["algebra"]["resolved"])
    entry=results[key]
    val=entry["rel64"]
    return {"rows":results,"sample_size":len(data[0]),"leader":leader,"best":best,
            "ratio":best/val,"guarded_ratio":(best-1.e-12)/(val+1.e-12),
            "numeric_gates_only":2*(val+1.e-12)<=best-1.e-12 and val+1.e-12<=1.e-6,
            "eligible":entry["algebra"]["resolved"] and entry["cost_ok"] and entry["grid_shape_ok"]}


def compare_stored(path,new,record):
    if record and not path.exists():
        save(path,new)
        return
    old=load(path)
    for k in ("status","leader","numeric_gates_only","eligible","guard_obstruction"):
        assert new.get(k)==old.get(k),(k,path)
    assert new["rows"].keys()==old["rows"].keys()
    for name,row in new["rows"].items():
        then=old["rows"][name]
        assert abs(row["rel64"]-then["rel64"])<=1.e-12
        for k in ("cost_ok","grid_shape_ok","ops","unary","divisions","constants"):
            assert row[k]==then[k]
        if "algebra" in row:
            assert row["algebra"]["resolved"]==then["algebra"]["resolved"]


if __name__=="__main__":
    d=check_d()
    compare_stored(Path("D_calibration.json"),d,True)
    print(d["status"],d["rows"]["Barry_Raven_N3"])
    for k,g in load("E_controls.json").items():
        print(k,verify_above(g,1.e-4,2*math.pi))
