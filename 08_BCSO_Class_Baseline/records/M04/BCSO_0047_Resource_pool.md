---
id: BCSO:0047
label: Resource pool
module: M04
parent: Entity aggregate
constraints: A02, A55
predicates: none
links:
  - BCSOR:001 BCSO:0046 | has part: a pool contains quantities of one declared resource
  - BCSOR:018 BCSO:0004 | constrained by: the pool is bounded, and its boundary fixes what counts as available
  - BCSOR:007 BCSO:0017 | has state variable: pool size is a time-indexed state variable
---
# BCSO:0047 Resource pool

## 1. Identity
ID BCSO:0047, label Resource pool, module M04 Resource, Capacity & Reserve, RC-3.0 parent Entity aggregate.
RC-3.0 definition: "A bounded collection of a resource available to a system or process."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A material aggregate when the resource is material (circulating red cells, hepatic glycogen); a bookkeeping aggregate when it is not (a blood bank's issue authority). Parent Entity aggregate fits the material cases. [authoring judgment]

## 3. Scope and distinctions
An instance is a bounded store of one resource that a declared system or process can draw from: the circulating red cell mass, the venous capacitance reservoir, the body oxygen store, a hospital blood bank's O-negative stock.
- Resource BCSO:0046: the quantity; the pool is where it is held. Test: does it have a boundary and a size?
- Reserve capacity BCSO:0050: the accessible capability beyond demand; a large pool can give little reserve if mobilization is slow or the route is blocked (A55).
- Network reserve BCSO:0283: reserve distributed across several pools with routing between them.
- Component BCSO:0003: a pool is not necessarily one anatomical part; the venous reservoir spans splanchnic, cutaneous and limb veins.

## 4. Necessary conditions
- A single declared resource. A store of mixed things is several pools.
- A boundary that decides what is in the pool. Without it the size is undefined.
- Some system or process with access to it. A sequestered store nobody can draw on is not available.

## 5. Required attributes
- `resource_ref`, `boundary_ref`, `size` with unit and time index (A02), `accessible_to[]`, `mobilization_route` and `mobilization_time` (A55), `floor` below which the pool is critical.

## 6. Connections
- is_a Entity aggregate (release parent, upper level).
- has part (BCSOR:001) BCSO:0046 Resource: the oxygen bound to haemoglobin is part of the body oxygen store.
- constrained by (BCSOR:018) BCSO:0004 System boundary: blood outside the vessels (in the thigh, the pleura, the retroperitoneum) has left the circulating pool though it is still in the body.
- has state variable (BCSOR:007) BCSO:0017 State variable: circulating blood volume in mL at time t.
- Incoming: Consumption BCSO:0055 depletes the pool; Replenishment BCSO:0056 replenishes it.

## 7. Domain profile bindings
Not warranted: a resource pool is a domain-neutral aggregate; anatomical stores such as blood or glycogen are coded in a physiology domain profile, not this class.

## 8. Physiological exemplar
Circulating blood volume is about 70 mL/kg, roughly 5 L in a 70 kg adult, with about 64 percent of it in systemic veins, which act as a capacitance reservoir that sympathetic venoconstriction can shift toward the heart [S1, high]. Breathing air, the body oxygen store is about 1.5 L, most of it bound to haemoglobin, enough for only a few minutes of resting consumption [S2, high]. Hepatic glycogen of roughly 100 g is a pool for glucose [S1, moderate].

## 9. Failure and pathophysiology
A pool fails when it is drained (haemorrhage), when its boundary moves so that contents are no longer accessible (blood sequestered in a body cavity, third-space fluid), or when it is diluted so that the size looks normal while the resource concentration falls [S3, high] [S4, moderate]. Reasoning fails when pool size is read as availability without mobilization time. [authoring judgment]

## 10. Observables and measurement
Blood volume can be measured by indicator dilution (for example labelled albumin or red cells), but in acute care it is inferred from estimated loss and haemodynamic response; haemoglobin concentration reflects pool composition, not size, and falls only after dilution [S1, high] [S3, high].

## 11. Temporal behaviour
The circulating pool can lose 15 percent in minutes with little sign; plasma volume is refilled over one to three days and red cell mass over weeks [S1, high] [S3, high].

## 12. Clinical reasoning use
"How much is left, and can it be reached in time?" A normal haemoglobin early after a bleed does not mean the pool is full: concentration is preserved while volume is lost until dilution occurs. Ignoring this delays transfusion. [authoring judgment]

## 13. Intervention and pharmacological evidence
Blood-product transfusion refills the circulating pool with both volume and carrier; crystalloid adds volume only and dilutes haemoglobin and clotting factors, which is why major-haemorrhage guidance limits crystalloid and favours early blood products [Evidence: guideline] [S4, moderate] [S3, high].

## 14. Non-biological realization
A fuel tank feeding a generator, or a hospital blood bank's inventory of red cell units [authoring judgment]. Mapping kind: identity/reuse; TM0 for any claim about transfer of dynamics.

## 15. Mathematical representation
A stock in a stock-and-flow model: V(t) with dV/dt = inflow(t) − outflow(t), bounded by V(t) ∈ [0, V_max], plus an access map giving, for each accessing process, the fraction a(τ) of V that can be mobilized within time τ.

## 16. Parameters and ranges
- circulating blood volume, adult | V_b | 65 to 75 | mL/kg | [S1, high]
- fraction of blood volume in systemic veins | f_v | about 0.64 | dimensionless | [S1, high]
- body oxygen store breathing air | O2_store | about 1.5 | L | [S2, high]
- hepatic glycogen store, fed adult | G_liv | about 100 | g | [S1, moderate]

## 17. Computational realization
A `Pool` record `{resource_ref, boundary_ref, size(t), floor, access_map}` held in RT06 (event-sourced state store). RT05 (semantic validator) refuses a pool without a boundary or single resource; RT11 (monitor) raises an event when size crosses the floor, which feeds CriticalResourcesAboveFloor in P001. As a control-loop element it is the integrator between consumption and replenishment. [authoring judgment]

## 18. Predicate roles
No release predicate names Resource pool in its source basis. Pool sizes are read by P001 Viable through CriticalResourcesAboveFloor and by P005 ReserveAdequate through its replenishment and accessibility constraints [S5, high]. No predicate outputs a pool. [authoring judgment]

## 19. Executable check
`declare_pool(resource, boundary, size, unit, time)` refuses a pool with more than one resource, no boundary, a size without unit or time, or a size above its declared maximum.

## 20. Falsifier
If draining the declared pool below its floor leaves every process that is said to draw on it unaffected over the horizon, the pool was not the store those processes actually use.

## 21. Competency questions
- How large is this pool now, and how fast is it falling?
- How much of it can be mobilized within the decision horizon?

## 22. Axiom bindings
- A02 State-time binding: pool size is asserted at a time.
- A55 Network reserve semantics: accessibility and time to mobilize decide how much of a pool is usable.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, blood volume and circulation chapters (chapter/page not verified); verified 2026-12-18.
- S2: Lumb AB and Thomas CR, 2021, Nunn and Lumb's Applied Respiratory Physiology, 9th edition, Elsevier, ISBN 978-0-7020-7908-5, oxygen stores section (chapter/page not verified); verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, shock chapter (page not verified); verified 2026-12-18.
- S4: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P005.

## 24. Known gaps and limitations
Pools that are not physical (time budgets, staff hours, authority) fit the definition but not the parent Entity aggregate. The access map is added here; the release definition says "available" without saying within what time.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
