---
id: BCSO:0046
label: Resource
module: M04
parent: BCSO:0173
constraints: A02, A34
predicates: none
links:
  - BCSOR:001 BCSO:0047 | part of: a resource quantity is held in a bounded resource pool
  - BCSOR:003 BCSO:0055 | participates in: a resource is what consumption uses up
  - BCSOR:003 BCSO:0056 | participates in: a resource is what replenishment restores
  - BCSOR:007 BCSO:0017 | has state variable: the amount of a resource is tracked by a state variable
---
# BCSO:0046 Resource

## 1. Identity
ID BCSO:0046, label Resource, module M04 Resource, Capacity & Reserve, RC-3.0 parent Role BCSO:0173.
RC-3.0 definition: "Matter, energy, information, time, attention, capacity, authority, or other consumable/enabling quantity required for system processes."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role: the status a quantity holds relative to a declared process, not a kind of thing. Oxygen, glucose and blood are material entities; time, attention and authority are not material at all, and "capacity" in the list is a quality (BCSO:0048); what unites them is that each counts as a resource only for some process. The RC-3.0 parent Role BCSO:0173 carries that reading, and the bearer is attached by bears role (BCSOR:110). [authoring judgment]

## 3. Scope and distinctions
An instance is the status a named quantity holds for some declared process that requires it, either by using it up (oxygen, ATP, fibrinogen) or by needing it present (circulating volume as the medium of transport, authority to give blood). The status is context-relative: the same unit of blood is a resource for the transfusion it is issued for and not for every process that could use blood.
- Resource pool BCSO:0047: the bounded store of a resource; oxygen is the resource, the body oxygen store is the pool. Test: does it have a boundary and a size?
- Capacity BCSO:0048: the maximum rate at which work can be done; cardiac output maximum is a capacity, not a resource. Test: is it a quantity that is held, or a ceiling on a rate?
- Reserve capacity BCSO:0050: accessible capability beyond current demand; a resource may be abundant while reserve is small because it is inaccessible.
- Demand BCSO:0052: the required amount; the resource is what meets it.

## 4. Necessary conditions
- At least one declared process requires it. A substance no process needs is not a resource in that context.
- A bearer that holds the role: the entity, process or variable the status is of, attached by bears role (BCSOR:110).
- It is quantifiable, at least ordinally. Without a quantity, deficit and utilization cannot be computed.

## 5. Required attributes
- `bearer_ref` (the bearer of the role, BCSOR:110), `kind` (matter, energy, information, time, attention, capacity, authority), `quantity_kind` and `unit` (A34), `consumable` (true if use depletes it) or `enabling` (true if presence suffices), `required_by[]` (process references), `amount` with time index (A02).

## 6. Connections
- is_a Role BCSO:0173 (RC-3.0 parent, M11): being a resource is a context-dependent status borne by a quantity, not a kind of thing.
- part of (BCSOR:001) BCSO:0047 Resource pool: oxygen bound to haemoglobin is part of the body oxygen store.
- participates in (BCSOR:003) BCSO:0055 Consumption: oxygen is used by mitochondrial respiration.
- participates in (BCSOR:003) BCSO:0056 Replenishment: red cells are restored by erythropoiesis or transfusion.
- has state variable (BCSOR:007) BCSO:0017 State variable: circulating blood volume in mL, haemoglobin in g/dL.
- Incoming: Function BCSO:0013, System process BCSO:0015, Effector BCSO:0032, Adaptability BCSO:0045 and Dependency BCSO:0008 consume resources (BCSOR:015); the quantity that holds the status is attached by bears role (BCSOR:110).

## 7. Domain profile bindings
Not warranted: Resource is a domain-neutral role class; specific resources such as oxygen, haemoglobin or fibrinogen carry codes in domain profiles, not this class.

## 8. Physiological exemplar
In the cardiovascular system during haemorrhage, the central consumable resource is oxygen. Arterial oxygen content is about 1.34 mL O2 per g haemoglobin times saturation, plus a small dissolved fraction, about 20 mL/dL at a haemoglobin of 15 g/dL [S1, high]. Delivery is cardiac output times content, about 1000 mL/min at rest, against a resting consumption of about 250 mL/min [S1, high]. Enabling resources include circulating blood volume, about 70 mL/kg, and coagulation proteins such as fibrinogen [S1, high] [S2, moderate].

## 9. Failure and pathophysiology
Resources fail by loss (bleeding removes red cells, plasma and clotting factors together), by consumption faster than supply (clotting factors used up at wound sites), and by dilution (crystalloid lowers haemoglobin and fibrinogen concentration without adding either) [S2, moderate]. A reasoning failure is treating an enabling resource such as volume as if it were consumed: blood lost from a vessel is not "used", and the deficit it leaves is in transport capacity, not in any process's consumption. [authoring judgment]

