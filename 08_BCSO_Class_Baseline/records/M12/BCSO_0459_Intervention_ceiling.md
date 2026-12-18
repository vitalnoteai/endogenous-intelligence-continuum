---
id: BCSO:0459
label: Intervention ceiling
module: M12
parent: Information content entity
constraints: A25, A32, A36, A51
predicates: none
links:
  - BCSOR:103 BCSO:0133 | is about: the ceiling bounds the kinds and intensities of intervention offered
  - BCSOR:101 BCSO:0192 | derived from: the ceiling is derived from the principal's care goals
  - BCSOR:101 BCSO:0448 | derived from: an advance directive may set or inform the ceiling
  - BCSOR:101 BCSO:0490 | derived from: a clinical judgement that an intervention would not achieve the goal may set part of the ceiling
  - BCSOR:115 BCSO:0177 | gates: escalation must pass the ceiling before it proceeds
  - BCSOR:053 BCSO:0174 | authorized by: the ceiling is set or confirmed by a clinician with authority, with the principal or their representative
---
# BCSO:0459 Intervention ceiling

## 1. Identity
ID BCSO:0459, label Intervention ceiling, module M12 Healthcare Lifecycle, release parent Information content entity (upper level).
Definition: "A declared upper bound on intervention kind, intensity or invasiveness acceptable for a principal, set by goals, preference or authority."
RC-3.0 draft class, Tier 2. Development record; the release row controls meaning.

## 2. Ontological category
An information content entity: a declaration, recorded and revisable. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the principal, the bounded interventions (CPR, intubation, ICU admission, dialysis, vasopressors, surgery), what remains in scope, who set it, the basis, and the review date. Examples: ward-based care only, no intubation, not for CPR; full treatment except CPR; a time-limited trial of ICU care with an agreed review point [S1, high] [S2, high].
- Escalation criterion BCSO:0154: when to escalate; the ceiling caps how far.
- Contraindication BCSO:0145: a clinical reason an intervention would harm; a ceiling may also rest on preference or goals, with no clinical contraindication.
- Advance directive BCSO:0448: the principal's prior statement; a ceiling is the current operational bound, which may draw on it.
- Level of care BCSO:0460: a tier of service; a ceiling may cap the level (no ICU) or specific interventions within it.

## 4. Necessary conditions
- A principal and a set of interventions.
- A declared bound that excludes some interventions otherwise available.
- A basis (goals, preference, clinical judgement of benefit) and an author with authority.

## 5. Required attributes
- `principal_ref`, `excluded` (interventions or intensity), `included`, `basis` (goals, preference, futility judgement), `author` and `authority_ref`, `principal_involvement` (consent, representative, capacity status), `valid_from`, `review_at` (A02), `time_limited_trial` terms if any.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- is about (BCSOR:103) BCSO:0133 Intervention.
- derived from (BCSOR:101) BCSO:0192 Care goal: ceilings follow from what the person wants care to achieve [S1, high].
- derived from (BCSOR:101) BCSO:0448 Advance directive.
- derived from (BCSOR:101) BCSO:0490 Futility assessment: the clinician-authored basis.
- gates (BCSOR:115) BCSO:0177 Escalation: an escalation beyond the ceiling is blocked unless the ceiling is reviewed.
- authorized by (BCSOR:053) BCSO:0174 Authority [S2, high].

## 7. Domain profile bindings
Not warranted: DNACPR and treatment-limitation orders have local codes in some profiles, but no standard code covers a general intervention ceiling.

## 8. Physiological exemplar
A frail older patient with septic shock and advanced heart failure, after discussion, agrees to ward-based care with antibiotics, fluids and peripheral low-dose vasopressor via critical care outreach, but not intubation or CPR. When MAP falls further, the ceiling directs the team to optimise within bounds and to palliative care rather than to ICU admission [authoring judgment] [S1, high].

## 9. Failure and pathophysiology
Ceiling absent: patients receive interventions they would not have wanted, or decisions are made at night by teams who do not know the person [S1, high]. Ceiling stale: a ceiling set during an earlier illness is applied after the situation changed. Ceiling misread: "DNACPR" read as "not for any treatment" [S2, high].

