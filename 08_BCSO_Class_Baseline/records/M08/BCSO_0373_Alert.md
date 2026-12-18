---
id: BCSO:0373
label: Alert
module: M08
parent: Information content entity
constraints: A03, A12, A24, A26
predicates: P008
links:
  - BCSOR:101 BCSO:0097 | derived from: the measurement record or computed score that met the detection criterion
  - BCSOR:105 BCSO:0130 | triggered by: the crossing of a declared detection threshold
  - BCSOR:105 BCSO:0187 | triggers: an assessment of the flagged case by the designated agent
  - BCSOR:103 BCSO:0016 | is about: the possible system state that requires assessment
  - BCSOR:058 BCSO:0172 | handed off to: the designated agent or role who must respond
  - BCSOR:108 BCSO:0231 | has horizon: the stated time within which the assessment must happen
---
# BCSO:0373 Alert

## 1. Identity
ID BCSO:0373, label Alert, module M08 Diagnostic Reasoning, release parent Information content entity (RC-3.0 draft, Tier 1).
Definition: "An information content entity issued when a detection criterion is met, directing a designated agent's attention to a possible state requiring assessment within a stated time."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a message with a cause (criterion met), an addressee, a content (possible state) and a deadline. The sounding of an alarm is the event that delivers it; the alert is what is delivered. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: a NEWS2 aggregate of 7 paging the critical care outreach team; a sepsis-model alert in the electronic record; a monitor alarm for SpO₂ below 88 percent; a massive transfusion protocol activation page triggered by shock index ≥ 1.0 with a positive FAST.
- Finding BCSO:0098 and Red flag BCSO:0379: the observation. An alert is the message produced when a criterion over observations is met; a red flag may generate one.
- Escalation criterion BCSO:0154 and Decision threshold BCSO:0130: the rule. The alert is its firing.
- Escalation BCSO:0177: the process of moving a case to higher capability; an alert directs attention but need not escalate.
- Diagnosis BCSO:0124: an alert claims only that a state is possible and needs assessment, never that it is present (A03).

## 4. Necessary conditions
- A declared detection criterion that was met at a time.
- A designated recipient agent or role.
- A possible state named as the reason.
- A stated time for assessment. Without the recipient or deadline it is a notification, not an alert.

## 5. Required attributes
- `alert_id`, `criterion_ref` and version, `source_record_refs[]`, `fired_at` (A02), `subject_ref`, `possible_state`, `recipient_role`, `response_deadline`, `priority`, `status` (open | acknowledged | assessed | dismissed | expired), `acknowledged_by`, `outcome` (true positive, false positive, indeterminate) once known.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- derived from (BCSOR:101) BCSO:0097 Measurement record.
- triggered by (BCSOR:105) BCSO:0130 Decision threshold.
- triggers (BCSOR:105) BCSO:0187 Assessment.
- is about (BCSOR:103) BCSO:0016 System state.
- handed off to (BCSOR:058) BCSO:0172 Agent.
- has horizon (BCSOR:108) BCSO:0231 Decision horizon.
- Incoming: BCSO:0377 Predictive value is a quality of an alert stream.

## 7. Domain profile bindings
HL7 FHIR R4 has resources that carry parts of an alert (Flag for a standing warning, DetectedIssue for a clinical issue detected by a check, Communication for delivery); none holds the full recipient-plus-deadline semantics, so the mapping is partial and belongs in an interoperability profile [S1, moderate].

## 8. Physiological exemplar
NEWS2: an aggregate score of 5 or 6, or a score of 3 in any single parameter, triggers an urgent ward-based response with at least hourly observations; a score of 7 or more triggers an emergency response by a team with critical care competencies and continuous monitoring [S2, high]. In haemorrhage, heart rate 125 and systolic pressure 95 mmHg give shock index 1.3 and NEWS2 points for both, so an alert should fire before hypotension appears [authoring judgment]. The Epic Sepsis Model's alert at score ≥ 6 fired in 18 percent of hospitalizations with PPV 12 percent [S3, high].

## 9. Failure and pathophysiology
Missed alerts (criterion too insensitive, or alert not delivered), and alert fatigue: 72 to 99 percent of physiological monitor alarms are false or clinically non-actionable, and desensitized staff silence or ignore alarms [S4, moderate]. Alarm-related sentinel events, including deaths, led to a US national patient safety goal on alarm management [S5, moderate]. Repeated alerts on the same patient raise the rate at which clinicians override them [S6, moderate]. An alert with no named recipient or deadline creates an unowned obligation. [authoring judgment]

## 10. Observables and measurement
Alert rate per patient-day, PPV (true alerts / all alerts), sensitivity (true events preceded by an alert within the lead time), time to acknowledgement and to assessment (minutes), override rate. [authoring judgment] Monitor alarm audits classify each alarm as true actionable, true non-actionable or false [S4, moderate].

