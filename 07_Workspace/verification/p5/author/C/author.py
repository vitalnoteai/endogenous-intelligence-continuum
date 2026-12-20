"""P5 set C task writer. Only the custodian supplies the two independent entropy files."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import random
import re

HERE = Path(__file__).resolve().parent
BODY_HASH = "511dfa85ae8b592288ecceaf5e880d215a4707085f530d84997b0c2bec1d121b"
DOMAINS = ("D09", "D13", "D23", "D25")


def library():
    data = (HERE / "bodies.json").read_bytes()
    if sha256(data).hexdigest() != BODY_HASH:
        raise ValueError("Unrecognized source library")
    return json.loads(data)


def rng(seed, domain, index, purpose):
    text = f"P5-C/{domain}/{index}/{purpose}".encode("ascii")
    return random.Random(int.from_bytes(sha256(seed + text).digest(), "big"))


def service(domain, group, r):
    """All numbers describe offline, synthetic workloads. Rows and columns are permuted independently."""
    n = r.randint
    if domain == "D09":
        unit = "late report-minutes"
        duration = [n(4, 10), n(4, 10), n(1, 4)]
        arrival = n(1, 9)
        parameters = dict(duration=duration, checkin=arrival, grace=[n(0, 3), n(0, 3)],
                          reports=[n(1, 6), n(1, 6)], shift=sum(duration) + arrival + n(0, 4))
        actions = [[0, 2, 1], [1, 2, 0]]
        worlds = [0, 1]

        def loss(flag, order):
            first, _, last = order
            confirmation = duration[first] if first == flag else (
                max(duration[first], arrival) + duration[2] + duration[last])
            return parameters["reports"][flag] * (confirmation - parameters["grace"][flag])

    elif domain == "D13":
        unit = "dispatch credits"
        demand = n(32, 65)
        low, high, reserve = n(1, 4), n(5, 9), n(2, 6)
        parameters = dict(load=demand, line_limit=4*high + n(0, 5), reserve=reserve,
                          local_cap=demand - 3*low + reserve + n(0, 6), remote_cap=4*high + n(0, 5))
        actions = [[demand - 3*k, 4*k] for k in (low, high)]
        worlds = [[n(2, 6), n(7, 12)], [n(8, 14), n(1, 5)]]

        def loss(tariffs, generation):
            return sum(rate * sent for rate, sent in zip(tariffs, generation, strict=True))

    elif domain == "D23":
        unit = "landed shipment credits"
        pallets, minimum, first = n(16, 35), n(2, 7), n(2, 8)
        low, high = n(1, 6), n(8, 14)
        rent = n(1, 5)
        parameters = dict(day1=first, day2=pallets, minimum=minimum, opening=first+minimum,
                          space=minimum+first+pallets+n(0, 6), dock=pallets+n(0, 5),
                          freight=n(1, 6), rent=rent, overtime=rent+n(1, 6))
        actions = [[e, pallets-e] for e in (low, high)]
        worlds = [pallets-low, pallets-high]

        def loss(staffed, shipments):
            extra = max(0, shipments[1] - staffed)
            return pallets * parameters["freight"] + rent * shipments[0] + extra * parameters["overtime"]

    elif domain == "D25":
        unit = "kg yield shortfall"
        low, high, dry = n(2, 6), n(7, 12), n(0, 3)
        reserve = n(2, 10)
        parameters = dict(saturation=high+dry, water=low+high+reserve+n(0, 4), reserve=reserve,
                          runoff_limit=high-low+n(0, 2), stress_limit=high-low,
                          coefficient=[n(1, 4), n(1, 4)])
        actions = [[low, high], [high, low]]
        wet = high-low+dry
        worlds = [[wet, dry], [dry, wet]]

        def loss(rain, allocation):
            deficits = [max(0, parameters["saturation"] - rain[i] - allocation[i]) for i in range(2)]
            return sum(parameters["coefficient"][i] * deficits[i]**2 for i in range(2))

    else:
        raise ValueError("Unknown service")
    r.shuffle(actions)
    r.shuffle(worlds)
    table = [[loss(w, a) for a in actions] for w in worlds]
    if (table[0][0] - table[0][1]) * (table[1][0] - table[1][1]) >= 0:
        raise ValueError("No strict preference reversal")
    details = dict(domain=domain, group=group, unit=unit, parameters=parameters, actions=actions, worlds=worlds)
    return table, details


def raw(program, graph):
    nodes = graph["values"]
    operation = {"abs": lambda x, y: abs(x-y), "sub": lambda x, y: x-y,
                 "mul": lambda x, y: x*y, "lt": lambda x, y: int(x < y)}[program["op"]]
    reduction = {"sum": sum, "min": min, "max": max}[program["reduce"]]
    scores = []
    for links in graph["links"]:
        reached = list(range(len(nodes)))
        for _ in range(program["hop"]):
            reached = [links[i] for i in reached]
        scores.append(reduction(operation(start[program["a"]], nodes[j][program["b"]])
                                for start, j in zip(nodes, reached, strict=True)))
    return None if scores[0] == scores[1] else int(scores[1] > scores[0])


def graph(r, program, flip, desired, test):
    """Independently ordered directed cycles with in-trees containing a tail of depth at least two."""
    for _ in range(1000):
        n = r.randint(11, 14) if test else r.randint(7, 10)
        readings = [0, 1, 2] + [r.randrange(3) for _ in range(n-3)]
        r.shuffle(readings)
        values = [[tag, r.randint(1, 20), r.randint(1, 20)] for tag in readings]
        arcs = []
        for _ in range(2):
            order = r.sample(range(n), n)
            core = r.randint(5, n-2)
            links = [None] * n
            for j in range(core):
                links[order[j]] = order[(j+1) % core]
            links[order[core]] = order[r.randrange(core)]
            links[order[core+1]] = order[core]
            for j in range(core+2, n):
                links[order[j]] = order[r.randrange(j)]
            arcs.append(links)
        g = dict(values=values, links=arcs)
        bit = raw(program, g)
        if bit is not None:
            if bit ^ flip != desired:
                arcs.reverse()
            return g
    raise ValueError("Unable to generate a strict instrument response")


def calibrate(r, pool, index, flip):
    for _ in range(64):
        labels = r.sample([0, 1]*6, 12) + r.sample([0, 1]*2, 4)
        rows = [dict(graph=graph(r, pool[index], flip, y, False), label=y) for y in labels]
        if all(j == index or all(any(raw(body, row["graph"]) != (row["label"] ^ f)
                                       for row in rows) for f in (0, 1))
               for j, body in enumerate(pool)):
            return rows
    raise ValueError("Unresolved calibration ambiguity")


def swapped(g):
    return dict(values=g["values"], links=g["links"][::-1])


def tests(r, programs, flips):
    items, truth = [], []
    kinds = [("selector", 0), ("selector", 1), ("banks", 0), ("banks", 1)]
    r.shuffle(kinds)
    for intervention, fixed in kinds:
        random_bit = r.getrandbits(1)
        selector, first = (random_bit, fixed) if intervention == "selector" else (fixed, random_bit)
        signal = graph(r, programs[0], flips[0], selector, True)
        banks = [graph(r, programs[1], flips[1], first ^ i, True) for i in range(2)]
        items.append(dict(selector=signal, banks=banks))
        if intervention == "selector":
            items.append(dict(selector=swapped(signal), banks=banks))
        else:
            items.append(dict(selector=signal, banks=[swapped(g) for g in banks]))
        world = selector ^ first
        truth.extend((world, 1-world))
    return items, truth


def generate(seed, count):
    pool = library()
    inputs, keys, services = [], [], []
    for domain in DOMAINS:
        for i in range(count):
            draw = rng(seed, domain, i, "programs")
            source = draw.sample(range(12), 2)
            flip = [draw.getrandbits(1) for _ in range(2)]
            losses, details = service(domain, i, rng(seed, domain, i, "service"))
            blocks = [calibrate(rng(seed, domain, i, f"calibration{j}"), pool, source[j], flip[j])
                      for j in range(2)]
            cases, worlds = tests(rng(seed, domain, i, "tests"), [pool[k] for k in source], flip)
            inputs.append(dict(domain=domain, group=i, losses=losses, calibration=blocks, tests=cases))
            keys.append(dict(domain=domain, group=i, source=source, flip=flip, worlds=worlds))
            services.append(details)
    return inputs, keys, services


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entropy", required=True, type=Path)
    parser.add_argument("--groups", required=True, type=int)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    entropy = args.entropy.read_bytes()
    if not re.fullmatch(rb"[0-9a-fA-F]{64}\n", entropy) or not 1 <= args.groups <= 96:
        raise ValueError("Use a separate 32-byte hex entropy file with LF and 1 to 96 groups per service")
    names = ("input.json", "key.json", "service.json")
    args.out.mkdir(exist_ok=True, parents=True)
    if any((args.out / name).exists() for name in names):
        raise ValueError("Destination already contains a draw")
    for name, rows in zip(names, generate(bytes.fromhex(entropy.decode("ascii")), args.groups), strict=True):
        payload = json.dumps(rows, sort_keys=True, separators=(",", ":"), allow_nan=False).encode() + b"\n"
        with (args.out / name).open("xb") as stream:
            stream.write(payload)
    print("Set C", 4 * args.groups, "groups")


if __name__ == "__main__":
    main()
