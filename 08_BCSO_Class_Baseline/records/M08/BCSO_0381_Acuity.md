---
id: BCSO:0381
label: Acuity
module: M08
parent: Quality
constraints: A02, A12, A32, A45
predicates: none
links:
  - BCSOR:117 BCSO:0016 | quality of: the case's current state, read for how soon it will deteriorate without action
  - BCSOR:071 BCSO:0227 | has latency: the expected time from now to harm if nothing is done
  - BCSOR:080 BCSO:0243 | has scale: an ordinal acuity scale such as ESI levels 1 to 5
  - BCSOR:102 BCSO:0379 | indicated by: red flags and danger-zone vital signs raise the acuity estimate
  - BCSOR:025 BCSO:0380 | contributes to: acuity is the main input to triage priority
  - BCSOR:057 BCSO:0177 | escalates to: high or rising acuity moves the case to a higher-capability process
---
# BCSO:0381 Acuity

## 1. Identity
ID BCSO:0381, label Acuity, module M08 Diagnostic Reasoning, release parent Quality (RC-3.0 draft, Tier 2).
Definition: "A quality of a case expressing how soon action is needed to avert deterioration or harm, independent of the eventual magnitude of disease."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality inhering in a case at a time (a time-indexed property of its state), expressing urgency. It is not a measurement and not a priority category; priority is an output of triage that also weighs resources and capacity. Parent Quality fits. [authoring judgment]

## 3. Scope and distinctions
Instances: the urgency of a stab-wound patient with shock index 1.1 (minutes); of a febrile neutropenic patient (within the hour); of a stable ankle fracture (hours).
- Severity BCSO:0126: magnitude or extent of dysfunction. Test: would waiting an hour change the outcome? A large but stable chronic subdural haematoma is severe but may be low acuity; a compensated class II haemorrhage is high acuity at moderate severity.
- Risk BCSO:0129: probability of an adverse outcome within a horizon. Acuity is the time-to-harm dimension; risk can be high over a year with low acuity today.
- Triage BCSO:0380: the process that turns acuity, expected resources and capacity into a priority.
- Red flag BCSO:0379: a finding that indicates high acuity; acuity is the quality it indicates.
- Severity of illness scores (SOFA, APACHE) measure magnitude, not urgency, though the two correlate.

## 4. Necessary conditions
- A case whose state can deteriorate or cause harm.
- A notion of time to harm without action (minutes, hours, days).
- Independence from eventual magnitude: if the value merely restates how bad the disease is, it is severity, not acuity.

## 5. Required attributes
- `case_ref`, `assessed_at` (A02), `scale` (ESI, Manchester, CTAS or a local scale) and version, `level`, `time_to_harm_estimate` with uncertainty, `basis` (findings and red flags used), `assessor`, `valid_until` (the re-assessment due time).

## 6. Connections
- is_a Quality (release parent).
- quality of (BCSOR:117) BCSO:0016 System state: acuity inheres in the case's current state.
- has latency (BCSOR:071) BCSO:0227 Latency: the expected delay to harm without action.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: an ordinal acuity scale.
- indicated by (BCSOR:102) BCSO:0379 Red flag.
- contributes to (BCSOR:025) BCSO:0380 Triage.
- escalates to (BCSOR:057) BCSO:0177 Escalation.

## 7. Domain profile bindings
Not warranted: acuity is graded on scales (ESI, Manchester Triage System, CTAS) that are themselves domain profiles; the class binds to the declared scale rather than to one code.

## 8. Physiological exemplar
ESI version 4 ranks acuity first by need for an immediate life-saving intervention (level 1) and then by high-risk situation, new confusion or severe distress (level 2) before counting expected resources for levels 3 to 5 [S1, high]. A 25-year-old with a stab wound to the left upper quadrant, heart rate 118 beats/min and systolic pressure 104 mmHg (shock index 1.13) has high acuity even though his blood pressure is still "normal": baroreflex compensation keeps pressure up while blood volume falls, and the time to decompensation may be minutes [S2, high] [authoring judgment]. A man with a known 5 cm asymptomatic abdominal aortic aneurysm has a serious disease and low acuity today. [authoring judgment]

## 9. Failure and pathophysiology
Acuity is underestimated when compensation masks the time course: young adults keep systolic pressure until large losses, beta-blockade blunts tachycardia, and older patients present atypically [S2, high] [authoring judgment]. It is overestimated when severity or distress is read as urgency. In a large US health-system study, ESI mistriage was common (about 32 percent of encounters), mostly overtriage [S3, moderate].

