---
id: BCSO:0360
label: Anomalous finding
module: M07
parent: BCSO:0098
constraints: A03, A11, A30, A39
predicates: none
links:
  - BCSOR:030 BCSO:0812 | an anomalous finding is evidence against the accepted knowledge claim or model whose prediction it contradicts
  - BCSOR:034 BCSO:0114 | an anomaly updates belief in the maintained mechanism hypotheses (including measurement error as a hypothesis)
  - BCSOR:105 BCSO:0456 | triggers: an anomaly triggers reassessment rather than silent acceptance or dismissal
  - BCSOR:032 BCSO:0104 | an anomaly carries explicit uncertainty about whether it is error or a new phenomenon
---
# BCSO:0360 Anomalous finding

## 1. Identity
ID BCSO:0360, label Anomalous finding, module M07 Observation & Evidence, release parent BCSO:0098 Finding, tier 2.
Release definition (RC-3.0 draft): "A finding inconsistent with predictions of the currently accepted knowledge claims or models, signalling possible error or new phenomenon."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information artifact (a finding) picked out by its relation to a model's prediction. Parent Finding fits. Anomaly is model-relative: the same finding is anomalous under one model and expected under another. [authoring judgment]

## 3. Scope and distinctions
An instance names the finding, the model or claim whose prediction it contradicts, the predicted value or range, and the size of the discrepancy: "heart rate falling from 120 to 70 per minute during continued haemorrhage, contrary to a baroreflex model predicting rising heart rate".
- Finding BCSO:0098: any interpreted observation; an anomaly is one that contradicts a declared prediction.
- Incidental finding BCSO:0362: unrelated to the question asked; it may be entirely expected. Test: is it judged against a prediction (anomaly) or against the question's scope (incidental)?
- Measurement artifact BCSO:0364: one possible explanation of an anomaly; the anomaly is the observation, the artifact a hypothesis about its cause.
- Evidence conflict BCSO:0106: disagreement between evidence items; an anomaly is disagreement between evidence and a model.
- Counterexample BCSO:0212: a case shown to defeat a mapping or generalization; an anomaly becomes one only after error is excluded.

## 4. Necessary conditions
- A declared model or knowledge claim and its prediction for this context.
- A finding outside the prediction's declared tolerance or interval.
- Both explanations (error and new phenomenon or wrong model) remain open until tested.

## 5. Required attributes
- `finding_ref`, `model_ref` (with version), `predicted` value or interval, `observed`, `discrepancy` (standardized where possible), `candidate_explanations[]` (artifact, error, unmodelled mechanism, model wrong), `status` (open, explained as error, explained as new mechanism), `time` (A02).

## 6. Connections
- is_a BCSO:0098 Finding (release parent).
- evidence against (BCSOR:030) BCSO:0812 Knowledge claim.
- updates belief in (BCSOR:034) BCSO:0114 Mechanism hypothesis.
- triggers (BCSOR:105) BCSO:0456 Reassessment.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: Hypothesis generation BCSO:0823 responds to it.

## 7. Domain profile bindings
Not warranted: anomaly is a relation between a finding and a model; no clinical terminology codes anomalousness apart from the finding itself.

## 8. Physiological exemplar
In acute haemorrhage the simple baroreflex model predicts rising heart rate, but in conscious mammals and humans a sympathoinhibitory phase with relative bradycardia and hypotension appears at roughly 30% blood volume loss [S1, moderate]. When first described, this was anomalous to the baroreflex model; it was a real phenomenon (a second, depressor phase), not error [S1, moderate]. Conversely, a potassium of 7 mmol/L in a well patient with a normal ECG is anomalous against the clinical picture and is often explained by sample haemolysis, an error [authoring judgment].

## 9. Failure and pathophysiology
Reasoning fails in two directions: dismissing anomalies as artifact by default (missing the falling heart rate of decompensation and reading it as recovery), or accepting them uncritically and changing the model on one unconfirmed observation [S2, high] [authoring judgment].

