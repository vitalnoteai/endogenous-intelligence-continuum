---
id: BCSO:0435
label: Adverse event
module: M10
parent: Event
constraints: A15, A12, A21, A26
predicates: P017
links:
  - BCSOR:044 BCSO:0575 | follows: an adverse event occurs after exposure to an intervention, represented by its administration event
  - BCSOR:037 BCSO:0126 | has severity: each adverse event is graded for severity, separately from seriousness
  - BCSOR:060 BCSO:0196 | recorded in: the event is documented, with time, exposure and outcome
  - BCSOR:105 BCSO:0187 | triggers: an adverse event triggers an assessment, including a causality assessment
---
# BCSO:0435 Adverse event

## 1. Identity
ID BCSO:0435, label Adverse event, module M10 Response, Recovery & Prevention, release parent Event (upper level).
Release definition (RC-3.0 draft, Tier 1): "An untoward occurrence in a unit exposed to an intervention, not necessarily causally related to it (ICH E2A)."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An event, recorded without a causal claim. Parent Event fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the occurrence, the exposed unit, the intervention, the time, severity and seriousness: blanching and swelling at a peripheral cannula site 4 hours into a noradrenaline infusion; a fall on day 2 of a beta-blocker; a new atrial fibrillation during vasopressor titration. None needs a causal judgment to be recorded [S2, high].
- Adverse effect BCSO:0149: a harm with a declared causal-evidence status linking it to the intervention. An adverse event becomes evidence for an adverse effect only after causality assessment. Test: has causality been graded?
- Incident BCSO:0297: an event in the safety and security module, not tied to exposure to an intervention.
- Complication BCSO:0170: arises from the condition, the intervention or both; it is a clinical outcome category, not a reporting category.
- Observed response BCSO:0148: any change after intervention; an adverse event is an untoward occurrence, whether or not a change in a monitored variable.

## 4. Necessary conditions
- An untoward (unfavourable, unintended) occurrence.
- In a unit that was exposed to an intervention, at or after the start of exposure.
- No causal claim is required, and none is implied (A15).

## 5. Required attributes
- `occurrence` description and coded term, `unit_ref`, `exposure_ref` (intervention and administration events), `onset_time` (A02), `severity` with scale, `seriousness` (death, life-threatening, hospitalization, disability, other), `outcome`, `reporter`, `causality_status` = unassessed until assessed.

## 6. Connections
- is_a Event (release parent, upper level).
- follows (BCSOR:044) BCSO:0575 Administration event: onset is after the start of exposure.
- has severity (BCSOR:037) BCSO:0126 Severity: graded on a declared scale (for example CTCAE grade 1 to 5).
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- triggers (BCSOR:105) BCSO:0187 Assessment: causality assessment and review of the intervention.

## 7. Domain profile bindings
In a pharmacovigilance profile, the occurrence is coded with MedDRA and severity with CTCAE, and serious events are reported according to ICH E2A timelines [S2, high] [authoring judgment]. These belong to the profile.

## 8. Physiological exemplar
Noradrenaline extravasation causes local tissue ischaemia and can lead to necrosis; infiltration of the area with phentolamine 5 to 10 mg in 10 to 15 mL saline is the recognised treatment [S3, moderate]. At the time it is noticed it is an adverse event; once infusion site, timing and mechanism are reviewed it is graded as a probable or certain adverse effect [authoring judgment]. In the high versus low MAP target trial, atrial fibrillation occurred more often in the higher-target group, an adverse event signal at the group level [S4, high].

## 9. Failure and pathophysiology
Reporting fails by under-recording (only events thought to be drug-related are written down, so the raw input to safety learning is biased) and by premature attribution (every event called a drug reaction) [S2, high] [authoring judgment]. Both collapse the separation between event and effect that this class exists to keep.

## 10. Observables and measurement
The occurrence is observed directly or through findings; severity is graded on a declared scale; seriousness by ICH E2A criteria (results in death, is life-threatening, requires or prolongs hospitalization, results in persistent or significant disability, or is a congenital anomaly) [S2, high].

