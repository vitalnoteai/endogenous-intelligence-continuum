"""Only the development instruments know application names or target equations."""
import numpy as np
from scipy.special import gammaincinv, ndtr
from scipy.optimize import brentq

BOUNDS = {"A":dict(ops=26,constants=12,unary=2),
          "B":dict(ops=22,constants=10,trans=0,roots=1,divides=2),
          "C":dict(ops=22,constants=10,trans=0,roots=1,divides=1),
          "D":dict(ops=26,constants=12,unary=3,divides=3),
          "E":dict(ops=23,constants=12,roots=1,trans=0,divides=1)}


def extension(force):
    if force < .05:
        u = force**2
        return force*(1/3+u*(-1/45+u*(2/945+u*(-1/4725+u*2/93555))))
    return 1/np.tanh(force)-1/force


def inverse_langevin(x):
    if x > .96:
        return 1/(1-x)
    return brentq(lambda t: extension(t)-x,0.,max(3.,2/(1-x)), xtol=1e-21,rtol=1e-15)


def infiltration(t):
    def elapsed(f):
        if f>=.05:
            return f-np.log1p(f)
        total = 0.
        for j in range(16,1,-1):
            total = 1/j-f*total
        return f*f*total
    return brentq(lambda f: elapsed(f)-t,0.,2*t+3,xtol=1e-21,rtol=1e-15)


def observations(key, size, shift=0.):
    u = (np.arange(size)+shift)/(size-1+2*shift)
    if key == "A":
        x = 10**(2*u-1)
        y = gammaincinv(2*x,.5)
        weights = np.maximum(1.,x)/y
    elif key == "B":
        x = np.unique(np.r_[np.geomspace(1e-6,.04,13), 1e-5+(.99998)*u, 1-np.geomspace(1e-6,.01,11)])
        y = np.array([inverse_langevin(v) for v in x])
        weights = 1/y
    elif key == "C":
        x = 8*(1e-6+(1-1e-6)*u)
        x = np.r_[-x[::-1],x]
        y = x*ndtr(x)
        weights = np.ones_like(x)
    elif key == "D":
        x = 10**(9*u-6)
        y = np.array([infiltration(t) for t in x])
        weights = 1/y
    elif key == "E":
        x = 1e-4*(2*np.pi*1e4)**u
        y = np.array([brentq(lambda v: v*np.tanh(v)-t,t,t+2.,xtol=1e-20,rtol=1e-15) for t in x])
        weights = 1/y
    else:
        raise ValueError("No such instrument.")
    return dict(x=x.tolist(),y=y.tolist(),w=weights.tolist(),limits=BOUNDS[key])
