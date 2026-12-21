"""Control-only feasibility check. Does not draw from any D reserve."""
import numpy as np
from mpmath import mp
from verify import ROOT, digest, signed, require

PIN = 'c8a7e60ebaf1ed24850d45110fea75d2c36e0b721d458ecd03f17e094fbefbbc'


def exploratory():
    # Offset development mesh, separate from the held registration.
    n = 41471
    t = np.exp(np.log(1e-6)+np.log(1e9)*(np.arange(n)+.8175)/n)
    y = 2*t+np.sqrt(2*t)
    for _ in range(8):
        y = y-(y-np.log1p(y)-t)*(1+y)/y

    # Barry et al. as implemented by Raven, LambertN at N=3. Set
    # log(-argument)=-1-t algebraically, preventing exponential underflow.
    s = np.sqrt(2*t)
    z = t+s/(1+s*(1/6.3))
    for _ in range(2):
        z = (1+z)*(t+np.log(1+z))/z-1

    e = abs(z/y-1)
    j = int(e.argmax())
    with mp.workdps(90):
        x = mp.mpf(float(t[j]))
        truth = -1-mp.lambertw(-mp.exp(-1-x), -1)
        require(abs(truth-mp.log1p(truth)-x) < mp.mpf('1e-80'), 'witness residual')
        checked = float(abs(mp.mpf(float(z[j]))/truth-1))
    return {'observations':n, 'screen_max':float(e[j]), 'screen_argmax':float(t[j]),
            'checked_at_peak':checked, 'necessary_minimum_rival_max':3e-12,
            'challenger_operations':18, 'unary_calls':3, 'divisions':3, 'distinct_constants':3,
            'screen_leaves_no_headroom':bool(e[j]<3e-12 and checked<3e-12)}


def confirm(full):
    require(digest((ROOT/'D-registration.json').read_bytes()) == PIN, 'D registration')
    lock = signed('D', 'registration')
    stop = signed('D', 'feasibility')
    require(lock['utc'] < stop['utc'] and stop['nominations']==0, 'D order or nominations')
    require(stop['verdict']=='feasibility_stop' and stop['opened_draws']==0, 'D status')
    if full:
        previous = stop['public_screen']
        current = exploratory()
        require(current['screen_leaves_no_headroom'] and
                abs(current['screen_max']-previous['screen_max']) < 2e-13,
                'D feasibility observations differ')
    print('D feasibility stop  zero nominations and no opened draw', flush=True)


if __name__ == '__main__':
    confirm(True)