## 10. Observables and measurement
Haemoglobin (g/dL) by laboratory or point-of-care analyser; arterial oxygen saturation (percent) by oximetry; fibrinogen (g/L) by Clauss assay; blood volume is rarely measured directly and is usually inferred from estimated loss [S1, high] [S2, moderate].

## 11. Temporal behaviour
Resources turn over on very different time scales: body oxygen stores would last only minutes without ventilation, plasma volume is restored over one to three days, and red cell mass over weeks [S1, high] [S3, high].

## 12. Clinical reasoning use
"Which resource is short?" separates shock types: haemorrhage loses carrier (haemoglobin) and medium (volume) together, hypoxaemia loses saturation with volume intact. Naming the resource tells the clinician what to replace. Ignoring it leads to replacing volume with crystalloid when the missing resource is oxygen-carrying capacity. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interventions act on a particular resource, its pool, its consumption or its replenishment, and are recorded in BCSO:0047, BCSO:0055 and BCSO:0056 rather than on the general class.

## 14. Non-biological realization
Fuel, water and spare parts in a power plant, or CPU time and memory in a computing cluster [authoring judgment]. Mapping kind: identity/reuse, since Resource is domain-neutral and the same class applies. TM ceiling applies to particular mappings, default TM0.

## 15. Mathematical representation
A typed quantity r with amount R(t) ≥ 0 in a declared unit, and a set of processes p that require it with requirement rate d_p(t). For consumables, dR/dt = s(t) − Σ c_p(t), supply minus consumption; for enabling resources the requirement is a presence condition R(t) ≥ R_min,p.

## 16. Parameters and ranges
- oxygen carrying constant of haemoglobin | k_Hb | 1.34 to 1.39 | mL O2/g | [S1, high]
- resting oxygen delivery, adult | DO2 | about 900 to 1100 | mL/min | [S1, high]
- resting oxygen consumption, adult | VO2 | about 200 to 300 | mL/min | [S1, high]
- plasma fibrinogen, adult reference | Fib | about 2 to 4 | g/L | [authoring judgment]

## 17. Computational realization
A `Resource` type record `{id, kind, quantity_kind, unit, consumable, required_by[], floor}` resolved by RT03 (ontology and profile resolver); amounts are time-indexed values in RT06 (event-sourced state store); RT04 (type and unit checker) refuses arithmetic across incompatible resource units. The `floor` field feeds the CriticalResourcesAboveFloor term of P001 and the Resources(a, Z_t) term of P007. [authoring judgment]

## 18. Predicate roles
No release predicate names Resource in its source basis. Resources are read indirectly: P001 Viable uses CriticalResourcesAboveFloor(Z_t, Profile), and P007 ActionAdmissible uses Resources(a, Z_t), both over resource amounts [S4, high]. No predicate outputs a Resource. [authoring judgment]

## 19. Executable check
`declare_resource(kind, unit, required_by)` refuses a resource with no requiring process, a declaration with no bearer, an amount without a unit or time index, or a negative amount for a consumable.

## 20. Falsifier
If a quantity declared as a resource for a process can be driven to zero with no change in that process's rate or outcome over the declared horizon, it was not required and the declaration is wrong.

## 21. Competency questions
- Which resources does this process require, and which are consumed versus merely enabling?
- Which resource is limiting oxygen delivery in this patient now?

## 22. Axiom bindings
- A02 State-time binding: resource amounts are time-indexed states.
- A34 Semantic determinacy: each resource must declare quantity kind and unit for deterministic validation.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, ISBN 978-0-323-59712-8, oxygen transport and circulation chapters (chapter/page not verified); verified 2026-12-18.
- S2: Hess JR et al., 2008, The coagulopathy of trauma: a review of mechanisms, Journal of Trauma 65(4):748-754, doi:10.1097/TA.0b013e3181877a9c; verified 2026-12-18.
- S3: Lumb AB and Thomas CR, 2021, Nunn and Lumb's Applied Respiratory Physiology, 9th edition, Elsevier, ISBN 978-0-7020-7908-5, oxygen stores section (chapter/page not verified); verified 2026-12-18.
- S4: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P001 and P007.

## 24. Known gaps and limitations
RC-3.0 C030 reparented Resource from Entity to Role BCSO:0173, so the reading this record argued for, a status borne by a quantity rather than a kind of thing, is now in the release, with the bearer attached by bears role (BCSOR:110). Two parts of the finding stand: the definition still lists capacity and authority, which are a quality (BCSO:0048) and a governance object (BCSO:0174); and Role BCSO:0173 is itself defined as a "responsibility or position" borne by an agent or entity, which fits authority better than it fits oxygen or time. The consumable/enabling distinction is not in the definition's structure and is added here as an attribute. [authoring judgment]
Source check 2026-12-18: S2 (Hess 2008) abstract does not state a fibrinogen reference interval, so the Fib row basis is now authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
