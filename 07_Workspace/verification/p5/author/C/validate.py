"""Set C consistency check. No candidate imports, no source seeds and no re-generation."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

DOMAINS = ("D09", "D13", "D23", "D25")
UNITS = ("late report-minutes", "dispatch credits", "landed shipment credits", "kg yield shortfall")
BODY_HASH = "511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b"


def need(ok, why):
    if not ok:
        raise ValueError(why)


def unique(pairs):
    data = dict(pairs)
    need(len(data) == len(pairs), "duplicate JSON field")
    return data


def load(file):
    return json.loads(file.read_bytes(), object_pairs_hook=unique)


def fields(obj, names):
    need(type(obj) is dict and set(obj) == set(names.split()), "wrong fields")


def vector(seq, n):
    need(type(seq) is list and len(seq) == n, "wrong length")
    return seq


def quantity(x, low=0, high=100000):
    need(type(x) is int and low <= x <= high, "invalid integer")
    return x


def integers(seq, n, low=0, high=100000):
    return [quantity(x, low, high) for x in vector(seq, n)]


def service_loss(domain, p, a, w):
    if domain == "D09":
        fields(p, "duration checkin grace reports shift")
        durations = integers(p["duration"], 3, 1, 10)
        grace = integers(p["grace"], 2, 0, 3)
        counts = integers(p["reports"], 2, 1, 6)
        release = [0, 0, quantity(p["checkin"], 1, 9)]
        need(sorted(integers(a, 3)) == [0, 1, 2] and a[1] == 2, "unfinished review")
        clock = late = 0
        for task in a:
            clock = max(clock, release[task]) + durations[task]
            if task == quantity(w, 0, 1):
                late = counts[task] * max(0, clock - grace[task])
        need(clock <= quantity(p["shift"]), "shift exceeded")
        return late
    if domain == "D13":
        fields(p, "load line_limit reserve local_cap remote_cap")
        local, remote = integers(a, 2, 1)
        need(remote % 4 == 0 and remote <= quantity(p["line_limit"]), "line overload")
        need(local + remote - remote // 4 == quantity(p["load"]), "unserved load")
        need(local + quantity(p["reserve"], 1) <= quantity(p["local_cap"]), "local reserve")
        need(remote <= quantity(p["remote_cap"]), "remote generation capacity")
        x, y = integers(w, 2, 1, 14)
        return local*x + remote*y
    if domain == "D23":
        fields(p, "day1 day2 minimum opening space dock freight rent overtime")
        early, late = integers(a, 2, 1)
        stock, floor = quantity(p["opening"]), quantity(p["minimum"], 1)
        space, dock = quantity(p["space"]), quantity(p["dock"])
        need(floor <= stock <= space, "initial inventory")
        cost = 0
        for day, amount in enumerate((early, late), 1):
            need(amount <= dock and stock + amount <= space, "receiving capacity")
            stock += amount - quantity(p["day" + str(day)], 1)
            need(stock >= floor, "stock drawn below minimum")
            cost += amount * quantity(p["freight"], 1)
            if day == 1:
                cost += quantity(p["rent"], 1) * (stock - floor)
            else:
                cost += quantity(p["overtime"], 1) * max(0, amount - quantity(w, 1, dock))
        need(stock == floor and early + late == p["day2"], "incomplete fulfillment")
        return cost
    fields(p, "saturation water reserve runoff_limit stress_limit coefficient")
    irrigation, rainfall = integers(a, 2, 1), integers(w, 2)
    weights = integers(p["coefficient"], 2, 1, 4)
    need(sum(irrigation) + quantity(p["reserve"], 1) <= quantity(p["water"]), "carryover shortfall")
    kg = runoff = 0
    for i, weight in enumerate(weights):
        surplus = irrigation[i] + rainfall[i] - quantity(p["saturation"], 1)
        runoff += max(0, surplus)
        short = max(0, -surplus)
        need(short <= quantity(p["stress_limit"]), "quality limit exceeded")
        kg += weight * short * short
    need(runoff <= quantity(p["runoff_limit"]), "runoff exceeded")
    return kg


def check_service(domain, raw, table):
    need(raw["unit"] == UNITS[DOMAINS.index(domain)], "wrong unit")
    options, worlds = vector(raw["actions"], 2), vector(raw["worlds"], 2)
    for costs in vector(table, 2):
        integers(costs, 2)
    computed = [[service_loss(domain, raw["parameters"], a, w) for a in options] for w in worlds]
    need(table == computed, "loss table differs from service equations")
    need((table[0][0] - table[0][1]) * (table[1][0] - table[1][1]) < 0, "no strict reversal")


def inspect_graph(g, test, seen):
    fields(g, "values links")
    rows = g["values"]
    need(type(rows) is list and len(rows) in (range(11, 15) if test else range(7, 11)), "wrong node count")
    for row in rows:
        k, a, b = vector(row, 3)
        quantity(k, 0, 2)
        quantity(a, 1, 20)
        quantity(b, 1, 20)
    need({row[0] for row in rows} == {0, 1, 2}, "missing class")
    n = len(rows)
    for links in vector(g["links"], 2):
        integers(links, n, 0, n-1)
        cycles = set()
        depth = 0
        for k in range(n):
            path = []
            while k not in path:
                path.append(k)
                k = links[k]
            split = path.index(k)
            cycles.add(frozenset(path[split:]))
            depth = max(depth, split)
        need(len(cycles) == 1 and 5 <= len(next(iter(cycles))) <= n-2 and depth >= 2, "incorrect topology")
    if seen is not None:
        identity = json.dumps([rows, sorted(g["links"])], separators=(",", ":"))
        need(identity not in seen, "reused independent graph")
        seen.add(identity)


def read(p, g):
    scores = []
    for links in g["links"]:
        terms = []
        for i, row in enumerate(g["values"]):
            j = i
            for _ in range(p["hop"]):
                j = links[j]
            x, y = row[p["a"]], g["values"][j][p["b"]]
            if p["op"] == "abs":
                value = abs(x-y)
            elif p["op"] == "mul":
                value = x*y
            elif p["op"] == "sub":
                value = x-y
            else:
                need(p["op"] == "lt", "unsupported operator")
                value = int(x < y)
            terms.append(value)
        scores.append({"min": min, "max": max, "sum": sum}[p["reduce"]](terms))
    return None if scores[0] == scores[1] else scores.index(max(scores))


def check_group(item, key, pool, seen):
    source = integers(key["source"], 2, 0, 11)
    flips = integers(key["flip"], 2, 0, 1)
    need(source[0] != source[1], "identical stage operators")
    for stage, rows in enumerate(vector(item["calibration"], 2)):
        labels = []
        survivors = {(i, f) for i in range(12) for f in range(2)}
        for row in vector(rows, 16):
            fields(row, "graph label")
            inspect_graph(row["graph"], False, seen)
            y = quantity(row["label"], 0, 1)
            labels.append(y)
            survivors = {(i, f) for i, f in survivors if read(pool[i], row["graph"]) == (y ^ f)}
        need(sum(labels[:12]) == 6 and sum(labels[12:]) == 2, "unbalanced calibration")
        need(survivors == {(source[stage], flips[stage])}, "ambiguous or incorrect calibration")

    def signal(g, stage):
        value = read(pool[source[stage]], g)
        need(value is not None, "tied instrument")
        return value ^ flips[stage]

    def reversed_links(a, b):
        return a["values"] == b["values"] and a["links"] == b["links"][::-1]

    worlds = integers(key["worlds"], 8, 0, 1)
    joint, changes = Counter(), []
    for i, case in enumerate(vector(item["tests"], 8)):
        fields(case, "selector banks")
        banks = vector(case["banks"], 2)
        for g in [case["selector"], *banks]:
            inspect_graph(g, True, seen if i % 2 == 0 else None)
        bank = signal(case["selector"], 0)
        values = [signal(g, 1) for g in banks]
        need(sum(values) == 1 and values[bank] == worlds[i], "incorrect selected bank or world")
        joint[bank, values[bank]] += 1
        if i % 2:
            prior = item["tests"][i-1]
            change = reversed_links(prior["selector"], case["selector"]) and prior["banks"] == banks
            both = prior["selector"] == case["selector"] and all(
                reversed_links(a, b) for a, b in zip(prior["banks"], banks, strict=True))
            need(change != both and worlds[i-1] != worlds[i], "invalid reversal")
            changes.append(change)
    need(sum(changes) == 2 and len(joint) == 4 and set(joint.values()) == {2}, "unbalanced interventions")


def validate(folder, groups):
    bodies = Path(__file__).resolve().with_name("bodies.json")
    need(sha256(bodies.read_bytes()).hexdigest() == BODY_HASH, "unknown source library")
    pool = vector(load(bodies), 12)
    inputs, keys, services = [vector(load(folder / name), 4*groups)
                              for name in ("input.json", "key.json", "service.json")]
    seen = set()
    for pos, (item, key, raw) in enumerate(zip(inputs, keys, services, strict=True)):
        fields(item, "domain group losses calibration tests")
        fields(key, "domain group source flip worlds")
        fields(raw, "domain group unit parameters actions worlds")
        domain = DOMAINS[pos // groups]
        for row in (item, key, raw):
            need(row["domain"] == domain and quantity(row["group"]) == pos % groups, "lineage mismatch")
        check_service(domain, raw, item["losses"])
        check_group(item, key, pool, seen)
    need(len(seen) == 44 * len(inputs), "unexpected graph count")
    return dict(groups=len(inputs), tables=len(services), calibrated_stages=2*len(inputs), tests=8*len(inputs),
                independent_graphs=len(seen), validated=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--groups", required=True, type=int)
    options = parser.parse_args()
    need(1 <= options.groups <= 96, "invalid count")
    print(json.dumps(validate(options.folder, options.groups), sort_keys=True))
