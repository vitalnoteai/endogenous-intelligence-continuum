---
id: BCSO:0391
label: Independent reassessment
module: M08
parent: BCSO:0187
constraints: A11, A13, A26, A32
predicates: none
links:
  - BCSOR:112 BCSO:0124 | tests: the first diagnosis, by reaching a conclusion without seeing it
  - BCSOR:054 BCSO:0172 | performed by: a different agent from the one who made the first assessment
  - BCSOR:104 BCSO:0016 | assesses: the same case's state, from the same or re-acquired evidence
  - BCSOR:059 BCSO:0179 | governed by: a double-reading or second-opinion policy stating when it is required
  - BCSOR:044 BCSO:0132 | precedes: a discrepancy leads to adjudication and diagnostic revision
---
# BCSO:0391 Independent reassessment

## 1. Identity
ID BCSO:0391, label Independent reassessment, module M08 Diagnostic Reasoning, release parent BCSO:0187 Assessment (RC-3.0 draft, Tier 2).
Definition: "An assessment of the same case or evidence by a different agent without access to the first conclusion, used to detect diagnostic error."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A process (an assessment) with two defining constraints: a different agent, and blindness to the first conclusion. Parent Assessment fits. [authoring judgment]

## 3. Scope and distinctions
Instances: independent double reading of screening mammograms; mandatory second-opinion review of pathology slides at a referral centre; a second clinician re-examining a trauma patient without reading the first note; a second model run on the same case with no access to the first model's answer.
- Human review BCSO:0175: an authorized human verifies, approves or rejects an inference and normally sees it; that is supervision, not independent reassessment.
- Reassessment (BCSO:0456, Tier 1): repeated assessment over time, usually by the same team, after an intervention or interval; it compares with baseline rather than testing a conclusion blind.
- Diagnostic revision BCSO:0132: the change that may follow.
- Tertiary trauma survey: a structured repeat examination, often by the same service with the first findings in hand; not independent by this definition.

## 4. Necessary conditions
- The same case or evidence.
- A different agent.
- No access to the first conclusion before reaching the second. If the second agent sees the first conclusion, anchoring can transfer, and the check is a review, not an independent reassessment.

## 5. Required attributes
- `case_ref`, `evidence_set` used, `first_agent`, `second_agent`, `blinding_status` (verified), `first_conclusion`, `second_conclusion`, `agreement` (agree, minor, major discrepancy), `adjudication` (method, adjudicator, result), times (A02).

## 6. Connections
- is_a BCSO:0187 Assessment (release parent).
- tests (BCSOR:112) BCSO:0124 Diagnosis.
- performed by (BCSOR:054) BCSO:0172 Agent.
- assesses (BCSOR:104) BCSO:0016 System state.
- governed by (BCSOR:059) BCSO:0179 Policy.
- precedes (BCSOR:044) BCSO:0132 Diagnostic revision.
- Incoming: Diagnostic error BCSO:0388 is derived from it when the conclusions differ.

## 7. Domain profile bindings
Not warranted: independent reassessment is a process design, not a coded clinical concept; second-opinion services may have billing codes, but they do not encode independence.

## 8. Physiological exemplar
A trauma patient's first examiner records "abdomen soft, non-tender" and attributes tachycardia to pain. A second clinician, asked to examine without reading the note, finds left upper quadrant tenderness and a narrowed pulse pressure and requests a CT, which shows a splenic injury [authoring judgment]. In screening mammography, double reading by two radiologists increases cancer detection compared with single reading, at the cost of more recalls depending on how discordance is resolved [S1, moderate]. At a referral hospital, mandatory second-opinion pathology review changed the diagnosis in a way that altered management in about 1.4 percent of cases [S2, moderate].

## 9. Failure and pathophysiology
Independence fails in practice: the second reader sees the first report, uses the same flawed images or history, or shares the same training and blind spots (correlated errors). Second opinions can also introduce errors when the first was right; adjudication is required. [authoring judgment] A second reader's yield depends on the first reader's error rate and on how different the two are. [authoring judgment]

