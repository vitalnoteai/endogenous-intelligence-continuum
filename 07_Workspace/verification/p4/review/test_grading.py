"""Synthetic controls for the independent P4 grader. No candidate or custody data."""
import copy
from fractions import Fraction
import importlib.util
from pathlib import Path
import random
import unittest

HERE = Path(__file__).resolve().parent


def load(stem):
    spec = importlib.util.spec_from_file_location(stem,HERE/(stem+".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


v = load("p4_grade")
checks = load("diagnostic_checks")
program = dict(reduce="sum",op="abs",hop=1,a=1,b=1)


def training():
    rng = random.Random(987654)
    rows = []
    while len(rows)<32:
        n = rng.randint(7,14)
        graph = dict(values=[[i%3,i+1,20-i] for i in range(n)],
                     links=[[rng.randrange(n) for _ in range(n)] for _ in range(2)])
        costs = [sum(abs(i-j) for i,j in enumerate(slot)) for slot in graph["links"]]
        if costs[0] != costs[1]:
            rows.append(dict(graph=graph,label=costs.index(max(costs))))
    return rows


def market(domain):
    kind,unit,_ = v.s.SERVICES[domain]
    t = dict(kind=kind,unit=unit,version="service-1")
    if domain=="D04":
        t.update(capacity=900,initial=500,minimum_head=2,demand=[200]*5,flows=[0,100,200,300,400])
        plans = [[300,100,200,200,200],[100,300,200,200,200]]
        worlds = [dict(t,rates=a+[2,2,2]) for a in ([1,3],[3,1])]
    else:
        jobs = [dict(id=str(i),release=0,duration=2,due=60) for i in range(5)]
        t.update(horizon=60,jobs=jobs)
        if domain=="D17":
            for j in jobs:
                j.update(batch=1,energy=1,scrap=0)
            t.update(scrap_cap=0,energy_cap=8,setup=1)
        else:
            t.update(yard=4,separation=1)
        worlds = [copy.deepcopy(t),copy.deepcopy(t)]
        worlds[0]["jobs"][0]["due"] = 2
        worlds[1]["jobs"][-1]["due"] = 2
        plans = [list("01234"),list("43210")]
    return worlds,plans


def example(domain):
    worlds,plans = market(domain)
    train = training()
    for i in range(1,7):
        row = train[i]
        train[i+6] = dict(graph=dict(values=row["graph"]["values"],
                            links=row["graph"]["links"][::-1]), label=1-row["label"])
    case = dict(domain=domain,group=0,worlds=worlds,plans=plans,sources=[train]*3,target=train,
                probe=train[0]["graph"],tests=[r["graph"] for r in train[1:7]])
    keys = dict(domain=domain,group=0,probe=train[0]["label"],tests=[r["label"] for r in train[1:7]])
    parents = dict(domain=domain,group=0,programs=[program]*3)
    arms = {}
    exact = [[(x + side + seen + keys["probe"])%2 for x in keys["tests"] for side in (0,1)] for seen in (0,1)]
    for name in v.ARMS:
        measured = name not in ("original","withheld")
        code = None if name in ("original","old","representation") else program
        arms[name] = dict(program=code,actions=copy.deepcopy(exact) if measured else [[0]*12,[0]*12],
                          calls=[int(measured)]*2)
    return case,keys,parents,dict(domain=domain,group=0,arms=arms)


class GraderChecks(unittest.TestCase):
    def test_cutoffs(self):
        d=v.design()
        self.assertEqual(d["strict_successes_for_sign_test"],120)
        self.assertEqual(d["median_interval_ranks"],[72,121])
        self.assertAlmostEqual(d["directional_power_at_design"],0.9184082710222281)
        self.assertLess(v.upper_tail(121),v.ALPHA/2)
        self.assertGreater(v.upper_tail(120),v.ALPHA/2)

    def test_gain_cutoff_and_ties(self):
        for k in (119,120,121,192):
            data = [dict(base=int(i<k),new=0) for i in range(192)]
            result = v.contrast(data,"base","new",Fraction(1,25))
            self.assertEqual(result["passed"],k>=121)
            self.assertEqual(result["tied"],192-k)

    def test_equivalence_removal_and_controls(self):
        base = {name:1 for name in v.ARMS}
        base.update(full=0,restored=0,conventional=0)
        data = [dict(base) for i in range(192)]
        self.assertTrue(all(x["passed"] for x in v.decisions(data).values()))
        for row in data[:72]:
            row["restored"] = 1
            row["disabled"] = 0
        result = v.decisions(data)
        self.assertFalse(result["restored_upper"]["passed"])
        self.assertFalse(result["disabled_vs_raw_upper"]["passed"])
        self.assertFalse(result["disabled"]["passed"])

    def test_groups(self):
        for d in v.s.SERVICES:
            result=v.check_group(*example(d))
            self.assertEqual(result["mistakes"]["full"],0)
            self.assertEqual(result["mistakes"]["withheld"],12)
            self.assertEqual(result["losses"]["full"],result["minimum_sum"])
            self.assertEqual(result["calls"]["withheld"],0)
            self.assertEqual(result["mistakes"]["old"],0)
            self.assertEqual(result["mistakes"]["representation"],0)

    def test_detect_fabrications(self):
        for name in ("read","index","choice","proof","plan","orientation"):
            task,key,parents,submitted = copy.deepcopy(example("D21"))
            arms=submitted["arms"]
            if name=="read":
                arms["withheld"]["calls"]=[1,1]
            elif name=="index":
                arms["old"]["actions"][1][5]=False
            elif name=="choice":
                arms["raw"]["actions"][0][9]^=1
            elif name=="proof":
                arms["full"]["program"]=dict(program,op="eq")
            elif name=="plan":
                task["plans"][1][3]=task["plans"][1][2]
            else:
                key["probe"]^=1
            with self.assertRaises(ValueError):
                v.check_group(task,key,parents,submitted)

    def test_prior_tie_and_unresolved_labels(self):
        self.assertEqual(v.decode([None,1,0],0,1,1),[1,1])
        self.assertEqual(v.decode([1,None,1],0,1,1),[1,0])
        self.assertEqual(v.decode([1,1,0],1,0,0),[0,0])

    def test_valuation_fixtures(self):
        for name,rows,sensors,budget,price,response,wanted,plan in checks.valuation():
            n=len(rows)
            prior=list(range(n))
            def best(ids):
                return min((sum(rows[i][a] for i in ids),a) for a in range(len(rows[0])))
            offers=[(sum(best([w for w in prior if sensor[w]==bit])[0] for bit in (0,1))+n*price,j)
                    for j,sensor in enumerate(sensors)]
            chosen=[min(offers)[1]] if budget and offers and min(offers)[0]<best(prior)[0] else []
            self.assertEqual(chosen,wanted,name)
            if chosen and response is not None:
                prior=[w for w in prior if sensors[chosen[0]][w]==response]
            self.assertEqual(best(prior)[1],plan,name)

    def test_partition_integrity(self):
        with self.assertRaises(ValueError):
            v.grade({"A": [], "C": []})
        with self.assertRaises(ValueError):
            v.index([{"domain":"D04","group":0}]*192,())


if __name__ == "__main__":
    unittest.main(verbosity=2)
