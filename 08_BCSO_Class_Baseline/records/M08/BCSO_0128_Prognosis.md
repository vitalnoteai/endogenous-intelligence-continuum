---
id: BCSO:0128
label: Prognosis
module: M08
parent: Information content entity
constraints: A02, A12, A31, A39, A53
predicates: none
links:
  - BCSOR:001 BCSO:0129 | has part: the risks of specific adverse outcomes within the forecast
  - BCSOR:069 BCSO:0232 | ends at: the outcome horizon over which the prediction is made
  - BCSOR:032 BCSO:0104 | has uncertainty: the spread of the predicted distribution and the model's own uncertainty
  - BCSOR:066 BCSO:0213 | has boundary condition: the population, setting and intervention assumptions under which it holds
  - BCSOR:031 BCSO:0109 | has provenance: the model, version and inputs that produced it
---
# BCSO:0128 Prognosis

## 1. Identity
ID BCSO:0128, label Prognosis, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "Prediction or distribution over future states/outcomes conditional on current state, mechanism, context, and intervention assumptions. The prognosis declares whether it is under usual care or under a stated intervention; only the latter is a counterfactual prediction."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a conditional forecast. It is not the future outcome, and it is not the risk of one outcome alone; it can contain several. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance is a forecast for a subject at a time, over named outcomes and a horizon, under stated assumptions: "probability of survival to discharge 0.78 by TRISS, assuming standard trauma care"; "if haemorrhage control is achieved within the hour, expected return of normal lactate within 24 hours".
- Risk BCSO:0129: probability of a specific adverse outcome within a horizon. A prognosis is the broader distribution over future states and outcomes, of which risks are parts.
- Expected response BCSO:0147: the predicted effect of a specific intervention. A prognosis states outcome over a horizon under a declared care basis: either under usual care, where the forecast is conditional on the treatment such patients ordinarily receive, or under a stated intervention, where it is a counterfactual prediction and carries the causal obligations that go with one.
- Stage BCSO:0127 and Severity BCSO:0126: present-state descriptions that inform a prognosis.
- Recurrence risk BCSO:0163: a specialized risk after recovery.

## 4. Necessary conditions
- A forecast over future states or outcomes, with a horizon.
- Conditioning on current state, mechanism or context. A population average with no conditioning is a base rate, not a prognosis for this subject.
- A declared care basis: usual care, or a stated intervention. Remove it and the prognosis is uninterpretable, because prognosis under treatment and without it differ. A prognosis declared under a stated intervention is a counterfactual prediction and requires a model that supports that reading; a usual-care prognosis makes no causal claim about what treatment would do.

## 5. Required attributes
- `subject_ref`, `outcomes[]`, `horizon`, `distribution` or point estimates with uncertainty, `conditioning_inputs[]`, `care_basis` (usual care | stated intervention), `intervention_assumptions[]` where the basis is a stated intervention, `model_ref` with version, `population` and validity domain, `time`, `scale` (A53).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- has part (BCSOR:001) BCSO:0129 Risk: the risk of each adverse outcome.
- ends at (BCSOR:069) BCSO:0232 Outcome horizon.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: population, setting, intervention assumptions.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- Incoming: Diagnosis BCSO:0124 and Stage BCSO:0127 have prognosis; records in M05 and M06 link to it.

## 7. Domain profile bindings
HL7 FHIR R4 ClinicalImpression.prognosisCodeableConcept and prognosisReference, and RiskAssessment for quantified outcome predictions, carry a prognosis in the clinical profile [S6, high]. Mapping is structural: FHIR does not require the intervention assumptions this class requires. [authoring judgment]

## 8. Physiological exemplar
TRISS estimates probability of survival after trauma from the Revised Trauma Score (Glasgow Coma Scale, systolic pressure, respiratory rate), the Injury Severity Score, age and mechanism, using logistic coefficients fitted in a reference population [S1, high]. For a bleeding patient, the prognosis also depends on time to haemorrhage control and on the treatment given; tranexamic acid given within 3 hours reduced death from bleeding, whereas given after 3 hours it appeared to increase it [S2, high].

## 9. Failure and pathophysiology
Prognoses fail by miscalibration in a new population, by ignoring intervention (self-fulfilling prognosis when a poor forecast leads to withdrawal of care), and by stale inputs. Prediction models commonly lose calibration when transported across settings or time [S3, high]. In haemorrhage, a prognosis based on early blood pressure is falsely reassuring while compensation holds pressure. [authoring judgment]

## 10. Observables and measurement
A prognosis is evaluated after the horizon: discrimination (area under the ROC curve), calibration (calibration slope and intercept, calibration plot) and overall accuracy (Brier score) against observed outcomes [S3, high] [S4, high].

## 11. Temporal behaviour
Every prognosis has a horizon (24 hours, 30 days, hospital discharge) and an issue time; it should be reissued when the state or the intervention plan changes [S4, high]. Early trauma prognoses change quickly over the first hours as response to resuscitation becomes known. [authoring judgment]