## 11. Temporal behaviour
An alert has a life cycle: fired, delivered, acknowledged, assessed, closed or expired. Its value depends on lead time before the event and on acknowledgement within the stated horizon; an unacknowledged alert past its deadline must escalate. [authoring judgment] NEWS2 ties monitoring frequency to score: at least 12-hourly at 0, 4- to 6-hourly at 1 to 4, at least hourly at 5 to 6, continuous at 7 or more [S2, high].

## 12. Clinical reasoning use
Question: does this patient need someone's attention now, and whose? The error from ignoring the class is designing criteria without counting alert burden and PPV, or treating an alert as a diagnosis. [authoring judgment]

## 13. Intervention and pharmacological evidence
NEWS2-triggered escalation is recommended for NHS-wide use [Evidence: expert consensus] [S2, high]; evidence that rapid response systems acting on such alerts reduce mortality is mixed and mostly observational [Evidence: observational] [authoring judgment]. Beta-blockade suppresses heart-rate components of early-warning scores and so delays alerts in compensated shock [Evidence: mechanistic] [authoring judgment].

## 14. Non-biological realization
A monitoring or observability alert routed to an on-call engineer with a severity and acknowledgement deadline (paging with escalation policy); an attention interrupt in an agent loop. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
alert = ⟨c, t_f, s, ψ, r, τ⟩ issued when criterion c(x_t) = TRUE at t_f, for subject s, possible state ψ, recipient r, deadline τ. Obligation O(alert) = assessed(s, ψ) by r before t_f + τ. Alert stream PPV = Σ true / Σ alerts; burden = alerts per patient-day. [authoring judgment]

## 16. Parameters and ranges
- NEWS2 aggregate for urgent response | NEWS2_urgent | 5 to 6, or 3 in one parameter | points | [S2, high]
- NEWS2 aggregate for emergency response | NEWS2_emergency | 7 or more | points | [S2, high]
- share of monitor alarms false or non-actionable | FA_monitor | 0.72 to 0.99 | proportion | [S4, moderate]
- Epic Sepsis Model alert rate at score ≥ 6 | AlertRate_ESM | 0.18 | proportion of hospitalizations | [S3, high]

## 17. Computational realization
An `Alert` event written by RT11 (monitor) when a criterion object fires, stored in RT06 (event-sourced state store) with its source records. Firing opens an assessment obligation for the recipient role with a deadline; RT11 escalates an unacknowledged alert at expiry (P008). RT12 replays why an alert fired from pinned criterion version and inputs. Outcome labels are attached later for PPV and sensitivity monitoring. [authoring judgment]

## 18. Predicate roles
- P008 ObligationsResolved: an alert creates a triggered obligation (assess within τ); P008 is FALSE while it is open past deadline, and its deadline violation creates an explicit escalation event. P008 does not name BCSO:0373 in its source basis; the binding is by role. [authoring judgment]

## 19. Executable check
`validate_alert(a)` requires criterion version, firing time, subject, possible state, recipient and deadline. It refuses an alert with no recipient role or no deadline, refuses to close an alert without an assessment record or authorized dismissal, and refuses to write the alert's possible state into the problem list as a diagnosis.

## 20. Falsifier
If alerts lacking a named recipient and deadline were acknowledged and assessed as promptly as alerts with them, the recipient and deadline conditions would not be doing work and the definition could be weakened.

## 21. Competency questions
- Which open alerts are past their deadline, and who owns them?
- What fraction of alerts from this criterion were true, and how many per patient-day?
- Why did this alert fire, from which data and criterion version?

## 22. Axiom bindings
- A03 Observation-state separation: an alert says a state is possible, not present.
- A12 Uncertainty explicitness: an unassessed alert is UNKNOWN, not dismissed.
- A24 Handoff sufficiency: the alert carries the evidence and deadline the recipient needs.
- A26 Audit reconstructability: firing, acknowledgement and closure are reconstructable.

## 23. Source register
- S1: HL7 International, 2019, FHIR Release 4 (v4.0.1), resources Flag, DetectedIssue and Communication, hl7.org/fhir/R4.
- S2: Royal College of Physicians, 2017, National Early Warning Score (NEWS) 2: standardising the assessment of acute-illness severity in the NHS, report of a working party, RCP, London.
- S3: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S4: Sendelbach S and Funk M, 2013, Alarm fatigue: a patient safety concern, AACN Advanced Critical Care 24(4):378 to 386.
- S5: The Joint Commission, 2013, Medical device alarm safety in hospitals, Sentinel Event Alert issue 50.
- S6: Ancker JS et al., 2017, Effects of workload, work complexity, and repeated alerts on alert fatigue in a clinical decision support system, BMC Medical Informatics and Decision Making 17:36.

## 24. Known gaps and limitations
Release finding: the definition requires "a designated agent", which excludes broadcast alarms with no named addressee; these are common and are exactly where alarms go unanswered, so the record treats an unaddressed alarm as a defective alert rather than a non-instance. Acuity BCSO:0381 (Tier 2) is the natural basis of alert priority (wanted link: BCSOR:117 BCSO:0381, Tier 2). Obligation BCSO:0446 is Tier 1 but the relation set has no "creates obligation" relation; the alert-obligation tie is carried through P008 only.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
