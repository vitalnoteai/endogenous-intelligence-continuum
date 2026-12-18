---
id: BCSO:0132
label: Diagnostic revision
module: M08
parent: Process
constraints: A11, A20, A26, A33
predicates: P017
links:
  - BCSOR:020 BCSO:0150 | responds to: nonresponse after adequate intervention triggers revision
  - BCSOR:020 BCSO:0148 | responds to: an observed response that departs from the expected one triggers revision
  - BCSOR:044 BCSO:0120 | follows: revision follows the arrival of a new diagnostic result
  - BCSOR:034 BCSO:0124 | updates belief in: revision changes the diagnosis or its confidence
  - BCSOR:060 BCSO:0182 | recorded in: each revision is written to the audit trail
  - BCSOR:059 BCSO:0179 | governed by: profile rules define what reopens the differential and who may revise
---
# BCSO:0132 Diagnostic revision

## 1. Identity
ID BCSO:0132, label Diagnostic revision, module M08 Diagnostic Reasoning, RC-3.0 parent Process.
RC-3.0 definition: "Reassessment that changes the maintained hypothesis set, confidence, or diagnosis in response to new evidence or nonresponse."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a reasoning act over time that takes a belief state and new evidence or a response and produces a changed differential, confidence or diagnosis. Parent Process fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a dated reassessment with a trigger and a change: "15:05: after transient response to 4 units of blood and a negative FAST, retroperitoneal and pelvic bleeding added to the differential; pelvic binder and angiography considered".
- Assessment BCSO:0187: any clinical evaluation. Revision is an assessment that changes the maintained hypothesis set, confidence or diagnosis. A reassessment that confirms everything unchanged is an assessment, not a revision.
- Posterior belief BCSO:0123: the belief state; revision is the process that acts on it and decides what changes in the maintained objects.
- Semantic drift BCSO:0215: uncontrolled change in meaning; revision is an explicit, recorded change.
- Escalation BCSO:0177: may follow revision but is a governance process.

## 4. Necessary conditions
- A prior maintained state: a differential, a confidence or a diagnosis.
- A trigger: new evidence, or nonresponse (and, under P017, adverse or paradoxical response, a response outside the expected window, or implementation failure).
- A change in the maintained hypothesis set, confidence or diagnosis. Without a change, the class does not apply.

## 5. Required attributes
- `subject_ref`, `trigger` (new evidence | nonresponse | adverse response | out-of-window response | implementation failure), `trigger_refs[]`, `before_state_ref`, `after_state_ref`, `changes[]` (added, excluded, re-weighted, diagnosis changed), `reasoning`, `performed_by`, `authorized_by` where required, `time`.

## 6. Connections
- is_a Process (release parent, upper level).
- responds to (BCSOR:020) BCSO:0150 Nonresponse and BCSO:0148 Observed response.
- follows (BCSOR:044) BCSO:0120 Diagnostic result.
- updates belief in (BCSOR:034) BCSO:0124 Diagnosis.
- recorded in (BCSOR:060) BCSO:0182 Audit trail.
- governed by (BCSOR:059) BCSO:0179 Policy.
- Incoming: Posterior belief BCSO:0123 feeds back to it.

## 7. Domain profile bindings
HL7 FHIR R4 ClinicalImpression with `previous` (link to the earlier impression) and Condition status changes can record a revision in the clinical profile [S5, high]. Mapping is structural: FHIR does not type the trigger or require the reasoning. [authoring judgment]

## 8. Physiological exemplar
ATLS classifies the response to initial fluid or blood as rapid, transient, or minimal or none [S1, high]. A transient response or no response in a presumed haemorrhage means ongoing bleeding or a non-haemorrhagic cause, and requires revising the differential: look again for bleeding in chest, abdomen, pelvis, retroperitoneum and long bones, and reconsider tension pneumothorax, tamponade and blunt cardiac injury [S1, high]. A falling heart rate during resuscitation must not be read as response on its own; at around 30 percent loss it can reflect phase II sympathoinhibition while pressure falls [S2, moderate].

## 9. Failure and pathophysiology
Revision fails by not happening (anchoring and premature closure keep the first diagnosis despite contrary evidence), by happening silently (the diagnosis changes with no record), or by over-revising on noise [S3, moderate] [S4, high]. In trauma, the costliest failure is persisting with fluid and blood for a non-haemorrhagic cause that the response pattern should have exposed [S1, high].

