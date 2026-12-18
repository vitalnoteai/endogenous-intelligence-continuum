---
id: BCSO:0010
label: Hierarchy level
module: M01
parent: Information content entity
constraints: A37, A53, A54
predicates: none
links:
  - BCSOR:064 BCSO:0276 | maps to: a hierarchy level corresponds to a scale
  - BCSOR:095 BCSO:0277 | aggregated by: moving up a level needs an aggregation rule
  - BCSOR:096 BCSO:0278 | decomposed by: moving down a level needs a decomposition rule
---
# BCSO:0010 Hierarchy level

## 1. Identity
ID BCSO:0010, label Hierarchy level, module M01 Structure & Boundary, frozen parent Information content entity.
Frozen definition: "A declared level of organization used to distinguish nested system scales."
Development record. RC-2.2 frozen definition controls.

## 2. Ontological category
An information artifact: a declared stratum in a nested organization. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
- Scale BCSO:0276: a measurement or resolution range; a hierarchy level is a stratum of organization. They often coincide but need not.
- Subsystem BCSO:0002: one part at a level; the level is the stratum containing many parts.
- Topology BCSO:0009: who connects to whom, not which stratum.

## 4. Necessary conditions
- An ordering of levels (one is nested in another).
- Members assigned to exactly one level for the analysis.
- Interactions within a level are stronger or faster than across levels, or the levels are not useful.

## 5. Required attributes
- `name`, `rank`, `members[]`, `aggregation_rule_up`, `decomposition_rule_down`.

## 6. Connections
- is_a Information content entity (frozen parent, upper level).
- maps to (BCSOR:064) BCSO:0276 Scale: organ level corresponds to centimetre and second-to-minute scales.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: summing organ flows gives cardiac output.
- decomposed by (BCSOR:096) BCSO:0278 Decomposition rule: splitting cardiac output into regional flows needs a rule.

## 7. Domain profile bindings
Not warranted: levels are declared per analysis; anatomical granularity terms exist in external ontologies but are bound in domain profiles, not in the neutral class.

## 8. Physiological exemplar
Molecule, organelle, cell, tissue, organ, organ system, whole body: the standard physiological hierarchy [S1, high]. In haemorrhage, whole-body (blood volume), organ-system (circulation), organ (kidney perfusion) and cell (lactate production from anaerobic metabolism) are all in play.

## 9. Failure and pathophysiology
Level confusion is a reasoning failure: a normal whole-body blood pressure does not guarantee organ- or tissue-level perfusion, so lactate can rise while pressure is held [S2, high].

## 10. Observables and measurement
Not warranted: levels are declared, not measured; each level has its own observables, recorded with the state variables at that level.

## 11. Temporal behaviour
Higher levels typically change more slowly than lower ones, which is what makes them separable [S3, high]; this is a property of nearly decomposable systems rather than of the level as an object.

## 12. Clinical reasoning use
Asking "at which level is this claim true?" stops a normal blood pressure being read as normal tissue perfusion, the core trap of compensated shock (A37). [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: levels are representational strata and not intervention targets; interventions act on entities at a level and are recorded with them.

## 14. Non-biological realization
Unit, plant, enterprise in process industry; device, substation, control area in a grid. Mapping kind: structural, TM1. [authoring judgment]

## 15. Mathematical representation
A nearly completely decomposable system: an interaction matrix that is block-diagonal with small coupling ε between blocks; each nesting of blocks is a level [S3, high] [S4, high].

## 16. Parameters and ranges
- cross-level to within-level coupling ratio | ε_lvl | well below 1; near 1 means the levels are not separable | dimensionless | [S4, moderate]

## 17. Computational realization
An ordered `Level` enumeration attached to every declaration, state variable and claim. RT04 rejects comparisons across levels unless an aggregation or decomposition rule is cited (A37, A54); RT05 tags each predicate evaluation with its level. [authoring judgment]

## 18. Predicate roles
Not warranted: no frozen predicate takes a level as an argument, but every predicate result carries a level tag through its Z_t scope.

## 19. Executable check
`assign_levels(members)` gives each member exactly one level and computes the cross-level coupling ratio. It refuses a member assigned to two levels or a comparison across levels without an aggregation rule.

## 20. Falsifier
If cross-level coupling is as strong and fast as within-level coupling, the proposed levels are not levels.

## 21. Competency questions
- At which level is this claim intended to hold?
- What rule lets this organ-level finding stand for the whole body?

## 22. Axiom bindings
- A37 Multi-scale consistency: claims are not projected across levels without a model.
- A53 Scale binding: claims state their level.
- A54 Aggregation transparency: cross-level rules preserve uncertainty and loss.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 1 (functional organization of the human body); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11), lactate as a perfusion marker.
- S3: Simon HA, 1962, The architecture of complexity, Proceedings of the American Philosophical Society 106(6).
- S4: Simon HA and Ando A, 1961, Aggregation of variables in dynamic systems, Econometrica 29(2).

## 24. Known gaps and limitations
Whether levels are defined by spatial scale, time scale or specification is not fixed by the frozen core.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
