---
id: BCSO:0380
label: Triage
module: M08
parent: BCSO:0187
constraints: A12, A38, A51, A55
predicates: none
links:
  - BCSOR:104 BCSO:0016 | assesses: the case's current state, for how soon it needs attention
  - BCSOR:093 BCSO:0273 | uses decision rule: a triage algorithm such as the Emergency Severity Index
  - BCSOR:018 BCSO:0049 | constrained by: available assessment and treatment capacity
  - BCSOR:044 BCSO:0124 | precedes: triage allocates attention before a diagnosis is reached
  - BCSOR:001 BCSO:0186 | part of: the first step of an emergency department encounter
  - BCSOR:059 BCSO:0179 | governed by: the local triage policy and its version
  - BCSOR:025 BCSO:0321 | contributes to: resource allocation across waiting cases
---
# BCSO:0380 Triage

## 1. Identity
ID BCSO:0380, label Triage, module M08 Diagnostic Reasoning, release parent BCSO:0187 Assessment (RC-3.0 draft, Tier 1).
Definition: "A rapid assessment process that assigns each case a priority for attention or resources from its acuity, expected needs and available capacity."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process (a short assessment) whose output is a priority category, not a diagnosis. Parent Assessment fits. [authoring judgment]

## 3. Scope and distinctions
Instances: ED triage by the Emergency Severity Index (ESI) to levels 1 to 5; field trauma triage to a trauma centre; mass-casualty triage (for example START) to colour categories; a nurse telephone triage line.
- Assessment BCSO:0187: the parent; triage is a fast, priority-producing kind.
- Severity BCSO:0126: magnitude of disease; triage ranks by urgency (acuity) and resource need. A stable patient with a large but slow problem can be low priority.
- Diagnosis BCSO:0124: comes later; triage must work without it.
- Reassessment BCSO:0456: re-triage of waiting patients is reassessment of the same case.
- Escalation BCSO:0177: moves an already-assessed case to higher capability; triage sets the initial priority.

## 4. Necessary conditions
- A set of cases competing for limited attention or resources.
- A rapid assessment of each case's acuity and expected needs.
- A priority category output. Without competition for capacity, prioritization has no work to do.

## 5. Required attributes
- `case_ref`, `triage_time` (A02), `triage_system` and version, `inputs` (chief complaint, vital signs, red flags, expected resources), `priority` (for example ESI 1 to 5), `triager_role`, `capacity_state` at the time, `retriage_times[]`, later `outcome` for audit (under-, over- or correct triage).

## 6. Connections
- is_a BCSO:0187 Assessment (release parent).
- assesses (BCSOR:104) BCSO:0016 System state: the case's present state.
- uses decision rule (BCSOR:093) BCSO:0273 Decision rule: ESI, START, field triage guideline.
- constrained by (BCSOR:018) BCSO:0049 Available capacity.
- precedes (BCSOR:044) BCSO:0124 Diagnosis.
- part of (BCSOR:001) BCSO:0186 Encounter.
- governed by (BCSOR:059) BCSO:0179 Policy.
- contributes to (BCSOR:025) BCSO:0321 Resource allocation.
- Incoming: BCSO:0374 Diagnostic sensitivity is a quality of it (1 − undertriage).

## 7. Domain profile bindings
Not warranted: triage acuity scales (ESI, Manchester, CTAS) are domain profiles themselves; the class binds to whichever is declared rather than to a single code.

## 8. Physiological exemplar
ESI version 4: level 1 needs an immediate life-saving intervention; level 2 is a high-risk situation, new confusion or lethargy, or severe pain or distress; levels 3 to 5 are assigned by the number of distinct resources expected (two or more, one, none), and a level 3 patient with danger-zone vital signs (adult heart rate above 100, respiratory rate above 20, SpO₂ below 92 percent) is considered for level 2 [S1, high]. A trauma patient with heart rate 118, systolic pressure 104 mmHg (shock index 1.13) and a stab wound is high risk: ESI 2 at least, and ESI 1 if hypotension or airway compromise needs immediate intervention. [authoring judgment]

## 9. Failure and pathophysiology
Undertriage delays care for time-critical patients; overtriage consumes scarce capacity. In a study of over five million ED encounters in a US health system, ESI mistriage occurred in about 32 percent, with undertriage about 3 percent and overtriage about 29 percent; undertriage was more common in some demographic groups [S2, moderate]. Normal-looking vital signs in compensated haemorrhage, older age and beta-blockade cause undertriage. [authoring judgment] Crowding pressures triagers to downgrade. [authoring judgment]

