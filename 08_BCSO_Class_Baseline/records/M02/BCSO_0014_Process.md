---
id: BCSO:0014
label: Process
module: M02
parent: Occurrent
constraints: A02
predicates: none
links:
  - BCSOR:069 BCSO:0220 | starts at: a process has an onset
  - BCSOR:070 BCSO:0222 | persists for: a process has a duration
  - BCSOR:024 BCSO:0023 | causes: processes produce transitions between states
---
# BCSO:0014 Process

## 1. Identity
ID BCSO:0014, label Process, module M02 Function & State, RC-3.0 parent Occurrent.
RC-3.0 definition: "A temporally extended occurrence involving one or more entities and capable of changing state."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An occurrent: something that happens over time rather than persists. Parent Occurrent fits. [authoring judgment]

## 3. Scope and distinctions
- System process BCSO:0015: a process defined relative to a focal system; Process is the general case.
- Transition BCSO:0023: a process specifically moving between state regions.
- Function BCSO:0013: a capacity; processes realize it.
- Event (upper level): an instantaneous happening; a process is temporally extended.

## 4. Necessary conditions
- Temporal extension (an interval, not a point).
- At least one participating entity.
- Capable of changing state.

## 5. Required attributes
- `participants[]`, `interval` (start, end or ongoing), `affected_variables[]`.

## 6. Connections
- is_a Occurrent (release parent, upper level).
- starts at (BCSOR:069) BCSO:0220 Onset: bleeding starts at the time of injury.
- persists for (BCSOR:070) BCSO:0222 Duration: ongoing bleeding lasts until haemostasis.
- causes (BCSOR:024) BCSO:0023 Transition: blood loss moves the circulation from a normal to a hypovolaemic state.

## 7. Domain profile bindings
Not warranted: Process is an upper-level neutral class; specific processes carry codes in domain profiles.

## 8. Physiological exemplar
Haemorrhage as a process: acute loss of circulating blood volume from the vascular space [S1, high], at a rate that can range from slow oozing to several hundred mL/min from a major arterial injury [authoring judgment].

## 9. Failure and pathophysiology
Not warranted: Process is too general to have its own failure pattern; failures belong to specific processes and to Pathological process BCSO:0081.

## 10. Observables and measurement
Not warranted: processes are observed through the state changes they produce, recorded in state variable and measurement classes.

## 11. Temporal behaviour
By definition a process has an interval; specific processes range from milliseconds (action potentials) to years (remodelling) [S2, high].

## 12. Clinical reasoning use
Asking whether a process is still running (is bleeding ongoing?) is different from asking about current state (what is the haemoglobin?), and resuscitation decisions turn on the first. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: Process is a general class; interventions target specific processes and are recorded with those processes and in M09.

## 14. Non-biological realization
A transmission-line fault in progress; mapping kind identity/reuse. [authoring judgment]

## 15. Mathematical representation
A map from a time interval [t0, t1] to changes in state variables, dx/dt = g(x, u, t) over that interval. [authoring judgment]

## 16. Parameters and ranges
Not warranted: Process has no class-level parameters; rates and durations belong to specific processes.

## 17. Computational realization
An event-sourced `Process` with start and end events in RT06; open processes stay open until an end event is recorded, so the runtime never assumes a process stopped. RT11 monitors open processes. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate takes a generic process as input; specific processes feed predicates through the state changes they cause.

## 19. Executable check
`declare_process(participants, interval)` refuses a process with no participant or with no start time.

## 20. Falsifier
If a declared process produces no change in any state variable over its interval, it was mislabelled or its effects were not measured.

## 21. Competency questions
- Is this process still running?
- When did it start?

## 22. Axiom bindings
- A02 State-time binding: process effects are time indexed.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, American College of Surgeons (Chicago), chapter 3 Shock; page not verified; verified 2026-12-18.
- S2: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (Philadelphia), ISBN 978-0-323-59712-8 (publisher date June 2020), chapter 1 (functional organization of the human body); chapter numbers from the publisher's table of contents, page not verified; verified 2026-12-18.

## 24. Known gaps and limitations
The RC-2.2 core, carried into RC-3.0 has no distinct Event class among the 300; instantaneous occurrences must be modelled as very short processes or via upper-level Event.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
