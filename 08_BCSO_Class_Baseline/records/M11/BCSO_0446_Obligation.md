---
id: BCSO:0446
label: Obligation
module: M11
parent: BCSO:0180
constraints: A12, A20, A24, A26
predicates: P008
links:
  - BCSOR:105 BCSO:0150 | triggered by: nonresponse after adequate exposure triggers a reassessment obligation
  - BCSOR:105 BCSO:0373 | triggered by: a critical-result alert triggers an obligation to acknowledge and act within a deadline
  - BCSOR:054 BCSO:0173 | the obligation is assigned to and discharged by a role, resolved to a named agent at run time
  - BCSOR:108 BCSO:0222 | the obligation has a deadline: a maximum duration from trigger to completion
  - BCSOR:057 BCSO:0177 | a missed deadline escalates to a higher authority or capability
  - BCSOR:059 BCSO:0179 | which events trigger which obligations, and who may cancel them, is set by policy
  - BCSOR:060 BCSO:0182 | trigger, assignment, completion, cancellation and supersession are recorded in the audit trail
---
# BCSO:0446 Obligation

## 1. Identity
ID BCSO:0446, label Obligation, module M11 Governance & Workflow, RC-3.0 parent BCSO:0180 Requirement. Tier 1.
Definition (RC-3.0 additions): "A triggered duty assigned to an agent or role, with a deadline or condition for completion, cancellation or supersession."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
A deontic information content entity: an instance-level duty created by a trigger, owned by an agent or role, with a lifecycle (open, completed, cancelled, superseded, overdue). Parent Requirement fits: an obligation is a requirement on an agent's future action, made specific by trigger and deadline. [authoring judgment]

## 3. Scope and distinctions
An instance has a trigger, an owner, a required action or outcome, a deadline or completion condition, and a state. Examples: initial lactate 4.1 mmol/L in suspected septic shock creates an obligation to remeasure lactate; a critical potassium result creates an obligation to notify the responsible clinician and act.
- Requirement BCSO:0180 (parent): a standing condition ("every transfusion is checked at the bedside"). An obligation is triggered, owned and closes.
- Validation obligation BCSO:0211: the subclass for mapping validation (RC-3.0 makes Obligation its parent).
- Order BCSO:0194: an instruction to perform an action; an order can create obligations, and an obligation can exist without an order (a pending test follow-up).
- Accountability BCSO:0443: standing answerability; obligations are its discharge units.
- Escalation criterion BCSO:0154: the rule for when to escalate; escalation of an overdue obligation is one application.

## 4. Necessary conditions
- A trigger event or state. Without one it is a standing requirement.
- An owner (agent or role). Without one, no one can be escalated to.
- A completion, cancellation or supersession condition, or a deadline. Without one it can never close and P008 cannot be evaluated.

## 5. Required attributes
- `trigger_ref`, `trigger_time`, `owner_ref` (role and resolved agent), `required_action`, `deadline`, `completion_condition`, `state` (open, completed, cancelled, superseded, overdue), `closed_by`, `closed_at`, `cancel_authority_ref`, `superseded_by`, `criticality`, `provenance_ref`.

## 6. Connections
- is_a BCSO:0180 Requirement (RC-3.0 parent).
- triggered by (BCSOR:105) BCSO:0150 Nonresponse: A20 makes nonresponse create a reassessment obligation.
- triggered by (BCSOR:105) BCSO:0373 Alert: a critical laboratory value alert.
- performed by (BCSOR:054) BCSO:0173 Role: the responsible clinician, the trauma team leader, the on-call radiologist.
- has horizon (BCSOR:108) BCSO:0222 Duration: antimicrobials within one hour of recognizing probable septic shock.
- escalates to (BCSOR:057) BCSO:0177 Escalation: an overdue obligation becomes an escalation event (P008).
- governed by (BCSOR:059) BCSO:0179 Policy: the critical-results policy.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- Incoming: Reassessment BCSO:0456 satisfies a reassessment obligation; Accountability BCSO:0443 has obligations as parts; Validation obligation BCSO:0211 is a subclass.

## 7. Domain profile bindings
FHIR profile: HL7 FHIR R4 Task resource (status, owner, focus, restriction.period, executionPeriod) carries an obligation's owner, state and deadline; it is a structural match, not a semantic code [S6, moderate].

## 8. Physiological exemplar
In sepsis, an initial lactate above 2 mmol/L triggers an obligation to remeasure it [S2, high], and probable septic shock triggers an obligation to give antimicrobials immediately, ideally within one hour [S3, high]. In haemorrhage, a falling haemoglobin after transfusion obliges the team to look for ongoing bleeding. [authoring judgment]

## 9. Failure and pathophysiology
Obligations fail by being lost at handoff, by having no owner, by closing on an action that did not meet the completion condition (test ordered but result never seen), and by silent expiry. Failure to follow up test results is common in ambulatory care, with reported rates varying widely between studies [S4, moderate]. A missed deadline that produces no escalation is the failure P008 is written to prevent [S1, high].

