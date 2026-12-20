"""Independent P3 evaluator using exact arithmetic and the stand-alone P1 equations."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
P1 = "4e54eb84afde80edefe4d75c141200b9ef34dd18518120d914fa144d4d57bd91"
PROTOCOL = "9f3f615159e8c4ddaa42f7c6ded053f11d0de324307cc2351f28272a77f012c4"
N, S, BUDGET, GROUPS = 12, 8, 3, 32
ALL = (1 << N) - 1
TRIPLES = tuple(itertools.combinations(range(S), BUDGET))
PRACTICAL = ("no_test", "fixed", "random", "entropy", "one_step", "best_fixed")
METHODS = ("candidate",) + PRACTICAL + ("adaptive", "full_information")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def oracle():
    path = HERE / "regrade.py"
    check(sha(path.read_bytes()) == P1, "P1 source digest mismatch")
    check(sha((HERE / "P3_REGISTRATION.md").read_bytes()) == PROTOCOL, "registration digest mismatch")
    spec = importlib.util.spec_from_file_location("p3_service_equations", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


g = oracle()


def require_list(value, length, name):
    check(type(value) is list and len(value) == length, f"{name} must have {length} entries")


def index_rows(rows, fields):
    require_list(rows, len(g.SERVICES)*GROUPS, "study")
    result = {}
    for r in rows:
        g.exact_keys(r, ("domain", "group", *fields))
        k = (r["domain"], r["group"])
        check(k[0] in g.SERVICES and type(k[1]) is int and 0 <= k[1] < GROUPS, "invalid service or group")
        check(k not in result, f"repeated {k}")
        result[k] = r
    return result


def cost(task, plan):
    if task["kind"] == "tank":
        check(all(type(x) is int and x in task["flows"] for x in plan), "illegal flow")
        value = g.water(task, plan)
    else:
        jobs = {j["id"]: j for j in task["jobs"]}
        check(all(type(x) is str for x in plan) and set(plan) == set(jobs), "unknown, missing or repeated job")
        value = g.jobs(task, [jobs[k] for k in plan])
    check(value is not None, "common plan violates constraints")
    return value


def cost_table(row):
    worlds, plans, sensors = row["worlds"], row["plans"], row["sensors"]
    require_list(worlds, N, "worlds")
    require_list(sensors, S, "sensors")
    check(type(plans) is list and 10 <= len(plans) <= 14, "expected 10 to 14 common plans")
    for plan in plans:
        require_list(plan, 5, "plan")
    check(len(set(map(g.canonical, plans))) == len(plans), "duplicate plan")
    for bits in sensors:
        require_list(bits, N, "binary outcomes")
        check(all(type(b) in (int, bool) and b in (0, 1) for b in bits), "nonbinary observation")
    matrix = []
    for i, task in enumerate(worlds):
        check(g.validate_task(task, row["domain"]) is None, "incomplete hypothesis")
        try:
            matrix.append([cost(task, plan) for plan in plans])
        except ValueError as exc:
            raise ValueError(f"world {i} {exc}") from exc
    return matrix


def exact(x):
    """JSON integer or an exact rational string for non-integral statistics."""
    f = Fraction(x)
    return f.numerator if f.denominator == 1 else str(f)


def number(x):
    return {"exact": exact(x), "decimal": round(float(x), 9)}


class Group:
    def __init__(self, matrix, sensors):
        self.matrix = matrix
        self.arms = range(len(matrix[0]))
        self.sensors = sensors
        self.yes = [sum(int(value) << i for i, value in enumerate(bits)) for bits in sensors]
        self.floor = [min(row) for row in matrix]
        self.members = lru_cache(None)(self._members)
        self.leaf = lru_cache(None)(self._leaf)
        self.controls = lru_cache(None)(self._controls)

    @staticmethod
    def _members(mask):
        return tuple(i for i in range(N) if mask & (1 << i))

    def _leaf(self, mask):
        """Minimum aggregate and its first plan index."""
        return min((sum(self.matrix[w][a] for w in self.members(mask)), a) for a in self.arms)

    def splits(self, mask):
        # Previously used tests are constant on surviving worlds. Skipping
        # constant tests therefore excludes all repeated observations.
        for index, bitset in enumerate(self.yes):
            active = mask & bitset
            if 0 < active < mask:
                yield index, mask ^ active, active

    def _controls(self, name, mask, left):
        leaf, _ = self.leaf(mask)
        if not left or leaf == sum(self.floor[i] for i in self.members(mask)):
            return leaf, None
        candidates = list(self.splits(mask))
        if not candidates:
            return leaf, None

        def descendants(i, a, b):
            return self.controls(name, a, left-1)[0] + self.controls(name, b, left-1)[0], i

        if name == "adaptive":
            return min(descendants(*parts) for parts in candidates)
        if name == "entropy":
            key = lambda parts: (abs(parts[1].bit_count() - parts[2].bit_count()), parts[0])
        elif name == "one_step":
            key = lambda parts: (self.leaf(parts[1])[0] + self.leaf(parts[2])[0], parts[0])
        else:
            raise ValueError("unknown adaptive method")
        return descendants(*min(candidates, key=key))

    def fixed(self, triple):
        partition = defaultdict(int)
        for w in range(N):
            observation = tuple(self.sensors[k][w] for k in triple)
            partition[observation] |= 1 << w
        return sum(self.leaf(cell)[0] for cell in partition.values())

    def references(self):
        totals = [(self.fixed(triple), triple) for triple in TRIPLES]
        strongest, indices = min(totals)
        results = {
            "full_information": sum(self.floor), "no_test": self.leaf(ALL)[0],
            "fixed": totals[0][0], "best_fixed": strongest,
            "random": Fraction(sum(s for s, _ in totals), len(totals)),
        }
        for method in ("adaptive", "entropy", "one_step"):
            results[method] = self.controls(method, ALL, BUDGET)[0]
        check(results["full_information"] <= results["adaptive"] <= min(results[k] for k in PRACTICAL),
              "adaptive bound inconsistent")
        return results, list(indices)

    def canonical_path(self, w):
        mask = ALL
        sensors = []
        for left in range(BUDGET, 0, -1):
            _, i = self.controls("adaptive", mask, left)
            if i is None:
                break
            sensors.append(i)
            mask &= self.yes[i] if self.sensors[i][w] else ALL ^ self.yes[i]
        return {"tests": sensors, "plan": self.leaf(mask)[1]}

    def assess_paths(self, decisions):
        require_list(decisions, N, "decisions")
        nodes, leaves = {}, defaultdict(list)
        total = used = different = 0
        lengths = Counter()
        by_world = []
        for w, decision in enumerate(decisions):
            g.exact_keys(decision, ("tests", "plan"))
            t, a = decision["tests"], decision["plan"]
            check(type(t) is list and len(t) <= BUDGET, "excess tests or wrong sequence type")
            check(all(type(k) is int and 0 <= k < S for k in t), "unknown sensor")
            check(len(t) == len(set(t)), "repeated sensor")
            check(type(a) is int and a in self.arms, "unknown plan")
            path = ()
            for action in [("sense", k) for k in t] + [("choose", a)]:
                check(nodes.setdefault(path, action) == action, f"decision anticipates an unseen outcome in world {w}")
                if action[0] == "sense":
                    idx = action[1]
                    path += ((idx, int(self.sensors[idx][w])),)
            leaves[path].append(w)
            total += self.matrix[w][a]
            used += len(t)
            lengths[len(t)] += 1
            different += t != self.canonical_path(w)["tests"]
            by_world.append(self.matrix[w][a])
        tie_violations = 0
        for path, worlds in leaves.items():
            plan = nodes[path][1]
            submitted = sum(self.matrix[w][plan] for w in worlds)
            if any(sum(self.matrix[w][i] for w in worlds) == submitted for i in range(plan)):
                tie_violations += 1
        return total, {
            "world_losses": by_world, "observations": used, "path_lengths": dict(sorted(lengths.items())),
            "terminal_histories": len(leaves), "plan_tie_errors": tie_violations,
            "paths_differing_from_canonical_optimum": different,
        }


def evaluate_group(case, decisions):
    table = cost_table(case)
    group = Group(table, case["sensors"])
    losses, strongest = group.references()
    losses["candidate"], audit = group.assess_paths(decisions)
    check(losses["candidate"] >= losses["adaptive"], "submitted decisions beat the mathematical lower bound")
    return {
        "group": case["group"], "plan_count": len(case["plans"]), "best_fixed_tests": strongest,
        "cost_table_sha256": sha(g.canonical(table).encode()), "audit": audit,
        "loss": {k: exact(losses[k]) for k in METHODS},
        "regret": {k: exact(losses[k] - losses["full_information"]) for k in METHODS},
        "difference": {k: exact(losses[k] - losses["candidate"]) for k in PRACTICAL + ("adaptive",)},
    }


def aggregate(rows):
    check(len(rows) == GROUPS, "wrong number of groups")
    means, differences = {}, {}
    for k in METHODS:
        loss = sum(Fraction(row["loss"][k]) for row in rows)/GROUPS
        regret = sum(Fraction(row["regret"][k]) for row in rows)/GROUPS
        means[k] = {"loss_per_group": number(loss), "regret_per_group": number(regret),
                    "regret_per_world": number(regret/N)}
    for k in PRACTICAL + ("adaptive",):
        change = [Fraction(row["difference"][k]) for row in rows]
        differences[k] = {
            "mean_gain": number(sum(change)/GROUPS), "sum_gain": number(sum(change)),
            "better": sum(x > 0 for x in change), "tied": change.count(0),
            "worse": sum(x < 0 for x in change),
        }
    checks = {
        "strict_improvement_vs_all_six_controls": all(Fraction(differences[k]["sum_gain"]["exact"]) > 0
                                                      for k in PRACTICAL),
        "every_group_at_adaptive_optimum": differences["adaptive"]["tied"] == GROUPS,
        "lowest_index_plan_ties": not any(row["audit"]["plan_tie_errors"] for row in rows),
    }
    return {"means": means, "comparisons": differences, "checks": checks,
            "candidate_tests": sum(r["audit"]["observations"] for r in rows),
            "common_world_plan_checks": sum(N*r["plan_count"] for r in rows),
            "passed": all(checks.values())}


def grade(tasks, decisions):
    data = index_rows(tasks, ("worlds", "plans", "sensors"))
    attempts = index_rows(decisions, ("decisions",))
    check(set(data) == set(attempts), "mismatched group keys")
    seen, services = set(), {}
    for domain in g.SERVICES:
        rows = []
        for i in range(GROUPS):
            r = data[domain, i]
            key = g.canonical([r["worlds"], r["plans"], r["sensors"]])
            check(key not in seen, "repeated identical trial inputs")
            seen.add(key)
            try:
                rows.append(evaluate_group(r, attempts[domain, i]["decisions"]))
            except (ValueError, KeyError, IndexError, TypeError) as exc:
                raise ValueError(f"{domain} group {i} {exc}") from exc
        services[domain] = dict(aggregate(rows), groups=rows,
                                unit="kWh" if domain == "D04" else "total late minutes")
    passed = all(section["passed"] for section in services.values())
    return {
        "scope": "P3 offline service-1 plan selection on a finite supplied hypothesis and action set.",
        "decision": "PASS" if passed else "HOLD", "groups_per_service": GROUPS, "worlds_per_group": N,
        "max_distinct_tests": BUDGET, "observation_price": 0, "uniform_random_triples": len(TRIPLES),
        "services": services,
        "limits": [
            "World traces must be jointly consistent with observations. Trace consistency cannot establish absence of hidden access.",
            "The exact oracle covers only supplied plans, worlds and sensors with up to three zero-price observations.",
            "Mean gains are descriptive over registered groups. They establish neither field performance nor independent institutional certification."
        ]
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tasks", type=Path)
    parser.add_argument("decisions", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    tasks, task_sha = g.read(args.tasks)
    decisions, decision_sha = g.read(args.decisions)
    report = grade(tasks, decisions)
    report["sha256"] = dict(tasks=task_sha, decisions=decision_sha, p1_oracle=P1, protocol=PROTOCOL,
                            grader=sha(Path(__file__).read_bytes()))
    text = json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if args.out is None:
        print(text, end="")
    else:
        args.out.write_bytes(text.encode("ascii"))
        print(report["decision"], {d: v["checks"] for d, v in report["services"].items()})
    if report["decision"] != "PASS":
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, IndexError, TypeError, OSError, EOFError) as err:
        sys.exit(f"HOLD: rejected evidence: {err}")
