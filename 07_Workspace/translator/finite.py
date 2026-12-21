"""Exact shared capacity and information requirements over finite source worlds."""
from collections import defaultdict, deque
from heapq import heappop, heappush
import json

from .records import require


def integer(x, low=0, high=10**9):
    require(type(x) is int and low <= x <= high, f"Expected integer in [{low}, {high}]")
    return x


def name(k):
    require(type(k) is str and 0 < len(k.strip()) <= 128 and len(k) <= 128, "Use short nonempty names")
    return k


def items(rows, keys, count=64, optional=()):
    require(type(rows) is list and 0 < len(rows) <= count, f"Expected 1 to {count} rows")
    d = {}
    for r in rows:
        require(type(r) is dict and keys <= r.keys() <= keys.union(optional), "Unexpected or missing fields")
        key = name(r["id"])
        require(key not in d, "Duplicate id")
        d[key] = r
    return d


def reserve(lots, needs, horizon):
    """Integer capacity consumed once over a horizon. Return a flow and matching cut."""
    integer(horizon, 1)
    jobs = items(needs, {"id", "units", "deadline"})
    supply = items(lots, {"id", "capacity", "available", "routes"})
    source, sink = ("in",), ("out",)
    adj = defaultdict(list)
    residual, capacity = {}, {}

    def arc(i, j, cap):
        adj[i].append(j)
        adj[j].append(i)
        capacity[i, j] = residual[i, j] = cap
        residual[j, i] = 0

    total = 0
    for key, job in jobs.items():
        integer(job["deadline"], high=horizon)
        units = integer(job["units"])
        arc(("d", key), sink, units)
        total += units
    for key, lot in supply.items():
        t = integer(lot["available"])
        arc(source, ("s", key), integer(lot["capacity"]))
        routes = lot["routes"]
        require(type(routes) is dict and routes.keys() <= jobs.keys(), "Unknown route or function")
        for target, delay in sorted(routes.items()):
            if t + integer(delay) <= jobs[target]["deadline"]:
                arc(("s", key), ("d", target), total + 1)

    delivered = 0
    while True:
        prev, queue = {source: None}, deque([source])
        while queue and sink not in prev:
            i = queue.popleft()
            for j in adj[i]:
                if j not in prev and residual[i, j] > 0:
                    prev[j] = i
                    queue.append(j)
        if sink not in prev:
            break
        path = []
        j = sink
        while j != source:
            path.append((prev[j], j))
            j = prev[j]
        delta = min(residual[e] for e in path)
        delivered += delta
        for i, j in path:
            residual[i, j] -= delta
            residual[j, i] += delta
    cut = sum(c for (i, j), c in capacity.items() if i in prev and j not in prev)
    require(cut == delivered, "Invalid reserve certificate")
    flows = [dict(lot=i[1], need=j[1], units=c-residual[i, j])
             for (i, j), c in capacity.items() if i != source and j != sink and residual[i, j] < c]
    missed = {k: residual[("d", k), sink] for k in jobs if residual[("d", k), sink]}
    return dict(feasible=delivered == total, required=total, delivered=delivered, flows=flows,
                shortfall=missed, cut=dict(capacity=cut, lots=[k for k in supply if ("s", k) in prev],
                                          needs=[k for k in jobs if ("d", k) in prev]))


def token(v):
    # Keep bool, int, string and explicit null distinct in every partition.
    require(v is None or type(v) in (bool, int, str), "Expected a categorical reading")
    if type(v) is int:
        integer(v, -(2**53-1), 2**53-1)
    if type(v) is str:
        require(len(v) <= 256, "Reading too long")
    return json.dumps(v, ensure_ascii=True)


def apply(policy, readings):
    """Evaluate the emitted test graph. Missing or unseen observations yield no decision."""
    if not policy or type(readings) is not dict:
        return None
    node = policy
    while "read" in node:
        if node["read"] not in readings:
            return None
        try:
            v = token(readings[node["read"]])
        except ValueError:
            return None
        node = next((branch for value, branch in node["cases"] if token(value) == v), None)
        if node is None:
            return None
    return node["choose"]


def synthesize(readings, alternatives, costs, priority, limit=8192):
    """Alternatives are internal results of a joint model, never an observation."""
    integer(limit, 1, 65536)
    require(type(costs) is dict and len(costs) <= 16, "Use at most 16 measurements")
    sensors = tuple(sorted(name(k) for k in costs))
    for c in costs.values():
        integer(c)
    require(len(readings) == len(alternatives) and 1 <= len(readings) <= 256, "Expected 1 to 256 worlds")
    require(1 <= len(priority) <= 64 and len(set(priority)) == len(priority), "Invalid priority")
    rank = {name(a): j for j, a in enumerate(priority)}
    obs, allowed = [], []
    for r, a in zip(readings, alternatives):
        require(type(r) is dict and r.keys() == costs.keys(), "Declare each measurement exactly once")
        obs.append({k:token(v) for k,v in r.items()})
        require(set(a) <= rank.keys(), "Unknown action")
        allowed.append(sum(1 << rank[k] for k in set(a)))
    if 0 in allowed:
        return dict(state="infeasible", witness=[i for i,v in enumerate(allowed) if not v], examined=0)

    def cells(keys):
        masks, groups = {}, defaultdict(list)
        for i, row in enumerate(obs):
            key = tuple(row[k] for k in keys)
            groups[key].append(i)
            masks[key] = masks.get(key, -1) & allowed[i]
        for key, mask in masks.items():
            if not mask:
                return groups[key], None
        return None, masks

    witness, _ = cells(sensors)
    if witness:
        return dict(state="indistinguishable", witness=witness, examined=0)
    frontier, seen = [(0, 0, ())], {()}
    for examined in range(1, limit+1):
        price, size, keys = heappop(frontier)
        bad, masks = cells(keys)
        if bad is None:
            def build(rows, depth):
                if depth == size:
                    mask = rows[0][1]
                    return {"choose":priority[(mask & -mask).bit_length()-1]}
                parts = defaultdict(list)
                for key, mask in rows:
                    parts[key[depth]].append((key, mask))
                return dict(read=keys[depth], cases=[[json.loads(v), build(part, depth+1)]
                                                       for v,part in sorted(parts.items())])

            policy = build(list(masks.items()), 0)
            for r, a in zip(readings, alternatives):
                require(apply(policy, r) in a, "Projection failed replay")
            return dict(state="realized", policy=policy, measurements=list(keys), cost=price,
                        cells=len(masks), replays=len(obs), examined=examined)
        for k in sensors:
            if k in keys or all(obs[i][k] == obs[bad[0]][k] for i in bad):
                continue
            child = tuple(sorted((*keys, k)))
            if child not in seen:
                heappush(frontier, (price+costs[k], size+1, child))
                seen.add(child)
    return dict(state="unresolved", examined=limit, lower_bound=frontier[0][0])
