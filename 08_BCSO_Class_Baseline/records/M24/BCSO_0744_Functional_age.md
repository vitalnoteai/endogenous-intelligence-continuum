---
id: BCSO:0744
label: Functional age
module: M24
parent: BCSO:0099
constraints: A12, A39, A45, A50
predicates: none
links:
  - BCSOR:102 BCSO:0724 | indicator of: functional age estimates how far the ageing process has gone
  - BCSOR:102 BCSO:0050 | indicator of: a functional age above chronological age signals reduced reserve capacity
  - BCSOR:101 BCSO:0191 | derived from: computed from biomarkers (methylation sites, blood chemistry, deficits, performance tests)
  - BCSOR:082 BCSO:0247 | the estimate is read against a reference population's age distribution
  - BCSOR:032 BCSO:0104 | each estimate carries prediction error (years) that must be reported
  - BCSOR:077 BCSO:0240 | quantity kind is time (years), comparable to chronological age
---
# BCSO:0744 Functional age

## 1. Identity
ID BCSO:0744, label Functional age, module M24 Biological Organization & Function, parent BCSO:0099 Indicator (RC-3.0 draft addition, Tier 3).
Definition: "An estimate of a system's ageing state from biomarkers of function or damage, compared with chronological age under a reference population."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a derived estimate. Parent Indicator BCSO:0099 fits. The underlying ageing state is the feature of interest; functional age is the indicator. [authoring judgment]

## 3. Scope and distinctions
Instances: an epigenetic clock age (Horvath, PhenoAge, GrimAge) from blood DNA methylation; a frailty index (proportion of deficits present); a vascular age from arterial stiffness; a model's degradation-based age.
- Ageing BCSO:0724: the process; this class estimates its state.
- Chronological age (no class): elapsed time since birth; the reference, not the indicator.
- Biomarker BCSO:0191: a single measured characteristic; functional age is derived from many and expressed on an age scale.
- Prognosis BCSO:0128 and Risk BCSO:0129: predictions of outcome; functional age is a state estimate that predicts outcome but is not itself a probability.

## 4. Necessary conditions
- Derived from biomarkers of function or damage, with a declared model.
- Expressed relative to chronological age in a declared reference population.
- An uncertainty or prediction error for the estimate.

## 5. Required attributes
- `estimate` (years) or index, `chronological_age`, `age_acceleration` (estimate minus expected), `model_ref` and version, `input_biomarkers[]`, `reference_population`, `prediction_error`, `tissue` (for epigenetic clocks), `time` of sampling.

## 6. Connections
- is_a BCSO:0099 Indicator (release parent).
- indicator of (BCSOR:102) BCSO:0724 Ageing: the state of the process.
- indicator of (BCSOR:102) BCSO:0050 Reserve capacity: frailty indices track loss of reserve.
- derived from (BCSOR:101) BCSO:0191 Biomarker.
- has reference interval (BCSOR:082) BCSO:0247 Reference interval: age-expected values in the reference population.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: time.

## 7. Domain profile bindings
Not warranted: epigenetic and frailty clocks have no standard terminology code; they are named by model and version, which belongs in a research profile rather than a clinical code system.

## 8. Physiological exemplar
Horvath's multi-tissue clock estimates age from methylation at 353 CpG sites with a median absolute error of about 3.6 years in test data [S1, moderate]. Second-generation clocks trained on mortality-linked phenotypes (PhenoAge, GrimAge) predict mortality and healthspan better than chronological age [S2, moderate] [S3, moderate]. Clinically, a frailty index counts deficits; it rises with age and predicts mortality and adverse outcomes [S4, high] [S5, high]. In the haemorrhage exemplar, an older frail patient tolerates a given blood loss worse, because reserve, not years, sets tolerance [authoring judgment].

## 9. Failure and pathophysiology
Failure is in reasoning: treating clock age as a validated target (lowering clock age is not shown to lower mortality), applying a clock outside its reference population or tissue, and reading small differences within the prediction error as real [S2, moderate] [authoring judgment]. Clocks trained on chronological age partly encode elapsed time rather than function [S3, moderate].

## 10. Observables and measurement
Inputs: DNA methylation arrays, routine blood chemistry, deficit counts from clinical assessment, gait speed and grip strength. Output: years, or an index from 0 to 1 for frailty indices [S4, high] [S5, high]. Report the model, version, tissue and error.

