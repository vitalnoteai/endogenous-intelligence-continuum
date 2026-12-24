"""Working out a world that nobody has explained, by acting in it.

A world shows a picture made of cells and takes actions. It does not say what the actions do, what the things in the picture
are, or what counts as success. EIC finds that out the way a person does who is handed a strange machine: it tries each
control once and watches what follows, tells apart what it moves, what stands in the way and what merely ticks along, and
from then on predicts what an action will do before it takes it. A prediction that fails is the most useful thing that can
happen, because it shows where the model of the world is wrong, and the model is mended there.

What to try next is decided by what it could teach and what it costs to get there. Things of a kind nobody has touched yet
come first, things that never did anything come last, and whatever led to success before is tried again as soon as it can be
reached. The way there is found in the mind first: EIC combines where it can walk with what each control is known to change,
such as a bridge that turns when a button is pressed, and plans through both. Nothing in here knows any particular world.

What it finds out about trying things is kept beyond the world in which it was found. How often a press on something small
and rare led to something new, or to success, is counted over all worlds, and where the next one begins, these counts say
what to try first. For a world that is met again, the shortest way EIC knows through each stage is kept and gone at once.
"""
import json
import subprocess
import sys
import urllib.request
from collections import Counter
from heapq import heappop, heappush
from itertools import count
from pathlib import Path
from threading import Thread
from time import monotonic

import numpy as np
from scipy.ndimage import find_objects, label

BROAD = 300                         # cells from which on a thing counts as ground or wall, known by its colour and not by its shape
DOUBT = 6.0                         # steps a detour may cost to avoid ground that has never been trodden
EDGE = 4                            # a gauge near the edge of the picture is at most this many cells thick
AROUND = np.ones((3, 3), int)
VOID = -1                           # what is left out of account
PRIZE = 25.0                        # how much a success is worth beside something new
TRUST = 6.0                         # how many tries the first guess about a sort of try is worth
ONE = 12.0                          # tries that one world counts for at most, so that no single world teaches too much


def picture(pictures):
    """The last of the pictures that an action led to: things have come to rest in it."""
    return np.asarray(pictures[-1]).astype(np.int16)


class Thing:
    """What hangs together in one colour."""
    __slots__ = ("colour", "top", "left", "mask", "size", "kind")

    def __init__(self, colour, top, left, mask):
        self.colour, self.top, self.left, self.mask, self.size = int(colour), top, left, mask, int(mask.sum())
        self.kind = (self.colour, "ground") if self.size > BROAD else (self.colour, mask.shape, mask.tobytes())

    @property
    def place(self):
        return self.top, self.left

    def spot(self):
        """A cell of its own, as near to its middle as there is one."""
        ys, xs = np.nonzero(self.mask)
        i = np.argmin((ys - (self.mask.shape[0] - 1) / 2) ** 2 + (xs - (self.mask.shape[1] - 1) / 2) ** 2)
        return int(self.top + ys[i]), int(self.left + xs[i])


def sort_of(way, thing, many):
    """A try in terms that hold in any world: what is done, and how big, how rare and how solid the thing is that it is done to."""
    size = sum(thing.size > n for n in (2, 16, 64, BROAD))
    return f"{way if isinstance(way, str) else 'control'}|size {size}|{'only one' if many == 1 else 'a few' if many <= 4 else 'many'}|{'solid' if thing.size >= 0.8 * thing.mask.size else 'open'}"


def merged(past, here):
    """What is known from all worlds so far, with one more. Each world counts for no more than a few tries of a sort."""
    out = {k: list(v) for k, v in (past or {}).items()}
    for sort, row in here.items():
        share, held = min(1.0, ONE / row[0]), out.setdefault(sort, [0.0] * 5)
        out[sort] = [round(a + share * b, 3) for a, b in zip(held, row)]
    return out


def things(grid):
    """([things], number of the thing each cell belongs to)."""
    out, owner = [], np.zeros(grid.shape, int)
    for colour in np.unique(grid):
        marks, _ = label(grid == colour)
        for i, where in enumerate(find_objects(marks), 1):
            mask = marks[where] == i
            owner[where][mask] = len(out)
            out.append(Thing(colour, where[0].start, where[1].start, mask))
    return out, owner


class Scene:
    """The world as it stands, apart from what EIC controls in it, with what has been tried in it and what is known to change it."""

    def __init__(self, grid, size=None):
        self.grid, self.size = grid, size               # size: the frame of what EIC moves in it, which grows by what it carries or pushes
        self.things, self.owner = things(grid)
        self.many = Counter(t.kind for t in self.things)
        self.tried, self.turns = set(), {}             # deeds done here; what a press turns this scene into, wherever EIC stands
        self.seen = {}                                  # (place of EIC, action, cell) -> what really came of it: (scene, place), None if it was the end
        self.low = self.stamp = self.near = None        # where EIC can walk, how much that takes into account, and how promising the scene looks
        self.whole = wholes(grid, self.things)


