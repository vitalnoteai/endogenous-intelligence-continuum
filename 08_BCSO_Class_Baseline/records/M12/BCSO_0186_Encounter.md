---
id: BCSO:0186
label: Encounter
module: M12
parent: Process
constraints: A01, A02, A24, A26
predicates: none
links:
  - BCSOR:001 BCSO:0185 | part of: an encounter is a member of a care episode
  - BCSOR:001 BCSO:0187 | has part: assessments occur within the encounter
  - BCSOR:054 BCSO:0172 | performed by: clinicians, teams and services act in the encounter
  - BCSOR:069 BCSO:0220 | starts at: arrival or first contact opens the encounter
  - BCSOR:060 BCSO:0196 | recorded in: the encounter is documented in the clinical record
  - BCSOR:058 BCSO:0173 | handed off to: at disposition, responsibility passes to a receiving role
---
# BCSO:0186 Encounter

## 1. Identity
ID BCSO:0186, label Encounter, module M12 Healthcare Lifecycle, RC-3.0 parent Process.
RC-3.0 definition: "Interaction between patient and healthcare actors or services for assessment, treatment, monitoring, or other care purpose."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process with a patient participant and at least one healthcare actor or service participant, bounded in time. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance needs a patient, a healthcare actor or service, a care purpose, and a time interval. The emergency department visit from triage at 14:02 to transfer to theatre at 15:10 is one; a telephone or video consultation is also one.
- Care episode BCSO:0185: the aggregate; an encounter is one interaction within it. Test: is there one continuous interaction with a service?
- Assessment BCSO:0187: an activity within an encounter; an encounter can contain several assessments and treatments.
- Intervention BCSO:0133: a process acting on the patient; an encounter can include none (a monitoring visit) or many.
- Handoff BCSO:0178: the transfer of responsibility that often ends an encounter, not the encounter itself.

## 4. Necessary conditions
- A patient participant (present, remote, or represented by proxy).
- At least one healthcare actor or service participant.
- A declared care purpose and a start time (A02).

## 5. Required attributes
- `patient_ref`, `participants[]` with roles, `class` (emergency, inpatient, ambulatory, virtual), `location`, `period` (start, end), `reason_refs[]`, `episode_ref`, `disposition`, `service_provider`.

## 6. Connections
- is_a Process (release parent, upper level).
- part of (BCSOR:001) BCSO:0185 Care episode: the ED visit is one encounter in the trauma episode.
- has part (BCSOR:001) BCSO:0187 Assessment: primary survey, secondary survey, FAST.
- performed by (BCSOR:054) BCSO:0172 Agent: the trauma team, the emergency physician, the radiographer.
- starts at (BCSOR:069) BCSO:0220 Onset: arrival time, which also anchors time-to-intervention metrics.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: the ED record.
- handed off to (BCSOR:058) BCSO:0173 Role: the receiving surgeon or ICU team at disposition.

## 7. Domain profile bindings
HL7 FHIR R4 Encounter is the clean match, with class (emergency, inpatient, ambulatory, virtual), period, participant, reasonReference and hospitalization.dischargeDisposition [S1, high]. In US billing, the evaluation and management level (for example CPT 99281 to 99285 for ED visits) is a coding assertion about an encounter, not the encounter itself [S2, moderate].

## 8. Physiological exemplar
A haemorrhaging trauma patient arrives at 14:02 with heart rate 128 beats/min and systolic pressure 88 mmHg (shock index about 1.45). The encounter contains the primary survey, a positive FAST, activation of the massive transfusion protocol and transfer to theatre [S3, high]. Interventions during the encounter change the state the next encounter inherits. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when the encounter boundary drops content: the theatre team receives a lower blood pressure without knowing how many units were given, or a decision taken in the ED is not reconstructable afterwards (A24, A26). In emergency care, encounter registration must not delay screening and stabilization [S4, high].

## 10. Observables and measurement
Arrival, triage, first-clinician, decision and departure timestamps; ED length of stay (minutes); door-to-intervention intervals such as time to haemorrhage control [S1, high] [S3, high]. Timestamps are only as good as their capture procedure; manual times carry recall error. [authoring judgment]

## 11. Temporal behaviour
Minutes (a triage contact) to weeks (an inpatient admission modelled as one encounter). Major trauma encounters have time-critical internal milestones; delay to haemorrhage control increases mortality [S3, high].

## 12. Clinical reasoning use
Question: what happened in this interaction, who acted, and what was handed on? Ignoring the class merges actions from different encounters and loses who was responsible when. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an encounter is the container of interventions, and no drug or procedure acts on the encounter itself.

## 14. Non-biological realization
A service session between a client and a support desk, with ticket open, actions and close. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Enc = ⟨patient, P, purpose, [t_s, t_e], A⟩ with P a nonempty set of (actor, role) pairs and A the activities occurring in [t_s, t_e]. An encounter is open while t_e is undefined.

## 16. Parameters and ranges
- shock index at which ATLS-aligned grading places a patient in class IV | SI_IV | 1.4 or above | dimensionless | [S5, moderate]
- normal adult shock index | SI_norm | about 0.5 to 0.7 | dimensionless | [S5, moderate]

## 17. Computational realization
An event stream in RT06 (event-sourced state store) with an open event, activity events and a close event; RT05 (semantic validator) checks participants, patient identity and time ordering; at close, a handoff packet is assembled and checked against A24, and RT12 can replay what was known at each time step. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Encounter; it scopes the time window of other predicates but is not taken as their argument.

## 19. Executable check
`encounter_valid(enc)` refuses an encounter with no patient, no healthcare participant, or a start time after its end; it refuses closure without a recorded disposition and receiving role when the patient is transferred.

## 20. Falsifier
If closed encounters with complete handoff packets showed no fewer omitted active orders or unresolved findings at the next encounter than encounters without them, the handoff requirement attached to this class would be unsupported.

## 21. Competency questions
- Who was responsible for the patient between 14:02 and 15:10?
- What active orders and unresolved findings were handed on at disposition?

## 22. Axiom bindings
- A01 Contextualized identity: the encounter is defined within a service, location and purpose.
- A02 State-time binding: the encounter has a start and, once closed, an end.
- A24 Handoff sufficiency: encounter closure with transfer should carry state, evidence, actions and obligations.
- A26 Audit reconstructability: actors, actions and times within the encounter must be reconstructable.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, Encounter resource definition.
- S2: American Medical Association, CPT 2026 Professional Edition, AMA Press, Chicago, emergency department evaluation and management codes 99281 to 99285 (page not verified); verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; initial assessment chapter and chapter 3, Shock (initial assessment chapter number and pages not verified); verified 2026-12-18.
- S4: Emergency Medical Treatment and Labor Act, 42 U.S.C. 1395dd, and 42 CFR 489.24(d)(4), delay in examination or treatment.
- S5: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.

## 24. Known gaps and limitations
The release definition does not say whether a remote or proxy interaction counts; this record includes virtual and proxy encounters. No release relation expresses "occurs at location". Encounter granularity (one admission versus one per ward) varies by system and must be fixed by profile.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