## 11. Temporal behaviour
Functional age changes over months to years; acute illness can shift some measures (frailty, blood-based clocks) transiently, so measurement during acute illness reflects state, not baseline [authoring judgment]. Repeated measures yield a pace of ageing.

## 12. Clinical reasoning use
Question: does this person's physiological reserve match their years? Frailty measures inform surgical risk, treatment intensity and goals of care [S5, high]. Ignoring the class leads to age-based rationing (or aggressive treatment) where function, not age, should decide. [authoring judgment]

## 13. Intervention and pharmacological evidence
No intervention has been shown to improve outcomes by lowering an epigenetic clock age; clock change is a surrogate under study [Evidence: expert consensus] [S2, low]. Frailty assessment is recommended to identify older people who may benefit from comprehensive geriatric assessment and tailored treatment intensity [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
A degradation-based age for a deployed model or component: drift, error rate and wear indicators expressed as equivalent age versus deployment time, used to schedule retraining or replacement. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Functional age A_f = f(b; θ) with biomarker vector b and model parameters θ fitted in a reference population; age acceleration Δ = A_f − E[A_f | chronological age a] (residual). Frailty index FI = (number of deficits present)/(number of deficits considered), FI ∈ [0, 1]. Prediction error is reported as median absolute error or root mean square error in years.

## 16. Parameters and ranges
- median absolute error of the Horvath multi-tissue clock in test data | MAE_Horvath | about 3.6 | years | [S1, moderate]
- CpG sites in the Horvath clock | n_CpG_Horvath | 353 | sites | [S1, moderate]
- frailty index range | FI | 0 to 1 | proportion of deficits | [S4, high]

## 17. Computational realization
A `FunctionalAgeEstimate` record `{model_ref, version, inputs, estimate, chronological_age, acceleration, error, reference_population, tissue, time}`. RT03 (ontology and profile resolver) checks that the reference population matches the subject; RT04 (type and unit checker) refuses comparison of clocks with different units or scales; RT05 (semantic validator) refuses an estimate with no error or model version. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Functional age; a frailty index may inform P005 ReserveAdequate as evidence, but no predicate defines it.

## 19. Executable check
`validate_functional_age(x)` refuses an estimate without model and version, refuses one with no prediction error, refuses comparison of two estimates from different models as if commensurable, and refuses an "accelerated ageing" claim within the model's error.

## 20. Falsifier
If functional age estimates did not predict mortality or functional outcomes better than chronological age in independent cohorts, the class would add nothing over age and its indicator links would fail.

## 21. Competency questions
- How does this subject's functional age compare with chronological age, and is the difference beyond error?
- Which model and reference population produced the estimate?
- Does the estimate indicate reduced reserve relevant to this decision?

## 22. Axiom bindings
- A12 Uncertainty explicitness: prediction error is reported.
- A39 Model-error allowance: clocks are models with known error and drift.
- A45 Reference contextuality: the estimate is relative to a reference population.
- A50 Transportability burden: use outside the training population or tissue requires justification.

## 23. Source register
- S1: Horvath S, 2013, DNA methylation age of human tissues and cell types, Genome Biology 14(10):R115.
- S2: Levine ME et al., 2018, An epigenetic biomarker of aging for lifespan and healthspan, Aging (Albany NY) 10(4):573 to 591.
- S3: Lu AT et al., 2019, DNA methylation GrimAge strongly predicts lifespan and healthspan, Aging (Albany NY) 11(2):303 to 327.
- S4: Mitnitski AB, Mogilner AJ and Rockwood K, 2001, Accumulation of deficits as a proxy measure of aging, ScientificWorldJournal 1:323 to 336.
- S5: Clegg A, Young J, Iliffe S, Rikkert MO and Rockwood K, 2013, Frailty in elderly people, Lancet 381(9868):752 to 762.

## 24. Known gaps and limitations
Release finding: the definition says "ageing state" but the parent Ageing BCSO:0724 is a process defined "in the absence of a specific disease", while frailty indices count disease deficits; functional age therefore indicates a state that mixes ageing and disease, which the Ageing definition excludes. The class conflates two kinds of estimate: age-scaled (clocks, years) and index-scaled (frailty, 0 to 1); a quantity-kind attribute separates them. Indicator of Reserve capacity BCSO:0050 stretches BCSOR:102, whose range lists states and variables rather than qualities. The Horvath figures are from memory of the abstract and graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0: coherent specification only.