def wholes(grid, found):
    """What hangs together whatever its colours, apart from the ground: {(place, size): its cells}."""
    ground = {t.colour for t in found if t.size > BROAD} | {VOID}
    marks, _ = label(~np.isin(grid, list(ground)))
    out = {}
    for where in find_objects(marks):
        h, w = where[0].stop - where[0].start, where[1].stop - where[1].start
        if 3 <= h <= 24 and 3 <= w <= 24 and len(out) < 40:
            out[(where[0].start, where[1].start), (h, w)] = grid[where]
    return out


def likeness(scene, start):
    """How far the parts of a scene that have changed since the start look like parts of the same size that have not: a sample may show what to make. From 0 to 1."""
    fixed = [(at, size, cells) for (at, size), cells in scene.whole.items() if (at, size) in start.whole and np.array_equal(cells, start.whole[at, size])]
    best = 0.0
    for (at, size), cells in scene.whole.items():
        if (at, size) in start.whole and not np.array_equal(cells, start.whole[at, size]) and len(np.unique(cells)) > 0:
            for _, other, sample in fixed:
                if other == size:
                    best = max(best, float((cells == sample).mean()) - float((start.whole[at, size] == sample).mean()))
    return best


class Record:
    """What became of every try of one sort."""
    __slots__ = ("n", "did", "new", "won", "died")

    def __init__(self):
        self.n = self.did = self.new = self.won = self.died = 0

    def add(self, did, new, won, died):
        self.n, self.did, self.new, self.won, self.died = self.n + 1, self.did + bool(did), self.new + bool(new), self.won + bool(won), self.died + bool(died)

    def rate(self, before=0.5, weight=2.0):
        """How often it does something, and above all something new, starting from what was expected before."""
        return (0.3 * self.did + 0.7 * self.new + weight * before) / (self.n + weight)


class Body:
    """What EIC moves: how much of which colour it is made of, the frame it fits in, and where it stands."""

    def __init__(self, colours, size, at):
        self.colours, self.size, self.at, self.lost = colours, size, at, 0

    def match(self, grid):
        """For every place its frame could take: the share of it that is found there."""
        h, w = self.size
        total = np.zeros((grid.shape[0] - h + 1, grid.shape[1] - w + 1))
        for c, n in self.colours.items():
            s = np.zeros((grid.shape[0] + 1, grid.shape[1] + 1))
            s[1:, 1:] = (grid == c).cumsum(0).cumsum(1)
            total += np.minimum(s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w], n)
        return total / sum(self.colours.values())

    def find(self, grid, likely=()):
        """Where it stands in a picture: at a likely place if it fits there, else at the nearest place where it fits."""
        m = self.match(grid)
        best = m.max()
        if best < 0.88:
            return None
        for y, x in likely:
            if 0 <= y < m.shape[0] and 0 <= x < m.shape[1] and m[y, x] >= best - 1e-9:
                return y, x
        ys, xs = np.nonzero(m >= best - 1e-9)
        i = np.argmin(abs(ys - self.at[0]) + abs(xs - self.at[1]))
        return int(ys[i]), int(xs[i])

    def cover(self, at, shape):
        out = np.zeros(shape, bool)
        out[at[0]:at[0] + self.size[0], at[1]:at[1] + self.size[1]] = True
        return out


