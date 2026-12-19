---
id: BCSO:0125
label: Diagnostic confidence
module: M08
parent: Quality
constraints: A12, A34, A39
predicates: none
links:
  - BCSOR:080 BCSO:0243 | has scale: the declared scale on which confidence is expressed
  - BCSOR:018 BCSO:0103 | constrained by: confidence may not exceed what the sufficiency of the evidence supports
  - BCSOR:018 BCSO:0123 | constrained by: under a probabilistic profile, confidence is read from the posterior belief
---
# BCSO:0125 Diagnostic confidence

## 1. Identity
ID BCSO:0125, label Diagnostic confidence, module M08 Diagnostic Reasoning, RC-3.0 parent Quality.
RC-3.0 definition: "Degree of support assigned to a diagnostic conclusion, using a declared scale or inference model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of a diagnostic conclusion: an assigned degree of support. Its bearer is an information entity, not the patient. Parent Quality fits, with the note that it is assigned by a reasoner rather than inherent. [authoring judgment]

## 3. Scope and distinctions
An instance is a support value attached to a named diagnosis on a declared scale: "P = 0.92 for intra-abdominal haemorrhage (Bayesian, FAST-updated)", or "provisional" on an ordinal scale (suspected, provisional, confirmed).
- Posterior belief BCSO:0123: a full distribution over the differential. Confidence is the support for one conclusion; on a probabilistic scale it equals that conclusion's posterior, on an ordinal scale it does not.
- Evidence quality BCSO:0102 and Evidence sufficiency BCSO:0103: properties of the evidence. Confidence is a property of the conclusion and must not exceed what the evidence supports.
- Mapping confidence BCSO:0208: confidence in a translation mapping, not a diagnosis.
- Uncertainty BCSO:0104: the general representation of what is not known; confidence is one directed measure of it.

## 4. Necessary conditions
- A diagnostic conclusion it attaches to.
- A declared scale or inference model. A bare word ("likely") with no declared scale is outside the class.

## 5. Required attributes
- `diagnosis_ref`, `value`, `scale_ref` (probability | ordinal with defined levels | other declared), `inference_model_ref`, `time`, `assigned_by`, `calibration_ref` where available.

## 6. Connections
- is_a Quality (release parent, upper level).
- has scale (BCSOR:080) BCSO:0243 Measurement scale.
- constrained by (BCSOR:018) BCSO:0103 Evidence sufficiency.
- constrained by (BCSOR:018) BCSO:0123 Posterior belief: the probabilistic reading.
- Incoming: Diagnosis BCSO:0124 has it as its uncertainty.

## 7. Domain profile bindings
HL7 FHIR R4 Condition `verificationStatus` (unconfirmed, provisional, differential, confirmed, refuted) is an ordinal confidence scale for diagnoses in the clinical profile [S4, high]. Mapping is structural: the FHIR codes are not calibrated probabilities. [authoring judgment]

## 8. Physiological exemplar
A hypotensive trauma patient with a positive FAST and a transient response to blood: confidence in "ongoing intra-abdominal haemorrhage" is high, and on a probabilistic scale can be stated, for example about 0.9 from the FAST update alone [S1, moderate]. Confidence in the specific organ source stays lower until CT or operation, because FAST shows fluid, not its origin [S2, high].

## 9. Failure and pathophysiology
Confidence fails by miscalibration: clinicians' stated confidence and their accuracy are often poorly aligned, with overconfidence common in difficult cases [S3, moderate]. A second failure is unstated scale: "probable" means different probabilities to different readers. [authoring judgment]

## 10. Observables and measurement
Recorded as a value on a declared scale. Calibration is measured across cases by comparing stated confidence with the observed frequency of correct diagnoses (calibration plot, Brier score) [S5, high].

## 11. Temporal behaviour
Rises or falls with each incorporated result; in a trauma resuscitation it changes over minutes. A confidence value is valid only at its assignment time. [authoring judgment]

