---
id: BCSO:0283
label: Network reserve
module: M18
parent: Reserve capacity
constraints: A06, A53, A55
predicates: P005
links:
  - BCSOR:018 BCSO:0009 | constrained by: which reserve can reach the point of demand depends on the topology of the network
  - BCSOR:018 BCSO:0058 | constrained by: the narrowest cut between reserve and demand caps the reserve that can be delivered
  - BCSOR:071 BCSO:0227 | has latency: each route from a reserve pool to the demand has a time to mobilize
  - BCSOR:001 BCSO:0047 | has part: network reserve is distributed across several resource pools at different locations
---
# BCSO:0283 Network reserve

## 1. Identity
ID BCSO:0283, label Network reserve, module M18 Multiscale, Network & Regime Dynamics, RC-3.0 parent Reserve capacity.
RC-3.0 definition: "Reserve whose accessibility depends on topology, routing, dependencies, and distribution across a network rather than a single scalar pool."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A dispositional quality, like its parent: capability beyond demand, here with accessibility fixed by network structure. Parent Reserve capacity fits; this is the subclass where a single scalar misrepresents what can be used. [authoring judgment]

## 3. Scope and distinctions
An instance names a demand point, the reserve pools, the routes between them with capacities and latencies, and a horizon. Blood products for a bleeding patient held in the emergency department refrigerator, the hospital blood bank and the regional blood service form one: the units exist, but how many can reach the patient in 15 minutes depends on routes, couriers and crossmatch steps.
- Reserve capacity BCSO:0050: the parent; a scalar pool suffices when location and routing do not constrain use.
- Resource pool BCSO:0047: a stock of resource; network reserve is the deliverable spare capability across several pools.
- Bottleneck BCSO:0058: the component that limits throughput; it caps network reserve.
- Redundancy BCSO:0281: multiple supports for a function; redundant routes are one source of network reserve.

## 4. Necessary conditions
- At least two locations or pools, or one pool with a constrained route to the demand. With one freely accessible pool the parent class applies.
- Declared routes with capacities or dependencies.
- A demand point and horizon (A06): reserve that cannot reach the demand within the horizon does not count.

## 5. Required attributes
- `demand_point`, `pools[]` with location and magnitude, `routes[]` with capacity, latency and dependencies, `horizon`, `deliverable_reserve` (computed), `bottleneck_ref`, `scale` (A53), `time`, plus the parent's `function_ref`, `demand_class`, `replenishment`.

## 6. Connections
- is_a Reserve capacity BCSO:0050 (release parent).
- constrained by (BCSOR:018) BCSO:0009 Topology: a patient in a rural hospital has the same national blood stock behind it but fewer routes to it.
- constrained by (BCSOR:018) BCSO:0058 Bottleneck: one porter or one pneumatic tube line limits the units per hour that reach the resuscitation bay.
- has latency (BCSOR:071) BCSO:0227 Latency: emergency-release group O units in minutes, group-specific units after typing, crossmatched units later.
- has part (BCSOR:001) BCSO:0047 Resource pool: the department refrigerator, blood bank and regional supplier.
- Incoming: Topology BCSO:0009 moderates it; Redundancy BCSO:0281 contributes to it; Reserve capacity BCSO:0050 names it as a distinct subclass.

## 7. Domain profile bindings
Not warranted: network reserve is a neutral class; blood-bank and logistics codes describe products and locations, not deliverable reserve.

## 8. Physiological exemplar
Inside the body, venous blood volume is a distributed reserve: the splanchnic veins hold about 20 percent of blood volume and can return part of it to the central circulation by sympathetic venoconstriction, whereas other venous beds contribute less [S1, moderate]. The volume is accessible only through the venous drainage and only as fast as venoconstriction and venous return allow [S2, high]. In the emergency department, transfusion capacity behaves the same way: massive transfusion protocols exist to move products from blood bank to bedside in pre-set packs, because stock in the blood bank is not reserve at the bedside until it is routed there [S3, high] [S4, moderate].

## 9. Failure and pathophysiology
Network reserve fails when a route fails or saturates while the pools are full: a blood bank with ample stock but delayed release, or an obstructed vascular access in a patient with adequate products waiting [authoring judgment]. In interdependent networks, a failure in one network can remove the routes in another and produce cascade [S5, moderate]. The reasoning failure is to sum pools into one scalar and report it as reserve (A55).

## 10. Observables and measurement
Deliverable reserve is computed, not observed: from pool inventories (units), route capacities (units per hour) and route latencies (minutes), as a maximum flow over the horizon [S6, high]. In transfusion practice, time from activation of a massive transfusion protocol to first product at the bedside is a measured process indicator [S4, moderate].