## 10. Observables and measurement
Triage category, time from arrival to triage and to clinician (minutes), undertriage and overtriage rates against an outcome-based reference (for example need for critical intervention, ICU admission or death), inter-rater agreement (kappa) [S1, high] [S2, moderate]. For trauma systems, undertriage below 5 percent with overtriage of 25 to 35 percent is the accepted target [S3, moderate].

## 11. Temporal behaviour
Triage takes minutes and must be repeated: a patient's acuity changes while waiting, so re-triage at intervals or on change is required. Priority is valid only for its time stamp. [authoring judgment]

## 12. Clinical reasoning use
Question: who must be seen first, and with what resources, before we know what is wrong? The error from ignoring the class is treating first-come order, or diagnostic severity, as priority, and missing compensated but time-critical cases. [authoring judgment]

## 13. Intervention and pharmacological evidence
Triage itself is the intervention on flow; direct-to-resuscitation pathways for ESI 1 and trauma team activation criteria are guideline practice [Evidence: guideline] [S1, high] [S3, moderate]. Medication history matters: beta-blockers and calcium channel blockers mask tachycardia, so triage protocols that weight heart rate need a medication check [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
Incident severity routing (SEV1 to SEV4), request queue prioritization, or compute scheduling by urgency in a multi-task agent: rank by time-to-impact and resource need under capacity limits. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Triage: (case features x, capacity κ_t) → priority π ∈ {1, …, K}. A rule-based form (ESI) is a decision tree d(x); undertriage rate = P(π > π* | case truly needs π*), overtriage = P(π < π* | …). Optimal allocation orders cases by expected loss of delay per unit resource, ∂E[harm]/∂t ÷ resource, subject to Σ resources ≤ κ_t. [authoring judgment]

## 16. Parameters and ranges
- ESI adult danger-zone heart rate | HR_dz | above 100 | beats/min | [S1, high]
- ESI adult danger-zone respiratory rate | RR_dz | above 20 | breaths/min | [S1, high]
- ESI danger-zone oxygen saturation | SpO2_dz | below 92 | percent | [S1, high]
- ESI overall mistriage in a large US health system | MT_ESI | about 0.32 | proportion of encounters | [S2, moderate]
- trauma undertriage target | UT_max | below 0.05 | proportion | [S3, moderate]

## 17. Computational realization
A `Triage` process that writes a time-stamped priority record to RT06 (event-sourced state store). RT08 (planner) uses priorities with capacity to order work; RT11 (monitor) schedules re-triage and raises priority on new red flags or vital-sign change; RT05 (semantic validator) refuses a priority with missing vital signs unless the case is ESI 1 (immediate action) and records missingness as UNKNOWN, not normal. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0380 in its source basis; triage outputs enter planning, not the state predicates.

## 19. Executable check
`validate_triage(t)` requires system version, time, inputs and priority. It refuses an ESI 3 to 5 assignment when a profile red flag or danger-zone vital sign is present without a documented reason, refuses a priority older than the re-triage interval as current, and refuses missing vital signs read as normal.

## 20. Falsifier
If priority assigned by a validated triage system predicted need for time-critical intervention no better than arrival order in the intended setting, the triage process would not be performing its defining function there.

## 21. Competency questions
- What priority does this case have now, from which inputs and system version?
- Which waiting cases are due for re-triage?
- What are this department's under- and overtriage rates?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a missing vital sign is not normal at triage.
- A38 Goal plurality: triage trades individual urgency against throughput and must declare the priority order.
- A51 Decision objective explicitness: the triage rule states what it optimizes.
- A55 Network reserve semantics: priority depends on accessible capacity and time to mobilize it.

## 23. Source register
- S1: Gilboy N, Tanabe P, Travers D and Rosenau AM, 2011 (2012 edition), Emergency Severity Index (ESI): A Triage Tool for Emergency Department Care, Version 4, Implementation Handbook, AHRQ Publication No. 12-0014, Agency for Healthcare Research and Quality, Rockville MD.
- S2: Sax DR et al., 2023, Evaluation of the Emergency Severity Index in US emergency departments for the rate of mistriage, JAMA Network Open 6(3):e233404; figures to confirm.
- S3: American College of Surgeons Committee on Trauma, 2014, Resources for Optimal Care of the Injured Patient, American College of Surgeons; triage targets; edition and page to confirm.

## 24. Known gaps and limitations
Release finding: the definition names acuity, but Acuity BCSO:0381 is Tier 2, so the defining input has no in-scope class (wanted link: BCSOR:104 BCSO:0381, Tier 2); the record links to BCSO:0016 System state instead. Triage sits under Assessment in M12 but is placed in M08; it is as much an operations (allocation) class as a diagnostic one. No relation expresses "assigns priority"; the priority is an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