class Explorer:
    """Acts in one world until it is mastered or the number of actions allowed is used up.

    world.act(action, place) and world.again() return (pictures, stages done, over, won, actions open now); place is (row, column) or None.
    """

    def __init__(self, world, most=2000, tell=lambda text: None, past=None, until=None, routes=None):
        self.world, self.most, self.tell, self.past_worlds, self.until = world, most, tell, past or {}, until
        self.routes = {int(k): [(a, tuple(p) if p else None) for a, p in v] for k, v in (routes or {}).items()}      # the shortest known way through each stage, as actions
        self.sorts, self.won_by = {}, []                           # what tries of each general sort did here: [tries, did something, something new, success, end]; what finished each stage
        self.taken = self.stage = self.life = 0
        self.records, self.trodden, self.walked = {}, {}, []       # what tries of each sort did; how often each kind of ground let EIC pass or stopped it
        self.body, self.alone, self.shifts, self.floor, self.past = None, None, {}, None, []       # alone: what EIC moves without what it carries at the moment
        self.bands, self.watched = {}, 0
        self.fresh()

    def fresh(self):
        """A new stage, or a new way of seeing it: the map starts empty, what is known about kinds of things stays."""
        self.scenes, self.near = {}, None

    # ---- acting and watching

    def take(self, action, place=None):
        """One action, and what it changed."""
        before, (here, was) = self.grid, self.now()
        body, scenes = self.body, self.scenes
        pictures, done, over, won, self.open = self.world.act(action, place)
        self.taken, self.life = self.taken + 1, self.life + 1
        self.gone.append((action, place))
        self.grid = picture(pictures) if len(pictures) else before
        self.progressed, self.over, self.won = done > self.stage, over, won
        if self.progressed or over:
            scenes[here].seen[was, action, place] = None
            return {"moved": None, "did": self.progressed, "new": self.progressed}
        changed = (self.grid != before) & ~self.clock
        moved = self.follow(before, action if place is None else None, changed)
        if self.body:
            changed &= ~self.body.cover(self.body.at, changed.shape)
            if was:
                changed &= ~self.body.cover(was, changed.shape)
        self.ticking(before, changed)
        changed &= ~self.clock
        many, new = len(self.scenes), False
        if (self.body is None) != (body is None):                   # it has only now learnt what it controls, or lost sight of it
            self.fresh()
        elif self.scenes is scenes:
            to = self.now()
            new = len(self.scenes) > many
            scenes[here].seen[was, action, place] = to
            if place is not None and to[1] == was:
                scenes[here].turns[action, place] = to[0]
        return {"moved": moved, "did": bool(changed.any()), "new": new}

    def plain(self):
        return [a for a in self.open if a != 6]

    def follow(self, before, action, changed):
        """Where is what EIC controls now? By how much did it move?"""
        if self.body is None:
            if action is not None and changed.any():
                self.past.append((np.where(self.clock, VOID, before), action, np.where(self.clock, VOID, self.grid)))
                return self.recognise(before)
            return None
        old = self.body.at
        step = self.shifts.get(action)
        now = self.body.find(self.grid, ([(old[0] + step[0], old[1] + step[1])] if step else []) + [old])
        if now is None and self.alone:                          # what it carried has stayed behind
            self.body, self.alone = self.alone, None
            now = self.body.find(self.grid, [(self.body.at[0] + step[0], self.body.at[1] + step[1])] if step else [])
            if now is not None:
                self.body.at = now
                self.ground()
                return None
        if now is None:
            self.body.lost += 1
            if self.body.lost > 3:
                self.body, self.alone, self.past, self.shifts = None, None, [], {}
            return None
        self.body.lost = 0
        if now == old:
            self.uncover()
            return None
        by = now[0] - old[0], now[1] - old[1]
        if action is not None and by != step and (step is None or self.doubted.get(action) == by):
            self.shifts[action] = by
        self.doubted = {action: by} if by != step else {}
        self.body.at = now
        if self.alone:
            self.alone.at = self.alone.at[0] + by[0], self.alone.at[1] + by[1]
        gone = self.body.cover(now, before.shape) & ~self.body.cover(old, before.shape)
        self.floor[gone] = before[gone]                       # it stands on what was to be seen there before
        self.uncover()
        if not self.alone:
            self.load(before, old, by)
        return by

    def load(self, before, old, by):
        """What moves along with EIC belongs to it as long as it does so, whether it is carried or pushed."""
        body, now = self.body, self.body.at
        was, new = things(np.where(body.cover(old, before.shape) | self.clock, VOID, before))[0], things(np.where(body.cover(now, before.shape) | self.clock, VOID, self.grid))[0]
        there, here = {(t.kind, t.place) for t in was}, {(t.kind, t.place) for t in new}
        along = [t for t in was if t.size <= BROAD and t.colour != VOID and (t.kind, t.place) not in here
                 and (t.kind, (t.top + by[0], t.left + by[1])) in here and (t.kind, (t.top + by[0], t.left + by[1])) not in there]
        if not along:
            return
        top, left = min(old[0], *(t.top for t in along)), min(old[1], *(t.left for t in along))
        size = max(old[0] + body.size[0], *(t.top + t.mask.shape[0] for t in along)) - top, max(old[1] + body.size[1], *(t.left + t.mask.shape[1] for t in along)) - left
        if size[0] * size[1] > BROAD:
            return
        colours = Counter(body.colours)
        for t in along:
            colours[t.colour] += t.size
        self.alone, self.body = body, Body(colours, size, (top + by[0], left + by[1]))
        self.ground()

    def recognise(self, before):
        """Find what moves as a whole when a control is used."""
        best = (0,)
        for b, action, g in self.past[-8:]:
            old, new = things(b)[0], things(g)[0]
            there, here = {(t.kind, t.place) for t in old}, {(t.kind, t.place) for t in new}
            gone = [t for t in old if (t.kind, t.place) not in here and t.size <= BROAD and t.colour != VOID]
            come = {}
            for t in new:
                if (t.kind, t.place) not in there and t.size <= BROAD:
                    come.setdefault(t.kind, []).append(t.place)
            votes = Counter()
            for t in gone:
                for y, x in come.get(t.kind, ()):
                    votes[(y - t.top, x - t.left)] += t.size
            for by, n in votes.items():
                if n > best[0] and 0 < abs(by[0]) + abs(by[1]) <= 24:
                    best = (n, by, [t for t in gone if (t.top + by[0], t.left + by[1]) in come.get(t.kind, ())])
        if best[0] < 4:
            return None
        parts, colours = best[2], Counter()
        for t in parts:
            colours[t.colour] += t.size
        top, left = min(t.top for t in parts), min(t.left for t in parts)
        size = max(t.top + t.mask.shape[0] for t in parts) - top, max(t.left + t.mask.shape[1] for t in parts) - left
        if size[0] * size[1] > BROAD:
            return None
        self.body = Body(colours, size, (top, left))
        self.shifts, self.doubted, moved = {}, {}, None
        for b, action, g in self.past[-8:]:
            p = self.body.find(b)
            if p is None:
                continue
            self.body.at = p
            q = self.body.find(g, [p])
            if q is not None and q != p:
                self.shifts.setdefault(action, (q[0] - p[0], q[1] - p[1]))
                moved = self.shifts[action]
        now = self.body.find(self.grid)
        if now is None or not self.shifts:
            self.body, self.shifts = None, {}
            return None
        self.body.at, self.past = now, []
        self.ground(before)
        return moved

    def ground(self, before=None):
        """What lies beneath, as far as it can be told: what was seen there before, else what surrounds the place."""
        here, self.floor = self.body.cover(self.body.at, self.grid.shape), self.grid.copy()
        ring = self.body.cover(self.body.at, self.grid.shape)
        ring[1:] |= here[:-1]
        ring[:-1] |= here[1:]
        ring[:, 1:] |= here[:, :-1]
        ring[:, :-1] |= here[:, 1:]
        around = Counter(self.grid[ring & ~here].tolist()).most_common(1)
        self.floor[here] = around[0][0] if around else self.grid[self.body.at]
        if before is not None:
            seen = here & ~np.isin(before, list(self.body.colours))
            self.floor[seen] = before[seen]

    def uncover(self):
        """Whatever is seen where EIC does not stand is what is there."""
        free = ~self.body.cover(self.body.at, self.grid.shape)
        self.floor[free] = self.grid[free]

    def ticking(self, before, rest):
        """Gauges that change with every step only count time. They are left out of account."""
        self.watched += 1
        marks, _ = label(rest, AROUND)
        for where in find_objects(marks):
            for axis, name in ((0, "row"), (1, "column")):
                a, b = where[axis].start, where[axis].stop
                if b - a > EDGE or where[1 - axis].stop - where[1 - axis].start > 16:
                    continue
                line = (slice(a, b), slice(None)) if axis == 0 else (slice(None), slice(a, b))
                colours = set(np.unique(self.grid[line]).tolist()) | set(np.unique(before[line]).tolist())
                seen = self.bands.setdefault((name, a, b), {"n": 0, "since": self.watched, "along": [], "colours": set()})
                seen["n"] += 1
                seen["along"].append(where[1 - axis].start)
                seen["colours"] |= set(np.unique(self.grid[where]).tolist()) | set(np.unique(before[where]).tolist())
                shown, steps = self.grid[line] if axis == 0 else self.grid[line].T, np.diff(seen["along"][-6:])
                rim = (a < EDGE or b > rest.shape[axis] - EDGE) and len(colours) <= 3 and int((shown[:, 1:] != shown[:, :-1]).sum(1).max()) <= 4      # a bar along the edge
                often = seen["n"] >= 5 and seen["n"] >= 0.6 * (self.watched - seen["since"] + 1) and ((steps >= 0).all() or (steps <= 0).all()) and len(set(seen["along"][-6:])) >= 3      # it goes one way only
                if rim or often:
                    strip = np.zeros(rest.shape, bool)
                    strip[line] = True
                    strip &= np.isin(self.grid, list(seen["colours"])) | rest
                    if (strip & ~self.clock).any():
                        self.clock |= strip
                        self.fresh()
                        self.tell("There is a gauge that only counts time.")

    # ---- what the world looks like now

    def now(self):
        """(name of the scene, where EIC stands in it)."""
        grid = self.grid
        if self.body:
            grid = np.where(self.body.cover(self.body.at, grid.shape), self.floor, grid)
        grid = np.where(self.clock, VOID, grid).astype(np.int8)
        name = grid.tobytes()
        if name not in self.scenes:
            self.scenes[name] = Scene(grid, self.body and self.body.size)
        return name, self.body.at if self.body else None

    def begin(self, answer):
        """A stage begins, or begins again."""
        pictures, _, self.over, self.won, self.open = answer
        if len(pictures):
            self.grid = picture(pictures)
        self.life, self.near, self.gone = 0, None, []            # gone: every action since the stage began
        if self.alone:
            self.body, self.alone = self.alone, None
        if self.body:
            at = self.body.find(self.grid)
            if at is None:
                self.body, self.shifts, self.past = None, {}, []
            else:
                self.body.at = at
                self.ground()
        self.start = self.now()

    # ---- finding a way

    def passable(self, scene):
        """For every place EIC could take in a scene: how likely the ground there lets it pass, judged by ground of that kind it has met."""
        if scene.stamp != len(self.walked):
            met = [self.trodden.get(t.kind, (0, 0)) for t in scene.things]
            ease = np.array([(1.0 + passed) / (1.6 + passed + 4.0 * stopped) for passed, stopped in met])[scene.owner]
            h, w = scene.size
            scene.low = np.lib.stride_tricks.sliding_window_view(ease, (h, w)).min((2, 3))
            fresh = np.array([t.colour != VOID and not (t.size > BROAD and t.kind in self.trodden) and ("touch", t.kind, t.place) not in scene.tried for t in scene.things])[scene.owner]
            scene.new = np.lib.stride_tricks.sliding_window_view(fresh, (h, w)).any((2, 3))
            scene.stamp = len(self.walked)
        return scene.low, scene.new

    def plan(self):
        """The best thing to try and the way there: [(action, cell)], then (sort of try, kind, place). Searched in the mind, over scenes and places in them."""
        here, order, valued = self.now(), count(), {}
        cost, back, queue, met = {here: 0.0}, {here: None}, [(0.0, next(order), here)], set()
        if self.life and self.start != here and self.start[0] in self.scenes:
            cost[self.start], back[self.start] = 1.0, (here, "again")
            heappush(queue, (1.0, next(order), self.start))
        best, value, top = None, 0.0, (6.0 if any(r.won for r in self.records.values()) else 1.4) * max([x.near for x in self.scenes.values() if x.near], default=1.0)
        steps = [(a, v) for a, v in self.shifts.items() if a in self.open] if self.body else []
        while queue:
            c, _, node = heappop(queue)
            if c > cost[node]:
                continue
            if top / (c + 2.0) <= value or len(cost) > 6000:
                break
            name, at = node
            scene = self.scenes[name]
            if scene.near is None:
                scene.near = 1.0 + 3.0 * max(-0.25, likeness(scene, self.scenes[self.start[0]])) if self.start[0] in self.scenes else 1.0
            near = scene.near
            if name not in met:
                met.add(name)
                for worth, t in self.presses(scene, valued):
                    worth *= near
                    if worth / (c + 2.0) > value:
                        value, best = worth / (c + 2.0), (node, t, ("press", t.kind, t.place))
            for a in self.plain():
                if a not in self.shifts and a != 7:
                    beside = self.near if node == here and self.body else None      # what it does may depend on what EIC stands next to
                    way = (a, *(beside or (None, None)))
                    if way not in scene.tried and (node == here or not self.body) and near * self.worth(*way[:2]) / (c + 2.0) > value:
                        value, best = near * self.worth(*way[:2]) / (c + 2.0), (node, (a, None), way)
            reach = {}
            for (press, cell), to in scene.turns.items():
                reach[press, cell] = (to, at), 1.0
            if at is not None:
                low, new = self.passable(scene)
                for a, (dy, dx) in steps:
                    y, x = at[0] + dy, at[1] + dx
                    if not (0 <= y < low.shape[0] and 0 <= x < low.shape[1]):
                        continue
                    if new[y, x]:
                        for number in np.unique(scene.owner[y:y + scene.size[0], x:x + scene.size[1]]).tolist():
                            t = scene.things[number]
                            way = ("touch", t.kind, t.place)
                            if t.colour == VOID or t.size > BROAD and t.kind in self.trodden or way in scene.tried:
                                continue
                            worth = max([self.worth("touch", t.kind, t, scene.many), *(0.8 * self.worth(b, t.kind) for b in self.plain() if b not in self.shifts and b != 7 and (b, t.kind) in self.records)])
                            if near * worth / (c + 2.0) > value:
                                value, best = near * worth / (c + 2.0), (node, (a, None), way)
                    if low[y, x] >= 0.25:
                        reach[a, None] = (name, (y, x)), 1.0 + DOUBT * max(0.0, 0.6 - float(low[y, x]))
            for (was, a, cell), to in scene.seen.items() if len(scene.seen) < 200 or at is None else ():
                if was == at:
                    if to is None:
                        reach.pop((a, cell), None)
                    elif to != node:
                        reach[a, cell] = to, 1.0
            for deed, (to, price) in reach.items():
                if to[0] in self.scenes and c + price < cost.get(to, 1e9):
                    cost[to], back[to] = c + price, (node, deed)
                    heappush(queue, (c + price, next(order), to))
        if best is None:
            return None
        node, deed, way = best
        if isinstance(deed, Thing):
            deed = 6, deed.spot()
        path = [(node, deed)]
        while back[node]:
            node, deed = back[node]
            path.append((node, deed))
        return path[::-1], way, best[0][0]

    def presses(self, scene, valued):
        """What could be pressed in a scene and has not been, with its worth. Things that look the same are valued once."""
        if 6 in self.open:
            for t in scene.things:
                if t.colour != VOID and ("press", t.kind, t.place) not in scene.tried:
                    alike = t.kind, t.size, scene.many[t.kind]
                    if alike not in valued:
                        valued[alike] = self.worth("press", t.kind, t, scene.many) * self.standing_out(t, scene.many)
                    yield valued[alike], t

    # ---- what could be tried, and what it is worth

    def record(self, *sort):
        return self.records.setdefault(sort, Record())

    def expected(self, way, thing, many):
        """What a try of this sort has brought in other worlds, beside what one would guess: 1 if just as much, more if more."""
        n, _, new, won, _ = self.past_worlds.get(sort_of(way, thing, many), (0, 0, 0, 0, 0))
        n_all, _, new_all, won_all, _ = [sum(col) for col in zip(*self.past_worlds.values())] if self.past_worlds else (0, 0, 0, 0, 0)
        if not n_all:
            return 1.0
        usual = (new_all + PRIZE * won_all + 1.0) / (n_all + 1.0)
        return ((new + PRIZE * won + TRUST * usual) / (n + TRUST)) / usual

    def worth(self, way, kind, thing=None, many=None):
        """What a try could bring: much if its like has led to success, much if nobody knows, little if it never did anything."""
        value = self.known_worth(way, kind)
        if thing is not None and self.past_worlds and not self.record(way, kind).won:
            value *= min(4.0, max(0.25, self.expected(way, thing, many[thing.kind]))) ** (2.0 / (2.0 + self.record(way, kind).n))       # what other worlds taught counts most where this one has not spoken yet
        return value

    def known_worth(self, way, kind):
        r = self.record(way, kind)
        if r.won:
            return 6.0 * (r.won + 1.0) / (r.won + 1.0 + 0.1 * (r.n - r.won))
        general = self.record(way).rate(0.6, 4.0)
        colour = self.record(way, kind[0] if kind else None).rate(general, 2.0)
        if r.died and r.died >= r.did:
            return 0.02
        least = 0.35 if isinstance(way, int) else 0.0               # there are few controls, and what they do depends on where they are used
        return max(least, 1.3 * colour if not r.n else r.rate(colour, 1.0)) / (1.0 + 0.15 * r.n) ** 0.5

    def standing_out(self, t, many):
        """What is small, compact and rare catches the eye."""
        if t.size > self.grid.size / 8:
            return 0.15
        return (0.5 if t.size > BROAD else 1.0) * (0.6 if t.size < 3 else 1.0) / (1.0 + 0.1 * (many[t.kind] - 1) ** 0.5)

    # ---- learning from what happened

    def tread(self, scene, at, passed):
        """Ground that let EIC pass is likely to do so again, and what stopped it is likely to stop it again."""
        kinds = {scene.things[n].kind for n in np.unique(scene.owner[at[0]:at[0] + scene.size[0], at[1]:at[1] + scene.size[1]]).tolist()}
        if not passed:                          # of several kinds underfoot, the one never trodden is the likeliest to blame
            kinds = {k for k in kinds if not self.trodden.get(k, (0, 0))[0]} or kinds
        for k in kinds:
            p, s = self.trodden.get(k, (0, 0))
            self.trodden[k] = (p + 1, s) if passed else (p, s + 1)
            if not passed or p < 2:                 # this may change which ways are open
                self.walked.append(k)

    # ---- the course of things

    def run(self):
        """Returns what was reached."""
        self.clock = None
        answer = self.world.again()
        self.stage, self.clock = answer[1], np.zeros(np.asarray(answer[0][-1]).shape, bool)
        self.begin(answer)
        self.retrace()
        for a in [a for a in self.plain() if a != 7]:               # each control once, to see what it does
            if not self.enough() and a in self.open:
                self.step(a, None, a, None)
        while not self.enough():
            self.turn()
        return {"stages": self.stage, "won": bool(self.won), "actions": self.taken}

    def enough(self):
        return self.won or self.taken >= self.most or self.until is not None and monotonic() > self.until

    def retrace(self):
        """Go through stages the way that worked before, for as long as it works."""
        while not self.enough() and (route := self.routes.get(self.stage)):
            stage = self.stage
            for action, place in route:
                self.step(action, place)
                if self.stage != stage or self.enough() or not self.life:
                    break
            if self.stage == stage:                 # the world has changed, so this way is no longer one
                del self.routes[stage]
                if self.life and not self.enough():
                    self.begin(self.world.again())
                    self.taken += 1

    def route(self, goal, last):
        """The shortest way from the start of this stage to a place in it, over what has really been seen to happen, then the last action. Else the way that was gone."""
        if self.start[0] not in self.scenes:
            return self.gone[:]
        back, queue = {self.start: None}, [self.start]
        for node in queue:
            if node == goal:
                break
            for (at, action, cell), to in self.scenes[node[0]].seen.items():
                if at == node[1] and to and to[0] in self.scenes and to not in back:
                    back[to] = node, (action, cell)
                    queue.append(to)
        if goal not in back:
            return self.gone[:]
        out, node = [last], goal
        while back[node]:
            node, deed = back[node]
            out.append(deed)
        return out[::-1]

    def step(self, action, place, way=None, kind=None, sort=None):
        """Take one action, learn from it, and start again where that is needed. Returns what was seen, None if a stage began."""
        at = self.now()
        seen = self.take(action, place)
        if sort is not None:
            row = self.sorts.setdefault(sort, [0, 0, 0, 0, 0])
            for i, hit in enumerate((True, seen["did"], seen["new"], self.progressed, self.over and not self.won)):
                row[i] += bool(hit)
        if way is not None:
            for sort in ((way,), (way, kind[0] if kind else None), (way, kind)):
                self.record(*sort).add(seen["did"], seen["new"], self.progressed, self.over and not self.won)
        if self.progressed:
            self.tell(f"Stage {self.stage + 1} done after {self.taken} actions, by {way} {kind[0] if kind else ''}")
            self.won_by.append({"stage": self.stage + 1, "actions": self.taken, "by": way, "colour": kind[0] if kind else None})
            self.routes[self.stage] = self.route(at, (action, place))
            self.stage += 1
            self.fresh()
            if not self.won:
                self.begin((self.grid[None], self.stage, False, False, self.open))
            return None
        if self.over:
            self.begin(self.world.again())
            self.taken += 1
            return None
        return seen

    def turn(self):
        """Weigh what could be tried, here or anywhere EIC knows how to get to, and try the best of it."""
        plan = self.plan()
        if plan is None:
            return self.shake()
        path, way, name = plan
        self.scenes[name].tried.add(way)
        aimed = next((t for t in self.scenes[name].things if t.kind == way[1] and t.place == way[2]), None) if len(way) == 3 and way[1] else None
        sort = sort_of(way[0], aimed, self.scenes[name].many[aimed.kind]) if aimed else None
        self.scenes[name].stamp = None
        frame = None
        for i, (node, deed) in enumerate(path):
            if self.enough() or self.now() != node:                 # things went differently from what was foreseen
                return None
            if deed == "again":
                self.begin(self.world.again())
                self.taken += 1
                continue
            last = i == len(path) - 1
            scene, at = self.scenes[node[0]], node[1]
            step, frame = self.shifts.get(deed[0]) if deed[1] is None and self.body else None, scene.size
            seen = self.step(*deed, *((*way[:2], sort) if last else ()))
            if seen is None:
                return None
            if step and self.body and at is not None and frame == self.body.size:
                aim = at[0] + step[0], at[1] + step[1]
                if 0 <= aim[0] <= scene.owner.shape[0] - frame[0] and 0 <= aim[1] <= scene.owner.shape[1] - frame[1]:
                    self.tread(scene, aim, self.body.at == aim)
            if last and way[0] in ("touch", "press"):
                self.near = way[1:] if not self.body or frame == self.body.size else None      # what it now carries is no longer beside it
        return None

    def shake(self):
        """Nothing is left untried. What did something before may do something else after something else."""
        live = {(k[0], k[1]) for k, r in self.records.items() if len(k) == 2 and r.did}
        for scene in self.scenes.values():
            scene.tried = {t for t in scene.tried if (t[0], t[1]) not in live}
            scene.stamp = None
        if self.life:
            self.begin(self.world.again())
            self.taken += 1
        if self.plan() is None:
            self.fresh()
            self.start = self.now()

    # ---- what it has come to know, for people

    def account(self):
        """What EIC worked out about this world, in words."""
        way = lambda by: " and ".join(f"{plus if n > 0 else minus} by {abs(n)}" for n, plus, minus in ((by[0], "down", "up"), (by[1], "right", "left")) if n)
        out = [f"Control {a} moves what I steer {way(by)}." for a, by in sorted(self.shifts.items())]
        if self.body:
            out.append(f"What I steer is {self.body.size[0]} by {self.body.size[1]} cells in the colours {', '.join(map(str, sorted(self.body.colours)))}.")
        stops = sorted({k[0] for k, (passed, stopped) in self.trodden.items() if stopped > passed})
        out += [f"Things of these colours stop me: {', '.join(map(str, stops))}."] if stops else []
        live = Counter({(k[0], k[1]): r.new for k, r in self.records.items() if len(k) == 2 and isinstance(k[0], str) and r.new})
        out += [f"{'Pressing' if w == 'press' else 'Touching'} things of colour {c} changed something {n} times." for (w, c), n in live.most_common(5)]
        for x in self.won_by:
            by = {"press": "pressing", "touch": "touching"}.get(x["by"]) or (f"using control {x['by']}" if x["by"] is not None else "a step on the way")
            out.append(f"Stage {x['stage']} was done after {x['actions']} actions, by {by}{f' something of colour {x['colour']}' if x['colour'] is not None else ''}.")
        return out