## 11. Temporal behaviour
Deliverable reserve grows with horizon as slower routes come into play: in the first minutes only emergency-release units count; over the first hour, group-specific and crossmatched units join [S3, high] [authoring judgment]. Route capacity can fall abruptly (a courier delay, a failed line), so deliverable reserve can drop without any change in stock.

## 12. Clinical reasoning use
Question: how much of what we have can reach this patient within the time that matters? Ignoring the network leads to false reassurance from a well-stocked blood bank while the patient waits for products, and to failure to activate a massive transfusion protocol early enough. [authoring judgment]

## 13. Intervention and pharmacological evidence
Early activation of a massive transfusion protocol, with pre-agreed packs and early use of emergency-release products, is recommended for major haemorrhage [Evidence: guideline] [S4, moderate]. Balanced ratios of plasma, platelets and red cells were compared in the PROPPR trial, which found no significant difference in 24-hour or 30-day mortality between 1:1:1 and 1:1:2 but fewer deaths from exsanguination at 24 hours with 1:1:1 [Evidence: RCT] [S7, moderate].

## 14. Non-biological realization
Spinning reserve in a power grid that cannot reach a load because of transmission constraints, or cloud capacity in one region that is unusable for a workload pinned to another. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
On a directed graph G = (V, E) with pools s ∈ S holding magnitude mₛ, route capacities c(e) and latencies τ(e), deliverable reserve to demand point d within horizon H is the maximum flow from S to d using only paths with Σ τ(e) ≤ H, less current demand. By the max-flow min-cut theorem it equals the capacity of the minimum cut separating the pools from d over that horizon [S6, high]. P005 requires no single scalar equation for this [S8, high].

## 16. Parameters and ranges
- splanchnic share of total blood volume | f_splanch_vol | about 20 | percent | [S1, moderate]
- PROPPR plasma : platelets : red cells ratios compared | r | 1:1:1 versus 1:1:2 | ratio of units | [S7, high]

## 17. Computational realization
A `NetworkReserve` object `{demand_point, pools, routes, horizon, deliverable_reserve, bottleneck_ref, scale}` that computes deliverable reserve as a time-bounded maximum flow. RT05 (semantic validator) evaluates P005 ReserveAdequate with the topology and mobilization-time terms from this object and refuses a scalar sum of pools as a P005 input in a networked profile (A55). RT11 (monitor) raises an obligation when a route fails or its latency grows beyond the horizon. RT08 (planner) uses the min-cut to show which route to reinforce. [authoring judgment]

## 18. Predicate roles
- P005 ReserveAdequate(Z_t, H, Profile): input; it tests the topology/accessibility and mobilization-time terms that this class supplies, and names BCSO:0283 in its release source [S8, high].
- P009 Recovered reads P005, so network reserve is an indirect input there [S8, high].

## 19. Executable check
`network_reserve(demand_point, horizon)` refuses to report reserve with no routes, with routes lacking capacity or latency, or as a plain sum of pool magnitudes; it refuses to count pools whose shortest route exceeds the horizon, and returns UNKNOWN when a route's status is stale (A12).

## 20. Falsifier
If the time and quantity of products actually reaching bleeding patients were predicted as well by total stock as by the route-constrained computation, the network structure would not be constraining reserve and the subclass would add nothing in that setting.

## 21. Competency questions
- How much reserve can reach this demand point within the horizon, and through which routes?
- Which route or step is the bottleneck?
- If one route fails, what reserve remains deliverable?

## 22. Axiom bindings
- A06 Reserve contextuality: reserve is defined against demand point, horizon and accessibility.
- A53 Scale binding: bedside reserve differs from hospital or regional reserve.
- A55 Network reserve semantics: topology, routing, dependency and time to mobilize constrain use.

## 23. Source register
- S1: Gelman S, 2008, Venous function and central venous pressure: a physiologic approach, Anesthesiology 108(4):735 to 748.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, chapters on venous return and blood reservoirs; chapter/page not verified; verified 2026-12-18.
- S3: American College of Surgeons, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, shock chapter, blood replacement; chapter/page not verified; verified 2026-12-18.
- S4: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S5: Buldyrev SV et al., 2010, Catastrophic cascade of failures in interdependent networks, Nature 464:1025 to 1028.
- S6: Ford LR and Fulkerson DR, 1956, Maximal flow through a network, Canadian Journal of Mathematics 8:399 to 404.
- S7: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.
- S8: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P005 and P009.

## 24. Known gaps and limitations
The physiological instance (distributed venous reserve) is a weak fit because the body's routing is fixed; the strongest instances are in the care system. The RC-2.2 core, carried into RC-3.0 has no relation for "delivered through route"; constrained by Topology and Bottleneck is the nearest fit. Time-bounded maximum flow is a simplification that ignores queueing and stochastic delays.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