## 10. Observables and measurement
Observable in the record as a dated change with trigger and reasoning. System-level measures include time from trigger (for example, nonresponse) to revision, and rates of diagnosis change between admission and discharge [S3, moderate].

## 11. Temporal behaviour
In trauma resuscitation, revision is expected within minutes of a nonresponse or transient response [S1, high]. Revisions are discrete events in a continuing process; their sequence forms the diagnostic trajectory, which should be replayable. [authoring judgment]

## 12. Clinical reasoning use
Question: does the new evidence or the response pattern require changing what we think is wrong? The error from ignoring the class is persisting with a failing plan because the diagnosis was never reopened [S3, moderate].

## 13. Intervention and pharmacological evidence
A transient or absent response to blood in suspected haemorrhage indicates the need for definitive haemorrhage control (operation or angioembolization) and a search for other causes [Evidence: guideline] [S1, high]. Structured reflection and diagnostic time-outs are proposed to counter premature closure, with mixed evidence of benefit [Evidence: expert consensus] [S4, high].

## 14. Non-biological realization
In incident response, rolling back a suspected bad deploy without recovery triggers a recorded revision of the incident hypothesis toward an upstream dependency fault. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A revision is a transition ρ: (D_t, conf_t, dx_t) × trigger → (D_{t'}, conf_{t'}, dx_{t'}) with (D_{t'}, conf_{t'}, dx_{t'}) ≠ (D_t, conf_t, dx_t). P017 is the guard: ReassessmentRequired(response, window, Profile) → ρ must be executed or its omission justified [S6, high]. [authoring judgment]

## 16. Parameters and ranges
Not warranted: the time allowed between trigger and revision is profile-specific and no general value can be cited without inventing one.

## 17. Computational realization
A `DiagnosticRevision` event raised by RT11 (monitor) when P017 fires or new evidence arrives, creating a new version of the differential and diagnosis. RT11 also opens a reassessment obligation on trigger and closes it only on a recorded revision or explicit justification; RT06 (event-sourced state store) stores before and after states; an automated revision proposal does not overwrite the authoritative diagnosis without required review (A33). [authoring judgment]

## 18. Predicate roles
- P017 ReassessmentRequired(response, window, Profile): this process is what P017 requires. When nonresponse, adverse or paradoxical response, out-of-window response, implementation failure or material new evidence occurs, P017 returns TRUE and a revision of the maintained differential must follow. P017's release source names BCSO:0150 and BCSO:0114, not this class; the binding records the output role.

## 19. Executable check
`check_revision(z)` evaluates P017 for each recorded response against its expected window. It refuses to close a reassessment obligation without a recorded revision or an explicit justified decision not to revise, refuses a change in diagnosis with no trigger and reasoning recorded (A26), and refuses an automated revision that bypasses required human review (A33).

## 20. Falsifier
If enforced reassessment after nonresponse did not shorten the time to correct diagnosis or to definitive treatment in comparable trauma cases, compared with unenforced practice, the claim that revision triggered by P017 improves reasoning would fail.

## 21. Competency questions
- What triggered this revision, and what changed?
- Has every nonresponse or out-of-window response been followed by a revision or a justified decision not to revise?
- Who revised the diagnosis, when, and on what evidence?

## 22. Axiom bindings
- A11 Differential preservation: revision is the explicit reasoning by which hypotheses leave or enter the differential.
- A20 Nonresponse reassessment: nonresponse after adequate exposure creates the obligation this process discharges.
- A26 Audit reconstructability: revisions, actors and times are reconstructable.
- A33 No hidden semantic mutation: automated proposals do not silently change the authoritative diagnosis.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter, responses to initial fluid resuscitation (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S3: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S4: Croskerry P, 2003, The importance of cognitive errors in diagnosis and strategies to minimize them, Academic Medicine 78(8):775 to 780.
- S5: HL7 International, FHIR Release 4 (4.0.1), 2019, ClinicalImpression and Condition resources.
- S6: BCSO-UBSRL RC-2.2 RC-3.0 release, UBSRL_predicates_v3.0.csv, P017.

## 24. Known gaps and limitations
P017 is the predicate that requires this process, but its release source basis names Nonresponse BCSO:0150 and Mechanism hypothesis BCSO:0114 rather than this class or Differential set BCSO:0115. The release definition lists "new evidence or nonresponse" as triggers while P017 also names adverse, paradoxical and out-of-window responses and implementation failure; this record follows P017's broader list.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
