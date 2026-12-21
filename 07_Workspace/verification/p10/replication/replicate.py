"""Numerical P10 replication. Run verify.py for signed replay."""
import csv
import gzip
import io
import platform
import statistics
import time

from mpmath import mp
import mpmath
import numpy as np
import scipy
from scipy.optimize import minimize_scalar

from circuit import inventory, shape, vector
from oracles import (DRAW, challenges, errors, high, mesh, reference_distance,
                     sample, screened)
from published import references

MAIN = {'A': ('relative', 'radius'), 'B': ('relative',), 'C': ('absolute',)}
CAP = {'A': 5e-6, 'B': 1e-4, 'C': 1e-6}
GUARD = 1e-12
ULP = 2.**-20


def fit_peaks(field, roster, grid, reference):
    """Refine the strongest twelve strict local peaks per arm and metric."""
    extra = set()
    for dag in roster.values():
        screen = errors(field, grid, vector(dag, grid), reference)
        for metric in MAIN[field]:
            e = screen[metric]
            peaks = np.where((e[1:-1] > e[:-2]) & (e[1:-1] > e[2:]))[0] + 1
            order = peaks[np.argsort(-e[peaks], kind='stable')[:12]]

            def target(x):
                z = np.array([x], dtype='float64')
                return -float(errors(field, z, vector(dag, z), screened(field, z))[metric][0])

            for j in order:
                result = minimize_scalar(target, bounds=(grid[j-1], grid[j+1]), method='bounded',
                                         options={'xatol': 1e-14, 'maxiter': 96})
                if not result.success:
                    raise ArithmeticError('bounded extremum search did not converge')
                extra.add(float(result.x))
    return np.array(sorted(extra), dtype='float64')


def measurements(field, roster, x, truth, dtype):
    outputs = {}
    maxima = {}
    for key, graph in roster.items():
        outputs[key] = vector(graph, x.astype(dtype)).astype('float64')
        maxima[key] = {}
        for metric, values in errors(field, x, outputs[key], truth).items():
            if not np.isfinite(values).all():
                raise ArithmeticError(f'nonfinite errors for {key}')
            index = int(np.argmax(values))
            maxima[key][metric] = dict(error=float(values[index]), x=float(x[index]),
                                        predicted=float(outputs[key][index]),
                                        reference=float(truth[index]))
    return outputs, maxima


def evaluate_scores(field, root64, root32):
    criteria = {}
    passed = True
    for metric in MAIN[field]:
        rival = min((key for key in root64 if key != 'candidate'),
                    key=lambda k: root64[k][metric]['error'])
        best = root64[rival][metric]['error']
        current = root64['candidate'][metric]['error']
        cap = CAP[field] if metric == MAIN[field][0] else None
        ceiling = (best-GUARD)/2
        ok = (current+GUARD <= ceiling and (cap is None or current+GUARD <= cap))
        passed &= ok
        criteria[metric] = dict(candidate=current, rival=rival, rival_max=best,
                                conservative_gain=(best-GUARD)/(current+GUARD), cap=cap,
                                passes=ok)
    if field == 'C':
        key = min((k for k in root32 if k != 'candidate'), key=lambda k: root32[k]['absolute']['error'])
        best = root32[key]['absolute']['error']
        current = root32['candidate']['absolute']['error']
        ok = current <= best+ULP
        criteria['binary32'] = dict(candidate=current, rival=key, rival_max=best,
                                    raw_regression=current-best, allowance=ULP, passes=ok)
        passed &= ok
    return criteria, passed


def benchmark(roster, grid):
    """Seven timed vector passes per arm after warm-up. Rotate order each round."""
    times = {name: [] for name in roster}
    labels = list(roster)
    for graph in roster.values():
        vector(graph, grid)
    for i in range(7):
        offset = i % len(labels)
        for name in labels[offset:]+labels[:offset]:
            start = time.perf_counter_ns()
            out = vector(roster[name], grid)
            elapsed = time.perf_counter_ns()-start
            times[name].append(elapsed)
            del out
    return {k: dict(elapsed_ns=s, median_ns_per_input=statistics.median(s)/len(grid))
            for k, s in times.items()}


def diagnostics(field, xs, reference, outputs):
    """Context only. These observations cannot change the registered decision."""
    context = {}
    for arm, y in outputs.items():
        if field == 'A':
            mask = (xs >= .15) & (xs <= 8.)
            r = errors(field, xs[mask], y[mask], reference[mask])
            context[arm] = dict(max_relative_in_015_to_8=float(max(r['relative'])),
                                max_radius_in_015_to_8=float(max(r['radius'])))
        elif field == 'B':
            mid = (xs > 0.) & (xs <= .9)
            far = xs > .99
            context[arm] = dict(max_relative_below_09=float(max(abs(y[mid]/reference[mid]-1))),
                                max_relative_above_099=float(max(abs(y[far]/reference[far]-1))))
        else:
            # Exact Phi is strictly in (0,1) on the scored interval. Negative
            # tails can be so small that low absolute error still flips sign.
            low = (xs < 0.) & (y > 0.)
            high = (xs > 0.) & (y > xs)
            context[arm] = dict(positive_negative_tail_outputs=int(np.sum(low)),
                                largest_wrong_positive=float(np.max(y[low], initial=0.)),
                                outputs_above_positive_input=int(np.sum(high)),
                                largest_overshoot=float(np.max(y[high]-xs[high], initial=0.)))
    return context


