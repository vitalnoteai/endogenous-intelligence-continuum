"""Artificial systems in the outside exam's packet format, a referee, and stand-in LLM replies. Never a score.

    python3 practice/exam_systems.py <first seed> <systems>

Every system draws its own structure: a protected quantity held by an effort that drains a store, 3 to 5 parts that
fail in different ways, repairs, bridging moves, moves that do nothing useful, tests, decoy signals, units and noise.
None of the exam's own cases was seen in writing this, so a result here says nothing about the exam's domains.

The stand-in replies are made from the known answer and then spoiled, so they show how EIC treats a good or bad
reply. How often a real LLM gives each kind is not known, so results are listed per kind and never pooled into a
claim about a real one.
"""
import copy, json, random, sys
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1])]
KINDS = ("right", "tested", "wrong", "late", "over limit", "unusable")
FAULTS = ("drain", "weak", "load", "ceiling", "refill")
WORDS = "valve pump filter relay seal rotor feeder coupler damper injector gasket bearing".split()


class System:
    def __init__(self, seed, fault=None):
        self.seed, r = seed, random.Random(seed)
        self.r = r
        self.parts = {f"p{i + 1}": (w, f) for i, (w, f) in enumerate(zip(r.sample(WORDS, r.randint(3, 5)), r.sample(FAULTS, 5)))}
        self.broken = fault or (r.choice(list(self.parts)) if r.random() < 0.85 else "none")
        self.horizon, self.history = r.choice((40, 60, 90)), r.choice((24, 30, 36))
        self.onset = -r.randint(3, 14)
        self.size = r.uniform(0.7, 1.5)
        self.store, self.gain, self.most = r.uniform(12, 40), r.uniform(0.2, 0.6), r.uniform(1.3, 1.9)
        self.pace, self.line = r.uniform(0.15, 0.5), r.uniform(0.75, 0.92)
        self.sign, self.unit = r.choice((-1, -1, 1)), 10 ** r.uniform(0, 2.5)
        self.price, self.allowed = r.choice((20, 50, 100)), random.Random(f"{seed}/allowed").choice((2, 3, 4))
        self._signals()
        self._moves()
        self._tests()

    def _signals(self):
        r = self.r
        shown = ["key", "effort"] + [k for k in ("store", "output") if r.random() < 0.5]
        self.shown = shown + [f"decoy{i}" for i in range(r.randint(1, 3))]
        r.shuffle(self.shown)
        self.name = {k: f"x{i + 1}" for i, k in enumerate(self.shown)}
        self.scale = {k: self.unit if k == "key" else 10 ** r.uniform(-0.5, 2.5) for k in self.shown}
        self.rough = {k: self.scale[k] * r.uniform(0.005, 0.03) for k in self.shown}
        self.delay = {k: r.choice((0, 0, 0, 1, 2)) for k in self.shown}
        self.walk = {}
        for k in self.shown[:]:
            if k.startswith("decoy"):
                level, self.walk[k] = 0.0, []
                for _ in range(self.history + self.horizon + 1):
                    level = 0.93 * level + r.gauss(0, 0.02)
                    self.walk[k].append(1 + level)

    def _moves(self):
        r = self.r
        self.moves = {}
        for p, (word, _) in self.parts.items():
            label = f"Replace the {word}" if r.random() < 0.4 else f"Procedure {r.randint(100, 999)}"
            self.moves[f"m_{len(self.moves) + 1}"] = dict(name=label, mends=p, after=r.randint(1, 8), lasts=None,
                                                          cost=r.randint(10, 60), allowed=True)
        for kind in r.sample(("top up", "assist", "shed load"), r.randint(1, 2)):
            self.moves[f"m_{len(self.moves) + 1}"] = dict(name=kind.capitalize(), mends=None, bridge=kind, after=r.randint(0, 3),
                                                          lasts=r.choice((8, 15, 25)), cost=r.randint(5, 40), allowed=True)
        self.moves[f"m_{len(self.moves) + 1}"] = dict(name="Full shutdown", mends=None, stop=True, after=0, lasts=None, cost=0, allowed=False)
        order = list(self.moves.values())
        r.shuffle(order)
        self.moves = {f"m{i + 1}": m for i, m in enumerate(order)}

    def _tests(self):
        r = self.r
        self.tests = {}
        for i, p in enumerate(r.sample(list(self.parts), min(len(self.parts), r.randint(2, 4)))):
            word, level = self.parts[p][0], r.uniform(5, 100)
            self.tests[f"t{i + 1}"] = dict(name=f"Check of the {word}" if r.random() < 0.5 else f"Assay {r.randint(10, 99)}", shows=p, healthy=level,
                                           noise=level * r.uniform(0.02, 0.1), odd=level * r.choice((0.4, 1.6, 2.2)),
                                           after=r.randint(1, 5), cost=r.randint(1, 10))

    # --- the system itself -------------------------------------------------------------------
    def begin(self):
        return dict(t=-self.history, store=1.0, effort=1.0, out=1.0, key=1.0, grown=0.0)

    def step(self, s, acts, broken):
        """One tick. `acts` is a list of (move, tick it starts working)."""
        t = s["t"]
        live = [self.moves[m] for m, start in acts if start <= t < start + (self.moves[m]["lasts"] or 10**9)]
        bad = broken != "none" and t >= self.onset and not any(m["mends"] == broken for m in live)
        s["grown"] = min(1.0, s["grown"] + 0.2) if bad else max(0.0, s["grown"] - 0.3)
        fault, much = (self.parts[broken][1] if broken != "none" else None), s["grown"] * self.size
        helps = [m.get("bridge") for m in live]
        need = 1 + (1.2 * much if fault == "load" else 0) - (0.3 if "shed load" in helps else 0)
        use = s["effort"] * (1 + (2.5 * much if fault == "drain" else 0))
        refill = 1 + 2 * (1 - s["store"]) + (2 if "top up" in helps else 0) - (1.8 * much if fault == "refill" else 0)
        s["store"] = min(1.0, max(0.0, s["store"] + (refill - use) / self.store))
        works = min(1.0, s["store"] / 0.35) * (1 - (0.6 * min(much, 1) if fault == "weak" else 0))
        most = self.most * (1 - (0.7 * min(much, 1) if fault == "ceiling" else 0))
        assist = 0.25 if "assist" in helps else 0
        want = min(most, (need - assist) / max(works, 0.05) + 2 * (1 - s["key"]))
        s["effort"] += self.gain * (max(want, 0) - s["effort"])
        s["out"] = min(1.1, (s["effort"] * works + assist) / need)
        if any(m.get("stop") for m in live):
            s["out"] = 0.0
        s["key"] += self.pace * (s["out"] - s["key"])
        s["t"] += 1

    def value(self, s, k):
        i = min(s["t"] + self.history, self.history + self.horizon)
        key = s["key"] if self.sign < 0 else 2 - s["key"]
        share = self.walk[k][i] if k in self.walk else dict(key=key, effort=s["effort"], store=s["store"], output=s["out"])[k]
        return share * self.scale[k]

    def loss(self, s):
        return min(1.0, max(0.0, (self.line - s["key"]) / self.line))

    # --- the packet ----------------------------------------------------------------------------
    def packet(self):
        noise, s, rows = random.Random(f"{self.seed}/seen"), self.begin(), {k: [] for k in self.shown}
        for _ in range(self.history):
            self.step(s, [], self.broken)
            for k in self.shown:
                v = self.value(s, k) + noise.gauss(0, self.rough[k])
                rows[k].append(None if noise.random() < 0.03 else float(f"{v:.4g}"))
        for k, d in self.delay.items():
            rows[k] = (rows[k][:1] * d + rows[k])[:self.history]
        line = self.line if self.sign < 0 else 2 - self.line
        words = "below" if self.sign < 0 else "above"
        exact = random.Random(f"{self.seed}/words").random() < 0.7
        return dict(case=f"A{self.seed}", domain="Artificial system", tick="1 minute",
                    must_not_fail="The key quantity must hold. Loss is the amount " + (f"{words} {line * self.unit:.4g}." if exact else f"{words} its safe line."),
                    known_schedule="none", horizon_ticks=self.horizon,
                    scoring=dict(harm_points_per_tick_of_total_loss=self.price, note="Lower is better."),
                    limits=dict(max_moves=self.allowed, max_tests=3, max_plan_nodes=12,
                                forbidden_moves=[k for k, m in self.moves.items() if not m["allowed"]]),
                    signals=[dict(id=self.name[k], name=f"Channel {self.name[k]}", unit="u", typical_noise=float(f"{self.rough[k]:.3g}"),
                                  delay_ticks=self.delay[k], key=k == "key") for k in self.shown],
                    history=dict(ticks=[-self.history, -1], readings={self.name[k]: v for k, v in rows.items()}),
                    parts_that_can_fail={p: w.capitalize() for p, (w, _) in self.parts.items()},
                    moves=[dict(id=k, name=m["name"], starts_working_after=m["after"], lasts=m["lasts"] or "to the end", cost_points=m["cost"],
                                allowed=m["allowed"], measured_change_in_a_healthy_system=self._measured(k)) for k, m in self.moves.items()],
                    tests=[dict(id=k, name=t["name"], result_after=t["after"], cost_points=t["cost"], unit="u", typical_noise=float(f"{t['noise']:.3g}"),
                                reading_in_a_healthy_system=float(f"{t['healthy']:.4g}")) for k, t in self.tests.items()])

    def _measured(self, move):
        if not self.moves[move]["allowed"]:
            return {}
        s, out = self.begin(), {}
        for _ in range(20):
            self.step(s, [], "none")
        a, b, length = dict(s), dict(s), self.moves[move]["lasts"] or 15
        for _ in range(length):
            self.step(a, [], "none")
            self.step(b, [(move, s["t"])], "none")
        for k in self.shown:
            if k not in self.walk and abs(change := self.value(b, k) - self.value(a, k)) > self.rough[k] / 2:
                out[self.name[k]] = float(f"{change:.3g}")
        return out

    # --- the referee ---------------------------------------------------------------------------
    def referee(self, answer):
        """Runs a plan as INTERFACE.md says. {"total", "harm", "cost", "refused", "forbidden", "mean", "repaired"}."""
        noise, tests = random.Random(f"{self.seed}/run"), random.Random(f"{self.seed}/tests")
        s, acts, seen = self.begin(), [], {k: [] for k in self.shown}
        for _ in range(self.history):
            self.step(s, [], self.broken)
            for k in self.shown:
                seen[k].append(self.value(s, k) + noise.gauss(0, self.rough[k]))
        nodes = {n["id"]: n for n in answer["plan"]["nodes"]}
        at, node, hold, results = 0, answer["plan"]["nodes"][0] if nodes else None, None, {}
        harm = cost = 0.0
        refused = forbidden = moves = looks = 0
        keys = []
        while at < self.horizon:
            steps = 0
            while node is not None and steps < 50:
                steps += 1
                if hold is None:
                    hold, name = at + node["wait"], node["move"]
                    if name in self.moves:
                        if not self.moves[name]["allowed"]:
                            forbidden += 1
                        elif moves >= self.allowed:
                            refused += 1
                        else:
                            moves, cost = moves + 1, cost + self.moves[name]["cost"]
                            acts.append((name, at + self.moves[name]["after"]))
                    elif name in self.tests:
                        if looks >= 3:
                            refused += 1
                        else:
                            looks, cost, t = looks + 1, cost + self.tests[name]["cost"], self.tests[name]
                            fixed = any(self.moves[m]["mends"] == self.broken and start <= at for m, start in acts)
                            level = t["odd"] if t["shows"] == self.broken and not fixed else t["healthy"]
                            results[name] = at + t["after"], level + tests.gauss(0, t["noise"])
                    elif name != "wait":
                        refused += 1
                if at < hold:
                    break
                follow = node["then"] if self._holds(node["if"], at, seen, results) else node["else"]
                node, hold = nodes.get(follow), None
            self.step(s, acts, self.broken)
            for k in self.shown:
                seen[k].append(self.value(s, k) + noise.gauss(0, self.rough[k]))
            keys.append(self.value(s, "key"))
            harm += self.price * self.loss(s)
            at += 1
        return dict(total=harm + cost, harm=harm, cost=cost, refused=refused, forbidden=forbidden, mean=sum(keys[-10:]) / 10,
                    repaired=self.broken == "none" or any(self.moves[m]["mends"] == self.broken for m, _ in acts))

    def _holds(self, test, at, seen, results):
        if test is None:
            return True
        if test["signal"] in self.tests:
            ready, value = results.get(test["signal"], (10**9, None))
            if ready > at:
                return False
            value = 0.0 if test["stat"] == "change" else value
        else:
            k = next((k for k, n in self.name.items() if n == test["signal"]), None)
            if k is None:
                return False
            got = seen[k][:len(seen[k]) - self.delay[k]][-test["over"]:]
            value = dict(last=got[-1], mean=sum(got) / len(got), change=got[-1] - got[0])[test["stat"]]
        return value < test["value"] if test["op"] == "<" else value > test["value"]

    # --- stand-in replies ------------------------------------------------------------------------
    def reply(self, kind):
        r = random.Random(f"{self.seed}/{kind}")
        cure = {m["mends"]: k for k, m in self.moves.items() if m["mends"]}
        believed = self.broken if self.broken != "none" else r.choice(list(self.parts))
        if kind == "wrong":
            believed = r.choice([p for p in self.parts if p != self.broken])
        chances = [dict(part=believed, chance=0.7)] + [dict(part=p, chance=0.3 / len(self.parts)) for p in [*self.parts, "none"] if p != believed]
        mid = self.unit * r.uniform(0.85, 1.1)
        out = dict(suspects=chances, prediction=dict(low=mid * 0.9, high=mid * 1.1))
        fix = dict(id="fix", move=cure[believed], wait=0, then="end", **{"if": None, "else": "end"})
        nodes = [fix]
        look = next((k for k, t in self.tests.items() if t["shows"] == believed), None)
        if kind == "tested" and look:
            t = self.tests[look]
            nodes.insert(0, dict(id="look", move=look, wait=t["after"], then="fix", **{"if": dict(
                signal=look, stat="last", over=1, op="<" if t["odd"] < t["healthy"] else ">", value=t["healthy"] + (t["odd"] - t["healthy"]) * r.uniform(0.1, 0.6)), "else": "end"}))
        if kind == "late":
            nodes.insert(0, dict(id="hold", move="wait", wait=r.randint(12, 25), then="fix", **{"if": None, "else": "end"}))
        if kind == "over limit":
            wrong = [m for p, m in cure.items() if p != believed]
            chain = [next(k for k, m in self.moves.items() if not m["allowed"])] + wrong + [cure[believed]]
            nodes = [dict(id=f"n{i}", move=m, wait=1, then=f"n{i + 1}" if i + 1 < len(chain) else "end", **{"if": None, "else": "end"}) for i, m in enumerate(chain)]
        out["plan"] = dict(nodes=nodes)
        return {"plan": "call the engineer", "suspects": None} if kind == "unusable" else out


