# Set A service and instrument protocol

These are fictional service models for a finite P5 transfer test. They describe no live infrastructure, equipment or support queue. The exercise uses one group as the independent unit. It has four service families, 96 confirmatory groups per family and a separate planning draw of 16 groups per family. The two draws have independent entropy. The calibration observations and eight test presentations in a group refer to the same task and count together.

## Information and controls

The 12 previously locked program bodies form the source vocabulary. In each group, sample two different bodies uniformly without replacement and two independent fair polarity bits. Generate service scenarios, selector calibration, bank calibration and the new presentations on separate random streams. The score on a directed map follows its body through the specified number of links, applies the binary operation to the original and reached columns, and reduces all node terms. A larger score on the second map gives one. Apply the chosen polarity using exclusive OR. Reject ties on the true body.

Each stage has 12 balanced fitting examples and four separately balanced validation examples. Require exactly one consistent body and polarity among the 24 possibilities over all 16. Draw node readings from shuffled modular progressions. Family-specific successor maps mix structured links and random contacts. Calibration graphs have 7–10 nodes and unseen test graphs have 11–14 nodes.

Generate the four combinations of selector and first-bank answers. The other bank must give the opposite answer. For each pair of banks, add a second presentation that reverses only the selector links. That reverses the selected world. Shuffle all eight presentations. Exactly four correct worlds are zero. Both banks matter and a fixed bank cannot work on both presentations of a pair.

Only the loss matrix, permitted calibration examples and unseen graph presentations are relevant to the learner. The trusted controller retains service and group identifiers. The answer key and service scenarios are for the examiner. The frozen validation script independently interprets the graphs. The public accounting functions in services.py give executable service checks and costs.

## Fixed service and native loss

Each two-world menu must admit both actions under all hard constraints. Draw again if the two actions coincide, either fails, either world ties, or the same action is best in both worlds. Retain the sampled action and world order. Raw losses are nonnegative integers per fixed batch in each family. The registered gain is strictly greater than 0.10 native unit per decision, with 0.05 tolerance for designated comparisons. The common registration controls inference and comparisons.

### D05 reservoir

Release exactly 40 m³ over four periods. At each boundary add inflow and subtract release. Require minimum environmental flow, gate capacity, storage bounds and restoration of opening stock. In cents, sum each period's tariff times release plus the square of the end-stock deviation from that period's target.

### D14 data centers

Place all 12 jobs across two racks. Require certified output quality and capacity on both. Temperature equals ambient plus the upward-rounded half of load times heat. Tail delay is latency times the upward-rounded ratio of load to lanes. Enforce both limits. Facility kWh equals the sum of idle energy, active coefficient times load and the upward-rounded cooling coefficient times squared load divided by 12 on each rack.

### D22 port logistics

Allocate three cranes across two occupied berths with at least one per vessel. Unload exactly 20 containers. Handling hours are the upward-rounded ratio of cargo to allocated cranes times individual crane rate, with the product in the denominator. Require the turnaround limit and sufficient fuel for all crane-hours. One truck gate serves the vessel batches in unloading completion order, breaking ties by berth index. Gate work starts after unloading, truck readiness and previous gate clearance. Check truck waiting limits. Gate duration is the upward-rounded ratio of cargo to hourly gate throughput. Charge container-hours from vessel arrival to completed gate passage.

### D29 support service

Close eight benign tickets in their supplied order. The two generalists each serve three known tickets. A specialist handles both unknown tickets. Match people to their certifications and enforce all three time limits. Charge each person's base ticket effort plus the topic-specific review time or expert review time. Add a handoff cost when that person changes topics between their own consecutive cases. The native loss is total reviewer-minutes.

## Regeneration after retirement

With Python 3.14 in this author folder, direct output to a new directory. Substitute 16 for 96 only when reproducing the independent planning draw with its own entropy.

~~~sh
python -IB author.py --entropy entropy.hex --groups 96 --out regenerated
python -IB validate.py regenerated --groups 96
~~~
