"""Weighted rational regression with output-space correction and adversarial reweighting."""
import numpy as np
from scipy.optimize import linprog


def linear(A, y, w):
    m = A*w[:,None]
    scale = np.linalg.norm(m,axis=0)
    if np.any(scale<1e-40) or not np.all(np.isfinite(scale)):
        return None
    solution = np.linalg.lstsq(m/scale, y*w, rcond=1e-15)[0]/scale
    return solution if np.all(np.isfinite(solution)) else None


def features(t, p, q, fixed):
    powers = {k:t**k for k in set(p+q)}
    a = np.column_stack([powers[i] for i in p if not (fixed is not None and i==0)])
    b = np.column_stack([powers[i] for i in q[1:]]) if len(q)>1 else np.zeros((len(t),0))
    return a,b


def fit(t, y, weights, p, q, fixed, rounds=7):
    """Optimize a variable basis. Normalize each denominator by its constant term."""
    a,b = features(t,p,q,fixed)
    base = 0 if fixed is None else fixed
    matrix = np.column_stack((a,-y[:,None]*b))
    rhs = y-base
    w = weights/np.max(weights)
    focus = np.ones_like(t)
    denom = np.ones_like(t)
    best, limit = None,np.inf
    for turn in range(rounds):
        coeff = linear(matrix,rhs,w*focus/np.maximum(abs(denom),1e-15))
        if coeff is None:
            break
        denom = 1 + b @ coeff[a.shape[1]:]
        if np.any(denom <= 0):
            if turn > 1:
                break
            continue
        error = abs(w*(matrix@coeff-rhs)/denom)
        peak = np.max(error)
        if peak < limit:
            best,limit = coeff,peak
        if peak < 1e-16:
            break
        if turn >= 1:
            focus *= np.maximum(error/peak, .005)**.45
            focus = np.maximum(focus/focus.max(),1e-6)
    return best


def refine(t, target, w, p, q, fixed, coeff, inverse, jacobian, rounds=12):
    """Exchange by iterated tangent minimax in the original output, with line search."""
    a,b = features(t,p,q,fixed)
    k = a.shape[1]
    origin = 0 if fixed is None else fixed

    def state(v):
        d = 1 + b@v[k:]
        f = (origin+a@v[:k])/d
        errors = (inverse(f)-target)*w
        return np.max(abs(errors)) if np.all(d>0) else np.inf,errors,d,f

    peak,errors,den,fx = state(coeff)
    for _ in range(rounds):
        if peak < 1e-15 or not np.isfinite(peak):
            break
        deriv = w*jacobian(fx)/den
        A = np.column_stack((a,-fx[:,None]*b))*deriv[:,None]
        mag = np.max(abs(A),axis=0)
        if not (np.all(np.isfinite(mag)) and np.all(mag>0)):
            break
        mat = A/mag
        bound = np.r_[-errors,errors]/peak
        problem = np.column_stack((np.vstack((mat,-mat)), -np.ones(len(bound))))
        res = linprog(np.r_[np.zeros(len(coeff)),1.], A_ub=problem, b_ub=bound,
                      bounds=[(None,None)]*len(coeff)+[(0,None)],method="highs",
                      options={"primal_feasibility_tolerance":1e-9,"dual_feasibility_tolerance":1e-9})
        if not res.success:
            break
        direction = res.x[:-1]*peak/mag
        for j in range(10):
            updated = coeff+direction*(.5**j)
            size, r, d, f = state(updated)
            if size < peak:
                break
        else:
            break
        prev = peak
        coeff,peak,errors,den,fx = updated,size,r,d,f
        if (prev-peak) < 5e-8*prev:
            break
    return coeff
