"""Finite relational plans. Build candidates dynamically from the brief's obligations."""
from collections import Counter
from itertools import combinations, pairwise
import operator

from .materials import ensure, number

TESTS = {"eq": operator.eq, "ne": operator.ne, "ge": operator.ge,
         "le": operator.le, "gt": operator.gt, "lt": operator.lt}


def comparable(value):
    ensure(value is not None, "A required measurement is missing.")
    return value.lower() if isinstance(value, str) else value


def holds(left, relation, right):
    return TESTS[relation](comparable(left), comparable(right))


def slots(rules, kind):
    return {k.split(":")[1]: v for k, v in rules.items() if k.startswith(kind+":")}


def bounds(rules, kind):
    return [(k.split(":")[1], *v) for k, v in rules.items() if k.startswith(kind+":")]


class Search:
    def __init__(self, rows, rules, edges, blocked, blanks, effort):
        self.rows, self.rules, self.edges, self.effort = rows, rules, edges, effort
        self.trace = effort.trace
        self.failures = Counter()
        self.forced = {k for k,v in slots(rules, "take").items() if v}
        self.unique = list(slots(rules, "distinct"))
        self.neighbor = list(slots(rules, "adjacent"))
        self.per = slots(rules, "per")
        self.groups = rules.get("groups", 0)
        self.total = bounds(rules, "total")
        self.goals = rules.get("objectives", [])
        self.order = (self.neighbor or any(key in rules for key in ("sequence", "first", "last", "precedence",
                                                                    "apart", "path"))
                      or any(mode == "delta" for mode,_,_ in self.goals))
        ensure(not (self.groups and self.order), "Grouping and sequencing require separate deliverables.")
        ensure(("group" in rules["columns"]) == bool(self.groups) or "group" in next(iter(rows.values())),
               "Group assignments need a group column.")
        ensure(not rules.get("separate") or self.groups, "State how many groups are needed.")
        ensure(not rules.get("unknown") or blanks, "State which missing field to infer.")
        ensure(not rules.get("path") or ("first" in rules and "last" in rules), "Provide both path endpoints.")
        ensure(not ("sort" in rules and self.order), "A fixed sort conflicts with an ordered search.")
        omit = list(slots(rules, "omit"))
        checks = bounds(rules, "row")
        self.ids = []
        for key, row in rows.items():
            if key in blocked or rules.get("take:"+key) is False or (rules.get("unknown") and key not in blanks):
                self.failures["excluded"] += 1
            elif any(row[h] is None for h in omit):
                self.failures["missing"] += 1
            elif not all(holds(row[h], op, v) for h,op,v in checks):
                self.failures["eligibility"] += 1
            else:
                self.ids.append(key)
        self.ids.sort()
        ensure(self.forced.issubset(self.ids), "A required entry is excluded by another condition.")
        self.categories = {h:{comparable(r[h]) for r in rows.values()} for h in self.per if h != "group"}
        sizes = {self.per[h]*len(cats) for h,cats in self.categories.items()}
        if "size" in rules:
            sizes.add(len(self.ids) if rules["size"] == "all" else rules["size"])
        if self.groups:
            ensure(1 <= self.groups <= len(self.ids), "There must be at least one entry per group.")
            sizes.add(len(self.ids))
            if "group" in self.per:
                sizes.add(self.groups*self.per["group"])
        ensure(len(sizes) <= 1, "The requested totals disagree.")
        self.size = next(iter(sizes), None if "path" in rules or "subset" in rules else len(self.ids))
        ensure(self.size is None or 1 <= self.size <= len(self.ids), "Insufficient eligible entries.")
        self.trace.update(eligible=len(self.ids), decisions=len(rows), links=len(edges),
                          search="partition" if self.groups else "sequence" if self.order else "selection")
        self.conflicts = edges | {(b,a) for a,b in edges}

    def rejection(self, plan, groups):
        """Recheck a whole proposed artifact independently of prefix pruning."""
        selected = set(plan)
        if not plan or len(plan) != len(selected) or not selected.issubset(self.ids):
            return "membership"
        if self.size and len(plan) != self.size or not self.forced <= selected:
            return "coverage"
        for h in self.unique:
            if len({comparable(self.rows[k][h]) for k in plan}) != len(plan):
                return "distinct"
        for h,categories in self.categories.items():
            if Counter(comparable(self.rows[k][h]) for k in plan) != dict.fromkeys(categories, self.per[h]):
                return "distribution"
        for h,op,v in self.total:
            if not holds(number(sum(number(self.rows[k][h]) for k in plan)), op, v):
                return "total"
        if self.groups:
            if set(groups) != selected or set(groups.values()) != set(range(1,self.groups+1)):
                return "assignment"
            if "group" in self.per and any(c != self.per["group"] for c in Counter(groups.values()).values()):
                return "group size"
        pos = {k:i for i,k in enumerate(plan)}
        for a,b in self.edges:
            if a not in selected or b not in selected:
                continue
            if self.rules.get("incompatible"):
                return "incompatible"
            if self.rules.get("separate") and groups[a] == groups[b]:
                return "same group"
            if self.rules.get("precedence") and pos[b] <= pos[a]:
                return "precedence"
            if self.rules.get("apart") and abs(pos[b]-pos[a]) == 1:
                return "linked neighbors"
        if plan[0] != self.rules.get("first",plan[0]) or plan[-1] != self.rules.get("last",plan[-1]):
            return "endpoints"
        for a,b in pairwise(plan):
            if self.rules.get("path") and (a,b) not in self.edges:
                return "step"
            if any(comparable(self.rows[a][h]) == comparable(self.rows[b][h]) for h in self.neighbor):
                return "neighbors"
        return ""

    def score(self, plan, groups):
        score = []
        if self.rules.get("subset") and self.size is None:
            score.append(len(plan))
        for mode,h,sign in self.goals:
            values = [number(self.rows[k][h]) for k in plan] if h else []
            if mode == "peak":
                ensure(groups, "Group totals need a partition.")
                totals = Counter()
                for key,value in zip(plan,values):
                    totals[groups[key]] += value
                measure_value = max(totals.values())
            elif mode == "delta":
                measure_value = sum(abs(a-b) for a,b in pairwise(values))
            elif mode == "count":
                measure_value = len(plan)
            else:
                measure_value = sum(values)
            score.append(sign*number(measure_value))
        return tuple(score)

    def choices(self):
        if self.groups:
            yield from self.assign({}, Counter())
        elif self.order:
            yield from self.paths(())
        else:
            for n in ([self.size] if self.size else range(1, len(self.ids)+1)):
                for plan in combinations(self.ids, n):
                    self.effort.spend()
                    yield plan, {}

    def assign(self, groups, sizes):
        self.effort.spend()
        if len(groups) == len(self.ids):
            yield tuple(self.ids), groups.copy()
            return
        key = self.ids[len(groups)]
        # Group labels are interchangeable. Only introduce the next unused label.
        for g in range(1, min(self.groups, max(groups.values(), default=0)+1)+1):
            if sizes[g] >= self.per.get("group",len(self.ids)):
                self.failures["group size"] += 1
                continue
            if self.rules.get("separate") and any(v == g and (key,k) in self.conflicts for k,v in groups.items()):
                self.failures["same group"] += 1
                continue
            groups[key] = g
            sizes[g] += 1
            yield from self.assign(groups,sizes)
            sizes[g] -= 1
            del groups[key]

    def paths(self, prefix):
        self.effort.spend()
        if self.size and len(prefix) == self.size or prefix and self.rules.get("path") and prefix[-1] == self.rules["last"]:
            yield prefix, {}
            return
        if not self.size and prefix and not self.rules.get("path"):
            yield prefix, {}
        for key in self.ids:
            if key in prefix:
                continue
            if not prefix and key != self.rules.get("first",key):
                continue
            if self.size and key == self.rules.get("last") and len(prefix)+1 != self.size:
                continue
            if self.rules.get("precedence") and any((key,p) in self.edges for p in prefix):
                self.failures["precedence"] += 1
                continue
            if prefix:
                pair = prefix[-1], key
                if self.rules.get("path") and pair not in self.edges:
                    self.failures["step"] += 1
                    continue
                if self.rules.get("apart") and pair in self.conflicts:
                    self.failures["linked neighbors"] += 1
                    continue
                if any(comparable(self.rows[key][h]) == comparable(self.rows[prefix[-1]][h]) for h in self.neighbor):
                    self.failures["neighbors"] += 1
                    continue
            yield from self.paths(prefix+(key,))

    def solve(self):
        best = None
        chosen = None
        improvements = 0
        for plan,groups in self.choices():
            reason = self.rejection(plan,groups)
            if reason:
                self.failures[reason] += 1
                continue
            self.trace["feasible"] += 1
            key = self.score(plan,groups), plan, tuple(groups.values())
            if best is None or key < best:
                best, chosen = key, (plan,groups)
                improvements += 1
        self.trace.update(rejected=dict(self.failures), improvements=improvements)
        ensure(chosen is not None, "No complete proposal satisfies the active requirements.")
        plan, groups = chosen
        if "sort" in self.rules:
            field,direction = self.rules["sort"]
            order = dict(zip(self.rows, range(len(self.rows))))
            plan = tuple(sorted(plan, key=lambda k: order[k] if field == "source" else comparable(self.rows[k][field]),
                                reverse=direction < 0))
        ensure(not self.rejection(plan,groups) and self.score(plan,groups) == best[0], "Final plan recheck failed.")
        self.trace["selected"] = list(plan)
        self.trace["comparison"] = list(best[0])
        return plan, groups
