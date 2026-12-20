"""Choose informative simulator controls using only unlabeled instrument requests."""
from contextlib import closing
from itertools import combinations, product
from pathlib import Path

from .. import research
from ..kit.engine import digest, need
from . import control
from .journal import Journal


def quality(values, width):
    """Favor axes with consistent observable changes on a 3-by-3 grid."""
    def differences(rows):
        return [abs(b - a) for row in rows for a, b in zip(row, row[1:])]
    x = differences(values)
    y = differences(list(zip(*values)))
    changes = [sum(gap > 0 for gap in gaps) for gaps in (x, y)]
    distinct = {v for row in values for v in row}
    spread = max(distinct) - min(distinct)
    return [min(changes), sum(changes), round(min(x + y) / (spread or 1), 8), len(distinct), width, spread]


def explore(names, channels, observe):
    """Test two controls at a time. Reuse observations shared by several grids."""
    cache, winner = {}, {}
    intervals = [(0, 1)]
    for i in range(1, 6):
        scale = 2 ** -i
        intervals.extend([(0, scale), (scale, 2 * scale)])
    tested = 0
    for axes in combinations(names, 2):
        control.checkpoint("Comparing how simulator outputs respond to changes")
        fixed = [name for name in names if name not in axes]
        for levels in product((0, 0.5, 1), repeat=len(fixed)):
            base = dict(zip(fixed, levels))
            for low, high in intervals:
                tested += 1
                grid = []
                values = [low, (low + high) / 2, high]
                for a in values:
                    line = []
                    for b in values:
                        point = {**base, axes[0]: a, axes[1]: b}
                        key = tuple(point[name] for name in names)
                        if key not in cache:
                            cache[key] = observe(point)
                        line.append(cache[key])
                    grid.append(line)
                for name in channels:
                    observed = [[round(cell[name], 10) for cell in line] for line in grid]
                    rank = quality(observed, high - low)
                    if name not in winner or rank > winner[name]["rank"]:
                        settings = {**base, **{k: [low, high] for k in axes}}
                        winner[name] = dict(settings=settings, rank=rank, observations=observed)
    return dict(grids=tested, probes=len(cache), measurements_hash=digest(list(cache.items())), choices=winner)


def choose(project, domain, channels):
    instrument = research.dispatch_instrument(domain)
    _, operator, profile = instrument
    controls = [name for name in research.Dispatch.model_fields if name != "domain"]
    need(len(controls) == 5, "Review the pilot budget for the changed instrument.")
    identity = digest([domain, vars(profile), operator["source_sha256"], controls, channels,
                       Path(__file__).read_text(encoding="utf-8"), Path(research.__file__).read_text(encoding="utf-8")])
    with closing(Journal(project)) as s:
        prior = s.db.db.execute("""
            SELECT run FROM episodes JOIN results USING(run)
            WHERE kind='design' AND valid=1 AND json_extract(body,'$.identity')=? ORDER BY seq DESC LIMIT 1
        """, (identity,)).fetchone()
        if prior:
            return s.record(prior[0])[1], True

        def observe(point):
            args = research.Dispatch(domain=domain, **point)
            data = research.measure_dispatch(args, instrument).data
            return {name: data[name] for name in channels}

        s.begin("design", domain=domain, controls=controls, instrument=identity)
        result = explore(controls, channels, observe)
        result.update(target=domain + " simulator controls", state="pilot", identity=identity)
        control.checkpoint("Saving the simulator ranges before testing")
        with s.commit(result):
            pass
        return result, False
