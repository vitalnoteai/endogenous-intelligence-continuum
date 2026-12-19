---
id: BCSO:0009
label: Topology
module: M01
parent: Information content entity
constraints: A55
predicates: none
links:
  - BCSOR:064 BCSO:0012 | maps to: a topology is the connection layer of an architecture
  - BCSOR:027 BCSO:0283 | moderated by: network reserve depends on topology
  - BCSOR:025 BCSO:0284 | contributes to: some topologies are fragile
---
# BCSO:0009 Topology

## 1. Identity
ID BCSO:0009, label Topology, module M01 Structure & Boundary, RC-3.0 parent Information content entity.
RC-3.0 definition: "A representation of system entities and their structural or dependency relations."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information artifact: a representation, not the physical layout itself. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
- System architecture BCSO:0012: adds functions, constraints, interfaces and organizing principles; topology records entities and relations only.
- Hierarchy level BCSO:0010: orders by level of organization; topology says who connects to whom.
- Connection BCSO:0007: one edge; topology is the whole pattern.

## 4. Necessary conditions
- A set of entities and a set of structural or dependency relations among them.
- Every relation refers to entities in the set.

## 5. Required attributes
- `system_ref`, `nodes[]`, `edges[]`, `relation_kind` (structural or dependency), `version`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- maps to (BCSOR:064) BCSO:0012 System architecture: the topology is the connection layer of the architecture.
- moderated by (BCSOR:027) BCSO:0283 Network reserve: how much reserve can reach a deficit depends on the paths available.
- contributes to (BCSOR:025) BCSO:0284 Fragility: a topology with single points of failure is fragile.

## 7. Domain profile bindings
Not warranted: a topology is an analysis-specific representation and has no external terminology code.

## 8. Physiological exemplar
The circulation is two pumps in series with organ beds in parallel; the parallel arrangement lets the body redistribute flow, cutting skin, gut and kidney flow while preserving brain and heart during haemorrhage [S1, high]. Collateral topology also matters: the circle of Willis gives the brain alternative paths [S1, high].

## 9. Failure and pathophysiology
Organs with end-arterial supply have no alternative path, so occlusion causes infarction; organs with dual or collateral supply tolerate it better [S1, high].

## 10. Observables and measurement
Not warranted: a topology is constructed from anatomical or imaging data rather than measured as a quantity; the imaging procedures belong in measurement classes.

## 11. Temporal behaviour
Not warranted: the representation itself is static per version; topological change (collateral growth, vessel occlusion) is recorded as a new version.

## 12. Clinical reasoning use
Knowing that organ beds sit in parallel explains why mottled skin and falling urine output precede confusion in haemorrhage: flow is withdrawn from the peripheral beds first [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: topology is a representation and not a drug target; interventions that change structure, such as revascularisation, act on the anatomy and are recorded there.

## 14. Non-biological realization
A grid one-line diagram or a computer network map. Mapping kind: structural, and the claim that grid parallel feeders behave like parallel organ beds for redistribution is TM1 at most. [authoring judgment]

## 15. Mathematical representation
A graph G = (V, E) with degree distribution, connectivity, centrality and articulation points [S2, high].

## 16. Parameters and ranges
Not warranted: topology is described by graph properties computed per instance, not by fixed parameter ranges; those properties belong to each instance's analysis.

## 17. Computational realization
A versioned graph object. RT05 rejects edges referring to undeclared nodes; RT08 computes alternative paths and articulation points when planning; network reserve evaluation (A55) traverses it. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a topology as an argument; P005 ReserveAdequate depends on topology through reserve accessibility.

## 19. Executable check
`validate_topology(G)` computes connectivity and articulation points. It refuses an edge referring to an undeclared node or a node with no relation to anything.

## 20. Falsifier
Two systems with the same recorded topology that differ in behaviour the record attributes to topology show the topology is missing a relevant edge or weight.

## 21. Competency questions
- Is there an alternative path if this vessel or link fails?
- Which beds lose flow first when supply falls?

## 22. Axiom bindings
- A55 Network reserve semantics: reserve accounts for topology and routing.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 14 (overview of the circulation); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Newman MEJ, 2010, Networks: An Introduction, Oxford University Press.

## 24. Known gaps and limitations
Topology omits weights and delays, so it cannot by itself predict redistribution magnitude.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
