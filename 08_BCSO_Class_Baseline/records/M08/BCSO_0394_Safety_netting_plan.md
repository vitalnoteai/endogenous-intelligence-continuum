---
id: BCSO:0394
label: Safety-netting plan
module: M08
parent: Plan specification
constraints: A11, A12, A24, A32
predicates: none
links:
  - BCSOR:103 BCSO:0124 | is about: the uncertain working diagnosis at the end of the encounter
  - BCSOR:118 BCSO:0154 | has member: the re-entry triggers (symptoms or signs that require return)
  - BCSOR:108 BCSO:0231 | has horizon: the interval over which the plan holds and by which review is due
  - BCSOR:105 BCSO:0456 | triggers: reassessment when a trigger occurs or the review time arrives
  - BCSOR:001 BCSO:0193 | part of: the discharge or follow-up care plan
  - BCSOR:060 BCSO:0196 | recorded in: clinical documentation, with what the patient was told
---
# BCSO:0394 Safety-netting plan

## 1. Identity
ID BCSO:0394, label Safety-netting plan, module M08 Diagnostic Reasoning, release parent Plan specification (RC-3.0 draft, Tier 2).
Definition: "A contingency plan specifying the conditions, timing and route for reassessment when a working diagnosis is uncertain at the end of an encounter."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A plan specification (a conditional plan): if trigger, then route, by time. It is information, communicated to the patient or carer and recorded. Parent fits. [authoring judgment]

## 3. Scope and distinctions
Instances: "if the abdominal pain worsens, you feel faint or your left shoulder hurts in the next 48 hours, come back to the ED at once" after discharge from blunt abdominal trauma with a normal examination; NICE-style advice to parents of a febrile child; a GP's planned review in two weeks if symptoms persist.
- Care plan BCSO:0193: the whole coordinated plan; safety netting is the contingency part addressing diagnostic uncertainty.
- Monitoring plan (BCSO:0406, Tier 1): planned tracking of intervention effect and harm by the care team; safety netting is aimed at the patient or carer and at re-entry after the encounter ends.
- Watchful waiting BCSO:0396: a decision policy to defer; safety netting is the communicated contingency that makes deferral safe.
- Escalation criterion BCSO:0154: one trigger; the plan bundles triggers, timing and route.

## 4. Necessary conditions
- An encounter ending with a working diagnosis that is uncertain.
- Stated trigger conditions (symptoms, signs, time elapsed).
- A stated route and timing for reassessment. Advice without triggers or route ("come back if worried") is a weak or incomplete safety net.

