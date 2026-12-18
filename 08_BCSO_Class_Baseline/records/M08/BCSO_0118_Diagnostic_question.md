---
id: BCSO:0118
label: Diagnostic question
module: M08
parent: Information content entity
constraints: A11, A51
predicates: none
links:
  - BCSOR:018 BCSO:0115 | constrained by: the question is scoped to the hypotheses held in the differential
  - BCSOR:018 BCSO:0130 | constrained by: the answer must be able to move belief across a decision threshold
  - BCSOR:018 BCSO:0231 | constrained by: the answer must arrive within the decision horizon to matter
  - BCSOR:044 BCSO:0119 | precedes: the question is formulated before a test is chosen to answer it
---
# BCSO:0118 Diagnostic question

## 1. Identity
ID BCSO:0118, label Diagnostic question, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A question formulated to distinguish states or mechanisms in a way that can change a decision."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: an interrogative directed at a system, paired with the decision it bears on. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the hypotheses it separates and the decision its answer could change: "Is there free intraperitoneal fluid in this hypotensive patient?" (laparotomy versus look elsewhere); "Is this a tension pneumothorax?" (decompress now versus not).
- Diagnostic test BCSO:0119: the process selected to answer the question. One question can have several candidate tests.
- Hypothesis BCSO:0113: a proposition. The question asks which proposition holds.
- A question whose every answer leads to the same action is outside the class, however interesting. Test: list the possible answers; if the chosen action is the same for all, it is not a diagnostic question in this sense.
- Information gain BCSO:0131: the expected reduction in uncertainty from answering it; a question can have high information gain and still change no decision.

## 4. Necessary conditions
- At least two states or mechanisms it distinguishes.
- A decision whose preferred option differs across possible answers. Remove the decision link and the class no longer applies.

## 5. Required attributes
- `subject_ref`, `hypotheses_distinguished[]`, `decision_ref`, `answer_space` (possible answers), `action_by_answer` mapping, `deadline` or decision horizon, `asked_by`, `time`.

## 6. Connections
- is_a Information content entity (release parent, upper level).
- constrained by (BCSOR:018) BCSO:0115 Differential set: the hypotheses it can distinguish.
- constrained by (BCSOR:018) BCSO:0130 Decision threshold: a question matters only if its answer can carry belief across a threshold.
- constrained by (BCSOR:018) BCSO:0231 Decision horizon: an answer after the decision is made has no value.
- precedes (BCSOR:044) BCSO:0119 Diagnostic test.
- Incoming: Diagnostic test BCSO:0119 is justified by it.

## 7. Domain profile bindings
Not warranted: diagnostic questions are reasoning objects without coded equivalents; FHIR ServiceRequest carries a reason for a test, not the question with its decision mapping.

## 8. Physiological exemplar
In a hypotensive blunt-trauma patient, the questions in the primary survey are which cavity is bleeding and whether a non-haemorrhagic cause is present: blood in the chest, abdomen or pelvis, tension pneumothorax, tamponade [S1, high]. "Is there free fluid on FAST?" changes the decision between immediate laparotomy and searching for another source, which is why it is asked within minutes, while CT, which would give more detail, is not appropriate for an unstable patient [S1, high].

## 9. Failure and pathophysiology
The question fails when it is not tied to a decision (tests ordered because they are available), when it distinguishes hypotheses that are not in the differential, or when it is answered too late to matter. Ordering tests whose results cannot change management adds cost and delay without benefit [S2, high]. In haemorrhage, asking "what is the haemoglobin?" to decide on transfusion is a poorly formed question early on, because concentration is near normal before haemodilution [S1, high].

## 10. Observables and measurement
Not warranted: a question is not measured; its value is expressed through the information gain and decision change of its answer, recorded in those classes.

## 11. Temporal behaviour
A diagnostic question is valid only within its decision horizon. In the bleeding trauma patient, the horizon for "where is the bleeding?" is minutes, because delay to haemorrhage control worsens outcome [S3, high]. [authoring judgment]

## 12. Clinical reasoning use
Question: what do we need to know to decide, and by when? The error from ignoring the class is testing without a question, which yields results that are either ignored or acted on without a decision rationale, and delays definitive care [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: a question is not acted on by drugs or procedures; it selects the diagnostic test that may lead to intervention.

## 14. Non-biological realization
In incident response, "Did the error rate rise before or after the 14:02 configuration push?" distinguishes a deployment cause from an upstream cause and decides between rolling back and escalating to the provider. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A diagnostic question q = (H_q, A_q, δ), with H_q ⊆ D (hypotheses it distinguishes), answer space A_q, and decision map δ: A_q → actions. q is decision-relevant iff ∃ a, a' ∈ A_q with δ(a) ≠ δ(a') [S2, high].

## 16. Parameters and ranges
Not warranted: a diagnostic question has no characteristic numeric parameters; numbers belong to the tests that answer it and the thresholds it must cross.

## 17. Computational realization
A `DiagnosticQuestion` object linking hypotheses, an answer space, a decision and a deadline. RT05 (semantic validator) checks decision relevance before a test order is admitted; RT11 (monitor) prompts new questions when the differential changes. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0118 in its source basis, and none takes a question as an argument.

## 19. Executable check
`validate_question(q)` requires at least two distinguished hypotheses in the current differential and an action map with at least two different actions. It refuses a question whose every answer maps to the same action, and refuses one whose hypotheses are not in the maintained differential.

## 20. Falsifier
If tests ordered against an explicit decision-relevant question changed management no more often than tests ordered without one, in a comparable case set, the claim that the question is a useful distinct object would fail.

## 21. Competency questions
- Which hypotheses does this question separate, and which decision does it bear on?
- Would any possible answer change what we do?
- By when must it be answered?

## 22. Axiom bindings
- A11 Differential preservation: the question refers to hypotheses still maintained in the differential.
- A51 Decision objective explicitness: the question names the decision and objective its answer serves.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, initial assessment and shock chapters (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 9 (Selection and Interpretation of Diagnostic Tests, from p. 243); verified 2026-12-18.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.

## 24. Known gaps and limitations
There is no BCSOR relation for "answered by" between a question and a test, or "bears on" between a question and a decision; BCSOR:044 precedes and BCSOR:018 constrained by are the nearest. The release definition requires that the question "can change a decision", which this record reads as a necessary condition; profiles may want to allow severity or prognostic questions that inform but do not switch a decision.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