## 11. Temporal behaviour
An event has an onset time relative to exposure. ICH E2A sets expedited reporting for serious unexpected adverse drug reactions in clinical trials: fatal or life-threatening within 7 calendar days, others within 15 [S2, high].

## 12. Clinical reasoning use
Question: did something untoward happen during or after this intervention, recorded before anyone decides whether the intervention caused it? Ignoring the class loses events that do not look drug-related, and with them the signals that later turn out to be [authoring judgment].

## 13. Intervention and pharmacological evidence
Phentolamine infiltration for noradrenaline extravasation [Evidence: expert consensus] [S3, moderate]. Higher MAP targets increase atrial fibrillation [Evidence: RCT] [S4, high].

## 14. Non-biological realization
A logged incident in production after a deployment (an error spike, a data inconsistency) recorded with timestamp and severity before root-cause analysis decides whether the deployment caused it. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
AE = (o, u, x, t_o, s, z, c) with occurrence o, unit u, exposure x with start t_x, onset t_o ≥ t_x, severity s, seriousness z, causality status c initialized to "unassessed". Incidence in a group = number of units with at least one AE / number of exposed units over the interval [authoring judgment].

## 16. Parameters and ranges
- expedited reporting, fatal or life-threatening unexpected ADR in trials | T_7 | 7 | calendar days | [S2, high]
- expedited reporting, other serious unexpected ADR in trials | T_15 | 15 | calendar days | [S2, high]
- phentolamine dose for noradrenaline extravasation | D_phent | 5 to 10 mg in 10 to 15 mL saline | mg (in mL saline) | [S3, moderate]

## 17. Computational realization
An `AdverseEvent` record appended to RT06 (event-sourced state store) with causality "unassessed". RT11 (monitor) creates it from harm channels in the monitoring plan and from manual entry; RT05 (semantic validator) refuses a causality grade attached at creation without a method; serious events trigger P017 and an assessment obligation tracked by RT11; RT12 keeps them for audit. [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): an adverse response reopens the differential and the plan [S5, high]. An adverse event is the earliest form of that input, before causality is known. P017 does not name this class; binding by authoring judgment.

## 19. Executable check
`adverse_event(o, unit, exposure, t_o)` refuses an event with onset before any exposure (that is not an adverse event of this intervention), refuses an event with no severity or seriousness field (unknown is allowed, missing is not), and refuses a causality grade at creation without a named assessment method.

## 20. Falsifier
If recording only events judged drug-related at the time detected the same safety signals as recording all untoward occurrences, the separation of event from effect would be unnecessary.

## 21. Competency questions
- What untoward events have occurred since this intervention started?
- Which are serious, and have they been reported in time?
- Which have had causality assessed, and with what result?

## 22. Axiom bindings
- A12 Uncertainty explicitness: causality is "unassessed", not "unrelated".
- A15 Association non-equivalence: an event after exposure is not caused by it without assessment.
- A21 Adverse response monitoring: harms are monitored with benefit.
- A26 Audit reconstructability: events are reconstructable with time and exposure.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/source/class_additions.csv, row BCSO:0435.
- S2: International Council for Harmonisation, 1994, ICH E2A: Clinical Safety Data Management: Definitions and Standards for Expedited Reporting, step 4 guideline.
- S3: Smith MD and Maani CV, Norepinephrine, StatPearls, NCBI Bookshelf NBK537259, Treasure Island (FL): StatPearls Publishing; update year to confirm.
- S4: Asfar P, Meziani F, Hamel JF et al., 2014, High versus low blood-pressure target in patients with septic shock, New England Journal of Medicine 370(17):1583 to 1593.
- S5: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
Release finding: the why_needed draft [S1, high] (raw input before causality judgment) is right, but no relation links an adverse event to the adverse effect it may become evidence for; BCSOR:029 evidence for has an information-entity domain, and the event is an occurrence. A relation "assessed as / assessment of" or a link through Causality assessment BCSO:0479 (Tier 2; wanted link: BCSOR:105 triggers BCSO:0479) would help. Safety signal BCSO:0816 (Tier 1, M27) is derived from aggregated adverse events; BCSOR:101 derived from runs from the signal, so the link belongs in that record. The ICH E2A definition refers to a patient or subject; "unit" generalizes it.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
