---
id: BCSO:0015
label: System process
module: M02
parent: Process
constraints: A01, A02
predicates: none
links:
  - BCSOR:002 BCSO:0001 | process of: a system process is defined relative to a focal system
  - BCSOR:015 BCSO:0046 | consumes: system processes consume resources
  - BCSOR:024 BCSO:0016 | causes: system processes change system state
---
# BCSO:0015 System process

## 1. Identity
ID BCSO:0015, label System process, module M02 Function & State, RC-3.0 parent Process.
RC-3.0 definition: "A process whose participants or effects are defined relative to a focal system."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An occurrent scoped to a declared system. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
- Process BCSO:0014: the unscoped general case.
- Control action BCSO:0033: a system process selected to influence a regulated variable; most system processes are not selected.
- Transition BCSO:0023: a process that moves between state regions; a system process may keep state steady.

## 4. Necessary conditions
- A focal system is declared.
- Participants or effects are defined relative to that system.

## 5. Required attributes
- `system_ref`, `participants[]`, `interval`, `affected_state_variables[]`.

## 6. Connections
- is_a BCSO:0014 Process (release parent).
- process of (BCSOR:002) BCSO:0001 System: circulation is a process of the cardiovascular system.
- consumes (BCSOR:015) BCSO:0046 Resource: cardiac work consumes myocardial oxygen.
- causes (BCSOR:024) BCSO:0016 System state: venoconstriction changes the distribution of blood volume.

## 7. Domain profile bindings
Not warranted: System process is a neutral scoping class; specific physiological processes carry codes in domain profiles.

## 8. Physiological exemplar
Transcapillary refill after haemorrhage: interstitial fluid moving into plasma as capillary hydrostatic pressure falls, restoring part of the lost plasma volume over hours [S1, moderate].

## 9. Failure and pathophysiology
A system process can turn against the system's purpose: in septic capillary leak the same transcapillary exchange removes volume instead of restoring it [S2, high].

## 10. Observables and measurement
Not warranted: system processes are observed through the state variables they change, recorded in those classes.

## 11. Temporal behaviour
Not warranted: time courses are specific to each system process, recorded with the process instance.

## 12. Clinical reasoning use
Listing the system processes that are active (bleeding, refill, renal retention, resuscitation) and their direction is how a clinician predicts the next haemoglobin and pressure rather than reacting to them. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: System process is a scoping class; interventions on specific processes are recorded in those records and in M09.

## 14. Non-biological realization
Automatic generation control as a process of a grid control area; identity/reuse. [authoring judgment]

## 15. Mathematical representation
A term in the system's state equations, dx/dt = Σ_k g_k(x, u), where each g_k is one system process. [authoring judgment]

## 16. Parameters and ranges
- exemplar early transcapillary refill rate after moderate haemorrhage | J_refill | order of 0.1 to 0.25 | mL/kg/min | [S1, low]

## 17. Computational realization
A `Process` record with a mandatory `system_ref`. RT05 rejects a system process whose system is undeclared; each process term is a named contributor to state updates in RT06, so the runtime can attribute a state change to processes. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a system process directly; processes change Z_t, which predicates read.

## 19. Executable check
`declare_system_process(system, participants, effects)` refuses a process with no system reference or whose participants are all outside that system's boundary.

## 20. Falsifier
If a state change is fully accounted for by other declared processes, a process claimed to contribute to it is not acting at the declared magnitude.

## 21. Competency questions
- Which processes are currently adding to or draining this state variable?
- Is this process restoring or depleting the system?

## 22. Axiom bindings
- A01 Contextualized identity: system processes inherit the system context.
- A02 State-time binding: their effects are time indexed.

## 23. Source register
- S1: Levick JR and Michel CC, 2010, Microvascular fluid exchange and the revised Starling principle, Cardiovascular Research 87(2).
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 16 (microcirculation and capillary fluid exchange); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
The refill rate in field 16 is low confidence: published estimates vary widely with species, loss size and method.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
