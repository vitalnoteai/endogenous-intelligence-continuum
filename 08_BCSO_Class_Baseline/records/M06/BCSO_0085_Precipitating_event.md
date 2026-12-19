---
id: BCSO:0085
label: Precipitating event
module: M06
parent: Event
constraints: A02, A14, A15
predicates: none
links:
  - BCSOR:044 BCSO:0080 | precedes: the precipitating event precedes the pathological state it triggers
  - BCSOR:025 BCSO:0023 | contributes to: the event contributes to a transition into dysfunction, with susceptibility as the other part
  - BCSOR:027 BCSO:0084 | moderated by: whether the event precipitates depends on predisposing factors
  - BCSOR:064 BCSO:0061 | maps to: a precipitating event is a perturbation acting on a susceptible system
---
# BCSO:0085 Precipitating event

## 1. Identity
ID BCSO:0085, label Precipitating event, module M06 Dysfunction & Pathology, RC-3.0 parent Event.
RC-3.0 definition: "An event that initiates or accelerates a transition into dysfunction within a susceptible system."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An event: a bounded occurrence with a time of onset. Parent Event fits. It is a precipitating event only relative to a susceptible system and a transition. [authoring judgment]

## 3. Scope and distinctions
An instance names the event, its time, the susceptible system and the transition it initiates or accelerates. Induction of anaesthesia in a compensated, hypovolaemic trauma patient, abolishing sympathetic tone and precipitating cardiovascular collapse, is one; atrial fibrillation or infection precipitating acute decompensation of chronic heart failure is another.
- Etiologic factor BCSO:0083: contributes to initiation and can be a standing entity. A precipitating event is a dated occurrence and also covers acceleration of an existing process.
- Predisposing factor BCSO:0084: the susceptibility. Same event, no susceptibility, no transition.
- Perturbation BCSO:0061: any disturbance; it becomes a precipitating event when it drives a susceptible system into dysfunction.
- Decompensation BCSO:0074: a possible result.

## 4. Necessary conditions
- A dated event (A02).
- A susceptible system, with the susceptibility named.
- A transition into dysfunction, initiated or accelerated, that follows the event within a declared window.

## 5. Required attributes
- `event_ref`, `time`, `system_ref`, `susceptibility_refs[]`, `transition_ref`, `role` (initiates or accelerates), `window`, `causal_model_ref`.

## 6. Connections
- is_a Event (release parent, upper level).
- precedes (BCSOR:044) BCSO:0080 Pathological state: anaesthetic induction precedes the collapse.
- contributes to (BCSOR:025) BCSO:0023 Transition: the event and the susceptibility together produce the transition.
- moderated by (BCSOR:027) BCSO:0084 Predisposing factor: hypovolaemia makes induction dangerous; a euvolaemic patient tolerates it.
- maps to (BCSOR:064) BCSO:0061 Perturbation: mapping kind subclass.

## 7. Domain profile bindings
Not warranted: precipitating events are coded by their kind (procedure, infection, arrhythmia), not as a class.

## 8. Physiological exemplar
A compensated hypovolaemic patient relies on sympathetic vasoconstriction; anaesthetic induction agents and positive-pressure ventilation remove that tone and reduce venous return, and can precipitate profound hypotension or arrest [S1, high] [S2, moderate]. In chronic heart failure, guidelines list infection, arrhythmia, uncontrolled hypertension, ischaemia and non-adherence as precipitants of acute decompensation [S3, high].

## 9. Failure and pathophysiology
Reasoning failures: attributing the transition entirely to the event and missing the susceptibility, so the next similar event is repeated [authoring judgment]; post hoc reasoning from temporal sequence alone (A15) [S4, high].

## 10. Observables and measurement
The event is documented with a time stamp (procedure record, rhythm strip, culture date); the transition is shown by a change in the monitored variables after it [S3, high].

## 11. Temporal behaviour
The event is brief; the transition follows within a window that is part of the claim (seconds to minutes for induction hypotension, hours to days for infection-precipitated heart failure). [authoring judgment]

## 12. Clinical reasoning use
Question: what tipped this susceptible system over, and can it be avoided or reversed? In trauma, recognizing induction as a precipitant leads to resuscitation before induction and reduced induction doses [S2, moderate]. In heart failure, identifying the precipitant is part of treatment [S3, high].

## 13. Intervention and pharmacological evidence
Identify and treat the precipitant in acute heart failure (for example infection, arrhythmia, acute coronary syndrome) [Evidence: guideline] [S3, high]. Resuscitate before induction in hypovolaemic patients and use reduced induction doses [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
A routine traffic spike that topples a service already running with a degraded cache: the spike is the precipitating event. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
An event e at time t_e is precipitating for transition T of system s if s is in a susceptible region S of state space at t_e, and the hazard of T rises after e: h_T(t | e, s ∈ S) > h_T(t | no e, s ∈ S) for t in (t_e, t_e + w].

## 16. Parameters and ranges
Not warranted: windows and effect sizes are specific to each event and transition type.

## 17. Computational realization
A `PrecipitatingEvent` record with time, susceptibility references and the transition it links to. RT11 checks the transition falls inside the declared window; RT07 holds the causal attribution as a hypothesis (A14). [authoring judgment]

## 18. Predicate roles
No release predicate names Precipitating event. It often marks the time step at which P004 Decompensated becomes true [S5, high]. [authoring judgment]

## 19. Executable check
A validator refuses a precipitating event with no time, refuses one with no named susceptibility, and refuses a causal attribution based only on the transition following the event.

## 20. Falsifier
If, in comparable susceptible systems, the transition occurs at the same rate and time with and without the event, the event is not precipitating.

## 21. Competency questions
- What event initiated or accelerated this transition?
- What susceptibility made the system vulnerable to it?
- Can the event be avoided or its effect blunted next time?

## 22. Axiom bindings
- A02 State-time binding: the event and the transition are time-stamped.
- A14 Causal-claim burden: "precipitated" is a causal claim under a declared model.
- A15 Association non-equivalence: following an event does not by itself show the event caused the transition.

## 23. Source register
- S1: Hall JE and Hall ME, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier, published June 2020, ISBN 978-0-323-59712-8, chapter 24, Circulatory Shock and Its Treatment (page not verified); verified 2026-12-18.
- S2: American College of Surgeons, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, 2018, American College of Surgeons; airway and shock chapters (chapter/page not verified); verified 2026-12-18.
- S3: McDonagh TA et al., 2021, 2021 ESC Guidelines for the diagnosis and treatment of acute and chronic heart failure, European Heart Journal 42(36).
- S4: Hill AB, 1965, The environment and disease: association or causation?, Proceedings of the Royal Society of Medicine 58(5).
- S5: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P004.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): Event is not a BCSO class, so the parent is upper level only; the relation to Transition BCSO:0023 needs a "triggers" relation, and contributes to (BCSOR:025) carries it here. The ATLS statements on induction in hypovolaemia need page confirmation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
