---
id: BCSO:0614
label: Between-subject variability
module: M21
parent: BCSO:0603
constraints: A12, A45, A54
predicates: none
links:
  - BCSOR:103 BCSO:0577 | is about: the variability most used for dosing decisions is that of clearance
  - BCSOR:101 BCSO:0623 | derived from: estimated as the variance of the individual random effects in a population kinetic model
  - BCSOR:101 BCSO:0601 | derived from: defined as what remains after the measured covariates have explained their share
  - BCSOR:025 BCSO:0599 | contributes to: large unexplained variability is the reason to measure exposure rather than rely on the typical value
  - BCSOR:025 BCSO:0422 | contributes to: Bayesian individualization shrinks an individual's estimate from the population value in proportion to this variance
---
# BCSO:0614 Between-subject variability

## 1. Identity
ID BCSO:0614, label Between-subject variability, module M21 Pharmacokinetics & Exposure, parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 3 addition).
Definition: "Variation in a kinetic parameter across individuals of a population, not explained by measured covariates."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A population-level statistical parameter (a variance, often reported as CV percent) of a kinetic model, an information content entity. Parent Kinetic parameter fits as "a parameter of the population model", though it is a second-order parameter (a parameter about a parameter). [authoring judgment]

## 3. Scope and distinctions
An instance is the unexplained variance of one parameter in one population and model: omega squared on clearance for an agent in critically ill adults.
- Within-subject variability BCSO:0629: variation in one person across occasions. Test: replicate occasions in the same subject.
- Kinetic covariate BCSO:0601: the explained part. Adding a good covariate lowers this variance.
- Residual error: assay and model misspecification error on each observation, not a parameter difference between people.
- Uncertainty BCSO:0104: incomplete knowledge of a value; between-subject variability is real dispersion and does not shrink with more data, while the uncertainty of its estimate does. [authoring judgment]

## 4. Necessary conditions
- A population of individuals and one kinetic parameter.
- A declared covariate model, since the quantity is defined as residual to it.
- An estimate separated from within-subject and residual variation.

## 5. Required attributes
- `parameter_ref`, `population_ref`, `model_ref`, `covariates_included`, `distribution` (usually log-normal), `omega2` or `CV_percent`, `estimate_uncertainty` (standard error or CI), `shrinkage`.

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- is about (BCSOR:103) BCSO:0577 Clearance.
- derived from (BCSOR:101) BCSO:0623 Population kinetic model and (BCSOR:101) BCSO:0601 Kinetic covariate.
- contributes to (BCSOR:025) BCSO:0599 Exposure monitoring and (BCSOR:025) BCSO:0422 Model-informed dose individualization.

## 7. Domain profile bindings
Not warranted: between-subject variability is a model statistic with no clean code in clinical or PK parameter terminologies.

## 8. Physiological exemplar
Critically ill patients show wide between-patient variation in antibiotic clearance and volume, driven partly by unmeasured changes in renal function, fluid status and binding, which is why standard doses miss targets in many patients [S2, moderate]. Noradrenaline requirements in septic shock differ widely between patients; part is kinetic and part dynamic, and titration to MAP absorbs both [S3, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Ignoring it treats the typical value as the patient's value. Overestimating it (a model with poor covariates) argues for monitoring that better covariates would make unnecessary; underestimating it (high shrinkage, sparse data) gives false confidence in model-based doses [S1, moderate] [authoring judgment].

## 10. Observables and measurement
Estimated, not observed: from population mixed-effects fits to concentration data, reported as omega squared or approximate CV percent with a standard error; eta-shrinkage above about 20 to 30 percent signals that individual estimates are poorly informed [S1, moderate].

## 11. Temporal behaviour
A population property, fixed for a given model and population. In critical illness some apparent between-subject variability is time-varying state that a time-varying covariate could capture. [authoring judgment]

## 12. Clinical reasoning use
Question: how far could this patient's exposure be from the population prediction before any level is measured? Large variability sets the need for individualization and drug monitoring [S1, moderate] [S2, moderate].

## 13. Intervention and pharmacological evidence
Therapeutic drug monitoring and model-informed dosing are recommended for agents with large unexplained variability and narrow targets, as in vancomycin AUC-guided dosing [Evidence: guideline] [S4, high].

## 14. Non-biological realization
Variation of a processing parameter (latency, throughput) across deployed instances of one service after hardware class and load are accounted for. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
P_i = TV(P)·f(covariates_i)·exp(eta_i), eta_i ~ N(0, omega²). Approximate CV percent = 100·sqrt(exp(omega²) − 1), close to 100·omega for small omega. Covariate value is measured by the fall in omega². [S1, moderate]

## 16. Parameters and ranges
- between-subject variance of log clearance | omega2_CL | agent-, population- and model-specific | dimensionless | [S1, moderate]
- approximate CV from log-normal variance | CV_BSV | 100·sqrt(exp(omega2) − 1) | percent | [S1, moderate]
- eta-shrinkage above which individual estimates are unreliable | shrink_eta | about 20 to 30 | percent | [S1, low]

## 17. Computational realization
A `VariabilityParameter{kind=between_subject, parameter_ref, distribution, omega2, se, shrinkage, model_ref}`. RT07 (reasoning engine) uses it as the prior variance in Bayesian dose individualization; RT05 (semantic validator) refuses a variability value without its covariate model (A45) and flags high shrinkage (A12). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Its size sets how much weight P017 ReassessmentRequired should give to "under-exposure in this patient" as an explanation of nonresponse. [authoring judgment]

## 19. Executable check
`bsv(model)` returns omega² and CV. It refuses a value without a declared covariate model, refuses to merge between-subject and within-subject variance into one figure, and refuses to report individual estimates as informative when shrinkage exceeds the declared limit.

## 20. Falsifier
If replicate dosing of the same subjects showed that the occasion-to-occasion variance of clearance equalled the reported between-subject variance, the quantity labelled between-subject variability would be within-subject variation mislabelled.

## 21. Competency questions
- How much of the spread in this parameter is unexplained by measured covariates?
- Does that spread justify measuring concentrations for this agent?
- How strongly should a single measured level move this patient's estimate away from the population value?

## 22. Axiom bindings
- A12 Uncertainty explicitness: variability and the uncertainty of its estimate are stated separately.
- A45 Reference contextuality: the value names population, model and covariates.
- A54 Aggregation transparency: a population variance is not read as a property of one individual.

## 23. Source register
- S1: US Food and Drug Administration, 2022, Population Pharmacokinetics, guidance for industry (section numbers to confirm).
- S2: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S3: Beloeil H, Mazoit JX, Benhamou D and Duranteau J, 2005, Norepinephrine kinetics and dynamics in septic shock and trauma patients, British Journal of Anaesthesia 95(6):782 to 788.
- S4: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.

## 24. Known gaps and limitations
Release finding: the parent Kinetic parameter (a model parameter quantifying an aspect of disposition) fits only loosely; between-subject variability is a dispersion parameter of a population model, not a disposition quantity of an individual. A parent such as a variance or dispersion parameter under Parameter (BCSO:0305) would be more exact. The shrinkage threshold of 20 to 30 percent is a convention from the population PK literature; the guidance section that states it is not confirmed, so it is graded low. Kinetic covariate (BCSO:0601) named BCSOR:113 defined against as the wanted link to this class; that relation's domain (capacity or reserve) does not fit, so this record uses BCSOR:101 derived from instead.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
