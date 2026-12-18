---
id: BCSO:0629
label: Within-subject variability
module: M21
parent: BCSO:0603
constraints: A12, A02, A45
predicates: none
links:
  - BCSOR:103 BCSO:0577 | is about: the parameter whose occasion-to-occasion variation most affects repeated dosing is clearance
  - BCSOR:101 BCSO:0623 | derived from: estimated as inter-occasion variability in a population model, or from replicate crossover studies
  - BCSOR:025 BCSO:0599 | contributes to: limits how well one measured level predicts exposure at the next occasion
  - BCSOR:025 BCSO:0615 | contributes to: high within-subject variability enlarges bioequivalence studies and permits reference-scaled limits
---
# BCSO:0629 Within-subject variability

## 1. Identity
ID BCSO:0629, label Within-subject variability, module M21 Pharmacokinetics & Exposure, parent BCSO:0603 Kinetic parameter (RC-3.0 Tier 3 addition).
Definition: "Variation in a kinetic parameter within one individual across occasions."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A dispersion parameter (variance or CV) of a kinetic model, an information content entity. As for BCSO:0614, the parent fits only as "parameter of a population model". [authoring judgment]

## 3. Scope and distinctions
An instance is the occasion-to-occasion variance of one parameter or exposure metric in one population: within-subject CV of Cmax for a reference product in a replicate crossover.
- Between-subject variability BCSO:0614: across people. Test: does the spread remain when one person is dosed repeatedly?
- Residual (assay) error: within one occasion and one sample; within-subject variability is a real change in the parameter between occasions.
- Time-varying covariate change (renal function falling in AKI): a trend explained by a measured state, not random occasion variation. [authoring judgment]

## 4. Necessary conditions
- At least two occasions per individual.
- A declared definition of occasion (dose, day, period).
- Separation from residual and between-subject variance.

## 5. Required attributes
- `parameter_ref` or `metric_ref`, `occasion_definition`, `population_ref`, `variance` or `CV_percent`, `design` (replicate crossover, population IOV), `time_span`.

## 6. Connections
- is_a BCSO:0603 Kinetic parameter (parent).
- is about (BCSOR:103) BCSO:0577 Clearance.
- derived from (BCSOR:101) BCSO:0623 Population kinetic model.
- contributes to (BCSOR:025) BCSO:0599 Exposure monitoring and (BCSOR:025) BCSO:0615 Bioequivalence.

## 7. Domain profile bindings
Not warranted: within-subject variability is a study or model statistic without a clean code in PK terminologies.

## 8. Physiological exemplar
A drug is called highly variable when the within-subject CV of AUC or Cmax is 30 percent or more; for such drugs the EMA allows the Cmax acceptance range to widen with the reference product's within-subject CV, up to 69.84 to 143.19 percent [S1, high]. In critical illness, a patient's clearance shifts between days as perfusion and organ function change; that is mostly explained state change rather than random variability [S3, moderate] [authoring judgment].

## 9. Failure and pathophysiology
High within-subject variability makes a single level a poor guide: a dose adjusted to one trough overshoots or undershoots on the next occasion. Reading random variation as a trend triggers needless dose changes. [authoring judgment]

## 10. Observables and measurement
Replicate crossover designs (each subject receives the same product twice) give the within-subject CV of exposure metrics [S1, high]; population models estimate inter-occasion variability on parameters [S2, moderate].

## 11. Temporal behaviour
Defined over the occasions sampled; variability over days differs from variability over months. The time span must be declared. [authoring judgment]

## 12. Clinical reasoning use
Question: if I dose again exactly the same way, how different will exposure be? It limits the precision achievable by individualized dosing; when it rivals between-subject variability, individualization gains little [S2, moderate] [authoring judgment].

## 13. Intervention and pharmacological evidence
Reference-scaled average bioequivalence for highly variable drugs is a regulatory method [Evidence: guideline] [S1, high]. Repeated monitoring rather than single-level adjustment for agents with high occasion variability is expert practice [Evidence: expert consensus] [S2, moderate].

## 14. Non-biological realization
Run-to-run variation of one service instance: the same job on the same machine yields different latencies across runs. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
P_ij = TV(P)·exp(eta_i + kappa_ij), kappa_ij ~ N(0, pi²) for occasion j in subject i. CV_w = 100·sqrt(exp(sigma_w²) − 1) from the within-subject residual of log-transformed exposure in a replicate design. [S1, high] [S2, moderate]

## 16. Parameters and ranges
- within-subject CV threshold for a highly variable drug | CV_HVD | 30 | percent | [S1, high]
- maximum EMA widened Cmax acceptance range | BE_range_HVD_max | 69.84 to 143.19 | percent | [S1, high]
- inter-occasion variance of log clearance | pi2_CL | agent- and population-specific | dimensionless | [S2, moderate]

## 17. Computational realization
A `VariabilityParameter{kind=within_subject, parameter_ref, occasion_definition, variance, span}`. RT07 widens prediction intervals for the next occasion; RT05 refuses a within-subject value with no occasion definition (A02) and refuses merging with between-subject variance (A12). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It bounds the exposure prediction that P017 ReassessmentRequired relies on across repeated doses. [authoring judgment]

## 19. Executable check
`cv_within(replicates)` returns CV_w. It refuses data with one occasion per subject, refuses occasions with different doses unless dose-normalized under declared proportionality, and refuses use of widened limits when CV_w is below 30 percent.

## 20. Falsifier
If replicate administration of a product classed as highly variable gave a within-subject CV well under 30 percent in an adequately sized replicate study, its classification would be wrong.

## 21. Competency questions
- How well does today's level predict exposure at the next dose?
- Is this product highly variable, and which bioequivalence limits apply?
- Is a change between levels a trend or noise?

## 22. Axiom bindings
- A12 Uncertainty explicitness: within- and between-subject variances are reported separately.
- A02 State-time binding: an occasion is a time-indexed state of the subject.
- A45 Reference contextuality: the value names design, occasion definition and population.

## 23. Source register
- S1: European Medicines Agency, 2010, Guideline on the investigation of bioequivalence, CPMP/EWP/QWP/1401/98 Rev. 1/Corr.
- S2: US Food and Drug Administration, 2022, Population Pharmacokinetics, guidance for industry (section numbers to confirm).
- S3: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.

## 24. Known gaps and limitations
Release finding: as for BCSO:0614, the parent Kinetic parameter fits loosely; this is a dispersion parameter. Release finding: the definition says "kinetic parameter", but the regulatory use (highly variable drugs) applies it to exposure metrics (AUC, Cmax), which are not kinetic parameters under BCSO:0603; the record admits both and requires `parameter_ref` or `metric_ref`. The FDA scaled approach for highly variable drugs differs in detail from the EMA one and is not stated here.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
