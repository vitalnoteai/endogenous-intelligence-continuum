---
id: BCSO:0008
label: Dependency
module: M01
parent: Relational entity
constraints: A55, A14
predicates: none
links:
  - BCSOR:015 BCSO:0046 | consumes: a dependency often names a resource the dependent consumes
  - BCSOR:025 BCSO:0091 | contributes to: chains of dependency carry failure cascades
  - BCSOR:027 BCSO:0281 | moderated by: redundancy weakens a dependency
  - BCSOR:097 BCSO:0007 | coupled to: a dependency usually travels along a connection
---
# BCSO:0008 Dependency

## 1. Identity
ID BCSO:0008, label Dependency, module M01 Structure & Boundary, RC-3.0 parent Relational entity.
RC-3.0 definition: "A relation in which realization of one function, state, or process requires another entity, resource, condition, or process."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A directed relational entity: one side requires the other. Parent Relational entity fits. [authoring judgment]

## 3. Scope and distinctions
- Connection BCSO:0007: permits transfer; a dependency is a requirement. A connection can exist without dependency, and a dependency can exist without a direct connection (shared environmental condition).
- Causal effect BCSO:0261: an estimated magnitude of influence; a dependency is a necessity claim.
- Coupling BCSO:0279: mutual dynamic influence; a dependency is directional.

## 4. Necessary conditions
- A named dependent (function, state or process) and a named requirement.
- Direction: removing the requirement prevents or degrades the dependent.
- A requirement type: existence, operation or supply.

## 5. Required attributes
- `dependent`, `required`, `requirement_type`, `redundancy` (number of alternative suppliers), `scale`.

## 6. Connections
- is_a Relational entity (release parent, upper level).
- consumes (BCSOR:015) BCSO:0046 Resource: tissue function depends on oxygen supply.
- contributes to (BCSOR:025) BCSO:0091 Cascade: chained dependencies carry failure from one organ to the next.
- moderated by (BCSOR:027) BCSO:0281 Redundancy: dual blood supply weakens the dependency of liver tissue on one vessel.
- coupled to (BCSOR:097) BCSO:0007 Connection: oxygen supply travels along vascular connections.

## 7. Domain profile bindings
Not warranted: Dependency is a neutral relation with no external terminology equivalent; specific dependencies are expressed through domain classes.

## 8. Physiological exemplar
Brain function depends on continuous cerebral blood flow: consciousness is lost within seconds of flow arrest [S1, high]. Cardiac output in turn depends on venous return, which depends on circulating volume [S1, high], so haemorrhage threatens the brain through a dependency chain.

## 9. Failure and pathophysiology
Dependencies make failure propagate: hypovolaemia lowers renal perfusion and produces prerenal acute kidney injury [S1, high]. Single points of failure, where a dependency has no redundancy, are where systems break first. [authoring judgment]

## 10. Observables and measurement
Not warranted: a dependency is inferred from structure or from what happens when the requirement is removed; it has no bedside measurement of its own.

## 11. Temporal behaviour
The tolerance window before a dependent fails varies widely: seconds for the brain without flow, minutes to hours for kidney and gut under reduced perfusion [S1, moderate].

## 12. Clinical reasoning use
Ranking organs by how fast they fail when a shared requirement is withdrawn sets resuscitation priority: brain and heart first, kidney and gut later. Ignoring dependency order leads to defending the wrong organ. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: interventions restore or replace the required resource or process, and those are recorded with the resource or process; the dependency relation itself is not a drug target.

## 14. Non-biological realization
A service that depends on a database, or a hospital ward that depends on one oxygen manifold. Mapping kind: identity/reuse; claims that a dependency behaves like a specific physiological one are heuristic, TM0. [authoring judgment]

## 15. Mathematical representation
A directed graph of necessity; its transitive closure gives failure propagation paths, and nodes whose removal disconnects many dependents are single points of failure [S2, high] [S3, high].

## 16. Parameters and ranges
- redundancy count | r | 0 (single point of failure) upward | count | [authoring judgment]
- exemplar time to loss of consciousness after cerebral flow arrest | t_loc | about 5 to 15 | s | [S1, moderate]

## 17. Computational realization
A directed `Dependency` edge `{dependent, required, type, redundancy}` in the runtime graph. RT08 (planner) traverses dependencies to find what an intervention must restore first; RT09 can block an action that removes a requirement of a protected function. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a dependency directly; P005 ReserveAdequate and P001 Viable are affected through the resources and functions the dependency links.

## 19. Executable check
`dependency_closure(graph)` computes transitive closure and flags cycles and nodes with redundancy 0. It refuses a dependency missing its dependent, its requirement or its type.

## 20. Falsifier
Remove the required entity. If the dependent continues unchanged across the horizon, there was no dependency.

## 21. Competency questions
- If this supply fails, what fails next and how soon?
- Where are the single points of failure?

## 22. Axiom bindings
- A14 Causal-claim burden: a dependency used causally states the model under which it holds.
- A55 Network reserve semantics: reserve accounting follows dependency and routing.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 62 (cerebral blood flow) and chapter 27 (glomerular filtration and renal blood flow); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Avizienis A, Laprie JC, Randell B and Landwehr C, 2004, Basic concepts and taxonomy of dependable and secure computing, IEEE Transactions on Dependable and Secure Computing 1(1).
- S3: Newman MEJ, 2010, Networks: An Introduction, Oxford University Press.

## 24. Known gaps and limitations
Strength of dependence (partial versus total) is not in the release definition.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
