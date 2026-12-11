# D17 shipment timing and clearance

**The shipment missing at minute 480 cleared 1.192 minutes later.** On the published seed 314159, order 73 shipped at minute 479.326 with three carriers and 481.192 with two. Both fleets ultimately shipped the same 102 orders and scrapped the same two. At shift close, the two-carrier fleet still had 31 orders in process versus 30 for the three-carrier fleet. [Paired order histories](results/orders.csv.gz)

The simulator processes its finite event queue to exhaustion before reporting shift-end shipments. We read the existing order maps, watched committed carrier reservations and preserved the normal schedule. The fixed protocol covered the published seed and seven successive seeds. All 832 orders arrived before minute 480. Both fleets ultimately shipped the same 815 and scrapped the same 17, with matching incoming arrival times, processing requirements and quality values. Only two seeds had different shipment counts at shift close. On both, order 73 crossed the boundary. [Protocol registered before execution](protocol.json) · [Full case and contrast records](results/report.json)

| Published seed 314159 | Three carriers | Two carriers |
| --- | ---: | ---: |
| Good shipments at minute 480 | 73 | 72 |
| Good shipments after queue exhaustion | 102 | 102 |
| Elapsed minutes from shift close to full clearance | 175.419 | 175.448 |
| Sum of waiting minutes for committed carrier requests | 32.045 | 104.542 |
| Post-close WIP, order-minutes | 2,675.451 | 2,688.405 |
| Shift electricity, modeled USD | 32.541 | 32.550 |
| Shift allocated capital, modeled USD | 888.773 | 846.273 |
| Total modeled shift cost, USD | 5,193.315 | 5,150.823 |
| Modeled shift cost per good shipped by close, USD | 71.141 | 71.539 |

The two-carrier fleet increased accumulated waiting for committed carrier requests on every seed, by 45.855–72.497 minutes. It also increased the integral of unfinished orders after shift close by 9.070–13.341 order-minutes. Full clearance occurred at the same time in five pairs and 0.029–0.359 minutes later in three. The two-carrier fleet consumed an additional 0.009–0.033 modeled kWh in post-close carrier activity per seed. These results locate a genuine transport delay even where the shift shipment count did not change.

Each anchor arm charged $2,912 for materials and $1,360 for shift labor. The smaller fleet reduced allocated shift capital by $42.50. Its shift cost per good shipment increased on the two seeds where one fewer shipment made cutoff and decreased on the other six. Terminal cost per completed item remains unidentified because the source closes labor and idle-plant accounting at minute 480. The post-close active energy estimates use native wattage and observed service durations. They exclude idle electricity and overtime.

Different final order identities, unaccounted orders or a persistent difference in the final good set would falsify the finite-cohort timing explanation. Every order reached one terminal disposition in both arms. Capacity under sustained arrivals remains open because this experiment stops admitting work after one finite shift.

The original source remained in temporary storage. The public checker reconstructs each cutoff, shipment/scrap total, clearance time, WIP integral and paired summary from the order record and validates the cost arithmetic. A second fresh execution reproduced the complete report and decompressed order data.

```text
python -B check.py
python -B observe.py PATH_TO_OWNER_BUNDLE results --verify
```