## 10. Observables and measurement
Acuity is not measured directly; it is estimated from vital signs, red flags, mechanism and presenting problem, graded on an ordinal scale, and audited against outcome surrogates such as need for a critical intervention within a set time [S1, high] [S3, moderate]. Inter-rater agreement (kappa) is the usual reliability measure. [authoring judgment]

## 11. Temporal behaviour
Acuity changes on the minute-to-hour scale and is valid only for its time stamp; it can rise abruptly at decompensation. A level assigned at arrival must be reassessed while the case waits. [authoring judgment]

## 12. Clinical reasoning use
Question: how long can this case safely wait? The error from ignoring it is to rank by diagnostic severity or by arrival order and miss a compensated but time-critical patient; the error from conflating it with severity is to rush stable serious disease ahead of unstable modest disease. [authoring judgment]

## 13. Intervention and pharmacological evidence
Acuity sets the deadline for action rather than the action itself. Drugs alter its observable signs: beta-blockers and calcium channel blockers blunt the heart-rate rise of compensation, so acuity estimated from heart rate is biased low in treated patients [Evidence: mechanistic] [authoring judgment]. In septic shock, guideline timing (antimicrobials within one hour) is an acuity-derived deadline [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Time-to-impact urgency of an incident (a disk filling in 20 minutes versus a cosmetic bug with wide reach), distinct from its blast radius (severity). Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Acuity a(t) = g(τ̂(t)), a monotone decreasing function of the estimated time to harm τ̂ under no action, with τ̂ having a distribution p(τ | x(t)). An ordinal scale maps τ̂ to levels: level k iff τ̂ ∈ [τ_k, τ_(k+1)). Severity s(t) is a separate coordinate; acuity and severity are not required to be monotone in each other. [authoring judgment]

## 16. Parameters and ranges
- ESI level count | K_ESI | 5 | levels | [S1, high]
- ESI adult danger-zone heart rate | HR_dz | above 100 | beats/min | [S1, high]
- time to antimicrobials in septic shock | t_abx_SS | 1 | h | [S4, high]

## 17. Computational realization
An `Acuity` attribute on a time-stamped case-state record in RT06 (event-sourced state store), carrying its scale, level, basis and expiry. RT11 (monitor) re-estimates it on new vital signs or red flags and on expiry; RT08 (planner) orders work by acuity and capacity; RT05 (semantic validator) refuses an acuity whose `valid_until` has passed as current. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0381 in its source basis; acuity is read by triage and escalation rules rather than by a state predicate.

## 19. Executable check
`validate_acuity(a)` requires scale, level, time stamp and basis. It refuses an acuity record past its `valid_until` used as current, refuses a low-acuity level when a profile red flag is present without a recorded reason, and refuses a level derived only from a severity score with no time-to-harm basis.

## 20. Falsifier
If, after adjusting for severity, triaged acuity level did not predict time to critical intervention or deterioration in the intended setting, acuity would not be a separable quality there and the distinction from severity would be empty.

## 21. Competency questions
- How long can this case wait, on which scale, from which findings?
- Which waiting cases have an expired acuity estimate?
- Is this case severe but not urgent, or urgent but not severe?

## 22. Axiom bindings
- A02 State-time binding: acuity is valid only at its time stamp.
- A12 Uncertainty explicitness: missing vital signs do not default to low acuity.
- A32 Safety priority: high acuity dominates throughput in ordering.
- A45 Reference contextuality: danger-zone thresholds are population-specific (adult versus paediatric).

## 23. Source register
- S1: Gilboy N, Tanabe P, Travers D and Rosenau AM, 2011 (2012 edition), Emergency Severity Index (ESI): A Triage Tool for Emergency Department Care, Version 4, Implementation Handbook, AHRQ Publication No. 12-0014, Agency for Healthcare Research and Quality.
- S2: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons; shock chapter; edition and page to confirm.
- S3: Sax DR et al., 2023, Evaluation of the Emergency Severity Index in US emergency departments for the rate of mistriage, JAMA Network Open 6(3):e233404; figures to confirm.
- S4: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
Release finding: the definition requires acuity to be "independent of the eventual magnitude of disease", but every operational scale (ESI included) mixes urgency with expected resource use and with high-risk features that partly encode severity; the record treats ESI level as an estimate of acuity, not acuity itself. No relation states "distinct from", so the separation from Severity BCSO:0126 and Risk BCSO:0129 lives only in field 3. Triage BCSO:0380 (Tier 1) wanted an assesses link to this class; that edge must be added by the lead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
