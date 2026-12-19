---
id: BCSO:0006
label: Interface
module: M01
parent: Relational entity
constraints: A34, A42
predicates: none
links:
  - BCSOR:001 BCSO:0004 | part of: an interface is a site on a boundary
  - BCSOR:003 BCSO:0007 | participates in: an interface is an endpoint of a connection
  - BCSOR:077 BCSO:0240 | has quantity kind: an interface carries a typed quantity
  - BCSOR:018 BCSO:0048 | constrained by: an interface has a transfer capacity
---
# BCSO:0006 Interface

## 1. Identity
ID BCSO:0006, label Interface, module M01 Structure & Boundary, RC-3.0 parent Relational entity.
RC-3.0 definition: "A defined locus through which matter, energy, information, authority, or work crosses between components or systems."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A relational entity: a site that exists only between two sides and is defined by what crosses it. Parent Relational entity fits. [authoring judgment]

## 3. Scope and distinctions
- Connection BCSO:0007: the persistent link between two entities; an interface is the site where the link meets one side.
- System boundary BCSO:0004: the whole criterion; an interface is one crossing site on it.
- Component BCSO:0003: a constituent, not a crossing site.
Note the release definition includes authority and work, so a clinical handoff is an interface too.

## 4. Necessary conditions
- Between two declared sides (components or systems).
- Something specific crosses: matter, energy, information, authority or work.
- A defined locus. If crossing happens everywhere, there is no interface, only a permeable boundary.

## 5. Required attributes
- `sides` (two references), `crossing_kind`, `direction`, `quantity_kind` and `unit` (A42), `capacity` where known.

## 6. Connections
- is_a Relational entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0004 System boundary: the capillary wall is a crossing site on the intravascular boundary.
- participates in (BCSOR:003) BCSO:0007 Connection: the aortic valve is an endpoint of the ventricle-aorta connection.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: volume flow crosses the capillary wall.
- constrained by (BCSOR:018) BCSO:0048 Capacity: an interface has a maximum transfer rate.

## 7. Domain profile bindings
Not warranted: Interface is a neutral relational role; specific anatomical interfaces such as valves or capillary walls are coded in domain profiles.

## 8. Physiological exemplar
The capillary wall as the interface between plasma and interstitium. Fluid crosses according to hydrostatic and oncotic pressure differences, with the glycocalyx and endothelial clefts as the effective barrier [S1, high]. In haemorrhage, falling capillary hydrostatic pressure shifts the balance toward absorption, so fluid moves into the plasma [S2, moderate].

## 9. Failure and pathophysiology
Interface failure changes what crosses. In sepsis, capillary leak lets protein and fluid out of the plasma, so the same interface that refills volume after haemorrhage drains it [S1, high]. In reasoning, an unrecorded interface hides a flow. [authoring judgment]

## 10. Observables and measurement
Crossing flows are usually inferred rather than measured directly: haemodilution (fall in haematocrit or haemoglobin) after haemorrhage is indirect evidence of fluid crossing into plasma [S2, moderate].

## 11. Temporal behaviour
Each interface has a transfer time course. Transcapillary refill after haemorrhage proceeds over minutes to hours, with a rapid early phase [S2, moderate].

## 12. Clinical reasoning use
A normal first haemoglobin after a large bleed is expected because refill across the capillary interface has not yet happened; interpreting it as "no significant loss" is a known error [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: Interface is a neutral role, and drugs that change transfer across specific interfaces (for example diuretics at the nephron) are recorded with those specific interfaces in domain profiles.

## 14. Non-biological realization
A software API, a substation transformer between transmission and distribution, or a nursing handoff that transfers authority and information. Mapping kind: identity/reuse for the class; any claim that a handoff behaves like a capillary wall is heuristic, TM0. [authoring judgment]

## 15. Mathematical representation
A typed port carrying a pair of variables, such as effort and flow in a bond graph (pressure and volume flow for fluids) [S4, high]. Transcapillary flow can be written J_v = K_f[(P_c − P_i) − σ(π_c − π_i)] [S1, high].

## 16. Parameters and ranges
- capillary hydrostatic pressure, arterial end | P_c | about 30 to 35 | mmHg | [S1, moderate]
- plasma oncotic pressure | π_c | about 25 to 28 | mmHg | [S1, high]
- reflection coefficient for plasma proteins | σ | about 0.9 | dimensionless | [S1, moderate]

## 17. Computational realization
A typed `Port` `{id, side_a, side_b, crossing_kind, direction, quantity_kind, unit, capacity}`. RT04 (type and unit checker) rejects connecting ports whose quantity kinds or units disagree (A43); RT05 requires every crossing in a boundary to name a port; handoff ports feed RT10 and are checked against A24. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes an interface as an argument; flows through interfaces reach predicates as state variable changes.

## 19. Executable check
`declare_interface(sides, crossing_kind, quantity_kind, unit)` requires both sides, a crossing kind, a quantity kind and a unit. It refuses a record missing any of these, or a connection between ports of incompatible quantity kinds.

## 20. Falsifier
Block the proposed interface in a model. If the crossing continues unchanged, the crossing happens somewhere else and the interface was misidentified.

## 21. Competency questions
- Through which site is this volume or information entering or leaving?
- What limits the rate of transfer?

## 22. Axiom bindings
- A34 Semantic determinacy: interfaces need units and value domains for deterministic validation.
- A42 Measurement determinacy: quantities crossing an interface identify quantity kind and unit.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 16 (microcirculation and capillary fluid exchange); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Levick JR and Michel CC, 2010, Microvascular fluid exchange and the revised Starling principle, Cardiovascular Research 87(2).
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.
- S4: Karnopp DC, Margolis DL and Rosenberg RC, 2012, System Dynamics: Modeling, Simulation, and Control of Mechatronic Systems, 5th edition, Wiley.

## 24. Known gaps and limitations
The revised Starling principle shows that sustained absorption at venous ends is smaller than the classical model implies [S2, moderate], so refill estimates built on classical Starling numbers may overstate it. The line between Interface and Connection is not fixed by the release registry.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
