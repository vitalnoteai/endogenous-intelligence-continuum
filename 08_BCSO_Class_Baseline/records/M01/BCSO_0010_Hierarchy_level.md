---
id: BCSO:0010
label: Hierarchy level
module: M01
parent: Information content entity
constraints: A37, A53, A54
predicates: none
links:
  - BCSOR:064 BCSO:0276 | maps to: a hierarchy level is the organizational dimension of a scale
  - BCSOR:095 BCSO:0277 | aggregated by: moving up a level needs an aggregation rule
  - BCSOR:096 BCSO:0278 | decomposed by: moving down a level needs a decomposition rule
---
# BCSO:0010 Hierarchy level

## 1. Identity
ID BCSO:0010, label Hierarchy level, module M01 Structure & Boundary, RC-3.0 parent Information content entity.
RC-3.0 definition: "A declared level of organization, defined by part-whole nesting, that is the organizational dimension of scale."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a declared stratum in a nested organization. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
- Scale BCSO:0276: the declared granularity at which a claim or model is evaluated, across spatial, temporal, organizational, functional and abstraction dimensions. A hierarchy level is not a separate thing beside a scale: it is the organizational dimension of one, and RC-3.0 states this from both sides. The distinction that remains is dimensional, not categorical: a spatial or temporal range is a scale and not a hierarchy level, and two strata can share a spatial range while differing in part-whole nesting.
- Subsystem BCSO:0002: one part at a level; the level is the stratum containing many parts.
- Topology BCSO:0009: who connects to whom, not which stratum.

## 4. Necessary conditions
- Part-whole nesting: the members of a lower level are parts of a member of the level above, and the ordering of levels is that nesting.
- Members assigned to exactly one level for the analysis.
- A declaration: the nesting is stated for the analysis, not inferred from the subject matter.
Near-decomposability (interactions within a level stronger or faster than across levels) is what makes a set of levels useful and separable, but RC-3.0 defines the level by nesting, so weak cross-level coupling is not a necessary condition.

## 5. Required attributes
- `name`, `rank`, `members[]`, `aggregation_rule_up`, `decomposition_rule_down`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0276 Scale: the organ level is the organizational dimension of a scale whose spatial and temporal dimensions are centimetres and seconds to minutes; the relation is the declaration RC-3.0 requires of a scale's organizational dimension, not a loose correspondence.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: summing organ flows gives cardiac output.
- decomposed by (BCSOR:096) BCSO:0278 Decomposition rule: splitting cardiac output into regional flows needs a rule.

## 7. Domain profile bindings
Not warranted: levels are declared per analysis; anatomical granularity terms exist in external ontologies but are bound in domain profiles, not in the neutral class.

## 8. Physiological exemplar
Molecule, organelle, cell, tissue, organ, organ system, whole body: the standard physiological hierarchy, and each step is part-whole nesting, cells being parts of a tissue and tissues parts of an organ [S1, high]. In haemorrhage, whole-body (blood volume), organ-system (circulation), organ (kidney perfusion) and cell (lactate production from anaerobic metabolism) are all in play.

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
Not warranted: no release predicate takes a level as an argument, but every predicate result carries a level tag through its Z_t scope.

## 19. Executable check
`assign_levels(members)` gives each member exactly one level, checks that each member of a level is a part of a member of the level above, and computes the cross-level coupling ratio. It refuses a member assigned to two levels, a level whose members are not parts of the level above, and a comparison across levels without an aggregation rule. A coupling ratio near 1 is reported as a separability warning, not a refusal.

## 20. Falsifier
If the members assigned to a lower level are not parts of a member of the level above, the proposed strata are not hierarchy levels but some other partition. Cross-level coupling as strong and fast as within-level coupling does not refute the nesting; it shows the levels are not separable, which is a different claim and the one ε_lvl in field 16 tests.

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
RC-3.0 C078 fixed what had been open here: a hierarchy level is defined by part-whole nesting and is the organizational dimension of scale, and the matching change to Scale BCSO:0276 states the same relation from the other side, so levels are no longer left to be read off spatial or temporal scale. The release relations still have no "nested in" relation between two levels, so the ordering is held in the `rank` attribute rather than as a link.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
