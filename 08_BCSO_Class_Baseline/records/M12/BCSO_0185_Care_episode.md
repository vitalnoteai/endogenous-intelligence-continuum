---
id: BCSO:0185
label: Care episode
module: M12
parent: Process aggregate
constraints: A01, A02, A22, A24
predicates: none
links:
  - BCSOR:001 BCSO:0186 | has part: an episode is made of one or more encounters
  - BCSOR:039 BCSO:0188 | targets: the episode's activities are organized around a clinical condition
  - BCSOR:008 BCSO:0192 | has target: the episode is steered toward declared care goals
  - BCSOR:059 BCSO:0193 | governed by: the care plan coordinates activities across the episode
  - BCSOR:069 BCSO:0220 | starts at: the episode opens at a declared onset event
  - BCSOR:069 BCSO:0221 | ends at: the episode closes at a declared offset event
  - BCSOR:060 BCSO:0196 | recorded in: the episode is reconstructed from clinical documentation
---
# BCSO:0185 Care episode

## 1. Identity
ID BCSO:0185, label Care episode, module M12 Healthcare Lifecycle, RC-3.0 parent Process aggregate.
RC-3.0 definition: "Temporally and clinically related set of healthcare activities organized around a condition, goal, or period of care."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An aggregate of processes (encounters, assessments, interventions) held together by a declared organizing criterion: a condition, a goal, or a period. Parent Process aggregate fits; the episode is not itself a single continuous process. [authoring judgment]

## 3. Scope and distinctions
An instance needs a declared organizing criterion (condition, goal or period), an opening event, a closing rule, and member activities. The trauma episode from injury through emergency department, theatre, ICU, ward and rehabilitation for one haemorrhage is one.
- Encounter BCSO:0186: a single interaction; an episode can span many encounters across services. Test: can the unit contain more than one patient-service interaction?
- Care plan BCSO:0193: the specification; the episode is what happened. Test: does it describe intent or occurrence?
- Clinical condition BCSO:0188: the state the episode is organized around; the condition can outlast the episode.
- Recovery process BCSO:0157: a biological process; an episode can close (discharge, payer episode end) before recovery, which must not be inferred from closure (A22).

## 4. Necessary conditions
- A declared organizing criterion: condition, goal or period. Remove it and the activities are only a list.
- At least one member healthcare activity.
- A start event and a closing rule (A02).

## 5. Required attributes
- `patient_ref`, `organizing_criterion` (condition_ref, goal_ref or period), `managing_organization`, `start`, `end` or `closing_rule`, `member_encounters[]`, `care_plan_ref`, `status`, `context` (A01).

## 6. Connections
- is_a Process aggregate (release parent, upper level).
- has part (BCSOR:001) BCSO:0186 Encounter: the ED encounter, the theatre encounter, the ICU stay.
- targets (BCSOR:039) BCSO:0188 Clinical condition: haemorrhagic shock after injury.
- has target (BCSOR:008) BCSO:0192 Care goal: haemorrhage control, then restoration of perfusion, then return to function.
- governed by (BCSOR:059) BCSO:0193 Care plan: the plan that coordinates services across the episode.
- starts at (BCSOR:069) BCSO:0220 Onset: injury or first contact.
- ends at (BCSOR:069) BCSO:0221 Offset: discharge, transfer of responsibility, or a payer-defined end date.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation: the episode is evidenced by its notes and orders.

## 7. Domain profile bindings
HL7 FHIR R4 EpisodeOfCare is the clean interoperability match: an association between a patient and an organization over a period during which care is provided, with status history and linked encounters [S1, high]. Payer "episode of care" groupings (bundled payment windows) are a different, profile-specific period rule and must not be equated with it [S2, moderate].