## 10. Observables and measurement
An anomaly is detected by comparing the observed value with the model's predictive interval; a standardized residual (observed minus predicted, divided by predictive standard deviation) above a declared threshold flags it [authoring judgment]. Confirmation needs a repeat observation, preferably by a different procedure.

## 11. Temporal behaviour
An anomaly is provisional: it is resolved within minutes (repeat measurement), days (further tests) or years (scientific revision). Persistent, replicated anomalies accumulate pressure for model change [S2, high].

## 12. Clinical reasoning use
Question: does this finding fit what I expected, and if not, is the measurement wrong or is my model of the patient wrong? Ignoring the class leads either to anchoring (explaining away inconvenient data) or to over-reaction to artifact. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: anomalies direct reassessment and testing; no drug or treatment acts on the anomalous status of a finding itself.

## 14. Non-biological realization
Out-of-distribution or surprise detection in a deployed model: an input whose likelihood under the training distribution is very low, or a prediction residual beyond the calibrated interval, flags either a sensor fault or a real shift [authoring judgment]. Mapping kind: structural (same relation of observation to predictive distribution); TM0.

## 15. Mathematical representation
Given model M with predictive distribution p(y | M, context), an observation y_obs is anomalous at level α when y_obs lies outside the central 1 − α predictive interval, or when the surprisal −log p(y_obs | M) exceeds a threshold. Bayesian reading: posterior odds for "error" versus "model wrong" are prior odds times the likelihood ratio of y_obs under each explanation. [authoring judgment]

## 16. Parameters and ranges
- standardized residual threshold for flagging | z_anom | profile-defined, commonly 3 | standard deviations | [authoring judgment]
- blood loss at which the depressor phase typically appears | f_loss_depressor | about 30 | % of blood volume | [S1, moderate]

## 17. Computational realization
An `Anomaly` record `{finding_ref, model_ref, predicted, observed, z, candidates[], status}` raised by RT11 (monitor) when a residual exceeds threshold. RT07 (reasoning engine) adds "measurement artifact" and "model inadequate" to the differential rather than replacing it (A11, A39). RT05 (semantic validator) refuses to close an anomaly as artifact without a recorded check. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Anomalous finding in its source basis; it is one form of "material new evidence" that reopens the differential under P017 ReassessmentRequired.

## 19. Executable check
`flag_anomaly(finding, model)` refuses when no model version or predictive interval is declared, refuses to mark an anomaly resolved as artifact without a linked repeat or quality check, and refuses to update a model on a single unconfirmed anomaly when the profile requires replication.

## 20. Falsifier
If findings flagged as anomalous were no more often explained by error or by a new mechanism than unflagged findings, the flagging adds nothing and the class is not doing work for that model.

## 21. Competency questions
- Which model prediction does this finding contradict, and by how much?
- What would distinguish artifact from a real unmodelled mechanism here?
- Has the anomaly been replicated?

## 22. Axiom bindings
- A03 Observation-state separation: an anomalous observation may not reflect the state.
- A11 Differential preservation: error and new phenomenon both remain open.
- A30 Counterexample obligation: anomalies are the observations that can count against a model.
- A39 Model-error allowance: a model must be able to represent its own inadequacy.

## 23. Source register
- S1: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hemorrhage in conscious mammals, American Journal of Physiology 260(2 Pt 2):H305 to H318.
- S2: Kuhn TS, 1962, The Structure of Scientific Revolutions, University of Chicago Press (chapter on anomaly and the emergence of scientific discoveries; edition and page to confirm).

## 24. Known gaps and limitations
Release finding: the definition says "currently accepted knowledge claims or models", which makes anomaly community-relative; at the bedside the relevant model is the working model of this patient, which is not "accepted" in that sense. Suggest "inconsistent with predictions of a declared model or knowledge claim". No release relation links an anomaly to the explanation that resolves it (explained by BCSOR:119 is restricted to counterexample to boundary condition). Wished relation: "explained by" generalized to finding to cause or artifact.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
