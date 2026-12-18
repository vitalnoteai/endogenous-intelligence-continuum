---
id: BCSO:0129
label: Risk
module: M08
parent: Information content entity
constraints: A02, A12, A31, A53
predicates: none
links:
  - BCSOR:069 BCSO:0232 | ends at: the horizon within which the adverse outcome is counted
  - BCSOR:032 BCSO:0104 | has uncertainty: the uncertainty of the risk estimate itself
  - BCSOR:094 BCSO:0276 | valid at scale: individual, cohort or population level
  - BCSOR:066 BCSO:0213 | has boundary condition: the population and context in which the estimate holds
  - BCSOR:031 BCSO:0109 | has provenance: the model, score or data source behind the estimate
---
# BCSO:0129 Risk

## 1. Identity
ID BCSO:0129, label Risk, module M08 Diagnostic Reasoning, RC-3.0 parent Information content entity.
RC-3.0 definition: "Probability of an adverse outcome within a stated horizon and context. A probability-weighted consequence measure is a declared form of risk and must say so."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: a quantified or structured statement about a possible future adverse outcome. It is not the hazard and not the outcome. Parent Information content entity fits. [authoring judgment]

## 3. Scope and distinctions
An instance names one adverse outcome, a horizon, a context and a probability: "probability of requiring massive transfusion in the next 24 hours is high (ABC score 3)"; "30-day mortality risk 0.12". A probability-weighted consequence measure (an expected-loss quantity) is also a risk, but only as a declared form: it must say that is what it holds, because it is a different quantity from the probability and the two do not combine.
- Prognosis BCSO:0128: a broader forecast over future states and outcomes; a risk is one part of it, for one adverse outcome.
- Hazard BCSO:0288: a disposition to produce harm. Risk is the probability of the harm occurring within a horizon, or, in the declared probability-weighted form, that probability combined with the consequence.
- Severity BCSO:0126: magnitude of current dysfunction.
- Recurrence risk BCSO:0163: the subclass for recurrence after recovery.
- Risk tolerance BCSO:0272: the decision authority's acceptable level of risk, not a property of the patient.

## 4. Necessary conditions
- A named adverse outcome.
- A stated horizon. A risk without a horizon cannot be compared or validated.
- A stated context or population.
- A probability of that outcome: a value in [0, 1], or ordinal bands whose probability meaning is declared.
- Where the value is a probability-weighted consequence measure instead, a declaration that it is that form, with the consequence scale. An undeclared expected-loss number reported as if it were a probability is not a valid instance.

## 5. Required attributes
- `subject_ref` or population, `outcome`, `horizon`, `form` (probability | probability-weighted consequence), `value` (probability, or ordinal band with definition), `consequence_magnitude` and its scale where the form is probability-weighted, `model_ref` with version, `inputs[]`, `population` and validity domain, `uncertainty`, `time`, `scale` (A53).

## 6. Connections
- is_a Information content entity (release parent, upper level).
- ends at (BCSOR:069) BCSO:0232 Outcome horizon.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- valid at scale (BCSOR:094) BCSO:0276 Scale: an individual's risk and a population's rate are different claims (A53).
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- has provenance (BCSOR:031) BCSO:0109 Provenance record.
- Incoming: Prognosis BCSO:0128 has it as a part; Recurrence risk BCSO:0163 is its subclass; records in M05 and M06 link to it.

## 7. Domain profile bindings
HL7 FHIR R4 RiskAssessment.prediction (outcome, probability or qualitativeRisk, when as period or range, rationale) is a close structural carrier in the clinical profile [S5, high]. In engineering safety profiles, ISO/IEC Guide 51 defines risk as the combination of the probability of occurrence of harm and the severity of that harm [S6, high]; a profile that follows Guide 51 is using the probability-weighted form and must declare it as such. [authoring judgment]

## 8. Physiological exemplar
In the trauma bay, the risk of needing massive transfusion is estimated early with the ABC score: one point each for penetrating mechanism, systolic pressure 90 mmHg or less, heart rate 120 beats/min or more, and positive FAST; a score of 2 or more was proposed to trigger massive transfusion protocol activation [S1, moderate]. The horizon is the initial resuscitation period, and the context is a level I trauma centre population. Shock index groups also stratify transfusion risk [S2, moderate].

## 9. Failure and pathophysiology
Risk estimates fail when used outside their population, when the horizon is unstated, or when an individual's risk is confused with a population rate (A53). A heart-rate criterion misses risk in patients whose tachycardia is blunted (elderly, beta-blocked) and can mislead near 30 percent loss, where heart rate may fall [S3, moderate]. Scores derived in one centre often lose accuracy elsewhere [S4, high].

## 10. Observables and measurement
Risk is estimated by a model or score and validated after the horizon by discrimination (area under the ROC curve), calibration and net benefit against observed outcomes [S4, high].

## 11. Temporal behaviour
A risk is issued at a time for a horizon and is updated as inputs change. Early trauma risk estimates are recomputed as FAST, response to blood and laboratory results arrive over minutes. [authoring judgment]