class Far:
    """A world at an address: POST /again and POST /act, both answered with pictures, stages done, over, won and the actions open now."""

    def __init__(self, address):
        self.address = address.rstrip("/")

    def call(self, what, body):
        ask = urllib.request.Request(f"{self.address}/{what}", json.dumps(body).encode(), {"Content-Type": "application/json", "User-Agent": "world-explorer"})
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(ask, timeout=60) as reply:
            got = json.loads(reply.read(20_000_000))
        return got["pictures"], int(got["stages done"]), bool(got["over"]), bool(got["won"]), [int(a) for a in got["actions"]]

    def act(self, action, place=None):
        return self.call("act", {"action": int(action), "place": None if place is None else [int(place[0]), int(place[1])]})

    def again(self):
        return self.call("again", {})


def main():
    """One world, explored in a process of its own. The task comes in as one line, and what is found goes out line by line."""
    task = json.loads(sys.stdin.readline())
    say = lambda **what: print(json.dumps(what), flush=True)
    explorer, wrong = Explorer(Far(task["address"]), task["most"], lambda text: say(tell=text), task.get("past"), monotonic() + task["seconds"], task.get("routes")), None
    try:
        explorer.run()
    except Exception as error:                      # the world went away, or showed something nobody can read
        wrong = f"{type(error).__name__}: {str(error)[:300]}"
    say(error=wrong, stages=explorer.stage, won=bool(getattr(explorer, "won", False)), actions=explorer.taken, account=explorer.account() if explorer.taken else [], learnt=explorer.sorts, routes=explorer.routes,
        **{"won by": explorer.won_by})


def explore(address, most, seconds, past, routes, stop, tell=lambda text: None):
    """Explore a world at an address until it is mastered, the actions or the time are used up, or stop is set."""
    task = json.dumps({"address": address, "most": most, "seconds": seconds, "past": past, "routes": routes})
    with subprocess.Popen([sys.executable, "-B", "-c", "from bridge.eic.worlds import main; main()"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=Path(__file__).resolve().parents[2]) as child:
        def watch():
            while child.poll() is None:
                if stop.wait(0.3):
                    child.kill()
        Thread(target=watch, daemon=True).start()
        child.stdin.write(task + "\n")
        child.stdin.close()
        last = {}
        for line in child.stdout:
            said = json.loads(line)
            if "tell" in said:
                tell(said["tell"])
            else:
                last = said
    return last