## 10. Observables and measurement
Obligation state and timing are observable from the record: time from trigger to completion (minutes or hours), proportion completed within deadline (percent), number overdue. These are process measures read from the audit trail. [authoring judgment]

## 11. Temporal behaviour
Created at the trigger time; open until completed, cancelled by authorized policy, or superseded with provenance; overdue after the deadline, at which point an escalation event is created [S1, high]. Obligations must survive handoff with their owners reassigned (A24).

## 12. Clinical reasoning use
Question: what is still owed, by whom, and by when? Ignoring the class lets "lactate remeasure due", "result to review" and "reassess after fluid bolus" vanish at shift change, and lets a recovery be declared while critical obligations are open (P009 requires ObligationsResolved) [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Remeasurement of an elevated initial lactate is part of the Surviving Sepsis hour-1 bundle [Evidence: guideline] [S2, high]. Immediate antimicrobials, ideally within one hour, are recommended for possible septic shock or high likelihood of sepsis [Evidence: guideline] [S3, high]. Timely reporting of critical results is a US accreditation safety goal [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
A pending task in an agent workflow: owner, deadline, completion test, escalation on timeout; for example, a deployment that must be validated within 24 hours or rolled back. Mapping kind: identity/reuse (the workflow concept is domain-neutral); TM0. [authoring judgment]

## 15. Mathematical representation
o = (trigger τ, owner r, condition φ, deadline δ, state s). s(t) ∈ {open, completed, cancelled, superseded, overdue}; s = completed only if φ is TRUE on recorded evidence; s = cancelled only with an authority reference; s = overdue iff open ∧ t > t_τ + δ, and the transition to overdue emits an escalation event e(o). Resolved(O_t) = ∀ o ∈ O_t critical : s(o) ∈ {completed, cancelled, superseded}.

## 16. Parameters and ranges
- initial lactate above which remeasurement is due | L_trig | 2 | mmol/L | [S2, high]
- deadline for antimicrobials in possible septic shock | δ_abx | 1 (ideally within) | hour | [S3, high]

## 17. Computational realization
An `Obligation` object with lifecycle, created by RT11 (monitor) when a trigger rule fires and stored as events in RT06 (event-sourced state store). RT11 evaluates P008 over open critical obligations each step and emits an escalation event on deadline breach; RT09 (assurance kernel) refuses cancellation without an authority reference; RT12 replays who owned what and when. Handoff packets must list open obligations with new owners (A24). [authoring judgment]

## 18. Predicate roles
- P008 ObligationsResolved(O_t, Profile): this class is the element type of O_t; P008 names BCSO:0446 in its RC-3.0 source basis. Each critical obligation must be completed, cancelled by authorized policy, or superseded with provenance, and deadline violations create escalation events [S1, high].
- P009 Recovered takes ObligationsResolved as a conjunct, and P010 ApparentRecovery holds when it is unmet, so open obligations block a recovery claim [S1, high].
- P017 ReassessmentRequired creates reassessment obligations when it fires [S1, high].

## 19. Executable check
`obligations_resolved(O, profile)` returns TRUE, FALSE or UNKNOWN. It refuses to mark an obligation completed when the completion condition is not evidenced, refuses cancellation without an authority reference, refuses supersession without a link to the superseding obligation, refuses an obligation with no owner, and returns UNKNOWN when an obligation's state is missing (A12).

## 20. Falsifier
If patients whose critical obligations were all resolved under this model had no fewer missed follow-ups or delayed escalations than patients managed without it, the object would not be capturing the duties that matter.

## 21. Competency questions
- Which critical obligations are open for this patient, who owns each, and which are overdue?
- Was this obligation closed by completion, by authorized cancellation, or by supersession?
- Did every overdue obligation produce an escalation event?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an obligation of unknown state is not counted as resolved.
- A20 Nonresponse reassessment: nonresponse creates a reassessment obligation, one of this class's main triggers.
- A24 Handoff sufficiency: open obligations transfer with owners at handoff.
- A26 Audit reconstructability: obligation lifecycle events are reconstructable.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P008, P009, P010, P017.
- S2: Levy MM, Evans LE and Rhodes A, 2018, The Surviving Sepsis Campaign Bundle: 2018 update, Critical Care Medicine 46(6):997 to 1000.
- S3: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S4: Callen JL et al., 2012, Failure to follow-up test results for ambulatory patients: a systematic review, Journal of General Internal Medicine 27(10):1334 to 1348.
- S5: The Joint Commission, National Patient Safety Goals, NPSG.02.03.01 Report critical results of tests and diagnostic procedures on a timely basis (current edition to confirm).
- S6: HL7 International, FHIR Release 4, Task resource, hl7.org/fhir/R4/task.html.

## 24. Known gaps and limitations
RC-3.0 makes Obligation the parent of Validation obligation BCSO:0211; that record is updated by the lead. The definition says "deadline or condition", so an obligation with a completion condition but no deadline is in scope, but P008 then cannot raise a deadline escalation; profiles should require a deadline for critical obligations. The owner link uses performed by (BCSOR:054), which speaks of actions; no relation means "owed by". Wished relation: "owed by / owes".

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