def witnesses(maxima):
    return {data['x'] for record in maxima.values() for data in record.values()}


def paired_archive(field, randoms, edges, maxima, maxima32, refined, roster):
    """Preserve every independent MP observation, challenges and worst witnesses."""
    display = io.StringIO(newline='')
    writer = csv.writer(display, lineterminator='\n')
    writer.writerow(['case', 'x_binary64', 'oracle_64_significant_digits', 'screened',
                     *[f'f64_{key}' for key in roster], 'x_binary32',
                     *[f'f32_{key}' for key in roster]])
    groups = [('draw', randoms), ('boundary', edges),
              ('witness64', sorted(witnesses(maxima))),
              ('witness32', sorted(witnesses(maxima32))), ('refinement', refined)]
    coordinates = np.concatenate([v for _, v in groups])
    level = [kind for kind, values in groups for _ in values]
    ref = screened(field, coordinates)
    predictions = [vector(expr, coordinates) for expr in roster.values()]
    singles = coordinates.astype('float32')
    valid = (singles < 1 if field == 'B' else np.ones_like(singles, dtype=bool))
    single_predictions = []
    for graph in roster.values():
        arr = np.full(len(singles), np.nan, dtype='float64')
        arr[valid] = vector(graph, singles[valid])
        single_predictions.append(arr)
    deviation = 0.
    cache = {}
    held = {key: {m: [0., None] for m in MAIN[field]} for key in roster}
    for i, entry in enumerate(coordinates):
        x = float(entry)
        if x not in cache:
            cache[x] = high(field, x)
        oracle = cache[x]
        distance = reference_distance(field, x, ref[i], oracle)
        deviation = max(deviation, distance)
        if not np.isfinite(distance) or distance > GUARD:
            raise ArithmeticError(f'oracle disagreement at {x} by {distance}')
        if level[i] == 'draw':
            for name, numbers in zip(roster, predictions):
                prediction = mp.mpf(float(numbers[i]))
                if field == 'C':
                    metrics = {'absolute': abs(prediction-oracle)}
                else:
                    metrics = {'relative': abs(prediction/oracle-1)}
                    if field == 'A':
                        metrics['radius'] = abs(mp.expm1(x*mp.log(oracle/prediction)))
                for m, e in metrics.items():
                    if e > held[name][m][0]:
                        held[name][m] = [float(e), x]
        writer.writerow([level[i], x, mp.nstr(oracle, 64), float(ref[i]),
                         *[float(series[i]) for series in predictions], float(singles[i]),
                         *[(float(series[i]) if valid[i] else '') for series in single_predictions]])
    return (gzip.compress(display.getvalue().encode('ascii'), compresslevel=6, mtime=0),
            {'rows': len(level), 'unique': len(cache), 'max_screen_disagreement': deviation,
             'random_maxima_error_and_x': held})


def build_roster(field, candidate, controls):
    if type(controls) is not dict or not controls:
        raise ValueError('independent fitted controls missing')
    roster = {'candidate': candidate, **references(field)}
    for name, graph in sorted(controls.items()):
        if not name or not name[0].isalpha() and not name[0].isdigit():
            raise ValueError('invalid control identifier')
        roster['prior_'+name] = graph
    return roster


def replicate(run, seed, candidate, controls, timed=True):
    field = run[0]
    roster = build_roster(field, candidate, controls)
    counts = {k: inventory(field, v) for k, v in roster.items()}
    grid = mesh(field)
    sanity = shape(field, candidate, grid)
    start = time.perf_counter()
    randoms = sample(seed, field)
    edges = challenges(field)
    refined = fit_peaks(field, roster, grid, screened(field, grid))
    xs = np.unique(np.r_[grid, randoms, edges, refined])
    if field == 'C':
        xs = np.unique(np.r_[xs, -xs])
    xs32 = np.unique(xs.astype('float32')).astype('float64')
    if field == 'B':
        xs32 = xs32[xs32 < 1.]
    ref64 = screened(field, xs)
    ref32 = screened(field, xs32)
    pred64, maxima = measurements(field, roster, xs, ref64, 'float64')
    pred32, maxima32 = measurements(field, roster, xs32, ref32, 'float32')
    archive, oracle = paired_archive(field, randoms, edges, maxima, maxima32, refined, roster)
    criteria, passed = evaluate_scores(field, maxima, maxima32)
    record = dict(task=run, inventory=counts, shape=sanity, binary64=maxima,
                  binary32=maxima32, criteria=criteria, high_precision=oracle,
                  context64=diagnostics(field, xs, ref64, pred64),
                  context32=diagnostics(field, xs32, ref32, pred32),
                  cases=dict(mesh=len(grid), draw=DRAW, challenges=len(edges),
                             refined=len(refined), combined64=len(xs), combined32=len(xs32)),
                  coverage_95_simultaneous=(.05/12)**(1/DRAW),
                  numerical_pass=bool(passed and sanity['sample_pass']),
                  independent_interval_check=sanity['intervals']['closed'])
    if timed:
        record.update(wall_seconds_excluding_benchmark=time.perf_counter()-start,
                      versions=dict(python=platform.python_version(), os=platform.platform(),
                                    mpmath=mpmath.__version__, numpy=np.__version__,
                                    scipy=scipy.__version__),
                      timings=benchmark(roster, grid))
    return record, archive
