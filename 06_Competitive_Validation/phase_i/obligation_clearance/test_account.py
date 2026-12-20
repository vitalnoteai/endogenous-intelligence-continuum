"""Fault injections and price identities using the released numeric receipts."""

from copy import deepcopy
import gzip
import json
import unittest

import account as a


class ClearanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.arm=a.native("D23")["arms"]["reference"]
        cls.extra=json.loads(gzip.decompress((a.HERE/"D23_fractional.json.gz").read_bytes()))["reference"]
        cls.prior=json.loads(gzip.decompress(a.PRIOR_23.read_bytes()))["arms"]["reference"]
        cls.plant=a.native("D17")["cases"][0]
        cls.previous=json.loads(a.PRIOR_17.read_bytes())["cases"][0]

    def test_native_prefix_substitution(self):
        arm=deepcopy(self.arm)
        m=arm["days"][23]["demand_matrix"]
        m[0],m[1]=m[1],m[0]
        with self.assertRaisesRegex(ValueError,"prefix"):
            a.supply_days(arm,self.extra,self.prior)

    def test_restart_new_arrivals(self):
        arm=deepcopy(self.arm)
        arm["days"][60]["demand_matrix"][0][0]=1.0
        arm["days"][60]["demand"]=1.0
        with self.assertRaisesRegex(ValueError,"New orders"):
            a.supply_days(arm,self.extra,self.prior)

    def test_lost_stock(self):
        arm=deepcopy(self.arm)
        arm["days"][100]["raw"][0][0]+=2
        with self.assertRaisesRegex(ValueError,"Accounting difference"):
            a.supply_days(arm,self.extra,self.prior)

    def test_false_inbound_book_quantity(self):
        arm=deepcopy(self.arm)
        arm["days"][90]["inbound"]+=1
        with self.assertRaisesRegex(ValueError,"Accounting difference"):
            a.supply_days(arm,self.extra,self.prior)

    def test_hidden_below_minimum_loss(self):
        extra=deepcopy(self.extra)
        row=next(x for x in extra if x["deducted_below_minimum"]>1e-4)
        row["deducted_below_minimum"]=0
        with self.assertRaisesRegex(ValueError,"Accounting difference"):
            a.supply_days(self.arm,extra,self.prior)

    def test_false_cash_total(self):
        arm=deepcopy(self.arm)
        arm["days"][90]["native"]["cash_cost"]+=100
        with self.assertRaisesRegex(ValueError,"Accounting difference"):
            a.supply_days(arm,self.extra,self.prior)

    def test_missing_order(self):
        old=deepcopy(self.previous)
        old["total_scrap"]+=1
        with self.assertRaisesRegex(ValueError,"Order accounting"):
            a.plant_state(self.plant,old)

    def test_overbooked_station(self):
        plant=deepcopy(self.plant)
        plant["stages"][0]["busy_minutes"]+=10000
        with self.assertRaisesRegex(ValueError,"station minutes"):
            a.plant_state(plant,self.previous)

    def test_negative_return_distance(self):
        plant=deepcopy(self.plant)
        plant["return_distance_m"][0]=-1
        with self.assertRaisesRegex(ValueError,"return paths"):
            a.plant_state(plant,self.previous)

    def test_repricing_and_completion_are_separate(self):
        info,details=a.supply()
        for label,window in info["windows"].items():
            standard=next(x for x in details["prices"] if x["window"]==label and
                          (x["delay"],x["waste"],x["omitted"])==(58,520,0))
            rate=window["break_even_delay_per_unit_day"]
            for arm in ("reference","probe"):
                a.close(standard[arm],window[arm]["native_generalized"])
                a.close(standard[arm+"_per_served"],window[arm]["native_cost_per_served"])
            if rate is not None:
                a.close(a.d23_price(window["reference"],rate,520,0),a.d23_price(window["probe"],rate,520,0))
        for m in info["milestones"].values():
            self.assertIsNotNone(m["first_followup_days"]["orders_clear"])
            self.assertIsNone(m["first_followup_days"]["full_restoration"])
            self.assertGreater(m["checks"]["remainder_only_stock_residual"]["days_above_tolerance"],0)
            self.assertEqual(m["checks"]["supplemental_stock_residual"]["days_above_tolerance"],0)

    def test_each_manufacturing_break_even(self):
        info,_=a.manufacturing()
        by_case={(x["seed"],x["carriers"]):x for x in info["cases"]}
        for row in info["pricing_at_1_5x_with_prorated_capital"]:
            values=[a.d17_price(by_case[row["seed"],fleet],row["modeled_reset"],1.5,True,row["break_even_wip_rate"])
                    for fleet in (3,2)]
            a.close(*values)


if __name__=="__main__":
    unittest.main()
