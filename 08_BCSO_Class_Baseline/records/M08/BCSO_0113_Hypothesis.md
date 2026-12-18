---
id: BCSO:0113
label: Hypothesis
module: M08
parent: Information content entity
constraints: A10, A11, A12, A30
predicates: none
links:
  - BCSOR:001 BCSO:0115 | part of: a hypothesis under active consideration is a member of the differential set
  - BCSOR:032 BCSO:0104 | has uncertainty: every hypothesis carries a declared degree of uncertainty
  - BCSOR:031 BCSO:0109 | has provenance: who proposed it, when, and from which findings
  - BCSOR:066 BCSO:0213 | has boundary condition: the population, context and time window in which the proposition is asserted
---
# BCSO:0113 Hypothesis

## 1. Identity
ID BCSO:0113, label Hypothesis, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "A proposition about state, cause, mechanism, or future behavior that is subject to evaluation against evidence; a forward-looking proposition that states an outcome distribution or probability over a declared horizon is a Prognosis or a Risk, not a Hypothesis."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a proposition held by a reasoner or system, about a system. It is not the state, cause or mechanism it is about (A10). Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a single evaluable proposition with a declared subject and time: "this hypotensive trauma patient is bleeding into the abdomen", "this patient is in ATLS class III haemorrhage", "pressure will fall within 15 minutes without transfusion".
- Mechanism hypothesis BCSO:0114: the subclass whose content is a causal process or structure. "Class III haemorrhage" is a state hypothesis; "splenic laceration bleeding into the peritoneum" is a mechanism hypothesis.
- Diagnosis BCSO:0124: a hypothesis that has been accepted as a justified conclusion at a time. Test: has a declared acceptance step, with evidence and confidence, been recorded?
- Differential set BCSO:0115: the maintained collection of competing hypotheses; a hypothesis is one member.
- Prognosis BCSO:0128 and Risk BCSO:0129: predictions with a horizon. Test: does the proposition state an outcome distribution or a probability over a declared horizon? If it does, it is a Prognosis or a Risk and not a hypothesis. A forward-looking proposition that asserts an outcome categorically and carries only a support value ("pressure will fall within 15 minutes without transfusion") stays a hypothesis: the support is the reasoner's confidence in the proposition, not an outcome distribution the proposition asserts.
- Evidence item BCSO:0100: what a hypothesis is evaluated against. The two must be separate objects (A10).

## 4. Necessary conditions
- A propositional content that can be true or false, or more or less supported. A bare label ("sepsis?") with no subject or time is not yet a hypothesis.
- A subject system and time or interval (A02 via A01).
- Evaluability: some possible evidence would raise or lower support for it (A30). A proposition no observation could bear on is outside the class.

## 5. Required attributes
- `subject_ref`, `content` (state, cause, mechanism or future behaviour), `kind` (state | cause | mechanism | prediction), `time` or interval, `proposed_by`, `proposed_at`, `support` (value on a declared scale, or UNKNOWN), `status` (active | excluded | decision-irrelevant | superseded | accepted), `discriminating_evidence[]`, `scale` where cross-scale meaning could change (A53).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- part of (BCSOR:001) BCSO:0115 Differential set: an active hypothesis is held in the maintained differential.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: its support is never implicit certainty.
- has provenance (BCSOR:031) BCSO:0109 Provenance record: origin, author and triggering findings.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: where and when the proposition is asserted.
- Incoming: Mechanism hypothesis BCSO:0114 is its subclass; Diagnostic result BCSO:0120 updates belief in it; Diagnosis BCSO:0124 is an accepted hypothesis.

## 7. Domain profile bindings
HL7 FHIR R4 Condition with `verificationStatus` = provisional or differential is the closest clinical carrier for a state or cause hypothesis about a patient [S5, high]. Mapping is structural, not equivalence: FHIR Condition does not carry the evaluability or support attributes this class requires. [authoring judgment]

## 8. Physiological exemplar
A 30-year-old after a motorcycle crash arrives with systolic pressure 86 mmHg, heart rate 128 beats/min and cool peripheries. In trauma, haemorrhage is the most common cause of shock, and the other hypotheses that must be held are tension pneumothorax, cardiac tamponade, blunt cardiac injury and neurogenic shock [S1, high]. Each is a separate hypothesis with its own discriminating findings: distended neck veins, absent breath sounds, a positive FAST, or warm peripheries with bradycardia.

## 9. Failure and pathophysiology
A hypothesis fails as a reasoning object in three ways: it is never generated (the correct cause is absent from consideration), it is generated too late, or it is held but not tested. Early generation of a small set of hypotheses is how clinicians actually reason, and a correct answer missing from the early set is hard to recover [S2, high]. Premature closure, accepting a hypothesis before it has been verified, is a frequent cognitive contributor to diagnostic error [S3, moderate].

