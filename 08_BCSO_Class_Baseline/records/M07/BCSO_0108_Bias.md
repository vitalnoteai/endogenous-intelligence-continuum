---
id: BCSO:0108
label: Bias
module: M07
parent: Quality
constraints: A15, A48
predicates: none
links:
  - BCSOR:027 BCSO:0248 | moderated by: calibration drift changes the size of measurement bias
  - BCSOR:026 BCSO:0258 | mediated by: selection bias arises through a selection mechanism
  - BCSOR:026 BCSO:0254 | mediated by: confounding bias arises through a confounder of exposure and outcome
---
# BCSO:0108 Bias

## 1. Identity
ID BCSO:0108, label Bias, module M07 Observation & Evidence, RC-3.0 parent Quality.
RC-3.0 definition: "Systematic deviation in observation, sampling, model, or inference that can distort estimates or decisions."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A quality of an observation channel, sample, model or inference procedure. Parent fits. [authoring judgment]

## 3. Scope and distinctions
An instance names where the deviation sits, its direction and, where known, its size: "finger pulse oximetry overestimates arterial saturation in patients with darker skin"; "oscillometric cuff under-reads systolic pressure relative to arterial line in low-flow states".
- Noise BCSO:0107: random variation that averaging reduces; bias does not average away [S1, high].
- Uncertainty BCSO:0104: incomplete confidence; a known bias should be corrected, an unknown bias widens uncertainty.
- Confounder BCSO:0254 and Selection mechanism BCSO:0258: causal structures that produce bias in an estimate.
- Evidence quality BCSO:0102: bias is one of its dimensions.
- Data-generating process BCSO:0112: the process whose selection and measurement steps produce bias.

## 4. Necessary conditions
- A declared estimate, observation or decision that can be distorted.
- A deviation that is systematic: its expected value is not zero.
- A locus: observation, sampling, model or inference.

## 5. Required attributes
- `locus` (observation, sampling, model, inference), `target_estimate`, `direction`, `magnitude` with unit or `unknown`, `mechanism` (calibration, selection, confounding, information, algorithmic), `population` or regime where it applies (A45), `causal_question` where relevant (A48), `correction` (applied, not applied, not possible).

## 6. Connections
- is_a Quality (release parent, upper level).
- moderated by (BCSOR:027) BCSO:0248 Calibration state: a transducer zeroed at the wrong height reads systematically high or low.
- mediated by (BCSOR:026) BCSO:0258 Selection mechanism: trauma registries that include only patients who reached hospital alive under-represent the most severe haemorrhage.
- mediated by (BCSOR:026) BCSO:0254 Confounder: sicker patients receive more transfusion and die more often, so a naive association overstates harm from transfusion.
- Incoming: Evidence quality BCSO:0102 is moderated by it; Data-generating process BCSO:0112 contributes to it.

## 7. Domain profile bindings
Not warranted: bias types are named in methodological catalogues, but no clinical terminology codes them as a value set suited to this class.

## 8. Physiological exemplar
Occult hypoxaemia, arterial saturation below 88 percent with SpO2 92 to 96 percent, occurred in about 11.7 percent of paired readings in Black patients against 3.6 percent in White patients [S2, moderate]. An arterial pressure transducer levelled below the phlebostatic axis reads falsely high by about 0.74 mmHg for each centimetre of height difference (the hydrostatic column) [S3, moderate].

## 9. Failure and pathophysiology
Bias fails reasoning silently: repeated measurements agree with each other and so look trustworthy. Survivor bias in trauma studies (patients who die before randomisation are excluded) can distort transfusion effect estimates [S4, moderate]. Confounding by indication makes treated patients look worse; selection on a collider creates spurious associations [S4, moderate] [S5, high].

## 10. Observables and measurement
Measurement bias is estimated as the mean difference from a reference method (Bland and Altman) [S1, high]. Selection and confounding bias are not observable from the data alone; they are assessed from the causal structure and sensitivity analysis [S5, high].

