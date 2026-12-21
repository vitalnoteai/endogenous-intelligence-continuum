"""Independent numerical oracles and deterministic held-point construction."""
from hashlib import sha256
import numpy as np
from mpmath import mp
from scipy import special

mp.dps = 86
DRAW = 2048
UNIFORM = 131073


def sample(seed, field):
    rows = []
    for i in range(DRAW):
        raw = sha256(seed + i.to_bytes(4, 'big')).digest()
        most52 = int.from_bytes(raw[:7], 'big') >> 4
        u = mp.mpf(2 * most52 + 1) / 2**53
        n = mp.power(10, 2*u - 1) if field == 'A' else (u if field == 'B' else 16*u - 8)
        rows.append(float(n))
    return np.array(rows)


def mesh(field):
    if field == 'A':
        return np.unique(np.r_[np.linspace(.1, 10, UNIFORM), np.geomspace(.1, 10, 65537)])
    if field == 'B':
        return np.linspace(0, 1, UNIFORM)[:-1]
    return np.linspace(-8, 8, UNIFORM)


def challenges(field):
    if field == 'A':
        return np.array([.1, np.nextafter(.1, 1.), .11, .15, .27, .36, .5, .6, 1., 4., 8.,
                         np.nextafter(10., 0.), 10.])
    if field == 'B':
        z = np.exp2(-np.arange(1, 53, dtype=float))
        return np.unique(np.r_[0., z, 1.-z, np.nextafter(1., 0.)])
    return np.array([-8., np.nextafter(-8., 0.), -4., -1., -2.**-35, 0., 2.**-35,
                     1., 4., np.nextafter(8., 0.), 8.])


def gamma_median(n):
    """Safeguarded Newton on the positive incomplete-gamma expansion.

    The series for P(a,x) has prefactor x^a exp(-x)/Gamma(a+1). The
    corresponding density is a/x times that prefactor. MP library gammainc
    supplies a second, separately evaluated check, never a starting value.
    """
    a = 2*n
    lo, hi = mp.zero, 2*a + 1
    log_g = mp.loggamma(1+a)
    guess = a
    for _ in range(90):
        prefactor = mp.exp(a*mp.log(guess) - guess - log_g)
        total = term = mp.one
        for j in range(1, 500):
            term = term * guess / (j + a)
            total += term
            if term < mp.eps * total:
                break
        else:
            raise ArithmeticError('gamma series failed')
        residual = prefactor * total - mp.mpf('.5')
        step = residual * guess / (a * prefactor)
        if abs(step) < mp.mpf('1e-67'):
            control = mp.gammainc(a, 0, guess, regularized=True) - mp.mpf('.5')
            if abs(control) > mp.mpf('1e-61'):
                raise ArithmeticError('gamma residual')
            return guess
        if residual > 0:
            hi = guess
        else:
            lo = guess
        trial = guess - step
        guess = trial if lo < trial < hi else (lo+hi)/2
    raise ArithmeticError('gamma inversion failed')


def inverse_langevin(x):
    if not x:
        return mp.zero
    if not 0 < x < 1:
        raise ValueError('invalid physical extension')
    # Up to 16 extra decimal digits are needed at each end of the tested
    # range for subtractive loss near zero and ill conditioning near one.
    with mp.workdps(112):
        lo, hi = mp.zero, 1 / (1-x)
        t = min(3*x / (1-x*x), hi)
        for _ in range(100):
            value = mp.coth(t) - 1/t - x
            slope = 1/(t*t) - mp.csch(t)**2
            step = value / slope
            if abs(step) < t * mp.mpf('1e-64'):
                alternate = 1 + 2/mp.expm1(2*t) - 1/t - x
                if abs(alternate) > mp.mpf('1e-61'):
                    raise ArithmeticError('Langevin residual')
                return +t
            if value > 0:
                hi = t
            else:
                lo = t
            proposed = t-step
            t = proposed if lo < proposed < hi else (lo+hi)/2
    raise ArithmeticError('Langevin inversion failed')


def high(field, value):
    x = mp.mpf(float(value))
    if field == 'A':
        return gamma_median(x)
    if field == 'B':
        return inverse_langevin(x)
    y = x*mp.erfc(-x/mp.sqrt(2))/2
    if abs(y - x*(1 + mp.erf(x/mp.sqrt(2)))/2) > mp.mpf('1e-68'):
        raise ArithmeticError('normal CDF check')
    return y


def forward(t):
    """Double precision L(t), with a cancellation-safe expansion near zero."""
    small = t < .075
    out = np.empty_like(t)
    z = t[small]**2
    out[small] = t[small] * (1/3 + z*(-1/45 + z*(2/945 + z*(-1/4725 + z*2/93555))))
    r = t[~small]
    out[~small] = 1/np.tanh(r) - 1/r
    return out


def vector_inverse(x):
    # As x approaches 1, subtracting similar numbers in L loses the
    # information needed by bisection. For t >= 32 the exponentially small
    # coth correction at full extension is far below binary64 resolution.
    values = 1/(1-x)
    active = (x > 0) & (x < 31/32)
    target = x[active]
    lower = np.zeros_like(target)
    upper = np.minimum(values[active], target*40)
    for _ in range(64):
        middle = lower + (upper-lower)/2
        rise = forward(middle) < target
        lower = np.where(rise, middle, lower)
        upper = np.where(rise, upper, middle)
    values[active] = (lower+upper)/2
    values[x == 0] = 0
    return values


def screened(field, values):
    x = np.asarray(values, dtype='float64')
    if field == 'A':
        return special.gammaincinv(2*x, .5)
    if field == 'B':
        return vector_inverse(x)
    return x * special.ndtr(x)


def errors(field, x, y, reference):
    y = np.asarray(y, dtype='float64')
    if field == 'A':
        if np.any(y <= 0):
            raise ValueError('non-positive photometry coefficient')
        r = (y-reference)/reference
        return {'relative': abs(r), 'radius': abs(np.expm1(-x*np.log1p(r))),
                'absolute': abs(y-reference)}
    if field == 'B':
        if np.any(y[x == 0] != 0) or np.any(y[x > 0] <= 0):
            raise ValueError('nonphysical force')
        # Benchmark controls as well as candidate have the limiting slope 3.
        return {'relative': abs(y-reference) / np.where(x == 0, 1., reference)}
    return {'absolute': abs(y-reference)}


def reference_distance(field, value, reference, oracle):
    if field == 'C':
        return float(abs(mp.mpf(float(reference))-oracle))
    if not value:
        return float(abs(oracle-reference))
    return float(abs(mp.mpf(float(reference))/oracle-1)) * (max(1., float(value)) if field == 'A' else 1.)
