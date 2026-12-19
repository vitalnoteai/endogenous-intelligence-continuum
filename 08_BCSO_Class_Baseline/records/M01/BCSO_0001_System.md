---
id: BCSO:0001
label: System
module: M01
parent: Entity
constraints: A01, A02, A08, A37
predicates: none
links:
  - BCSOR:001 BCSO:0002 | has part: a system has subsystems as proper parts under its active boundary
  - BCSOR:001 BCSO:0003 | has part: a system has components as constituents
  - BCSOR:018 BCSO:0004 | membership is fixed by a declared boundary
  - BCSOR:066 BCSO:0011 | every assertion about the system holds only under a declared context (A01)
  - BCSOR:002 BCSO:0015 | has process: a system has processes defined relative to it
  - BCSOR:004 BCSO:0013 | has function: a system bears functions that its processes realize
  - BCSOR:006 BCSO:0016 | a system has a time-indexed state
  - BCSOR:019 BCSO:0061 | a system can be perturbed from outside or inside its boundary
  - BCSOR:097 BCSO:0005 | a system is coupled to an environment across its boundary
---
# BCSO:0001 System

## 1. Identity
ID BCSO:0001, label System, module M01 Structure & Boundary, RC-3.0 parent Entity.
RC-3.0 definition: "A bounded set of interacting entities and processes treated as a whole for a stated purpose and analysis context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A declaration over a physical whole. The interacting entities exist whether or not anyone analyses them; which of them form "the system" is fixed by a purpose and a boundary. The open-system tradition already treats a system as a whole defined against an environment [S1, moderate]. The release parent Entity fits the physical whole but not the declaration (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance is any collection of interacting entities and processes that someone has chosen to treat as one thing, with a stated boundary and purpose. The same anatomy can be several systems: heart, vessels and blood are the cardiovascular system for a perfusion question; the heart alone is the system for a valve question.
- Aggregate (not a BCSO class): a collection with no internal interaction, such as a list of lab values. Test: delete every interaction; if nothing about the collection changes, it was an aggregate.
- Subsystem BCSO:0002: a System that is also a proper part of a declared larger System. Test: is there an enclosing system whose boundary is active?
- Component BCSO:0003: a constituent whose internal structure is not analysed at this level. Test: is it analysed for its own purpose?
- System architecture BCSO:0012: the description of the organization, not the whole. Test: can it be printed?
- Environment BCSO:0005: what lies outside the boundary.

## 4. Necessary conditions
- A declared boundary. Without it membership is undefined.
- At least one interaction among members. Without it the collection is an aggregate.
- A stated purpose. Without it nothing decides which interactions matter.
- An analysis context with a time horizon. Without it A01 is violated.

## 5. Required attributes
- `context`: reference to a System context BCSO:0011 holding boundary, purpose and horizon (A01).
- `boundary`: reference to a System boundary BCSO:0004 that assigns every named entity.
- `members`: two or more components or subsystems; `processes`: one or more.
- `scale`: the hierarchy level at which the system is declared (A37, A53).
- Every state asserted for it carries a time index (A02).

## 6. Connections
- is_a Entity (release parent, upper level, not one of the 300).
- has part (BCSOR:001) BCSO:0002 Subsystem: the baroreflex arc is part of the cardiovascular system.
- has part (BCSOR:001) BCSO:0003 Component: the heart is a component of the cardiovascular system.
- constrained by (BCSOR:018) BCSO:0004 System boundary: membership is fixed by the boundary.
- has boundary condition (BCSOR:066) BCSO:0011 System context: claims hold only inside the declared context.
- has process (BCSOR:002) BCSO:0015 System process: circulation is a process of the cardiovascular system.
- has function (BCSOR:004) BCSO:0013 Function: tissue oxygen delivery.
- has state (BCSOR:006) BCSO:0016 System state: the pressures, flows and volumes at a given time.
- perturbed by (BCSOR:019) BCSO:0061 Perturbation: haemorrhage perturbs the cardiovascular system.
- coupled to (BCSOR:097) BCSO:0005 Environment: heat, fluid loss and therapy cross the boundary.

## 7. Domain profile bindings
Not warranted: System is domain-neutral by design, and no external terminology code means "system" in this purpose-relative sense; codes belong to specific systems in domain profiles.

## 8. Physiological exemplar
The cardiovascular system declared for a perfusion analysis in a 70 kg adult: heart, arterial tree, capillary beds, venous capacitance vessels, and blood volume of about 70 mL/kg (about 5 L) [S4, high]. Resting cardiac output is about 5 L/min and mean arterial pressure about 70 to 100 mmHg [S4, high]. In this context the purpose is tissue oxygen delivery, and the baroreflex, the renin-angiotensin-aldosterone axis and transcapillary refill are interacting parts [S4, high].

## 9. Failure and pathophysiology
Whole-system failure is failure to realize the declared purpose: circulatory shock is the cardiovascular system failing to meet tissue oxygen demand [S4, high]. The commoner reasoning failure is declaring the wrong system. With the heart alone as the system in a bleeding patient, venous return is outside the boundary, and a normal ejection fraction gets read as reassurance while preload falls. [authoring judgment]

## 10. Observables and measurement
Not warranted: a System is never measured as such; its state variables are, and their units, procedures and limits are recorded in State variable BCSO:0017 and the M15 measurement classes.

## 11. Temporal behaviour
A system has as many time scales as its processes. The cardiovascular system spans seconds (baroreflex), minutes to hours (transcapillary refill, vasopressin, angiotensin II) and days to weeks (erythropoiesis restoring red cell mass) [S4, high]. The context horizon decides which of these are in scope. [authoring judgment]

