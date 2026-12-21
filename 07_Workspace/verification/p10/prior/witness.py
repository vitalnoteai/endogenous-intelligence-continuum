"""High-precision deterministic stress-point checks, independent of SciPy and random draws."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import math


PI = D("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117")
HALF = D("0.5")


def bernoulli(n):
    b=[F(1)]
    for i in range(1,n+1):
        b.append(-sum(math.comb(i+1,j)*b[j] for j in range(i))/(i+1))
    return b


BERNOULLI = bernoulli(42)


def loggamma(z):
    # Shift well into the asymptotic range, then use twenty Bernoulli terms.
    prod=D(1)
    while z<100:
        prod*=z
        z+=1
    v=(z-HALF)*z.ln()-z+(2*PI).ln()/2
    for j in range(2,41,2):
        b=BERNOULLI[j]
        v+=D(b.numerator)/(D(b.denominator)*j*(j-1)*z**(j-1))
    return v-prod.ln()


def b_reference(n):
    a=2*n
    lg=loggamma(a+1)
    # Bisection from an analytic interval. Upper endpoint enlarged for safety.
    lo,hi=D(0),a+1
    for _ in range(190):
        z=(lo+hi)/2
        v=t=D(1)
        for k in range(1,999):
            t*=z/(a+k)
            v+=t
            if t<D("1e-71"): break
        cdf=(a*z.ln()-z-lg).exp()*v
        if cdf<HALF: lo=z
        else: hi=z
    return (lo+hi)/2


def force_reference(x):
    if x==0: return D(0)
    low,high=D(0),1/(1-x)
    for _ in range(205):
        y=(low+high)/2
        t=2/((2*y).exp()-1) if y<110 else D(0)
        if (1-x)+t<1/y: low=y
        else: high=y
    return (low+high)/2


def gelu_reference(x):
    # Integrate the density's even power series term by term.
    t=total=x
    for k in range(1,999):
        t*=-x*x/(2*k)
        total+=t/(2*k+1)
        if abs(t)<D("1e-71"): break
    return x*(HALF+total/(2*PI).sqrt())


def stress(task, point, observed, oracle):
    with localcontext() as ctx:
        ctx.prec=90
        x=D(float(point))
        y={"A":b_reference,"B":force_reference,"C":gelu_reference}[task](x)
        value=D(float(observed))
        ref=D(float(oracle))
        out={"input":point,"kernel":float(observed),"decimal_reference":format(y,".36g")}
        if task=="C":
            out["error"]=float(abs(value-y))
            out["oracle_delta"]=float(abs(ref-y))
        else:
            out["error"]=float(abs(value/y-1))
            out["oracle_delta"]=float(abs(ref/y-1))
            if task=="A":
                out["radius"]=float(abs((x*(y/value).ln()).exp()-1))
                out["oracle_radius_delta"]=float(abs((x*(y/ref).ln()).exp()-1))
        return out
