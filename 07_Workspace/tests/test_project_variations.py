"""Fresh development variations, separate from qualification and its statistics."""
import csv
import io
import itertools
import random
from unittest import TestCase
from bridge.continuum.briefs.worker import deliver
from bridge.continuum.briefs.inference import Effort


class ProjectVariations(TestCase):
    def test_dated_bounds_and_random_fields(self):
        rng = random.Random(73452)
        for i in range(24):
            price, rating = "load"+str(i), "gain"+str(i)
            names = ["x"+str(i*10+k) for k in range(7)]
            rng.shuffle(names)
            data = {name:(rng.randint(1,15),rng.randint(1,20)) for name in names}
            q = ["Pick exactly three entries.", f"Maximize total {rating}, then minimize total {price}.",
                 f"Deliver chosen.csv with fields id, {price} and {rating}."]
            rng.shuffle(q)
            report = "id,"+price+","+rating+"\n"+"".join(f"{key},{p},{r}\n" for key,(p,r) in data.items())
            costs = sorted(p for p,_ in data.values())
            floor = sum(costs[:3])
            packet = dict(goal=" ".join(q),files={
                "data.csv":report, "earlier.txt":f"Date: 2026-01-01\nKeep total {price} below 1.",
                "later.txt":f"Date: 2026-02-01\nKeep total {price} below {floor+1}."})
            answer = deliver(packet)
            revised = deliver(dict(packet,previous=answer,change=f"Total {price} at most 90.",added={}))
            for item,cap in [(answer,floor),(revised,90)]:
                plans = [(sum(data[k][0] for k in combo),sum(data[k][1] for k in combo),combo)
                         for combo in itertools.combinations(sorted(data),3)]
                expected = min((-r,p,ids) for p,r,ids in plans if p <= cap)[2]
                self.assertEqual(item["status"],"delivered",item["reason"])
                records = list(csv.DictReader(io.StringIO(item["artifact"]["content"])))
                self.assertEqual([x["id"] for x in records], list(expected))
                for row in records:
                    self.assertEqual((int(row[price]),int(row[rating])), data[row["id"]])

    def test_knowledge_and_data_are_separate(self):
        data = "id,heat,flow\nNorth,4,3\nWest,9,1\nEast,2,9\n"
        request = "Deliver report.csv with columns id and amount. Pick exactly one entry. "
        files = {"data.csv":data,"rule.spec":"amount = heat * flow"}
        first = deliver(dict(goal=request+"Maximize total amount.",files=files))
        other = deliver(dict(goal=request+"Minimize total amount.",files=files))
        self.assertEqual(first["trace"]["selected"],["East"])
        self.assertEqual(other["trace"]["selected"],["West"])
        self.assertEqual(first["sources"]["data.csv"],other["sources"]["data.csv"])
        self.assertNotEqual(first["sources"]["@goal"],other["sources"]["@goal"])

    def test_search_budget_never_silently_continues(self):
        stats = {"visited":0}
        effort = Effort(stats,cap=10)
        for _ in range(10):
            effort.spend()
        with self.assertRaises(ValueError):
            effort.spend()
        self.assertEqual(stats["visited"],10)

    def test_topic_and_reporting_predicates_do_not_choose_answers(self):
        packet = dict(goal="Deliver x.csv with fields id and size. Pick one sample. Minimize total size.",
                      files={"xdata.csv":"id,size\nSmall,1\nMedium,2\nLarge,3\n"})
        reference = deliver(packet)
        self.assertEqual(reference["status"],"delivered")
        intros = [f"Kindly {verb} a summary for spring." for verb in ("assemble","draft","gather","collect")]
        reports = ["The attached log reflects a weekend event.", "The inputs mirror today's rates.",
                   "The new series depicts the whole exhibit.", "The measurements illustrate two seasons."]
        for note in intros + reports:
            result = deliver(dict(packet,goal=note+" "+packet["goal"]))
            self.assertEqual(result["artifact"],reference["artifact"],result["reason"])
            self.assertEqual(result["requirements"],reference["requirements"])
            self.assertEqual(result["trace"]["context"][0]["text"],note[:-1])
            updated = dict(packet,previous=reference,added={},change=note+" Size must be at least 2.")
            amended = deliver(updated)
            self.assertEqual(amended["trace"]["selected"],["Medium"])
            self.assertEqual(amended["trace"]["revision"]["changed"],["row:size:low"])
        for note in ("The entries must reflect the client's preference.", "Exclude the item without permission.",
                     "The summary should identify unknown partners.", "Keep the final fee under 80."):
            self.assertEqual(deliver(dict(packet,goal=note+" "+packet["goal"]))["status"],"held")
