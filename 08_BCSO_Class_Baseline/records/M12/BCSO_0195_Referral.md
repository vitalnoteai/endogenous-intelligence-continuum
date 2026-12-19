---
id: BCSO:0195
label: Referral
module: M12
parent: Information content entity
constraints: A12, A24, A25
predicates: none
links:
  - BCSOR:058 BCSO:0172 | handed off to: the referral directs the patient or question to a receiving clinician or service
  - BCSOR:057 BCSO:0173 | escalates to: a referral to a higher level of care moves the issue to a more capable role
  - BCSOR:053 BCSO:0174 | authorized by: a referral is issued under the referrer's authority
  - BCSOR:040 BCSO:0118 | justified by: the referral carries the question the receiver is asked to answer
  - BCSOR:063 BCSO:0200 | evaluated under: some payers require referral before a specialist service is covered
  - BCSOR:060 BCSO:0196 | recorded in: the referral and its response are documented
---
# BCSO:0195 Referral

## 1. Identity
ID BCSO:0195, label Referral, module M12 Healthcare Lifecycle, RC-3.0 parent Information content entity.
RC-3.0 definition: "Request or transfer directing a patient/question to another service, clinician, or level of care."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A directive information artifact that requests involvement of another service; it may accompany a physical transfer. Parent Information content entity fits; the transport itself is a separate process. [authoring judgment]

## 3. Scope and distinctions
An instance needs a referrer, a receiver (service, clinician or level of care), a patient or question, and a reason. A rural emergency department's request to transfer a haemodynamically unstable pelvic fracture patient to a Level I trauma centre is one; an e-consult asking a haematologist about anticoagulation reversal is also one.
- Order BCSO:0194: requests an activity within the current service; a referral directs to another.
- Handoff BCSO:0178: the transfer of responsibility; a referral can request advice without transferring responsibility.
- Escalation BCSO:0177: moving an issue upward within or across authority; a transfer to a higher level of care is both.

## 4. Necessary conditions
- An identified receiver.
- A patient or a clinical question being directed.
- A reason or question; a referral with no question gives the receiver nothing to answer.

## 5. Required attributes
- `patient_ref`, `referrer`, `receiver`, `reason` or `question`, `urgency`, `type` (advice, shared care, transfer), `clinical_summary_ref`, `status`, `authored_on`, `accepted_at`, `response_ref`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- handed off to (BCSOR:058) BCSO:0172 Agent: the receiving trauma surgeon or centre.
- escalates to (BCSOR:057) BCSO:0173 Role: the higher level of care, a trauma centre with interventional radiology.
- authorized by (BCSOR:053) BCSO:0174 Authority: the referring physician.
- justified by (BCSOR:040) BCSO:0118 Diagnostic question: "ongoing pelvic haemorrhage despite binder; needs angioembolization?"
- evaluated under (BCSOR:063) BCSO:0200 Coverage rule: managed-care referral requirements for non-emergency specialist services.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.

## 7. Domain profile bindings
HL7 FHIR R4 ServiceRequest with category referral, and the IHE 360X profile for closed-loop referral, are the closest matches [S1, high] [S2, moderate].

## 8. Physiological exemplar
ATLS advises recognising early the need for transfer when patient needs exceed local capability, not delaying transfer for diagnostic tests that will not change immediate management, and doctor-to-doctor communication with a written summary of findings and treatment [S3, high]. For a patient in class III haemorrhage with a pelvic source and no local angiography, the referral directs the patient to definitive haemorrhage control. [authoring judgment]

## 9. Failure and pathophysiology
Referrals fail when the loop is not closed (no response or acceptance tracked), when the summary omits active issues and treatments given (A24), and when unstable patients are transferred without stabilization. Under EMTALA a hospital may not transfer an unstabilized emergency patient unless conditions for an appropriate transfer are met [S4, high].

## 10. Observables and measurement
Referral-to-acceptance and referral-to-arrival intervals (minutes or days), closed-loop completion rate, and summary completeness [S2, moderate]. [authoring judgment]

## 11. Temporal behaviour
Emergency transfer referrals resolve in minutes to hours; elective specialist referrals in days to months. An open referral is an obligation until accepted, declined or cancelled. [authoring judgment]

## 12. Clinical reasoning use
Question: who else must be involved, why, and has the receiver accepted? Ignoring the class leaves a patient waiting while each side assumes the other has acted. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a referral directs care to another service and is not itself dosed, given or acted on pharmacologically.

## 14. Non-biological realization
An escalation ticket from first-line support to a specialist engineering team, with a question, context and acceptance step. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Ref = ⟨patient, q, from, to, urgency, t, status⟩ with status ∈ {draft, sent, accepted, declined, completed, cancelled}; closed(Ref) iff status ∈ {completed, declined, cancelled} with a response record.

## 16. Parameters and ranges
Not warranted: referral timing targets are set by local service agreements and have no general numerical range.

## 17. Computational realization
A referral object in RT06 (event-sourced state store) whose open status is tracked by RT11 (monitor) as an obligation until closed; RT05 (semantic validator) checks that the attached handoff summary carries state, treatments given, open questions and obligations (A24); RT09 (assurance kernel) checks referrer authority. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Referral; an open referral is one obligation that P008 tracks, but the class is not a predicate argument.

## 19. Executable check
`referral_valid(r)` refuses a referral with no receiver or no question, refuses a transfer referral whose summary omits treatments given and active orders, and refuses to treat "sent" as "accepted"; an unacknowledged referral stays UNKNOWN, not accepted (A12).

## 20. Falsifier
If closed-loop referral tracking did not reduce the proportion of referrals with no documented response, the obligation semantics given here would be unsupported.

## 21. Competency questions
- Has the trauma centre accepted the transfer, and when?
- Does the transfer summary list the blood products and tranexamic acid already given?

## 22. Axiom bindings
- A12 Uncertainty explicitness: an unacknowledged referral is not silently treated as accepted.
- A24 Handoff sufficiency: a transfer referral carries state, evidence, actions and obligations.
- A25 Authority before mutation: referral and transfer are gated by the referrer's authority.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, ServiceRequest resource definition.
- S2: Integrating the Healthcare Enterprise, IHE Patient Care Coordination Technical Framework Supplement, 360 Exchange Closed Loop Referral (360X), Rev. 1.2, Trial Implementation, 14 April 2021; verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 13, Transfer to Definitive Care (page not verified); verified 2026-12-18.
- S4: Emergency Medical Treatment and Labor Act, 42 U.S.C. 1395dd(c), restricting transfers until the individual is stabilized.

## 24. Known gaps and limitations
The release definition joins "request" and "transfer", which have different responsibility consequences; this record uses a type attribute to separate advice, shared care and transfer. No release relation expresses "accepted by". Coverage referral requirements vary by plan and do not apply to emergency care.
S2 corrected 2026-12-18: 360X is an IHE Patient Care Coordination supplement (Rev. 1.2, 2021), not an IT Infrastructure profile.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
