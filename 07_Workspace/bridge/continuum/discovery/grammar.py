"""Discovery grammar. Infer scaling, parity and boundary residues from anonymous observations."""
from dataclasses import dataclass
from fractions import Fraction
import numpy as np
from .graph import X, const, join, power, polynomial, serialize

ONE = const(1)
add = lambda a,b: join("+",a,b)
sub = lambda a,b: join("-",a,b)
mul = lambda a,b: join("*",a,b)
div = lambda a,b: join("/",a,b)


def snap(value, tol):
    guessed = float(Fraction(float(value)).limit_denominator(24))
    return guessed if abs(guessed-value) <= tol else None


@dataclass(frozen=True)
class Projection:
    """For an affine output envelope, approximate a transformed residual."""
    baseline: tuple
    scale: tuple
    odd: float
    fixed: float | None
    label: str

    def compose(self, residual):
        if self.odd:
            return mul(const(self.odd),add(X,add(self.baseline,mul(self.scale,residual))))
        return add(self.baseline,mul(self.scale,residual))


def analyze(x, y):
    if np.all(x == -x[::-1]):
        pos = x>0
        differences = (y-y[::-1])[pos]/(2*x[pos])
        offset = snap(np.median(differences),1e-10)
        if offset and np.max(abs(differences-offset)) < 1e-10:
            # The non-affine residual is even. Learn one side, preserve both in the graph.
            return dict(odd=offset)
    if x[0] > 0 and x[0] < 1e-4:
        boundary = snap(x[-1],1e-4)
        if boundary and boundary > x[-1]:
            slope = snap(y[0]/x[0],1e-6)
            products = (boundary-x[-4:])*y[-4:]
            residue = snap(np.median(products),1e-5)
            if slope and residue and np.ptp(products)<1e-5:
                return dict(boundary=boundary, slope=slope, residue=residue)
    return {}


def projections(facts):
    zero = const(0)
    if "odd" in facts:
        a = facts["odd"]
        magnitude = ("sqrt",power(X,2))
        for base in (zero,magnitude):
            for scale in (ONE,magnitude,power(X,2)):
                # Reflect a negative residual back onto a positive target.
                yield Projection(base,sub(zero,scale) if base!=zero else scale,a,None,"reflected")
        return
    if "boundary" in facts:
        b, slope, res = (facts[k] for k in ("boundary","slope","residue"))
        for j in (1,2,3,4):
            # Enumerate singularity carriers with inferred unit and slope.
            a = j*res/(b*b)
            gap = sub(ONE,power(div(X,const(b)),j))
            singular = div(const(a),gap)
            yield Projection(mul(X,singular),X,0,slope-a,"boundary")
        return
    for scale in (ONE,X,power(X,2),("sqrt",X)):
        yield Projection(zero,scale,0,None,"plain")


def abscissas(facts, limits):
    """Grow transformed coordinates without consulting the reference function."""
    if "odd" in facts:
        yield power(X,2)
        yield ("sqrt",power(X,2))
        return
    yield X
    yield power(X,2)
    yield ("sqrt",X)
    yield mul(X,("sqrt",X))
    yield ("sqrt",("sqrt",X))
    if limits.get("trans",1):
        yield ("log",X)
        yield ("log",add(ONE,X))
        yield ("exp",sub(const(0),X))


def transforms(facts, limits):
    yield 1
    if "boundary" not in facts:
        yield 2
        yield 3
        yield 4
        yield 8
        yield 16
        yield .5
    if limits.get("trans",1):
        yield "exp"


def transform(y,d):
    if d == "exp":
        return np.log(y)
    return np.power(y,1/d)


def backward(d):
    if d=="exp":
        return np.exp,np.exp
    return (lambda x: np.power(x,d)),(lambda x:d*np.power(x,d-1))


def build(phi, z, degree, p, q, coeff):
    fixed = phi.fixed
    split = len(p)-int(fixed is not None)
    top = ([fixed] if fixed is not None else [])+list(coeff[:split])
    # The fraction is unchanged if both polynomials are scaled by
    # the same nonzero constant. Reuse an existing coordinate literal.
    normal = phi.scale[2][1] if phi.label == "translated" else 1.
    bot = [1]+list(coeff[split:])
    if phi.label=="balance":
        # Normalize the largest available leading coefficient to one.
        # A monic polynomial saves a multiplication in Horner evaluation.
        candidates = [a[-1] for a in (top,bot) if len(a)>1 and a[-1]!=0]
        unit = max(candidates,key=abs,default=1.)
        num = polynomial(z,p,[v/unit for v in top])
        den = polynomial(z,q,[v/unit for v in bot])
    else:
        num = polynomial(z,p,[v*normal for v in top])
        den = polynomial(z,q,[v*normal for v in bot])
    val = div(num,den)
    if degree == "exp":
        r = ("exp",val)
    elif degree == .5:
        r = ("sqrt",val)
    else:
        r = power(val, degree)
    expr = phi.compose(r)
    # Generic cancellations for common outer factors and a negated product.
    if phi.odd and phi.baseline != const(0):
        scale = ONE if phi.scale == const(-1) else phi.scale[2]
        expr = mul(const(phi.odd),add(X,sub(phi.baseline,mul(scale,r))))
    elif phi.baseline[0] == "*" and phi.baseline[1] == phi.scale:
        expr = mul(phi.scale,add(phi.baseline[2],r))
    if getattr(phi,"lift",None):
        for _ in range(phi.lift):
            expr = ("sqrt",expr)
    return serialize(expr)