## 12. Clinical reasoning use
Declaring the system is the first move in any assessment. "Is this patient's circulation adequate?" fixes the cardiovascular system, an oxygen-delivery purpose, and a minutes-to-hours horizon. Too narrow a system (only the heart) or too short a horizon (only the current pressure) is a common route to missing compensated shock, which is the situation axiom A08 guards against. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: System is the most general structural class, and no intervention acts on systemhood itself; interventions act on specific components, processes or state variables and are recorded there.

## 14. Non-biological realization
A chemical-process control volume drawn for a mass balance [S5, high], or an electrical grid control area whose generators, lines, loads and relays are declared together for the purpose of holding frequency within limits [authoring judgment]. Mapping kind: identity/reuse, because System is domain-neutral and the same class is used rather than an analogue. A TM ceiling applies to claims about a particular system, not to the class.

## 15. Mathematical representation
A tuple S = (M, I, B, P, T, L): members M, interactions I ⊆ M × M, a boundary B that partitions the declared universe into M and its environment, purpose P, interval T, and hierarchy level L. Whether a candidate cut is a good one can be judged by near-decomposability: interaction strength across the cut should be small relative to interaction within it, which in dynamic systems shows up as time-scale separation [S2, high] [S3, high].

## 16. Parameters and ranges
- cross-cut coupling ratio | ε | below about 0.1 suggests a defensible cut; near 1 means the cut splits a tightly coupled whole | dimensionless | [authoring judgment]
- exemplar blood volume | V_b | 65 to 75 | mL/kg | [S4, high]
- exemplar resting cardiac output | Q | 4 to 6 | L/min | [S4, high]
- exemplar mean arterial pressure | MAP | 70 to 100 | mmHg | [S4, high]

## 17. Computational realization
A `SystemDeclaration` record: `{id, members[], interactions[], boundary_ref, context_ref, purpose, interval, scale, version}`. It is the root scope of the runtime state Z_t: the Sigma-to-Z crosswalk assigns the boundary/context component Σ.B to the profile and context rather than to a Z slot, so every runtime value is interpreted inside a declared system [S6, high]. RT03 (ontology and profile resolver) resolves its member classes; RT06 (event-sourced state store) versions it, so changing the boundary creates a new system version instead of silently mutating the old one; RT05 (semantic validator) rejects state, evidence or predicates that reference no declared system; RT09 (assurance kernel) blocks any action whose target system is undeclared [S7, high]. As a control-loop element it is not a loop itself; it is the container that tells the loop which variables are internal state and which are disturbances. [authoring judgment]

## 18. Predicate roles
No release predicate names System in its source basis. Every one of the 18 predicates is evaluated over the state of a declared system, so System is the implicit scope argument of all of them (for example P001 Viable(Z_t, Profile) and P002 Compensated(Z_t, Profile) read Z_t, which only exists inside a declared system), and no predicate outputs a System [S8, high]. [authoring judgment]

## 19. Executable check
`declare_system(members, interactions, boundary, purpose, interval, scale)` returns the internal and crossing interaction sets. It refuses an empty or single-member set, a boundary that leaves any named entity unassigned, a blank purpose, a missing interval, or a member list with no interaction among members.

## 20. Falsifier
Move one interaction from inside the declared boundary to outside it. If every output attributed to the system is unchanged across the declared horizon, that interaction was not part of the whole and the boundary was drawn wrongly. If outputs change but the record's listed members did not include the moved entity, the member list was incomplete.

## 21. Competency questions
- For this clinical question, which entities and processes are inside the system and which are environment?
- Is a given change in output attributable to the system's own processes or to something crossing its boundary?
- Under which declared context and horizon does a claim about this system hold, and does it still hold if the horizon changes?

## 22. Axiom bindings
- A01 Contextualized identity: a System without a declared context is incomplete.
- A02 State-time binding: any state asserted for the system is time indexed.
- A08 Health beyond output: adequacy of a system is not judged on current output alone.
- A37 Multi-scale consistency: a claim at one system level is not projected to another without an aggregation or decomposition model.

## 23. Source register
- S1: von Bertalanffy L, 1968, General System Theory: Foundations, Development, Applications, George Braziller (New York); chapter/page not verified; verified 2026-12-18.
- S2: Simon HA, 1962, The architecture of complexity, Proceedings of the American Philosophical Society 106(6).
- S3: Simon HA and Ando A, 1961, Aggregation of variables in dynamic systems, Econometrica 29(2).
- S4: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), Unit IV The Circulation, chapters 14 to 24; chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.
- S5: Bird RB, Stewart WE and Lightfoot EN, 2002, Transport Phenomena, 2nd edition, John Wiley & Sons (New York), macroscopic balances; chapter/page not verified; verified 2026-12-18.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, Sigma_to_Z_crosswalk_v2.2.csv, row Σ.B.
- S7: BCSO-UBSRL RC-2.2 RC-3.0 release, Runtime_components_informative_v2.2.csv (informative, non-normative).
- S8: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv.

## 24. Known gaps and limitations
The release parent Entity covers the physical whole but not the purpose-relative declaration; a later release could split the class or define it through BCSO:0004 and BCSO:0011. There is no universal threshold for "interacting enough" to be one system; the ε cut-off in field 16 is authoring judgment, and the same problem recurs in BCSO:0002 and BCSO:0010, so it should be settled once and referenced from all three.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
