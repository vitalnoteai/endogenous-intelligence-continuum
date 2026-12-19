---
id: BCSO:0601
label: Kinetic covariate
module: M21
parent: BCSO:0251
constraints: A45, A43, A39, A12
predicates: none
links:
  - BCSOR:103 BCSO:0603 | is about: a kinetic covariate is about a kinetic parameter, whose between-subject variability it partly explains
  - BCSOR:102 BCSO:0016 | indicator of: renal function and body size stand in for eliminating-organ capacity and distribution space, which are system state features
  - BCSOR:025 BCSO:0401 | contributes to: covariate values are the inputs from which a dose adjustment is computed
  - BCSOR:079 BCSO:0242 | a covariate value carries a unit (kg for weight, mL/min for creatinine clearance)
  - BCSOR:032 BCSO:0104 | a covariate relation carries uncertainty: the explained fraction of variability is estimated, not exact
---
# BCSO:0601 Kinetic covariate

## 1. Identity
ID BCSO:0601, label Kinetic covariate, module M21 Pharmacokinetics & Exposure, release parent BCSO:0251 Causal variable (RC-3.0 Tier 2 addition).
Release definition (RC-3.0 draft): "Measurable individual characteristic that explains part of between-subject variability in a kinetic parameter."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A variable: a measurable individual characteristic used as a predictor in a disposition model. Parent Causal variable (BCSO:0251) fits when the covariate is a node in a declared model; a purely empirical covariate is predictive rather than causal, and the record keeps that distinction in field 3. [authoring judgment]

## 3. Scope and distinctions
An instance is one characteristic, declared for one kinetic parameter, in one model: body weight on clearance and volume; creatinine clearance on renal partial clearance; CYP2D6 phenotype on metoprolol clearance; serum albumin on unbound fraction.
- Kinetic parameter BCSO:0603: the quantity explained, not the explanator. Test: which side of the regression is it on?
- Pathway capacity phenotype BCSO:0604: a child of this class, restricted to categorical pathway capacity.
- Unbound fraction BCSO:0611: itself a kinetic parameter; albumin concentration is its covariate.
- Confounder BCSO:0254: a covariate here predicts a parameter; it need not confound any treatment-outcome relation.
- Between-subject variability BCSO:0614 (Tier 3): the residual after covariates are included.
- A characteristic that is not measurable before dosing (observed concentration) is not a covariate but an observation.

## 4. Necessary conditions
- Measurable in the individual, in principle before or independently of the dose being chosen.
- Associated with a declared kinetic parameter in a declared model and population; the association must be estimated, not assumed.
- Explains a non-trivial share of the parameter's between-subject variability in that model; otherwise it is a candidate, not a covariate.

## 5. Required attributes
- `covariate_name`, `value`, `unit` or `category_set`, `parameter_ref`, `model_ref`, `population_ref`, `functional_form` (linear, power, categorical shift), `variability_explained`, `time` (A02 for time-varying covariates such as renal function).

## 6. Connections
- is_a BCSO:0251 Causal variable (parent).
- is about (BCSOR:103) BCSO:0603 Kinetic parameter: the parameter whose variability it explains.
- indicator of (BCSOR:102) BCSO:0016 System state: weight and renal function stand in for distribution space and eliminating-organ capacity.
- contributes to (BCSOR:025) BCSO:0401 Dose adjustment: covariate-based dosing reads these values.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: kg, mL/min, g/L.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the covariate relation is an estimate with a confidence interval.
- Incoming: BCSO:0604 Pathway capacity phenotype is a kind of kinetic covariate.
- Wanted: BCSO:0623 Population kinetic model and BCSO:0614 Between-subject variability (both Tier 3).

## 7. Domain profile bindings
In a CDISC SDTM profile, covariates used in a population analysis are carried as subject-level findings (demographics DM for weight and age, laboratory LB for creatinine and albumin, pharmacogenomics PF for genotype), not as PK parameter records [S5, low].

## 8. Physiological exemplar
Two covariates dominate practical dosing. Body weight: infused vasoactive agents such as noradrenaline are ordered in microgram per kg per minute, so weight scales the delivered rate directly [S4, moderate]; theory-based scaling uses an allometric exponent near 0.75 for clearance and 1 for volume [S3, moderate]. Renal function: creatinine clearance, estimated from age, weight, sex and serum creatinine, is the standard covariate for renally cleared agents, and labels state dose changes by its bands [S2, high] [S1, high].

## 9. Failure and pathophysiology
Covariate reasoning fails in three ways. The covariate is measured badly: serum creatinine lags acute changes in filtration, so an estimated creatinine clearance overstates renal function in early acute kidney injury [S1, moderate]. The covariate relation is transported outside its population: a weight relation fitted in adults misstates clearance in neonates without a maturation term [S3, moderate]. The covariate is time-varying but treated as fixed: in critical illness renal function, albumin and body water change over hours to days, so a value taken at admission misdirects later doses [S1, moderate].

## 10. Observables and measurement
Each covariate has its own procedure and unit: weight in kg on a scale; serum creatinine in micromol/L or mg/dL converted to an estimated clearance in mL/min by a declared equation [S2, high]; albumin in g/L; genotype or phenotype by assay. The quantity used in the model and the quantity measured must be the same object: an estimated clearance is not a measured one (A03) [authoring judgment].

## 11. Temporal behaviour
Covariates split by time scale: fixed for life (genotype), slowly varying (weight, age), and fast (renal function, albumin, body water in resuscitation). A fast covariate must be time indexed, and the parameter it predicts changes with it on the same time scale. [authoring judgment]

