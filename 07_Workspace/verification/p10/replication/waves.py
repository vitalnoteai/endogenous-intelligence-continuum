"""Independent addendum E. Surface gravity waves in the linear theory."""
import csv
import gzip
import hashlib
import io
import math
import platform
import time

from mpmath import mp, iv
import numpy as np
import scipy
from scipy.optimize import minimize_scalar

from circuit import inventory, vector
from published import Graph
from replicate import benchmark, GUARD, witnesses
from verify import require

SIZE = 2048
LOW, HIGH = 1e-4, 2*math.pi
mp.dps = 90
iv.dps = 42


def hunt9():
    # Catalogue labels and constants from ricbencar/wave-dispersion-equation, sec. 4.5.
    g = Graph()
    x = g('x')
    den = g.horner(x, .00011, .00039, .00171, .00654, .02174,
                   .0632, .16084, .3555, .6666666667, 1.)
    return g.finish('sqrt', g('+', g('*', x, x), g('/', x, den)))


def pade4():
    # The catalogue's Sec. 7.6 full-precision literals. The expression
    # requires 20 arithmetic operations for P5/Q5's polynomials alone.
    g = Graph()
    x = g('x')
    a = g.horner(x, .00204463718201973, .00866458140843225, .0123471280480147,
                 .147076211695128, -.0889915717930786, .999996682596798)
    b = g.horner(x, .000184273251439305, .00784491418150148, -.0106101311382749,
                 .159493904911975, -.255723982020183, 1.)
    return g.finish('*', g('sqrt', x), g('/', a, b))


def cost(graph):
    info = inventory('A', graph)
    symbols = info['histogram']
    require(info['operations'] <= 23 and info['constants'] <= 12 and
            not symbols.get('exp') and not symbols.get('log') and
            symbols.get('sqrt', 0) <= 1 and symbols.get('/', 0) <= 1,
            'wave cost class violated')
    return info


def random_sample(seed):
    points = []
    for i in range(SIZE):
        raw = hashlib.sha256(seed+i.to_bytes(4,'big')).digest()
        k = int.from_bytes(raw[:7], 'big') >> 4
        u = mp.mpf(2*k+1)/2**53
        points.append(float(mp.power(20000*mp.pi,u)/10000))
    return np.array(points)


def boundary():
    return np.unique(np.r_[[10.**i for i in range(-4,1)], np.nextafter(LOW, 1.),
                           np.arange(1,9)*(math.pi/4), np.nextafter(HIGH, 1.), HIGH])


def inverse_hi(value):
    # For x = y*tanh(y), x^2 <= y^2 <= x^2 + x follows from
    # 2y <= sinh(2y). Also y^2 >= x. Use Newton on y with the
    # exponential representation, then check against the hyperbolic form.
    x = mp.mpf(float(value))
    lo, hi = max(x,mp.sqrt(x)), mp.sqrt(x*x+x)
    y = hi
    for _ in range(96):
        v = mp.expm1(-2*y)
        t = -v/(2+v)
        f = y*t-x
        if abs(f) < mp.mpf('1e-78'):
            require(abs(y*mp.tanh(y)-x) < mp.mpf('1e-76'), 'wave residual')
            return y
        if f < 0:
            lo = y
        else:
            hi = y
        trial = y-f/(t+y*(1-t*t))
        y = trial if lo < trial < hi else (lo+hi)/2
    raise ArithmeticError('independent wave root')


def inverse64(x):
    # Bisection in the squared wavenumber instead of direct Newton iteration.
    a = np.maximum(x, x*x)
    b = x*x+x
    for _ in range(56):
        u = a+(b-a)/2
        y = np.sqrt(u)
        rise = y*np.tanh(y) < x
        a, b = np.where(rise,u,a), np.where(rise,b,u)
    return np.sqrt((a+b)/2)


def enclosure(graph, x):
    values = []
    for op,*args in graph['nodes']:
        if op == 'c':
            y, d = iv.mpf(float(args[0])), iv.mpf(0)
        elif op == 'x':
            y, d = x, iv.mpf(1)
        else:
            a, da = values[args[0]]
            if op == 'sqrt':
                if a.a <= 0:
                    return None
                y = iv.sqrt(a)
                d = da/(2*y)
            else:
                b, db = values[args[1]]
                if op == '+':
                    y,d = a+b, da+db
                elif op == '-':
                    y,d = a-b, da-db
                elif op == '*':
                    y = a**2 if args[0] == args[1] else a*b
                    d = a*db+b*da
                else:
                    if b.a <= 0 <= b.b:
                        return None
                    y,d = a/b, (da*b-a*db)/(b**2)
        values.append((y,d))
    return values[-1]


def interval_check(graph):
    # Use a centered mean-value enclosure near deep water, where the gap
    # y-x is small and naive natural interval evaluation loses precision.
    stack = [(math.nextafter(LOW,0.), math.nextafter(HIGH,8.))]
    boxes = 0
    while stack and boxes < 24000:
        a,b = stack.pop()
        mid = (a+b)/2
        boxes += 1
        segment = iv.mpf([a,b])
        check = enclosure(graph, segment)
        if check is not None:
            y,d = check
            if d.a > 0 and math.isfinite(float(y.b)):
                if (y-segment).a > 0:
                    continue
                x0 = iv.mpf(mid)
                center = enclosure(graph, x0)
                if center is not None and (center[0]-x0+(d-1)*(segment-x0)).a > 0:
                    continue
        if not a < mid < b:
            stack.append((a,b))
            break
        stack.extend([(a,mid),(mid,b)])
    return dict(closed=not stack,boxes=boxes,remaining=len(stack))