## 8. Physiological exemplar
A 30-year-old with a pelvic fracture and roughly 30 percent blood loss: prehospital contact, ED resuscitation, angioembolization, ICU stay and ward rehabilitation form one episode organized around haemorrhagic shock and the injury [S3, high]. Haemodynamic recovery in the ICU does not close the episode; the goal set (mobility, anaemia correction) is still open. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning fails when an episode boundary is mistaken for a clinical boundary: a closed episode read as recovery (A22), or a readmission for delayed bleeding treated as a new unrelated episode, losing the link to the first injury. Fragmented episodes across organizations lose handoff content (A24). [authoring judgment]

## 10. Observables and measurement
Episode start and end timestamps, member encounter count, length of stay (days), and readmission within a declared window are read from documentation and administrative data [S1, high]. These describe the aggregate, not the patient's state. [authoring judgment]

## 11. Temporal behaviour
Hours (an uncomplicated ED visit) to years (a chronic condition episode). Payer episode windows are fixed by rule, for example a defined number of days after an anchor hospitalization [S2, moderate]; clinical episodes close by a closing rule that should reference goal status. [authoring judgment]

## 12. Clinical reasoning use
Question: which activities belong to the same clinical story, so that evidence, obligations and goals carry across encounters? Ignoring the class loses the prior injury when the patient re-presents with delayed splenic bleeding. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a care episode is an organizing aggregate, and no drug or procedure acts on the episode itself.

## 14. Non-biological realization
A maintenance campaign on a fleet aircraft from fault report through repair, test flights and return to service, grouping work orders under one defect. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
E = ⟨patient, κ, [t_start, t_end), A⟩, where κ is the organizing criterion and A = {a_i} a set of activities with a_i.time ∈ [t_start, t_end) and relevant(a_i, κ) = TRUE. Closure: t_end defined iff closing_rule(κ, Z_t) holds.

## 16. Parameters and ranges
Not warranted: episode length and composition are set by local or payer rules, not by a general numerical range.

## 17. Computational realization
An aggregate object in RT06 (event-sourced state store) that accumulates encounter and activity events under one organizing criterion; RT05 (semantic validator) checks that every member activity references the episode's patient and lies within its interval; RT11 (monitor) keeps goal and obligation status open across encounter boundaries and refuses to mark recovery from episode closure alone. [authoring judgment]

## 18. Predicate roles
Not warranted: no release predicate names Care episode; it supplies the context window inside which P008 and P009 are evaluated but is not their argument.

## 19. Executable check
`episode_valid(E)` refuses an episode with no organizing criterion, refuses member activities that fall outside the interval or belong to another patient, and refuses to derive Recovered from the episode's end status.

## 20. Falsifier
If grouping encounters by declared organizing criterion carried no more handoff-relevant content (open goals, active orders, unresolved findings) than grouping them by date alone, the class would add nothing operational.

## 21. Competency questions
- Which encounters and orders belong to this haemorrhage episode?
- Which goals of the episode were still open at discharge?

## 22. Axiom bindings
- A01 Contextualized identity: the episode exists only relative to a declared organizing criterion and managing context.
- A02 State-time binding: the episode is bound to a start and an end or closing rule.
- A22 Recovery persistence: episode closure is not a recovery criterion and carries no persistence horizon.
- A24 Handoff sufficiency: transitions between member encounters should carry state, evidence and obligations.

## 23. Source register
- S1: HL7 International, FHIR Release 4 (4.0.1), 2019, EpisodeOfCare and Encounter resource definitions.
- S2: Centers for Medicare and Medicaid Services Innovation Center, BPCI Advanced model web page, model overview: a Clinical Episode covers the anchor inpatient stay or outpatient procedure and the 90 days that follow (accessed 2026-12-18; page not applicable); verified 2026-12-18.
- S3: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago; chapter 3, Shock (page not verified); verified 2026-12-18.

## 24. Known gaps and limitations
The release definition allows three organizing criteria (condition, goal, period) without stating which wins when they disagree; a profile must choose. The parent Process aggregate is not itself a BCSO class, so is_a resolves outside the registry. No release relation says "groups" or "member of" for non-mereological membership; has part is used.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