## 12. Clinical reasoning use
Question: what is different about this patient that should change the dose before any concentration is measured? Ignoring covariates produces systematic over- or under-exposure in the patients furthest from the population mean (small or large body size, impaired or augmented clearance), which is exactly where harm concentrates. [authoring judgment] In the shock exemplar, weight sets the pressor infusion rate and renal function sets the dose of renally cleared co-medication; neither is a reason to delay titration to the haemodynamic target [S4, moderate].

## 13. Intervention and pharmacological evidence
Dose adjustment by estimated renal function is standard labelling and prescribing practice [Evidence: guideline] [S1, high] [S2, high]. Covariate-based (population PK) dose selection is a recognised regulatory approach to extrapolating doses to subgroups [Evidence: guideline] [S5, low]. Allometric scaling of clearance by weight is supported by mechanistic and observational work rather than by trials of the scaling itself [Evidence: mechanistic] [S3, moderate].

## 14. Non-biological realization
An instance attribute that predicts how fast that instance is processed: payload size, tenant tier or hardware class entering a service's latency model. As with kinetic covariates, the attribute is known before the work is scheduled and explains part, never all, of the spread. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A covariate enters a parameter model as a function of the individual's value: power form P_i = P_pop·(x_i/x_ref)^theta, linear form P_i = P_pop·(1 + theta·(x_i - x_ref)), or categorical shift P_i = P_pop·theta_k for category k. With between-subject random effect eta_i, P_i = P_pop·f(x_i; theta)·exp(eta_i). The covariate's worth is the reduction in the variance of eta when it is included.

## 16. Parameters and ranges
- allometric exponent for clearance on body weight | theta_WT_CL | 0.75 | dimensionless | [S3, moderate]
- allometric exponent for volume on body weight | theta_WT_V | 1 | dimensionless | [S3, moderate]
- normal adult creatinine clearance | CrCl | about 90 to 130 | mL/min | [S1, moderate]
- covariate effect on a parameter | theta_cov | model- and covariate-specific | dimensionless | [S1, high]
- reference body weight used for scaling | WT_ref | 70 | kg | [S3, moderate]

## 17. Computational realization
A `Covariate{name, value, unit, time, source}` attached to a patient record, plus a `CovariateModel{parameter_ref, form, theta, population_ref}` attached to a kinetic model. RT04 (type and unit checker) refuses a covariate whose unit does not match the model's declared unit (A43); RT05 (semantic validator) refuses a covariate value outside the range the model was fitted over and flags a stale fast covariate (A12, A45); RT07 (reasoning engine) computes the individual parameter and the resulting regimen. [authoring judgment]

## 18. Predicate roles
No release predicate names this class. Covariate-adjusted parameters feed the exposure prediction that P017 ReassessmentRequired and P018 MechanismMatched rely on when deciding whether nonresponse reflects too little exposure rather than a wrong mechanism. [authoring judgment]

## 19. Executable check
`apply_covariate(parameter, covariate, model)` returns an individual parameter value. It refuses a covariate not declared in the model, refuses a unit mismatch, refuses a value outside the declared covariate range, refuses a time-varying covariate with no time index, and refuses to apply a covariate relation to a population it was not estimated in unless a transport assumption is declared.

## 20. Falsifier
If, in an adequately powered population analysis of a renally cleared agent, stratifying by estimated creatinine clearance left the between-subject variance of clearance unchanged, creatinine clearance would not be a kinetic covariate for that agent, and this record's central example would be wrong.

## 21. Competency questions
- Which measurable features of this patient change the predicted clearance or volume, and by how much?
- Is this covariate value current enough to use for the next dose?
- How much of the between-subject variability remains unexplained after covariates, and does that residual justify measuring concentrations?

## 22. Axiom bindings
- A45 Reference contextuality: a covariate relation names the population, method and regime it was estimated in.
- A43 Unit compatibility: covariate units must match the model's (kg versus lb, mL/min versus mL/min/1.73 m2).
- A39 Model-error allowance: covariate relations are out of distribution in critical illness and at the extremes of size and age.
- A12 Uncertainty explicitness: a missing or stale covariate is not silently treated as the population median.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: Cockcroft DW and Gault MH, 1976, Prediction of creatinine clearance from serum creatinine, Nephron 16(1):31 to 41.
- S3: Anderson BJ and Holford NHG, 2008, Mechanism-based concepts of size and maturity in pharmacokinetics, Annual Review of Pharmacology and Toxicology 48:303 to 332.
- S4: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, dosage and administration.
- S5: CDISC SDTM Implementation Guide and FDA population pharmacokinetics guidance for industry (versions and sections to confirm).

## 24. Known gaps and limitations
Release finding: the parent Causal variable (BCSO:0251) asserts more than the definition does. A kinetic covariate is often chosen for prediction, and a predictive covariate (serum creatinine for clearance) need not be a node in any causal model of disposition; a parent of State variable (BCSO:0017) with an optional causal role would be more honest, and the record carries the distinction in field 3 instead. Release finding: the relation set has no "explains variability in" or "predicts" relation, so the central tie to Kinetic parameter is made with BCSOR:103 is about, which understates it; BCSOR:027 moderated by reads the wrong way round from the covariate's side. Wanted links: BCSOR:101 BCSO:0623 Population kinetic model and BCSOR:113 BCSO:0614 Between-subject variability, both Tier 3. The explained-variability figures that would make field 16 fully numeric are agent- and model-specific, so no invented value is given.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