## 11. Temporal behaviour
Calibration bias drifts with time since zeroing or calibration; selection bias is fixed by the sampling design; algorithmic bias persists until the model is retrained or recalibrated. [authoring judgment]

## 12. Clinical reasoning use
Question: is this estimate systematically off, in which direction, and for whom? The error from ignoring the class is trusting a consistent but wrong measurement, or reading an association as a causal effect. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: bias lies in observation and inference; correcting it is calibration or study design, not a drug or patient treatment.

## 14. Non-biological realization
A fraud-detection model trained only on transactions that were investigated, so it learns the investigators' selection rather than fraud. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
Bias(θ̂) = E[θ̂] − θ. For measurement, y = x + b + v with constant or state-dependent b and zero-mean v. Selection bias arises when conditioning on S changes E[Y | X, S] relative to E[Y | X] [S5, high].

## 16. Parameters and ranges
- validated cuff device maximum mean difference from reference | b_max | 5 or less | mmHg | [S6, moderate]
- hydrostatic offset per centimetre of transducer height error | b_hydro | about 0.74 | mmHg per cm | [S3, moderate]
- occult hypoxaemia definition, arterial saturation | SaO2_occ | below 88 | percent | [S2, moderate]

## 17. Computational realization
A `Bias` annotation on sensor channels, models and estimates, held in RT06 (event-sourced state store). RT05 (semantic validator) applies a declared correction where one is validated, otherwise widens uncertainty; it refuses causal readings of associational estimates without a causal model (A15, A48). RT03 (ontology and profile resolver) supplies population-specific bias where known. [authoring judgment]

## 18. Predicate roles
No release predicate names Bias. P006 EvidenceSufficient includes bias within its quality and uncertainty policy, and P018 MechanismMatched rejects proxy improvement whose apparent effect may be biased; the class is an indirect input. [authoring judgment]

## 19. Executable check
`check_bias(estimate, profile)` refuses to report a causal effect from an observational association with no declared causal model, refuses to apply a bias correction outside the population that validated it, and refuses to treat repeat agreement among readings from one device as evidence of absence of bias.

## 20. Falsifier
If a declared measurement bias disappeared on comparison with a reference method in the declared population (mean difference indistinguishable from zero), the bias claim is wrong for that population.

## 21. Competency questions
- Where in the data-generating process could systematic deviation enter?
- In which direction does the bias push the estimate, and for which patients?
- Is a correction validated for this population, or should uncertainty widen instead?

## 22. Axiom bindings
- A15 Association non-equivalence: biased associations are not causal effects.
- A48 Causal role contextuality: confounder and collider roles that create bias are relative to a declared causal question.

## 23. Source register
- S1: Bland JM and Altman DG, 1986, Statistical methods for assessing agreement between two methods of clinical measurement, Lancet 327(8476):307 to 310.
- S2: Sjoding MW, Dickson RP, Iwashyna TJ, Gay SE and Valley TS, 2020, Racial bias in pulse oximetry measurement, New England Journal of Medicine 383(25):2477 to 2478.
- S3: Saugel B, Kouz K, Meidert AS, Schulte-Uentrop L and Romagnoli S, 2020, How to measure blood pressure using an arterial catheter: a systematic 5-step approach, Critical Care 24:172.
- S4: Hernán MA and Robins JM, Causal Inference: What If, Chapman and Hall/CRC, 2020, chapters 7 and 8.
- S5: Hernán MA, Hernández-Díaz S and Robins JM, 2004, A structural approach to selection bias, Epidemiology 15(5):615 to 625.
- S6: Stergiou GS et al., 2018, A universal standard for the validation of blood pressure measuring devices: AAMI/ESH/ISO collaboration statement, Hypertension 71(3):368 to 374.

## 24. Known gaps and limitations
The survivor-bias example in trauma transfusion research is supported in general by S4 but a trauma-specific source should be added. The hydrostatic figure follows from 1 cmH2O ≈ 0.74 mmHg and should be checked against S3. The release relation set has no relation from bias to the estimate it distorts; that bearer is an attribute.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