## 5. Required attributes
- `encounter_ref`, `working_diagnosis`, `residual_concerns` (can't-miss hypotheses not excluded), `triggers[]`, `review_time` or horizon, `route` (where and how to return), `communicated_to`, `format` (verbal, written), `understanding_checked`, `recorded_at` (A02).

## 6. Connections
- is_a Plan specification (release parent).
- is about (BCSOR:103) BCSO:0124 Diagnosis.
- has member (BCSOR:118) BCSO:0154 Escalation criterion.
- has horizon (BCSOR:108) BCSO:0231 Decision horizon.
- triggers (BCSOR:105) BCSO:0456 Reassessment.
- part of (BCSOR:001) BCSO:0193 Care plan.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.

## 7. Domain profile bindings
Not warranted: safety-netting advice is free-text or templated communication with no single terminology code; some record systems have local templates only.

## 8. Physiological exemplar
A cyclist with a left-sided rib injury, normal vital signs and a soft abdomen is discharged. Delayed splenic rupture is uncommon but can occur days after injury, so the plan names triggers (worsening left upper abdominal or left shoulder-tip pain, dizziness on standing, pallor), a route (return to the ED at once, call an ambulance if faint) and a horizon (the next several days) [authoring judgment]. Safety netting was described in primary care as communicating uncertainty, what to look for and how and when to seek help [S1, high]. NICE sepsis guidance advises giving people assessed as low risk information on symptoms that should prompt them to seek further care [S2, high].

## 9. Failure and pathophysiology
Safety nets fail when advice is vague, not understood, not written down, or not actionable (no route out of hours), and when the patient's ability to recognize deterioration is limited (intoxication, cognitive impairment, language barrier). Evidence on which safety-netting practices reduce harm is limited [S3, moderate].

## 10. Observables and measurement
Documentation of triggers, timing and route; patient recall and understanding; unplanned return rates and outcomes of returns; delayed diagnoses among patients who were safety-netted [S3, moderate].

## 11. Temporal behaviour
Holds from the end of the encounter to the review time or horizon; triggers can fire at any point within it. It lapses at the horizon unless renewed. [authoring judgment]

## 12. Clinical reasoning use
Question: if my working diagnosis is wrong, how will we find out in time? It turns residual uncertainty, including open can't-miss hypotheses, into explicit re-entry conditions. The error from ignoring it is a closed episode with unacknowledged uncertainty and a delayed diagnosis [S1, high].

## 13. Intervention and pharmacological evidence
Safety netting is recommended in guidelines for conditions where early presentation can be non-specific, including suspected sepsis [Evidence: guideline] [S2, high]. Evidence that particular formats (written versus verbal) improve outcomes is weak and mostly observational [Evidence: observational] [S3, moderate]. Drug advice can be part of the plan (for example to return if bleeding occurs on an anticoagulant). [authoring judgment]

## 14. Non-biological realization
Conditional re-open rules and monitoring hooks attached to a closed incident or an answered query: "reopen if error rate exceeds 1 percent in the next 24 hours", routed to the on-call queue. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A safety-netting plan is a set of rules {(c_k, r_k, d_k)} with trigger condition c_k over future observations, route r_k and deadline d_k, active over [t_end, t_end + H]. Residual risk after discharge: P(missed condition | E) · P(trigger fails to fire or is not acted on). [authoring judgment]

## 16. Parameters and ranges
Not warranted: safety-netting horizons and triggers are condition-specific, and no source states a class-level numeric value that a check could use.

## 17. Computational realization
A `SafetyNetPlan` object attached to the closed episode in RT06 (event-sourced state store), with triggers and horizon. RT11 (monitor) watches incoming data (patient messages, remote observations, later encounters) for triggers and opens a reassessment; RT09 (assurance kernel) refuses closure of an episode with an open can't-miss hypothesis and no safety-netting plan. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0394 in its source basis; the plan's triggers feed reassessment through the monitor rather than through a state predicate.

## 19. Executable check
`validate_safety_net(p)` requires triggers, route, horizon and a record of communication. It refuses a plan whose only trigger is "if worried", refuses a plan without a route, and refuses episode closure with uncertain diagnosis and no plan.

## 20. Falsifier
If patients discharged with explicit triggers, route and timing returned no sooner with evolving serious conditions than patients given no advice, the plan would not perform its defining function in that setting.

## 21. Competency questions
- What uncertainty remained at discharge, and what triggers address it?
- Was the plan communicated and understood, and by whom?
- Has any trigger fired since discharge?

## 22. Axiom bindings
- A11 Differential preservation: open hypotheses remain represented after the encounter.
- A12 Uncertainty explicitness: residual uncertainty is stated to the patient and in the record.
- A24 Handoff sufficiency: the plan hands monitoring to the patient or carer.
- A32 Safety priority: closure is blocked without a safety net when serious hypotheses remain open.

## 23. Source register
- S1: Almond S, Mant D and Thompson M, 2009, Diagnostic safety-netting, British Journal of General Practice 59(568):872 to 874.
- S2: National Institute for Health and Care Excellence, 2016 (updated 2024), Suspected sepsis: recognition, diagnosis and early management, NICE guideline NG51; information and safety netting sections; check current version.
- S3: Jones D, Dunn L, Watt I and Macleod U, 2019, Safety netting for primary care: evidence from a literature review, British Journal of General Practice 69(678):e70 to e79.

## 24. Known gaps and limitations
Release finding: the definition ties safety netting to the end of an encounter; in inpatient and remote-monitoring settings the same contingency logic applies mid-episode. Has member BCSOR:118 to Escalation criterion BCSO:0154 reads a trigger as an escalation criterion, which fits for "come back at once" but less for routine review. Triggers BCSOR:105 from a plan is a stretch: strictly, the plan's conditions trigger reassessment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