## 12. Clinical reasoning use
Question: what is likely to happen to this patient over the stated horizon, under which treatment assumptions? The error from ignoring the class is quoting a single number without its horizon, population or assumptions, or treating it as fixed when the plan changes [S4, high].

## 13. Intervention and pharmacological evidence
Prognosis is conditional on treatment: in CRASH-2, tranexamic acid within 1 hour of injury reduced death due to bleeding (relative risk about 0.68), between 1 and 3 hours also reduced it (about 0.79), and after 3 hours increased it (about 1.44) [Evidence: RCT] [S2, high].

## 14. Non-biological realization
A remaining-useful-life forecast for a jet engine from vibration and temperature data, conditional on the maintenance plan and stated operating profile. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Under usual care, Prog(s, t) = P(Y_{t+H} | X_t, m, ctx), a distribution over future outcomes Y at horizon H conditional on current state X_t, mechanism m and context ctx, with the care actually given in the development population left inside the conditioning. Under a stated intervention the prognosis is the counterfactual form Prog(s, t, π) = P(Y_{t+H} | X_t, m, ctx, do(π)) for intervention policy π, which requires the identification conditions for do(·) to hold [S5, high]. The two are different quantities and a model fitted for the first does not license the second. For TRISS, P_s = 1 / (1 + e^(−b)), with b = b_0 + b_1·RTS + b_2·ISS + b_3·AgeIndex [S1, high].

## 16. Parameters and ranges
- TRISS probability of survival range | P_s | 0 to 1 | dimensionless | [S1, high]
- CRASH-2 relative risk of bleeding death, tranexamic acid within 1 h | RR_TXA_1h | about 0.68 | dimensionless | [S2, high]
- CRASH-2 relative risk of bleeding death, tranexamic acid after 3 h | RR_TXA_3h | about 1.44 | dimensionless | [S2, high]

## 17. Computational realization
A `Prognosis` object with outcomes, horizon, distribution, conditioning inputs, intervention assumptions and model version. RT07 inference adapters and RT04 (type and unit checker) supply checked inputs; RT03 (ontology and profile resolver) holds the model and its validity domain; RT05 refuses to issue a prognosis outside that domain without a declared model-inadequacy flag (A39); RT06 records it. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0128 in its source basis, and no predicate takes a prognosis as an argument.

## 19. Executable check
`validate_prognosis(p)` requires outcomes, a horizon, a model with version, conditioning inputs and declared intervention assumptions. It refuses a prognosis without a horizon, refuses one with no declared care basis, refuses a care basis of stated intervention where the model is not declared as supporting a do(·) reading, and refuses issuing a model's prognosis for a patient outside its declared population unless the out-of-domain flag is set.

## 20. Falsifier
If prognoses from the declared model were poorly calibrated against observed outcomes at the stated horizon in the declared population (for example, predicted survival 0.9 with observed survival 0.6), the prognosis would be wrong for that population.

## 21. Competency questions
- What outcomes are expected over which horizon, under which treatment assumptions?
- How certain is the forecast, and which model and inputs produced it?
- How would the forecast change under a different intervention plan?

## 22. Axiom bindings
- A02 State-time binding: a prognosis is issued at a time for a horizon.
- A12 Uncertainty explicitness: forecast uncertainty is explicit.
- A31 Boundary-condition obligation: the model's validity population and assumptions are declared.
- A39 Model-error allowance: out-of-distribution use is flagged.
- A53 Scale binding: individual-level and population-level forecasts are not interchanged.

## 23. Source register
- S1: Boyd CR, Tolson MA and Copes WS, 1987, Evaluating trauma care: the TRISS method, Journal of Trauma 27(4):370 to 378.
- S2: CRASH-2 collaborators, 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771):1096 to 1101.
- S3: Van Calster B et al., 2019, Calibration: the Achilles heel of predictive analytics, BMC Medicine 17:230.
- S4: Steyerberg EW, 2019, Clinical Prediction Models: A Practical Approach to Development, Validation, and Updating, 2nd edition, Springer (Statistics for Biology and Health), doi:10.1007/978-3-030-16399-0 (chapter/page not verified); verified 2026-12-18.
- S5: Hernán MA and Robins JM, 2020, Causal Inference: What If, Chapman and Hall/CRC, Boca Raton (authors' recommended citation; chapter/page not verified); verified 2026-12-18.
- S6: HL7 International, FHIR Release 4 (4.0.1), 2019, ClinicalImpression and RiskAssessment resources.

## 24. Known gaps and limitations
RC-3.0 C045 added the care-basis declaration, so the distinction between a usual-care forecast and a counterfactual one is now made in the release rather than left to the profile; the record states both forms in field 15. What remains is that the release does not say what a model must show to be declared as supporting the stated-intervention reading, so the sufficiency of a model's causal claim is still a profile judgment. Using BCSOR:069 ends at to reach the outcome horizon is the nearest available relation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
