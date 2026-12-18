---
id: BCSO:0003
label: Component
module: M01
parent: Entity
constraints: A01
predicates: none
links:
  - BCSOR:001 BCSO:0001 | part of: a component is a constituent of a system
  - BCSOR:097 BCSO:0006 | coupled to: a component interacts through at least one interface
  - BCSOR:004 BCSO:0013 | has function: a component contributes to system function
  - BCSOR:003 BCSO:0015 | participates in: a component bears a role in system processes
---
# BCSO:0003 Component

## 1. Identity
ID BCSO:0003, label Component, module M01 Structure & Boundary, RC-3.0 parent Entity.
RC-3.0 definition: "A material, informational, organizational, or computational constituent that participates in system structure or function."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A role-bearing entity: any material, informational, organizational or computational thing, counted as a component because it is a constituent of a declared system. Being a component is relative to the system, not intrinsic. Parent Entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a constituent treated as a unit for the system's purpose, with its internal structure not analysed at that level.
- Subsystem BCSO:0002: analysed for its own purpose with its own internal interactions. Test: do we open the box?
- Interface BCSO:0006: the site where a component meets a crossing, not the component.
- Connection BCSO:0007: the link between components, not a constituent.

## 4. Necessary conditions
- Member of a declared system. A free-standing object is not a component.
- Individually identifiable within that system.
- Participates in structure or function through at least one interaction.

## 5. Required attributes
- `system_ref`: the system of which it is a component.
- `kind`: material, informational, organizational or computational.
- `interfaces[]`: at least one.

## 6. Connections
- is_a Entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0001 System: the heart is a component of the cardiovascular system.
- coupled to (BCSOR:097) BCSO:0006 Interface: the heart meets the vessels at the valves and great vessel ostia.
- has function (BCSOR:004) BCSO:0013 Function: the heart's function is pumping.
- participates in (BCSOR:003) BCSO:0015 System process: the heart participates in circulation.

## 7. Domain profile bindings
Not warranted: Component is a role any entity can take in a declared system, so it has no clean external code; the entity filling the role (for example a heart, coded in UBERON) carries the code in its domain profile.

## 8. Physiological exemplar
For a whole-circulation analysis, the heart treated as a pump with a Frank-Starling relationship between filling and stroke volume, without opening it into myocytes [S1, high]. For a cellular-energy analysis, the Na+/K+-ATPase is a component of the myocyte [S1, high].

## 9. Failure and pathophysiology
Component failure propagates through the system's dependencies: a failing ventricle lowers output and raises upstream venous pressure [S1, high]. The modelling failure is treating something as a black box when its internals matter, for example treating "the kidney" as one component in a question about tubular versus glomerular injury. [authoring judgment]

## 10. Observables and measurement
Not warranted: components are observed through their own state variables, which are recorded in State variable BCSO:0017 and the M15 measurement classes.

## 11. Temporal behaviour
Not warranted: Component is a structural role with no characteristic time course of its own; timing belongs to the processes components take part in.

## 12. Clinical reasoning use
Naming components fixes the grain of reasoning. In haemorrhage the useful components are blood volume, heart, resistance vessels and capacitance veins, not individual cells. Picking the wrong grain either drowns the reasoning in detail or hides the failing part. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: drugs target specific components such as receptors or vessels, and those claims belong in the records of the specific component classes or domain profiles, not in the neutral role class.

## 14. Non-biological realization
A pump or valve in a process loop, or a service in a software system. Mapping kind: identity/reuse. [authoring judgment]

## 15. Mathematical representation
A node in the system's interaction graph, or a black box with typed input and output ports and a transfer function relating them [S2, high].

## 16. Parameters and ranges
Not warranted: Component has no parameters of its own; numerical properties belong to the particular component's state variables and transfer function.

## 17. Computational realization
A `Component` record `{id, system_ref, kind, interfaces[], function_refs[]}` and a node in the runtime graph. RT03 resolves its class; RT05 rejects a component with no system or no interface; RT08 (planner) uses component nodes as targets when planning interventions. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a component as a direct argument; predicates read state variables, which components carry.

## 19. Executable check
`declare_component(id, system, interfaces)` requires a system reference and at least one interface. It refuses an orphan component or one with no interface.

## 20. Falsifier
Remove the component in a model and leave the boundary unchanged. If no output attributed to the system changes, the item was decorative, not a participating component.

## 21. Competency questions
- Which component, if lost, would change this output?
- At what grain should this system be decomposed for this question?

## 22. Axiom bindings
- A01 Contextualized identity: component status is relative to a declared system and context.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 9 (cardiac muscle; the heart as a pump); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: Astrom KJ and Murray RM, 2008, Feedback Systems: An Introduction for Scientists and Engineers, Princeton University Press.

## 24. Known gaps and limitations
The component versus subsystem line depends on the level of analysis, not on the thing itself, and the release registry gives no rule for choosing it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