## 12. Clinical reasoning use
Question: how sure are we, on what scale, and is that enough to act or stop testing? The error from ignoring the class is acting on a conclusion with unknown support, or stopping the search because a diagnosis "feels" certain [S3, moderate].

## 13. Intervention and pharmacological evidence
Not warranted: confidence is an epistemic quality of a conclusion; no drug or procedure acts on it directly.

## 14. Non-biological realization
The confidence score an automated root-cause analysis tool attaches to each candidate cause of an outage, on a declared calibrated scale. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
conf(d) = P(d | E, M) under a probabilistic profile [S1, moderate]; otherwise conf(d) ∈ L, a declared ordered set of levels, with a declared mapping L → probability intervals if probabilistic comparison is needed. Calibration: E[1(d correct) | conf = c] ≈ c [S5, high].

## 16. Parameters and ranges
- probabilistic confidence range | conf_p | 0 to 1 | dimensionless | [S5, high]
- FHIR verification levels used as ordinal scale | conf_ord | unconfirmed, provisional, differential, confirmed, refuted | ordinal category | [S4, high]

## 17. Computational realization
A `Confidence` value object attached to a diagnosis with scale and model references. RT05 (semantic validator) compares it with acceptance and action thresholds only on compatible scales; RT06 records who assigned it. Calibration reports per profile are kept by RT03 so the scale can be audited. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0125 in its source basis; P006 judges the evidence, not the confidence in the conclusion.

## 19. Executable check
`validate_confidence(c)` requires a diagnosis reference, a value and a declared scale. It refuses a free-text confidence with no scale, refuses comparison of an ordinal level with a numeric threshold unless a declared mapping exists, and refuses a "confirmed" level when evidence sufficiency for the use is FALSE or UNKNOWN.

## 20. Falsifier
If confidence values on the declared scale showed no relation to the observed rate of correct diagnoses across a case series (a flat calibration curve), the scale would be shown to carry no information about support.

## 21. Competency questions
- How confident is this diagnosis, and on which scale?
- Is the confidence consistent with the evidence sufficiency for the intended use?
- How well calibrated has this scale been in this profile?

## 22. Axiom bindings
- A12 Uncertainty explicitness: low or unknown confidence is not collapsed into "normal" or "confirmed".
- A34 Semantic determinacy: the scale and value domain are declared so validation is deterministic.
- A39 Model-error allowance: calibration records where the inference model is inadequate.

## 23. Source register
- S1: Stengel D et al., 2018, Point-of-care ultrasonography for diagnosing thoracoabdominal injuries in patients with blunt trauma, Cochrane Database of Systematic Reviews 2018(12):CD012669, doi:10.1002/14651858.CD012669.pub2; 34 studies, 8635 participants of all ages, target condition any thoracoabdominal injury, pooled sensitivity 0.74 (95% CI 0.65 to 0.81) and specificity 0.96 (95% CI 0.94 to 0.98); children-only pooled sensitivity 0.62 and specificity 0.91; verified 2026-12-18.
- S2: American College of Surgeons Committee on Trauma, 2018, ATLS Advanced Trauma Life Support Student Course Manual, 10th edition, American College of Surgeons, Chicago, abdominal trauma chapter (chapter numbers and pages not verified); verified 2026-12-18.
- S3: Meyer AND, Payne VL, Meeks DW, Rao R and Singh H, 2013, Physicians' diagnostic accuracy, confidence, and resource requests: a vignette study, JAMA Internal Medicine 173(21):1952 to 1958.
- S4: HL7 International, FHIR Release 4 (4.0.1), 2019, Condition resource, verificationStatus value set.
- S5: Van Calster B et al., 2019, Calibration: the Achilles heel of predictive analytics, BMC Medicine 17:230.

## 24. Known gaps and limitations
Release parent Quality implies an inherent property; diagnostic confidence is assigned by a reasoner, so it behaves more like an information content entity. The release relation set has no "has confidence" relation; the Diagnosis record uses BCSOR:032 has uncertainty to reach this class, although the relation's range is Uncertainty.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