def refine(roster, grid, ref):
    added = set()
    for graph in roster.values():
        v = abs(vector(graph,grid)-ref)/ref
        peaks = np.flatnonzero((v[1:-1]>v[:-2]) & (v[1:-1]>v[2:]))+1
        for j in peaks[np.argsort(-v[peaks],kind='stable')[:12]]:
            def objective(x):
                y = vector(graph,np.array([x]))[0]
                return -float(abs(mp.mpf(float(y))/inverse_hi(x)-1))
            result = minimize_scalar(objective,method='bounded',bounds=(grid[j-1],grid[j+1]),
                                      options={'xatol':1e-16,'maxiter':96})
            require(result.success,'peak search failure')
            added.add(float(result.x))
    return np.array(sorted(added))


def maxima(roster, x, ref, dtype):
    results = {}
    for name,graph in roster.items():
        y = vector(graph,x.astype(dtype)).astype('float64')
        require(np.isfinite(y).all() and np.all(y>0), 'nonphysical wave result')
        v = abs(y-ref)
        results[name] = {}
        for label, err in {'relative':v/ref, 'speed':v/y, 'phase_deg':360000*(v/ref)}.items():
            i = int(np.argmax(err))
            results[name][label] = dict(error=float(err[i]), x=float(x[i]),
                                        predicted=float(y[i]), reference=float(ref[i]))
    return results


def archive(roster, fresh, special, hi, lo, added):
    batches = [('draw', fresh), ('boundary', special), ('witness64',sorted(witnesses(hi))),
               ('witness32',sorted(witnesses(lo))), ('refinement',added)]
    x = np.concatenate([points for label,points in batches])
    rowtype = [label for label,points in batches for _ in points]
    y = {name:vector(dag,x) for name,dag in roster.items()}
    z = {name:vector(dag,x.astype('float32')) for name,dag in roster.items()}
    held = {name:0. for name in roster}
    ref = inverse64(x)
    buf = io.StringIO(newline='')
    writer = csv.writer(buf,lineterminator='\n')
    writer.writerow(['case','x_binary64','oracle_64_significant_digits','screened',
                     *['f64_'+k for k in y],'x_binary32',*['f32_'+k for k in z]])
    discrepancy = 0.
    for i,point in enumerate(x):
        true = inverse_hi(point)
        discrepancy = max(discrepancy,float(abs(mp.mpf(float(ref[i]))/true-1)))
        if rowtype[i] == 'draw':
            for key,seq in y.items():
                e = float(abs(mp.mpf(float(seq[i]))/true-1))
                held[key] = max(held[key], e)
        writer.writerow([rowtype[i],float(point),mp.nstr(true,64),float(ref[i]),
                         *[float(seq[i]) for seq in y.values()],float(np.float32(point)),
                         *[float(seq[i]) for seq in z.values()]])
    require(discrepancy <= GUARD,'wave oracle disagreement')
    return gzip.compress(buf.getvalue().encode('ascii'),compresslevel=6,mtime=0), discrepancy, held


def evaluate(run, seed, candidate, controls, timed=True):
    start = time.perf_counter()
    arms = {'candidate':candidate,'Hunt_9':hunt9(),'Catalogue_Pade_4':pade4()}
    arms.update({'prior_'+k:v for k,v in sorted(controls.items())})
    costs = {name:cost(dag) for name,dag in arms.items()}
    box = interval_check(candidate)
    grid = np.unique(np.r_[np.geomspace(LOW,HIGH,65537),np.linspace(LOW,HIGH,131073)])
    sample = random_sample(seed)
    edge = boundary()
    added = refine(arms,grid,inverse64(grid))
    x = np.unique(np.r_[grid,sample,edge,added])
    y = vector(candidate,x)
    separate = np.diff(x)>128*np.spacing(x[:-1])
    x32 = np.unique(x.astype('float32')).astype('float64')
    hi = maxima(arms,x,inverse64(x),'float64')
    lo = maxima(arms,x32,inverse64(x32),'float32')
    paired, delta, held = archive(arms,sample,edge,hi,lo,added)
    best = min((k for k in arms if k!='candidate'), key=lambda k:hi[k]['relative']['error'])
    rival = hi[best]['relative']['error']
    current = hi['candidate']['relative']['error']
    criteria = dict(cap=current+GUARD <= 1e-6, twofold=2*(current+GUARD) <= rival-GUARD,
                    increasing=bool(np.all(np.diff(y)[separate]>0)), above_x=bool(np.all(y>x)))
    record = dict(task=run,inventory=costs,intervals=box,binary64=hi,binary32=lo,
                  random_maxima=held,max_screen_disagreement=delta,
                  coverage_95_simultaneous=(.05/3)**(1/SIZE),
                  cases=dict(mesh=len(grid),draw=SIZE,challenges=len(edge),refined=len(added),
                             combined64=len(x),combined32=len(x32)),
                  strongest=best,conservative_gain=(rival-GUARD)/(current+GUARD),
                  criteria=criteria,numerical_pass=all(criteria.values()))
    if timed:
        record.update(wall_seconds_excluding_benchmark=time.perf_counter()-start,
                      timings=benchmark(arms,grid),versions=dict(python=platform.python_version(),
                      os=platform.platform(),numpy=np.__version__,scipy=scipy.__version__))
    return record, paired
