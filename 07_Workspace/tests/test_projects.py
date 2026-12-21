"""Development-only checks. No held families or service names are embedded in the learner."""
import csv
import io
import itertools
from unittest import TestCase

from bridge.continuum.briefs.worker import deliver
from bridge.continuum.briefs.materials import fingerprint

DATA = {"items.csv": "id,color,mass,benefit,state\nOak,red,4,5,ready\nElm,blue,6,6,idle\n"
        "Ash,red,3,7,ready\nFir,blue,8,10,ready\nYew,green,5,8,ready\n"}
OUTPUT = "Please deliver result.csv with columns id, color and mass. "


class Projects(TestCase):
    def checked(self, packet):
        result = deliver(packet)
        self.assertEqual(result["status"],"delivered",result["reason"])
        self.assertEqual(fingerprint(packet),result["request"])
        self.assertTrue(all(result["checks"].values()))
        self.assertGreater(result["trace"]["feasible"],0)
        return result

    def test_precedence_change_and_tie(self):
        files = {**DATA, "old.txt":"Priority: 4\nDate: 2026-05-01\nTotal mass cannot exceed 11.",
                 "now.md":"Priority: 4\nDate: 2026-06-01\nThe upper limit on total mass is 13.",
                 "spec.spec":"net = benefit * 2 - mass\nrequire mass <= 8"}
        p = dict(goal=OUTPUT+"Pick exactly two specimens. Only use rows where state is ready. "
                 "No two entries can share a color. Maximize total benefit, then minimize total mass.",files=files)
        a = self.checked(p)
        self.assertEqual(a["trace"]["selected"],["Fir","Yew"])
        self.assertEqual(a["trace"]["discarded"][0]["source"],"old.txt")
        changed = dict(p,change="Keep combined mass at or below 11.",added={},previous=a)
        b = self.checked(changed)
        self.assertEqual(b["trace"]["selected"],["Ash","Fir"])
        self.assertEqual(b["previous"],fingerprint(a))
        self.assertEqual(b["trace"]["revision"]["changed"],["total:mass:high"])
        self.assertEqual(deliver(dict(changed,goal=OUTPUT))["status"],"held")
        conflict = dict(files,**{"new.txt":"Priority: 4\nDate: 2026-06-01\nTotal mass at most 6."})
        self.assertIn("disagree",deliver(dict(p,files=conflict))["reason"])

    def test_directed_order_and_pair_measure(self):
        p = dict(goal=OUTPUT+"Arrange all samples in order. Every arrow must point from an earlier to a later entry. "
                 "Adjacent entries must have different colors. Minimize total change in mass between consecutive entries.",
                 files={**DATA,"allowed.dot":"Elm -> Oak"})
        result = self.checked(p)
        rows = {r["id"]:r for r in csv.DictReader(io.StringIO(DATA["items.csv"]))}
        def legal(seq):
            return seq.index("Elm") < seq.index("Oak") and all(
                rows[a]["color"] != rows[b]["color"] for a,b in itertools.pairwise(seq))
        def price(seq):
            return sum(abs(int(rows[a]["mass"])-int(rows[b]["mass"])) for a,b in itertools.pairwise(seq))
        actual = tuple(result["trace"]["selected"])
        self.assertTrue(legal(actual))
        self.assertEqual((price(actual),actual),min((price(s),s) for s in itertools.permutations(rows) if legal(s)))

    def test_graph_and_requirement_replace_source(self):
        files = {**DATA,"links.dot":"Oak -> Fir\nFir -> Elm\nOak -> Ash\nAsh -> Elm"}
        p = dict(goal="Find a path from Oak to Elm following the arrows. Minimize total mass. "+OUTPUT,files=files)
        a = self.checked(p)
        self.assertEqual(a["trace"]["selected"],["Oak","Ash","Elm"])
        b = self.checked(dict(p,previous=a,change="",added={"links.dot":"Oak -> Fir\nFir -> Elm"}))
        self.assertEqual(b["trace"]["selected"],["Oak","Fir","Elm"])
        self.assertIn("links.dot",b["trace"]["replaced"])

    def test_partition_search_and_ambiguity(self):
        p = dict(goal="Assign every row to one of three groups. Linked entries must be in different groups. "
                 "Minimize the largest group total mass. Produce partition.csv with columns id and group.",
                 files={**DATA,"m.dot":"Elm -> Oak"})
        r = self.checked(p)
        assignments = {k:v for k,v in csv.reader(io.StringIO(r["artifact"]["content"]))}
        self.assertNotEqual(assignments["Elm"],assignments["Oak"])
        self.assertEqual(r["trace"]["comparison"],[9])
        self.assertEqual(deliver(dict(p,goal=OUTPUT+"Hide one arbitrary feature."))["status"],"held")

    def test_learn_and_withhold_ambiguous(self):
        goal = "Infer yield from the completed examples. Return only the rows with missing yield. "
        p = dict(goal=goal+"Give a table with fields id and yield.",
                 files={"a.csv":"id,height,width,yield\nA,3,2,6\nB,5,4,20\nC,3,3,9\nD,4,8,?\n"})
        result = self.checked(p)
        self.assertEqual(result["artifact"]["content"],"id,yield\nD,32\n")
        self.assertGreater(result["trace"]["experiment"]["rejected"],0)
        p["files"]["a.csv"] = "id,a,b,yield\nA,3,3,3\nB,5,5,5\nC,2,2,2\nD,4,8,?\n"
        self.assertIn("disagree",deliver(p)["reason"])

    def test_joins_units_and_safe_specifications(self):
        files = {**DATA, "x.csv":"id,extra\nElm,8\nFir,5\nAsh,4\nYew,1\nOak,2\n",
                 "math.spec":"total_load = mass + extra\nrequire abs(benefit - extra) < 6"}
        goal = "Use all eligible rows. Sort by total_load in descending order. Return list.csv with fields id and total_load."
        self.assertEqual(self.checked(dict(goal=goal,files=files))["trace"]["selected"],["Elm","Fir","Ash","Oak"])
        for spec in ("cost = x", "cost = size(mass)", "cost = 10", "cost = mass ** mass",
                     "cost = mass.__class__", "cost = mass // 0","cost = benefit + cost"):
            response = deliver(dict(goal=goal,files={**files,"bad.spec":spec}))
            self.assertEqual(response["status"],"held")
            self.assertIsNone(response["artifact"])
        self.assertEqual(deliver(dict(goal=goal,files={**DATA,"z.csv":"id,c\nAsh,2"}))["status"],"held")

    def test_incompatible_rows_and_relabeling(self):
        p = dict(goal="Maximize total benefit. Return one per color. Linked entries cannot both be selected. "+OUTPUT,
                 files={**DATA,"pairs.dot":"Ash -> Fir"})
        a = self.checked(p)
        self.assertEqual(a["trace"]["selected"],["Fir","Oak","Yew"])
        renamed = {n:txt.replace("color","label").replace("benefit","number") for n,txt in p["files"].items()}
        new = self.checked(dict(goal=p["goal"].replace("color","label").replace("benefit","number"),files=renamed))
        self.assertEqual(a["trace"]["selected"],new["trace"]["selected"])

    def test_frozen_worker_equivalence(self):
        from verification.p9.trial import source
        scope = {}
        exec(compile(source(),"frozen","exec"),scope)
        p = dict(goal=OUTPUT+"Pick two samples with the highest total benefit.", files=DATA)
        self.assertEqual(scope["deliver"](p),self.checked(p))