## 10. Observables and measurement
Presence, content and date of the ceiling record; documented discussion with the principal or representative; compliance of actual care with the recorded ceiling [S1, high].

## 11. Temporal behaviour
Ceilings are set at a point in time and reviewed when the condition or the person's wishes change; a time-limited trial sets an explicit review point [S3, high].

## 12. Clinical reasoning use
Question: how far should this person's care escalate if they deteriorate? Ignoring the ceiling produces unwanted escalation or, conversely, under-treatment by teams guessing at limits [S1, high].

## 13. Intervention and pharmacological evidence
Guidance from professional bodies requires treatment-limitation decisions to be made with the patient or those close to them, recorded and reviewed [Evidence: guideline] [S2, high]. Time-limited trials of intensive treatment with agreed endpoints are recommended where benefit is uncertain [Evidence: expert consensus] [S3, high].

## 14. Non-biological realization
Operator-set action limits on an autonomous agent: no irreversible actions, no production writes, no spend above a threshold, with an escalation path to a human for anything beyond. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A bound on the admissible action set: A_admissible(p, t) = {a ∈ A : kind(a) ∉ Excluded(p, t) ∧ intensity(a) ≤ I_max(p, t)}, where the ceiling C(p, t) = (Excluded, I_max) is time-indexed and authored [authoring judgment].

## 16. Parameters and ranges
Not warranted: ceilings are categorical declarations about specific interventions, with no numeric bound that generalizes across principals.

## 17. Computational realization
A `Ceiling` record attached to the principal: excluded and included interventions, basis, author, review date. RT09 (permission gate) blocks proposed actions beyond the ceiling; RT08 plans within it; RT11 raises a review obligation when the condition changes materially or the review date passes; RT12 logs each block. [authoring judgment]

## 18. Predicate roles
No UBSRL predicate names this class. It enters P007 ActionAdmissible as a hard bound under Authority and Safety: an action beyond the ceiling is not admissible unless the ceiling is reviewed. P016 SafeAbstentionRequired applies when the ceiling's scope is unknown for a proposed action. [authoring judgment]

## 19. Executable check
`within_ceiling(action, principal, t)` refuses any action beyond a valid ceiling; refuses a ceiling record without author, authority and basis; and refuses to apply a ceiling past its review date without flagging it as stale.

## 20. Falsifier
If care delivered under recorded ceilings matched the person's wishes no better than care without them, the ceiling record would not be doing the job claimed for it.

## 21. Competency questions
- What is the highest intensity of care this person has agreed to?
- Does the proposed escalation exceed the ceiling?
- When was the ceiling set, by whom, and is it due for review?

## 22. Axiom bindings
- A25 Authority before mutation: a ceiling is set and changed only by an authorized author with the principal's involvement.
- A32 Safety priority: an explicit prohibition dominates performance optimization.
- A36 Reversibility awareness: ceilings typically exclude the least reversible interventions.
- A51 Decision objective explicitness: the ceiling states the goals it serves.

## 23. Source register
- S1: Resuscitation Council UK, ReSPECT (Recommended Summary Plan for Emergency Care and Treatment), resus.org.uk; version and year to confirm.
- S2: General Medical Council, 2010, Treatment and care towards the end of life: good practice in decision making, GMC, London; later revision to confirm.
- S3: Quill TE and Holloway R, 2011, Time-limited trials near the end of life, JAMA 306(13):1483 to 1484, doi:10.1001/jama.2011.1413.

## 24. Known gaps and limitations
Release finding: the definition merges three bases (goals, preference, authority) that carry different weight: a clinician may decline an intervention judged not beneficial, while a patient's refusal binds. A profile must record which basis applies. The why_needed note is right that Escalation criterion BCSO:0154 lacks a cap. The link to Futility assessment BCSO:0490 uses derived from; a futility-based ceiling is contested and should carry its basis explicitly.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
