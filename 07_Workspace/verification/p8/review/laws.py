"""Independent integer service models. No author or learner imports."""
from itertools import accumulate
import hashlib
import json

FAMILIES = tuple(f"D{n:02d}" for n in range(1, 31))


def check(test, note="service contract"):
    if not test:
        raise ValueError(note)


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(x):
    return hashlib.sha256(canonical(x)).hexdigest()


def seq(x, size):
    check(type(x) is list and len(x) == size, "length")
    return x


def ints(x, n, minimum=0, maximum=None):
    for i in seq(x, n):
        check(type(i) is int and i >= minimum and (maximum is None or i <= maximum), "integer bounds")
    return x


def whole(x):
    check(type(x) is int and x >= 0, "nonnegative integer")
    return x


def order(x, n):
    check(sorted(ints(x, n)) == list(range(n)), "missing or duplicated job")
    return x


def batches(total, per):
    check(total >= 0 and per >= 1, "batch")
    return 0 if not total else 1 + (total-1)//per


def zero_or_more(x):
    return x if x > 0 else 0


def reading(family, req, choice, exam=False):
    """Compute service loss from the physical assignment, including failed options."""
    if family == "D01":
        cap, offset, first, saved = ints(req, 4)
        limit, add, keep = ints(choice, 3)
        check(keep in (0, 1))
        def expected(q):
            return min(cap, max(0, (offset + q)//12))
        def observed(q):
            return min(limit, max(0, (add + q)//12))
        loss = sum(observed(q) != expected(q) for q in range(first*12, (first+2)*12))
        ok = (loss <= 12 and observed(int(exam)) == 0 and observed(12*(cap+1+int(exam))) == cap
              and (saved if keep else 0) == saved)
    elif family == "D02":
        n, floor, unit, due = ints(req, 4)
        workers, batch, duration, init, quality, power = ints(choice, 6)
        check(n > 0 and workers*batch > 0)
        # Count every complete wave plus the final partial wave.
        loss = init + duration*((n - n//100 - 1)//(workers*batch) + 1)
        joules = workers*power*duration*batches(n, workers*batch)
        ok = loss <= due and quality >= floor and joules <= n*unit
    elif family == "D03":
        demand, reserve, floor = ints(req, 3)
        local, cap, line, p, q, drop = ints(choice, 6)
        check(demand > 0)
        imported = demand - local
        loss = q*demand + local*(p-q)
        ok = (cap >= local+reserve and 0 <= imported <= line
              and drop*imported <= 1000-floor)
    elif family == "D04":
        start, d, e, minimum, floor, cap = ints(req, 6)
        x, y, p, q = ints(choice, 4)
        a, b = start+x-d, start+x+y-d-e
        loss = p*x+q*y
        ok = (0 <= a <= cap and minimum <= b <= cap
              and min(2*a+d, 2*b+e) >= floor)
    elif family == "D05":
        start, x, y, target, minimum, flow, cap = ints(req, 7)
        u, evap, p, q = ints(choice, 4)
        end = start+x+y-target-2*evap
        loss = q*target+(p-q)*u
        ok = flow <= u <= target-flow and 0 <= start+x-u-evap <= cap and minimum <= end <= cap
    elif family == "D06":
        required, life, price, supply = ints(req, 4)
        b, r, a = ints(choice, 3)
        loss = 9*b+2*r+5*a
        ok = (b <= supply and b*2+r+a*3 >= required
              and r*2+b+a >= life and a*5+b*4+r <= price)
    elif family == "D07":
        arrivals, durations, close, bound = req
        ints(arrivals, 3)
        ints(durations, 3, 1)
        perm, t = choice
        waiting = []
        for j in order(perm, 3):
            waiting.append(zero_or_more(t-arrivals[j]))
            t = arrivals[j] + waiting[-1] + durations[j]
        loss = sum(waiting)
        ok = t <= close and max(waiting) <= bound
    elif family == "D08":
        category, calls, base, limit, cap = ints(req, 5)
        crews, step, offset, shift = ints(choice, 4)
        check(calls > 0 and crews > 0)
        loss = base+offset+(calls-1)//crews*step
        ok = loss <= limit and crews*zero_or_more(loss+step-shift) <= cap
    elif family == "D09":
        times, due, late, window, close = req
        ints(times, 4)
        ints(due, 4)
        check(sum(ints(late, 4, 0, 1)) == 2)
        perm, duration = choice
        t, lead = 0, []
        for j in order(perm, 4):
            t = duration + max(t, times[j])
            if late[j]:
                lead.append(zero_or_more(due[j]-t))
        ok = t <= close and min(lead) > 0
        loss = 2*window - sum(lead)
    elif family == "D10":
        expected, initial, d0, d1, lower, upper, waste = ints(req, 7)
        code, x, y, price = ints(choice, 4)
        a = initial-d0+x
        b = initial-d0-d1+x+y
        loss = price*(zero_or_more(a)+zero_or_more(b))
        ok = code == expected and lower <= a <= upper and lower <= b <= min(upper, lower+waste)
    elif family == "D11":
        requested, tolerance, limit, daily = req
        slots, reminders = choice
        ints(tolerance, 4)
        ints(requested, 4)
        ints(slots, 4)
        ints(reminders, 4, 0, 1)
        burden = [abs(a-b) for a, b in zip(requested,slots)]
        misses = [v > t+r for v, t, r in zip(burden,tolerance,reminders)]
        loss = sum(misses)
        ok = (len(set(slots)) == 4 and max(slots) <= 11 and sum(reminders) <= daily
              and max(burden) <= limit and not any(all(misses[j:j+2]) for j in (0,2)))
    elif family == "D12":
        start, first, second, due, reserve = ints(req, 5)
        pickup, exit_at, change, spares = ints(choice, 4)
        loss = second + exit_at - start
        ok = start <= pickup <= exit_at-change-first and loss <= due-start and spares >= reserve
    elif family == "D13":
        east, west, line, a, b, reserve = ints(req, 6)
        x, p, q, rate = ints(choice, 4)
        loss = p*(east+(x>0)) + q*west + x*(p-q+x*rate)
        ok = (x <= min(line, west) and east+x+(x>0) <= a and west-x <= b
              and a+b >= east+west+(x>0)+reserve)
    elif family == "D14":
        work, deadline, limit, floor = req
        location, speed, power, cool, quality = choice
        ints(work, 3)
        ints(location, 3, 0, 1)
        ints(speed, 2, 1)
        ints(power, 2)
        assigned = [0,0]
        for n, i in zip(work, location):
            assigned[i] += n
        time = list(map(batches,assigned,speed))
        loss = sum(a*b for a,b in zip(time,power)) + cool*max(time)
        ok = max(time) <= deadline and max(time)*2+20 <= limit+cool and quality >= floor
    elif family == "D15":
        start, delivery, cap, wear_limit = ints(req, 4)
        amount, pct, loss_rate, wear = ints(choice, 4)
        check(0 < delivery and 0 < amount and pct <= 100)
        gain = amount*pct//100
        loss = amount
        ok = delivery+loss_rate <= gain <= cap-start and wear*(delivery+amount) <= wear_limit
    elif family == "D16":
        good, wip, cap, close = ints(req, 4)
        rejects, capacity, setup, cycle, energy = ints(choice, 5)
        loss = cycle*batches(good+rejects, capacity)+setup
        ok = (good >= rejects*9 and capacity <= wip and loss <= close
              and energy*(good+rejects) <= cap)
    elif family == "D17":
        duration, due, classes, close, cap = req
        ints(duration, 4, 1)
        ints(due, 4)
        ints(classes, 4)
        perm, machine, setup, scrap = choice
        order(perm, 4)
        ints(machine, 4, 0, 1)
        loss = 0
        schedules = []
        for m in (0, 1):
            previous, t = None, 0
            for j in perm:
                if machine[j] != m:
                    continue
                if previous is not None and classes[j] != classes[previous]:
                    t += setup
                t += duration[j]+m
                previous = j
                loss += zero_or_more(t-due[j])
            schedules.append(t)
        ok = max(schedules) <= close and schedules[0]+2*schedules[1] <= cap and scrap <= 1
    elif family == "D18":
        crew, daily, start, reserve, purity, cap = ints(req, 6)
        supply, recycled, quality, power = ints(choice, 4)
        loss = supply
        ok = crew*daily+reserve <= start+supply+recycled and quality >= purity and power*recycled <= cap
    elif family == "D19":
        arrival, needed, due, close = req
        ints(arrival, 3)
        ints(needed, 3)
        ints(due, 3)
        perm, crews, inspect = choice
        check(crews > 0)
        available = [0]*crews
        loss = 0
        for j in order(perm, 3):
            m = available.index(min(available))
            available[m] = max(available[m],arrival[j]) + inspect + needed[j]
            loss += zero_or_more(available[m]-due[j])
        ok = crews <= 2 and inspect > 0 and max(available) <= close
    elif family == "D20":
        headcount, arrival, bound, spill, emissions = req
        a, b = ints(headcount, 2)
        x, y = ints(arrival, 2)
        t, interval, seats, grams = ints(choice, 4)
        board = min(seats, a)
        overflow = a-board
        last = t+interval if overflow else t
        loss = board*(t-x)+overflow*(last-x)+b*(t+interval-y)
        ok = (t >= x and t+interval >= y and overflow <= spill
              and b+overflow <= seats and last <= x+bound and grams*2 <= emissions)
    elif family == "D21":
        ready, run, due, gap, yard = req
        ints(ready, 3)
        ints(run, 3, 1)
        ints(due, 3)
        depart, = choice
        ints(depart, 3)
        finish = [a+b for a,b in zip(depart, run)]
        loss = sum(zero_or_more(a-b) for a,b in zip(finish, due))
        separation = all(finish[i]+gap <= depart[j] or finish[j]+gap <= depart[i]
                         for i in range(3) for j in range(i))
        # Staging can increase only at a release time.
        peak = max(sum(t <= tick < d for t,d in zip(ready, depart)) for tick in ready)
        ok = all(d >= r for r,d in zip(ready,depart)) and separation and peak <= yard
    elif family == "D22":
        arrival, boxes, turn, truck, cap = ints(req, 5)
        berth, cranes, step, waiting, fuel = ints(choice, 5)
        check(boxes > 0 and cranes > 0)
        n, odd = divmod(boxes,cranes)
        duration = (n+int(odd > 0))*step
        loss = ((berth-arrival+waiting)*boxes + step*(n+1)*odd
                + step*cranes*(n+1)*n//2)
        ok = (berth >= arrival and cranes <= 4 and duration+berth <= arrival+turn
              and waiting <= truck and fuel*cranes*duration <= cap)
    elif family == "D23":
        start, a, b, stock, due = ints(req, 5)
        items, ship, lead, price, levy = ints(choice, 5)
        loss = items*price+levy+batches(items, 5)*lead
        ok = min(start-a, start+items-a-b) >= stock and ship <= due-lead
    elif family == "D24":
        volume, load, limit, stored, cap, fee = ints(req, 6)
        air, rate, buffer, price = ints(choice, 4)
        loss = rate*air
        ok = load <= limit+air*2+buffer and buffer <= cap-stored and price*buffer <= fee
    elif family == "D25":
        base, price, cap, floor, soil, minimum = ints(req, 6)
        water, cover, cost = ints(choice, 3)
        crop = base+cover+min(2*water, 16)
        loss = 2000+cost-price*crop
        ok = (water <= min(cap,cover+7) and 10+cover-zero_or_more(water-8) >= floor
              and soil+cover >= minimum+water//2)
    elif family == "D26":
        old, last, actual, scale = req
        points, bands = forecast(old, last, choice)
        ints(actual, 8, 1)
        check(scale > 0)
        loss = sum(scale*abs(a-b) for a,b in zip(actual, points))
        covered = sum(lo <= truth <= hi for (lo,hi),truth in zip(bands, actual))
        ok = min(points) > 0 and covered == 6 and sum(choice[2]) <= 24
    elif family == "D27":
        population, duration, access, stock, reserve, equity = req
        ints(population, 3)
        ints(duration, 3)
        perm, kits, start = choice
        ints(kits, 3)
        jobs = [max(1,duration[j]-kits[j]) for j in order(perm,3)]
        ends = list(accumulate(jobs, initial=start))[1:]
        loss = sum(population[j]*end for j,end in zip(perm, ends))
        ok = ends[-1] <= access and ends[-1]-ends[0] <= equity and sum(kits) <= stock-reserve
    elif family == "D28":
        category, packets, tail, jitter, reserve, cap = ints(req, 6)
        width, cached, base, energy = ints(choice, 4)
        check(packets > 0 and width > 0)
        loss = base+batches(zero_or_more(packets-packets//100-cached), width)
        ok = (width+reserve <= 10 and 1 <= cached <= packets and packets-cached <= jitter*width
              and loss <= tail and width*energy+cached <= cap)
    elif family == "D29":
        routine, unknown, shift, cap = ints(req, 4)
        fast, normal, referred, staff = ints(choice, 4)
        loss = routine*normal - (normal-1)*fast + 2*referred
        ok = fast <= routine and referred == unknown and loss <= min(cap, staff*shift)
    elif family == "D30":
        bills, income, start, reserve, cutoff = req
        ints(bills, 3)
        ints(income, 3)
        perm, advance, price = choice
        net = [credit-bills[j] for credit, j in zip(income, order(perm,3))]
        flow = list(accumulate(net))
        loss = advance*price
        ok = (min(flow)+start+advance >= reserve and flow[-1]+start >= reserve
              and perm.index(0) <= cutoff)
    else:
        raise ValueError("unknown service")
    return [whole(loss), int(not ok)]


def forecast(older, newer, option):
    """Construct a forecast without access to realized future map."""
    ints(older, 8, 1)
    ints(newer, 8, 1)
    trend, shift, widths = option
    check(type(trend) is int and trend in range(3))
    check(type(shift) is int and -2 <= shift <= 2)
    check(len(set(ints(widths, 8, 1, 3))) == 1)
    means = [(trend+1)*b-trend*a+shift for a,b in zip(older,newer)]
    return means, [[m-r, m+r] for m,r in zip(means,widths)]


def patch(option):
    limit, inc, preserve = ints(option, 3)
    return ("def quote(q):\n    return min(%d, max(0, (q + %d) // 12))\n\n"
            "def recover(x):\n    return %s\n") % (limit, inc, "x" if preserve else "0")


def local(pins, setting):
    # Build an integer from the high pin downward, preserving the public bit order.
    value = 0
    for p in reversed(pins):
        value = 2*value + int(bool(setting & (1 << p)))
    return value


def artifact(task, setting):
    check(type(setting) is int and 0 <= setting < 64, "setting")
    out = []
    for block in task["blocks"]:
        j = local(block["pins"], setting)
        choice = block["options"][j]
        plan = dict(name=block["name"], index=j, choice=choice)
        if task["family"] == "D01":
            plan["source"] = patch(choice)
        if task["family"] == "D26":
            plan["point"], plan["intervals"] = forecast(*block["exam"][:2], choice)
        out.append(plan)
    return dict(action=setting, plans=out)


def amount(task, row):
    """Exact numerator and denominator of the service endpoint in its declared units."""
    f = task["family"]
    reqs = [b["request"] for b in task["blocks"]]
    def total(*indices):
        return sum(r[i] for r in reqs for i in indices)
    n = sum(v[0] for v in row)
    denom = {"D02":6, "D06":60, "D07":1080, "D08":6, "D10":12,
             "D11":24, "D12":6, "D14":18000, "D17":24, "D19":18,
             "D21":18, "D26":48, "D27":1, "D28":6}
    if f in denom:
        d = denom[f]
    elif f == "D01":
        n, d = 144-n, 1
    elif f in ("D03","D29"):
        d = total(0)
    elif f in ("D04","D23"):
        d = total(1,2)
    elif f == "D05":
        d = total(3)
    elif f == "D09":
        n, d = 2*total(3)-n, 12
    elif f == "D13":
        d = total(0,1)
    elif f == "D15":
        n,d = total(1)*100, n
    elif f == "D16":
        d = 60*total(0)
    elif f == "D18":
        d = 100*total(0)
    elif f in ("D20","D30"):
        d = sum(sum(r[0]) for r in reqs)
    elif f == "D22":
        d = 60*total(1)
    elif f == "D24":
        d = 1000*total(0)
    elif f == "D25":
        n, d = 12000-n, 6
    else:
        raise ValueError("missing native unit")
    check(d > 0)
    out = {"native": [n,d]}
    if f in ("D08","D28"):
        out["classes"] = [[sum(p[0] for p in row[k::2]),3] for k in (0,1)]
    return out


def _leaves(x, signed=False):
    if type(x) is list:
        for y in x:
            _leaves(y, signed)
    else:
        check(type(x) is int and (-2 if signed else 0) <= x < 2**53, "invalid quantity")


def survey(req):
    old, past, future, scale = req
    check(scale > 0)
    for series in (old,past,future):
        ints(series, 8, 1)
    classes = [b-a for a,b in zip(old, past)]
    check(sorted(classes) == [-3,-2,-1,0,0,1,2,3], "D26 transects")
    shocks = [x-y for x,y,d in zip(future,past,classes) if not d]
    check(abs(shocks[0]) >= 6 and sum(shocks) == 0, "D26 disturbance")
    return {d: x-y for x,y,d in zip(future,past,classes) if d}


def optimum(table):
    choices = [x for x,row in enumerate(table) if all(ok == 0 for _,ok in row)]
    check(2 <= len(choices) < 64, "trivial feasibility")
    values = {x:sum(loss for loss,_ in table[x]) for x in choices}
    check(max(values.values()) > min(values.values()), "trivial objective")
    return min(values, key=values.get)


def block_data(family, block, i, exam):
    req, choices = block["request"], block["options"]
    private = block.get("exam")
    if exam and private is not None:
        req = private
    _leaves(req)
    for choice in choices:
        _leaves(choice, family == "D26")
    if family in ("D08","D28"):
        check(req[0] == i % 2, "class missing")
    if family == "D01":
        cap, offset, k, state = req
        check(cap >= 10 and 0 <= offset <= 10 and state > 0)
        check(k in ((5,6) if exam else (1,2)), "D01 interior fixture")
        for limit, add, keep in choices:
            check(add <= 10 and limit in (cap, cap+1))
        if exam:
            check(req[:2] == block["request"][:2] and state != block["request"][3],
                  "D01 test or checkpoint separation")
    if family == "D26" and exam:
        history = block["request"]
        check(req[:2] != history[:2] and req[3] == history[3], "D26 distinct map pair")
        check(survey(req) == survey(history), "D26 drift stability")
    views = [reading(family, req, option, exam) for option in choices]
    pins = block["pins"]
    for bit in range(len(pins)):
        check(any(views[i] != views[i ^ (1 << bit)] for i in range(len(views))), "idle connection")
    return [views[local(pins, j)] for j in range(64)]


def table(task, exam=False):
    family, blocks = task["family"], seq(task["blocks"], 6)
    check(set(task) == {"family","group","site","blocks"} and family in FAMILIES, "task")
    check(whole(task["site"]) <= 2 and whole(task["group"]) < 128, "task address")
    unique, masks, cols = set(), set(), []
    for i, block in enumerate(blocks):
        fields = {"request","options","pins","name"}
        if family in ("D01","D26"):
            fields.add("exam")
        check(type(block) is dict and set(block) == fields, "block")
        name = block["name"]
        check(type(name) is str and name and name not in unique, "identifier")
        unique.add(name)
        pins = block["pins"]
        check(1 <= len(set(pins)) == len(pins) <= 3)
        ints(pins,len(pins),0,5)
        seq(block["options"], 1 << len(pins))
        masks.add(frozenset(pins))
        cols.append(block_data(family, block, i, exam))
    check(len(masks) == 6 and len(set().union(*masks)) == 6, "inactive or duplicate wiring")
    return [list(row) for row in zip(*cols)]


def verify_patch(task, action, row):
    # Evaluate auditor-generated templates only. Never execute source supplied by a candidate.
    program = artifact(task, action)
    for block, plan, reading_ in zip(task["blocks"], program["plans"], row, strict=True):
        cap, offset, k, state = block["exam"]
        scope = {"__builtins__": {"min":min,"max":max}}
        exec(compile(plan["source"],"<generated-bounded-template>","exec"),scope)
        saved = json.loads(canonical({"saved":state}))["saved"]
        check(scope["recover"](saved) == state and scope["quote"](1) == 0
              and scope["quote"](12*(cap+2)) == cap, "D01 regression or recovery")
        faults = sum(scope["quote"](j) != max(0,min((j+offset)//12,cap))
                     for j in range(k*12, k*12+24))
        check(reading_ == [faults,0] and faults == 0, "D01 requirements")


def verify_exam(task, data, best):
    family = task["family"]
    private = table(task, True) if family in ("D01","D26") else data
    if private is not data:
        check(optimum(private) == best, "hidden optimum")
        for j, col in enumerate(zip(*private)):
            check(len({p[0]-old[j][0] for p,old in zip(col,data)}) == 1)
            check(all(p[1] == old[j][1] for p,old in zip(col,data)), "held feasibility")
        if family == "D01":
            verify_patch(task, best, private[best])
    return private[best]


UNITS = {
  "D01": "accepted requirements",
  "D02": "mean class p99 ms",
  "D03": "cents/MWh",
  "D04": "kWh/1000 m3",
  "D05": "cents/m3",
  "D06": "kg CO2e/m3",
  "D07": "hours/episode",
  "D08": "mean district tail minutes",
  "D09": "lead minutes/delayed report",
  "D10": "cents/order",
  "D11": "misses/booking",
  "D12": "minutes/route",
  "D13": "cents/MWh",
  "D14": "kWh/job",
  "D15": "percent",
  "D16": "hours/good wafer",
  "D17": "late minutes/part",
  "D18": "kg/crew-day",
  "D19": "delay minutes/flight",
  "D20": "passenger-minutes/trip",
  "D21": "late minutes/train",
  "D22": "hours/container",
  "D23": "cents/delivered unit",
  "D24": "kWh/m3",
  "D25": "cents/hectare",
  "D26": "metres/transect",
  "D27": "resident-hours",
  "D28": "mean district p99 ms",
  "D29": "review minutes/closure",
  "D30": "basis points"
}


def native(task, row):
    measured = amount(task, row)
    n, d = measured["native"]
    return dict(loss=sum(p[0] for p in row), violations=sum(p[1] for p in row),
                numerator=n, denominator=d, unit=UNITS[task["family"]],
                classes=[dict(class_id=k, numerator=nk, denominator=dk)
                         for k,(nk,dk) in enumerate(measured.get("classes", []))])

