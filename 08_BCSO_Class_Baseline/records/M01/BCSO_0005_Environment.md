---
id: BCSO:0005
label: Environment
module: M01
parent: Entity aggregate
constraints: A01, A58
predicates: none
links:
  - BCSOR:018 BCSO:0004 | constrained by: environment is defined relative to a declared boundary
  - BCSOR:024 BCSO:0061 | causes: external events are a source of perturbation
  - BCSOR:097 BCSO:0001 | coupled to: environment exchanges matter, energy and information with the system
---
# BCSO:0005 Environment

## 1. Identity
ID BCSO:0005, label Environment, module M01 Structure & Boundary, RC-3.0 parent Entity aggregate.
RC-3.0 definition: "Entities and processes outside the focal boundary that can influence or be influenced by the focal system."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An aggregate of entities and processes, defined relatively: the same thing is environment for one system and member of another. Parent Entity aggregate fits. [authoring judgment]

## 3. Scope and distinctions
Only what can influence or be influenced counts; the rest of the universe is not environment.
- System context BCSO:0011: the declared frame, not the surroundings.
- System boundary BCSO:0004: the line, not what lies beyond it.
- Perturbation BCSO:0061: an event that may come from the environment; the environment is the source, not the event.

## 4. Necessary conditions
- Outside a declared boundary.
- Able to influence or be influenced by the system. Remove all possible coupling and it is irrelevant universe, not environment.

## 5. Required attributes
- `boundary_ref`, `members[]`, `couplings[]` (which crossings link it to the system).

## 6. Connections
- is_a Entity aggregate (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0004 System boundary: environment exists only relative to the boundary.
- causes (BCSOR:024) BCSO:0061 Perturbation: trauma, heat or a treating team are external sources of perturbation.
- coupled to (BCSOR:097) BCSO:0001 System: exchange crosses the boundary in both directions.

## 7. Domain profile bindings
Not warranted: environment is relative to a declared boundary and has no fixed external code; specific environmental entities carry their own codes in domain profiles.

## 8. Physiological exemplar
For the circulation declared at the endothelium, the environment includes the interstitial fluid that refills plasma after haemorrhage, the external world into which blood is lost, ambient temperature, and the clinicians who infuse fluids [S1, high] [authoring judgment].

## 9. Failure and pathophysiology
Hostile environments add load: cold exposure in a bleeding patient worsens coagulopathy, part of the lethal triad of hypothermia, acidosis and coagulopathy [S2, high]. The modelling failure is leaving an influential environment out, for example forgetting that ongoing external loss continues while the system compensates. [authoring judgment]

## 10. Observables and measurement
Ambient temperature (°C), measured external losses (mL, from drains, suction, swabs), and infused volumes (mL) are the usual environmental observables in haemorrhage; visual estimates of blood loss are known to be inaccurate [S2, moderate].

## 11. Temporal behaviour
Not warranted: the environment has no time course as a class; its members' processes have their own time courses, recorded with those processes.

## 12. Clinical reasoning use
Asking "what in the environment is still acting?" separates a patient who is stabilising from one who looks stable only because the next bleed has not happened. External loss, cold and delayed transport are environment terms. [authoring judgment]

## 13. Intervention and pharmacological evidence
Active warming and reducing exposure are environmental interventions that reduce coagulopathy risk in trauma [Evidence: guideline] [S2, moderate]. Drug effects act on system members and are recorded there.

## 14. Non-biological realization
Weather and demand acting on a power grid control area; mapping kind identity/reuse. [authoring judgment]

## 15. Mathematical representation
The complement U \ M of the member set within the declared universe, entering the system's equations as inputs and boundary conditions [S3, high].

## 16. Parameters and ranges
- core temperature threshold defining hypothermia in trauma (ambient cold drives it) | T_core | below 35 | °C | [S2, moderate]

## 17. Computational realization
An `Environment` set derived from universe minus members, with exogenous input channels. RT05 marks environmental inputs as disturbances rather than state; RT11 (monitor) watches declared environmental inputs such as ongoing loss. Adversarial environmental actors are modelled separately (A58). [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes an environment as an argument; environmental effects enter predicates through perturbations and state changes.

## 19. Executable check
`environment(universe, members)` returns U minus M. It refuses if the universe is undeclared or if any environment member has no coupling to the system.

## 20. Falsifier
If an entity named as environment never changes any system input or output across the horizon, it was not part of the environment.

## 21. Competency questions
- What outside the system is still acting on it?
- Is this change endogenous or exogenous?

## 22. Axiom bindings
- A01 Contextualized identity: environment depends on the declared boundary in the context.
- A58 Adversarial distinction: strategic actors in the environment are modelled separately from random disturbance.

## 23. Source register
- S1: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 25 (body fluid compartments); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.
- S3: Astrom KJ and Murray RM, 2008, Feedback Systems, Princeton University Press.

## 24. Known gaps and limitations
Which outside entities count as environment is a judgment the RC-2.2 core, carried into RC-3.0 leaves open; "can influence" has no threshold.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