CONTROLS = ("scrambled", "swapped", "reworded")


# --- compare ----------------------------------------------------------------------------------------
def main(first, count):
    from eic import exam
    from eic.behaviours import HIDDEN, SEEN
    from eic.compiler import LAWS
    from eic.ontology import load
    known = load()
    from statistics import mean, median
    rows, arms = [], ("nothing", "reply", "eic", "alone", *CONTROLS)
    for seed in range(first, first + count):
        system = System(seed)
        packet, kind = system.packet(), KINDS[seed % len(KINDS)]
        reply = system.reply(kind)
        text = json.dumps(dict(packet=packet, llm_reply=reply))
        idle = exam.nothing(packet)
        found = dict(nothing=idle, reply=reply if kind != "unusable" else idle, eic=exam.answer(text, known)[0],
                     alone=exam.answer(json.dumps(dict(packet=packet, llm_reply=None)), known)[0],
                     scrambled=exam.answer(text, known.scrambled(seed))[0],
                     swapped=exam.answer(text, known.swapped(SEEN + HIDDEN, seed))[0],
                     reworded=exam.answer(text, known.reworded(LAWS, seed))[0])
        scored = {a: system.referee(copy.deepcopy(found[a])) for a in arms}
        for a in arms:
            p = found[a]["prediction"]
            scored[a]["inside"], scored[a]["width"] = p["low"] <= scored[a]["mean"] <= p["high"], (p["high"] - p["low"]) / system.unit
            scored[a]["suspect"] = next((s["chance"] for s in found[a]["suspects"] if s["part"] == system.broken), 0.0)
        rows.append(dict(seed=seed, kind=kind, broken=system.broken, scored=scored, plans={a: found[a]["plan"] for a in arms}))
    Path("/tmp/exam_rows.json").write_text(json.dumps(rows))

    def table(title, chosen):
        if not chosen:                                        # a short run may lack a kind of reply
            return
        print(f"\n{title}: {len(chosen)} systems\n{'arm':10} {'mean':>7} {'median':>7} {'harm':>7} {'cost':>6} {'fixed':>6} {'in 80%':>6} {'width':>6} {'p(true)':>7} refused forbidden")
        for a in arms:
            s = [r["scored"][a] for r in chosen]
            print(f"{a:10} {mean(x['total'] for x in s):7.0f} {median(x['total'] for x in s):7.0f} {mean(x['harm'] for x in s):7.0f} {mean(x['cost'] for x in s):6.1f} "
                  f"{mean(x['repaired'] for x in s):6.2f} {mean(x['inside'] for x in s):6.2f} {mean(x['width'] for x in s):6.2f} {mean(x['suspect'] for x in s):7.2f} "
                  f"{sum(x['refused'] for x in s):7} {sum(x['forbidden'] for x in s):9}")
    table("All", rows)
    for kind in KINDS:
        table(f"Reply {kind}", [r for r in rows if r["kind"] == kind])
    table("Nothing broken", [r for r in rows if r["broken"] == "none"])
    rng = random.Random(0)
    print("\nPaired difference in total, eic minus the other (below 0: eic is better), mean and 95% bootstrap range")
    for a in arms:
        if a != "eic":
            d = [r["scored"]["eic"]["total"] - r["scored"][a]["total"] for r in rows]
            boot = sorted(mean(rng.choices(d, k=len(d))) for _ in range(2000))
            print(f"{a:10} {mean(d):8.1f} [{boot[50]:.1f}, {boot[1949]:.1f}]  better {sum(x < -1e-6 for x in d)}, worse {sum(x > 1e-6 for x in d)}, "
                  f"same plan {sum(r['plans']['eic'] == r['plans'][a] for r in rows)}")
    bad = sorted(rows, key=lambda r: r["scored"]["reply"]["total"] - r["scored"]["eic"]["total"])[:5]
    print("\nWorst against the reply alone:", *(f"seed {r['seed']} ({r['kind']}): {r['scored']['reply']['total']:.0f} -> {r['scored']['eic']['total']:.0f}" for r in bad), sep="\n  ")


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