## 10. Observables and measurement
Agreement between first and second conclusions (percent agreement, kappa), discrepancy rate by severity, and the adjudicated proportion of discrepancies in which the first conclusion was wrong; for screening, cancer detection rate and recall rate per 1,000 screens [S1, moderate] [S2, moderate].

## 11. Temporal behaviour
Usually done within hours to days of the first assessment, before action when the diagnosis is high-stakes and irreversible (surgery, chemotherapy), or after action as quality control. The value falls if the case evolves between assessments, since the two then assess different states. [authoring judgment]

## 12. Clinical reasoning use
Question: would another agent, not influenced by the first conclusion, reach the same diagnosis? It is the main structural check against cognitive bias in the first assessor. The error from ignoring independence is to treat a confirmatory review as an independent check and so double-count one opinion. [authoring judgment]

## 13. Intervention and pharmacological evidence
Double reading is standard in several European breast screening programmes; computer-aided detection and human second reading have been compared in systematic reviews [Evidence: observational] [S1, moderate]. Second-opinion pathology before definitive treatment is recommended practice at many cancer centres [Evidence: observational] [S2, moderate]. No drug acts on this class.

## 14. Non-biological realization
An independent model or agent cross-check: a second model, with no access to the first model's output, classifies the same incident or answers the same question; disagreements go to adjudication. Ensemble diversity is the analogue of reader independence. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Two classifiers A and B on the same case with error indicators e_A, e_B. If errors were independent, P(both wrong) = P(e_A) P(e_B); with correlation ρ, P(both wrong) = P(e_A)P(e_B) + ρ·σ_A σ_B. Detection probability of A's error by B = P(¬e_B | e_A). Blinding is the constraint that B's input excludes A's conclusion. [authoring judgment]

## 16. Parameters and ranges
- second-opinion surgical pathology changes altering management | p_major_change_path | about 0.014 | proportion of cases reviewed | [S2, moderate]

## 17. Computational realization
An `IndependentReassessment` workflow in RT08 (planner) that routes the case to a second agent with the first conclusion withheld; RT05 (semantic validator) verifies that the second agent's input excludes the first conclusion; RT09 (assurance kernel) requires the step before high-consequence irreversible actions when the policy says so; RT06 (event-sourced state store) records both conclusions and the adjudication. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0391 in its source basis; its result enters predicates as a diagnostic result or as evidence conflict.

## 19. Executable check
`validate_independent_reassessment(r)` requires two different agent identities, a blinding record and both conclusions. It refuses a reassessment as independent when the second agent's input log contains the first conclusion, refuses one performed by the same agent, and refuses closure of a major discrepancy without adjudication.

## 20. Falsifier
If blinded second assessments found no more first-assessment errors than unblinded reviews of the same cases, blinding would add nothing and the independence condition in the class would be unnecessary.

## 21. Competency questions
- Was this second assessment truly independent (different agent, blinded)?
- Do the two conclusions agree, and how was a discrepancy resolved?
- For this service, what proportion of discrepancies revealed a first-assessment error?

## 22. Axiom bindings
- A11 Differential preservation: a discrepant second view reopens the differential.
- A13 Provenance requirement: each conclusion carries agent and input provenance.
- A26 Audit reconstructability: blinding must be demonstrable afterwards.
- A32 Safety priority: the check is required before irreversible high-consequence action where policy demands it.

## 23. Source register
- S1: Taylor P and Potts HWW, 2008, Computer aids and human second reading as interventions in screening mammography: two systematic reviews to compare effects on cancer detection and recall rate, European Journal of Cancer 44(6):798 to 807.
- S2: Kronz JD, Westra WH and Epstein JI, 1999, Mandatory second opinion surgical pathology at a large referral hospital, Cancer 86(11):2426 to 2435; figure to confirm.

## 24. Known gaps and limitations
Release finding: the definition demands no access to the first conclusion, but many real second-opinion and double-reading processes are only partly blind; the record treats blinding as a verified attribute. No relation expresses "detects" (wished: "detects / detected by") or lets a check mitigate a quality of an agent, so the link to Cognitive bias BCSO:0385 is stated in prose. The parent Assessment fits, but in non-clinical use the evidence is often a document or model output rather than a patient.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
