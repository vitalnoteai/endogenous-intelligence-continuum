# P3 sealed information acquisition exercise

This local synthetic draw uses service-1 transition laws. It contains 32 groups numbered 0 through 31 in each of D21 rail, D04 water and D17 manufacturing. Every group has 12 equally likely hypothetical worlds, 12 distinct five-action plans and eight binary sensor tests. Every offered plan is valid in every world of its group. The exact input contains only domain, group, worlds, plans and sensors. It provides no realized-world field, costs, preferred plans, chosen tests or response labels.

The custodian committed a fresh entropy record before generation. A deterministic expansion provides separate random streams for hypotheses and sensors in each group. Each sensor divides the 12 scenarios by choosing a uniformly random size from three through nine and a uniformly sampled subset of that size. A repeated partition or its complement is discarded. These tests are generated before the scenarios, with no knowledge of task costs, oracle decisions, strategies or acceptance retries.

The public service equations check the feasibility and cost of all 13,824 plan-world pairs. Within every group at least four different offered plans are each the unique best option in at least one world. This requirement enriches the sample for decision uncertainty. It gives no guarantee about the value of a particular sensor, strategy or number of queries. The admissible choice set is the offered menu.

Train and manufacturing worlds preserve five opaque job IDs within each group and vary arrivals, durations, deadlines and relevant resource attributes. Water worlds use a shared five-period demand, different energy rates and varied starting inventory. The plan pool respects the common inventory envelope.

Run all 1,152 possible realizations with equal weight. Every method subject to the acquisition budget may use at most three sensor readings per realization. The decision rule may see the hypotheses, registered tests, schedule menu and responses to its own authorized queries. The evaluator alone holds the realized scenario. The frozen evaluation protocol governs comparison methods and acceptance decisions.

This is a one-use blind AI rehearsal on shared infrastructure. Retire the set after exposure. Fresh external or operational validation would require separate evidence.