## 12. Clinical reasoning use
Question: how likely is this adverse outcome within this horizon, for this patient, and is that above our action threshold? The error from ignoring the class is waiting for overt decompensation before preparing blood, when an early risk estimate would have triggered the protocol [S1, moderate].

## 13. Intervention and pharmacological evidence
Risk stratification guides early activation of massive transfusion protocols and damage-control resuscitation; European guidance recommends using such scores together with clinical judgment [Evidence: guideline] [S7, high].

## 14. Non-biological realization
The probability that a storage array loses data within the next year given its age, disk model and rebuild time, optionally weighted by data value. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
R(o, H | x, ctx) = P(outcome o occurs in [t, t + H] | x_t, ctx, M). The declared probability-weighted form is R_c = Σ_o P(o) · c(o), with consequence c on a declared scale [S4, high] [S6, high]. R and R_c are different quantities in different units; a threshold set for one may not be applied to the other.

## 16. Parameters and ranges
- risk probability range | R | 0 to 1 | dimensionless | [S4, high]
- ABC score criteria count | ABC | 0 to 4 | points | [S1, moderate]
- ABC score threshold proposed for protocol activation | ABC_thr | 2 or more | points | [S1, moderate]
- ABC systolic pressure criterion | SBP_ABC | 90 or less | mmHg | [S1, moderate]
- ABC heart rate criterion | HR_ABC | 120 or more | beats/min | [S1, moderate]

## 17. Computational realization
A `Risk` object with outcome, horizon, value, model version and population. RT04 (type and unit checker) checks the inputs; RT03 holds the model and validity domain; RT05 compares the risk with decision thresholds on compatible scales; RT06 records it. A heart-rate-only risk channel is flagged as insufficient. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names BCSO:0129 in its source basis; risk reaches P007 and P016 only through profile thresholds.

## 19. Executable check
`validate_risk(r)` requires an outcome, a horizon, a value on a declared scale, a model and a population. It refuses a risk with no horizon, refuses a value outside [0, 1] or an ordinal band with no declared probability meaning where the form is probability, refuses a probability-weighted consequence value that does not declare that form and its consequence scale, refuses comparing a probability-weighted value with a threshold set on probabilities, refuses an individual risk derived by projecting a population rate without a declared model (A53), and refuses a missing risk input silently treated as normal (A12).

## 20. Falsifier
If patients scored as higher risk by the declared model did not experience the adverse outcome more often within the horizon, in the declared population (no discrimination), the risk estimate would carry no information.

## 21. Competency questions
- What is the probability of this adverse outcome within which horizon?
- Which model and inputs produced it, and is this patient inside its population?
- Is the risk above the action threshold?

## 22. Axiom bindings
- A02 State-time binding: risk is issued at a time for a horizon.
- A12 Uncertainty explicitness: unknown risk inputs are not treated as normal.
- A31 Boundary-condition obligation: the model's validity domain is declared.
- A53 Scale binding: individual and population risk are distinguished.

## 23. Source register
- S1: Nunez TC, Voskresensky IV, Dossett LA, Shinall R, Dutton WD and Cotton BA, 2009, Early prediction of massive transfusion in trauma: simple as ABC (assessment of blood consumption)?, Journal of Trauma 66(2):346 to 352, doi:10.1097/TA.0b013e3181961c35; verified 2026-12-18.
- S2: Mutschler M et al., 2013, The Shock Index revisited: a fast guide to transfusion requirement? A retrospective analysis on 21,853 patients derived from the TraumaRegister DGU, Critical Care 17(4):R172.
- S3: Schadt JC and Ludbrook J, 1991, Hemodynamic and neurohumoral responses to acute hypovolemia in conscious mammals, American Journal of Physiology 260(2 Pt 2).
- S4: Steyerberg EW, 2019, Clinical Prediction Models: A Practical Approach to Development, Validation, and Updating, 2nd edition, Springer (Statistics for Biology and Health), doi:10.1007/978-3-030-16399-0 (chapter/page not verified); verified 2026-12-18.
- S5: HL7 International, FHIR Release 4 (4.0.1), 2019, RiskAssessment resource.
- S6: ISO/IEC Guide 51:2014, 3rd edition, Safety aspects: Guidelines for their inclusion in standards, ISO and IEC; risk defined in clause 3.9 as the combination of the probability of occurrence of harm and the severity of that harm; verified 2026-12-18.
- S7: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.

## 24. Known gaps and limitations
RC-3.0 C037 removed "structured likelihood" from the definition, which ends the clash with Likelihood BCSO:0121 in the statistical sense, and now requires a probability-weighted consequence measure to declare itself, so the two quantities can no longer share one class silently. The release does not give the declaration a form or a place in the table, so the `form` attribute here is this record's proposal and may not match what other profiles do. Using BCSOR:069 ends at for the horizon is the nearest available relation.
Source check 2026-12-18: S1 (Nunez 2009) page range corrected from 346 to 350 to 346 to 352 and DOI added; the cited ABC score content matched the abstract.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
