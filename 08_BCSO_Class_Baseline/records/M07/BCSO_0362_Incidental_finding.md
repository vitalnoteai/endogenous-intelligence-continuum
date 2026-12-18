---
id: BCSO:0362
label: Incidental finding
module: M07
parent: BCSO:0098
constraints: A11, A36, A41
predicates: none
links:
  - BCSOR:101 BCSO:0236 | derived from: the finding comes from an observation act ordered for a different diagnostic question
  - BCSOR:105 BCSO:0350 | triggers: an incidental finding can trigger an intervention cascade of further tests and procedures
  - BCSOR:025 BCSO:0392 | pursuing incidental findings contributes to overdiagnosis
  - BCSOR:060 BCSO:0196 | recorded in: the finding and the decision taken on it are documented, including a decision not to pursue
---
# BCSO:0362 Incidental finding

## 1. Identity
ID BCSO:0362, label Incidental finding, module M07 Observation & Evidence, release parent BCSO:0098 Finding, tier 2.
Release definition (RC-3.0 draft): "A finding unrelated to the diagnostic question that motivated the observation act which produced it."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact (a finding) picked out by its relation to the purpose of the act that produced it. Parent Finding fits. Incidentality is purpose-relative, not a property of the lesion. [authoring judgment]

## 3. Scope and distinctions
An instance names the finding, the observation act, and the diagnostic question that motivated the act: "a 5 mm solid lung nodule on a trauma CT ordered to look for haemorrhage after a road traffic collision".
- Finding BCSO:0098: any interpreted result.
- Anomalous finding BCSO:0360: contradicts a model prediction; an incidental finding may be ordinary and expected for age. Test: judged against prediction, or against the question's scope?
- Diagnostic result BCSO:0120: the answer to the question asked.
- Overdiagnosis BCSO:0392 (Tier 2): an outcome assessment that a labelled condition would not have caused harm; incidental findings are one route to it, not the same thing.
- Screening BCSO:0797 (Tier 2): looks for a named condition on purpose; its findings are not incidental to it.

## 4. Necessary conditions
- An observation act with a declared diagnostic question.
- A finding from that act outside the scope of the question.
- The finding is not the answer to the question (if it explains the presenting problem, it is not incidental).

## 5. Required attributes
- `finding_ref`, `observation_act_ref`, `diagnostic_question_ref`, `category` (size, type), `management_rule_ref` (for example Fleischner category), `action` (no follow-up, surveillance, work-up), `communicated_to`, `time`.

## 6. Connections
- is_a BCSO:0098 Finding (release parent).
- derived from (BCSOR:101) BCSO:0236 Observation act.
- triggers (BCSOR:105) BCSO:0350 Intervention cascade.
- contributes to (BCSOR:025) BCSO:0392 Overdiagnosis.
- recorded in (BCSOR:060) BCSO:0196 Clinical documentation.
- The defining relation to Diagnostic question BCSO:0118 ("unrelated to") has no release relation; it is an attribute (field 24).

## 7. Domain profile bindings
Not warranted: no clean code for incidentality exists; SNOMED CT codes the finding itself, and incidental status is carried as context.

## 8. Physiological exemplar
Whole-body CT for trauma in a haemorrhaging patient answers "where is the bleeding?"; the same scan commonly shows unrelated findings such as lung nodules, adrenal masses or renal cysts [S1, moderate]. For an incidental solid lung nodule under 6 mm in a low-risk adult, Fleischner Society 2017 guidance advises no routine follow-up [S2, high].

## 9. Failure and pathophysiology
Two failures: an important incidental finding (a large aortic aneurysm, a suspicious mass) is not communicated or followed up because attention is on the presenting problem; or a harmless finding starts a cascade of tests, biopsies and anxiety whose harms exceed any benefit [S1, moderate] [S2, high].

## 10. Observables and measurement
The finding's own measurements (size in mm, attenuation, morphology), plus documented incidentality: which question was asked and whether the finding is outside it. Reported frequencies depend on modality, population and definition [S1, moderate].

## 11. Temporal behaviour
An incidental finding is born with the scan; management rules set follow-up intervals (for nodules, months to years) and an end of surveillance when stability is shown [S2, high].

## 12. Clinical reasoning use
Question: is this finding part of the current problem, and if not, does it need action, and who owns it? Ignoring the class risks either losing follow-up of a real lesion after discharge or starting an unplanned diagnostic branch during an emergency. [authoring judgment]

## 13. Intervention and pharmacological evidence
Management guidelines for incidental findings, such as Fleischner 2017 for lung nodules, stratify follow-up by size, type and risk to limit unnecessary imaging and procedures [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A security audit targeted at one service surfaces an unrelated misconfiguration in another; triage rules decide whether to open a ticket, monitor or ignore [authoring judgment]. Mapping kind: structural; TM0.

## 15. Mathematical representation
Let Q be the diagnostic question with relevant feature set R(Q). A finding f from act a(Q) is incidental if its feature of interest is not in R(Q). Expected net benefit of pursuing f: Σ over outcomes of p(outcome | f) · (benefit − harm of work-up), compared with not pursuing; pursue only if positive under the declared objective. [authoring judgment]

## 16. Parameters and ranges
- size threshold below which a low-risk solid incidental nodule needs no routine follow-up | d_nodule_nofu | below 6 | mm | [S2, high]

## 17. Computational realization
An `IncidentalFinding` record links finding, act and question; RT07 (reasoning engine) keeps it out of the active differential for the presenting problem but opens a separate follow-up obligation; RT11 (monitor) tracks that obligation past discharge; RT05 (semantic validator) refuses to close an encounter with an incidental finding that has neither a management decision nor a documented owner. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Incidental finding; any follow-up it creates is tracked through obligations under P008 ObligationsResolved, not as an argument.

## 19. Executable check
`classify_incidental(finding, question)` refuses when no diagnostic question is recorded for the act, refuses to label a finding incidental if it is declared to explain the presenting problem, and refuses closure without an action and owner.

## 20. Falsifier
If findings classed as incidental were managed no differently, and led to no different rate of further testing or missed follow-up, than findings related to the question, the class adds nothing operational.

## 21. Competency questions
- Was this finding part of the question asked?
- What does the management rule say for this finding and patient?
- Who is responsible for its follow-up?

## 22. Axiom bindings
- A11 Differential preservation: the incidental finding is kept, not discarded, in a separate thread.
- A36 Reversibility awareness: biopsies and procedures from a cascade are hard to undo, so action is weighed first.
- A41 Observation act/result separation: incidentality depends on the act's question, so act and result are kept apart.

## 23. Source register
- S1: Lumbreras B, Donat L and Hernández-Aguado I, 2010, Incidental findings in imaging diagnostic tests: a systematic review, British Journal of Radiology 83(988):276 to 289.
- S2: MacMahon H, Naidich DP, Goo JM et al., 2017, Guidelines for management of incidental pulmonary nodules detected on CT images: from the Fleischner Society 2017, Radiology 284(1):228 to 243.

## 24. Known gaps and limitations
No release relation expresses "outside the scope of" (finding to diagnostic question), the relation that defines the class; it is held as an attribute. Wished relation: "answers / outside scope of" between finding and diagnostic question. The Fleischner threshold applies to adults without cancer or immunosuppression; other populations follow other rules.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