## 10. Observables and measurement
A hypothesis is not observed; its support is measured. Support is recorded as a probability (0 to 1), odds, or an ordinal confidence on a declared scale, together with the evidence used [S4, high]. A hypothesis with no recorded support is UNKNOWN, not unlikely (A12). [authoring judgment]

## 11. Temporal behaviour
In the emergency department, trauma hypotheses are generated in the first minutes of the primary survey and tested within minutes by examination, chest radiograph, FAST and response to fluid or blood [S1, high]. A hypothesis carries the time it was proposed and the time its status last changed; a hypothesis about a state goes stale as the state evolves. [authoring judgment]

## 12. Clinical reasoning use
Question: what propositions about this patient are under evaluation, and what would change each one? The error from ignoring the class is treating the working label as a fact, for example "hypovolaemic" in a patient whose pressure is actually low from a tension pneumothorax, which fluid will not correct [S1, high].

## 13. Intervention and pharmacological evidence
Not warranted: a hypothesis is a proposition, so no drug or procedure acts on it directly; interventions attach to the mechanism hypothesis and to the decision threshold.

## 14. Non-biological realization
A site-reliability engineer's proposition "the latency spike is caused by connection-pool exhaustion on the database tier", held alongside "network partition" and "a bad deploy", each with discriminating checks. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A hypothesis h is a proposition over the system's state space X and time: h ⊆ X × T, with support s(h | E) on a declared scale. Under a probabilistic profile, s(h | E) = P(h | E, M) for an inference model M [S4, high]. Evaluability: ∃ e such that P(e | h, M) ≠ P(e | ¬h, M). [authoring judgment]

## 16. Parameters and ranges
- probability support range | P(h) | 0 to 1 | dimensionless | [S4, high]
- odds support range | O(h) | 0 to infinity | dimensionless | [S4, high]

## 17. Computational realization
A `Hypothesis` object with an identifier, typed content, subject, time, support, status and provenance. RT05 (semantic validator) reads hypotheses when evaluating differential and threshold rules; RT11 (monitor) raises the reassessment that changes their status; RT06 (event-sourced state store) records every status change. A hypothesis can only leave the active set by an explicit, recorded transition (A11). [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0113 in its source basis; P017 and P018 act on its subclass Mechanism hypothesis BCSO:0114.

## 19. Executable check
`validate_hypothesis(h)` requires a subject, a time, a content kind and either a support value or an explicit UNKNOWN. It refuses a hypothesis with no subject or time, refuses one whose support is blank and silently read as zero (A12), refuses a `kind` of prediction whose content is an outcome distribution or probability over a declared horizon (that content is a Prognosis BCSO:0128 or a Risk BCSO:0129), and refuses a status change from active to excluded with no linked evidence or reasoning (A11).

## 20. Falsifier
If clinicians or systems that record hypotheses as separate, evaluable objects with support and status did no better at retaining the correct cause in the differential than those who record only a working label, the case for this class as a distinct, required object would fail.

## 21. Competency questions
- Which hypotheses about this patient are active now, and what is the support for each?
- What evidence would raise or lower support for each one?
- When, by whom and on what basis was a hypothesis excluded?

## 22. Axiom bindings
- A10 Mechanism/evidence distinction: the hypothesis is stored apart from the evidence that supports or weakens it.
- A11 Differential preservation: a hypothesis stays representable until it is excluded, made decision-irrelevant or superseded by explicit reasoning.
- A12 Uncertainty explicitness: unknown support is not collapsed to false.
- A30 Counterexample obligation: a hypothesis must name observations that would count against it.

## 23. Source register
- S1: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, shock chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S2: Elstein AS, Shulman LS and Sprafka SA, 1978, Medical Problem Solving: An Analysis of Clinical Reasoning, Harvard University Press (chapter/page not verified); verified 2026-12-18.
- S3: Graber ML, Franklin N and Gordon R, 2005, Diagnostic error in internal medicine, Archives of Internal Medicine 165(13):1493 to 1499.
- S4: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, ISBN 978-0-470-65866-6, chapter 3 (Probability: Quantifying Uncertainty, from p. 27) and chapter 4 (Understanding New Information: Bayes' Theorem, from p. 61); verified 2026-12-18.
- S5: HL7 International, FHIR Release 4 (4.0.1), 2019, Condition resource, verificationStatus value set.

## 24. Known gaps and limitations
RC-3.0 C073 added the exclusion to the definition, so the line against Prognosis BCSO:0128 and Risk BCSO:0129 is now drawn in the release rather than left to this record: a forward-looking proposition that states an outcome distribution or probability over a declared horizon is one of those classes. The definition still keeps "future behavior" in the genus, so a forward-looking proposition with no stated distribution remains a hypothesis and nothing in the release says which support scale it may carry. There is no BCSOR relation for "is about" between a hypothesis and the state or mechanism it concerns, so that link is carried in attributes, not in the graph.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
