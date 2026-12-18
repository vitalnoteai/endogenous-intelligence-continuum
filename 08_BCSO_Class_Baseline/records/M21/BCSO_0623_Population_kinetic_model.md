---
id: BCSO:0623
label: Population kinetic model
module: M21
parent: BCSO:0591
constraints: A39, A45, A50, A54, A12
predicates: none
links:
  - BCSOR:001 BCSO:0614 | has part: the between-subject variance terms are parameters of the model
  - BCSOR:001 BCSO:0629 | has part: inter-occasion (within-subject) variance terms are parameters of the model
  - BCSOR:116 BCSO:0601 | the model conditions on kinetic covariates (weight, renal function) to explain part of the variability
  - BCSOR:101 BCSO:0599 | derived from: fitted to concentrations from exposure monitoring, often sparse and unbalanced
  - BCSOR:025 BCSO:0422 | contributes to: the model and a patient's levels give Bayesian individual estimates used for dose individualization
  - BCSOR:032 BCSO:0104 | parameter estimates carry estimation uncertainty in addition to the variability the model describes
---
# BCSO:0623 Population kinetic model

## 1. Identity
ID BCSO:0623, label Population kinetic model, module M21 Pharmacokinetics & Exposure, parent BCSO:0591 Compartment model (RC-3.0 Tier 3 addition).
Definition: "Hierarchical mixed-effects model estimating typical kinetic parameters, covariate effects and between- and within-subject variability."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a statistical model with a structural (usually compartmental) layer and a hierarchical random-effects layer. Parent Compartment model fits for the structural layer. [authoring judgment]

## 3. Scope and distinctions
An instance is one fitted model for one agent and one population: a two-compartment vancomycin model with creatinine-clearance covariate on clearance in adults [S3, high].
- Compartment model BCSO:0591 (parent): describes one individual's disposition; adds no population layer.
- Kinetic covariate BCSO:0601, Between-subject variability BCSO:0614, Within-subject variability BCSO:0629: components of this model.
- Standard two-stage analysis: fits each individual separately then summarizes; needs rich data per subject. The mixed-effects model pools sparse data [S1, high].
- Prediction model BCSO:0376: predicts an outcome; a population kinetic model predicts concentrations and parameters.

## 4. Necessary conditions
- A structural kinetic model.
- Typical (fixed-effect) parameters and at least one random-effect level (between subjects).
- A residual error model.
- Data from more than one individual.

## 5. Required attributes
- `agent_ref`, `population_ref` (inclusion criteria, covariate ranges), `structural_model`, `typical_values`, `covariate_model`, `omega` (between-subject), `iov` (between-occasion, optional), `residual_error`, `estimation_method`, `software_version`, `validation` (VPC, external), `parameter_uncertainty`.

## 6. Connections
- is_a BCSO:0591 Compartment model (parent).
- has part (BCSOR:001) BCSO:0614 Between-subject variability and (BCSOR:001) BCSO:0629 Within-subject variability.
- conditions on (BCSOR:116) BCSO:0601 Kinetic covariate.
- derived from (BCSOR:101) BCSO:0599 Exposure monitoring: monitored concentrations are its data.
- contributes to (BCSOR:025) BCSO:0422 Model-informed dose individualization.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
In an FDA submission profile, population PK analyses are reported in a dataset and report structure described in the agency's population PK guidance [S2, moderate]. No terminology code for the model itself.

## 8. Physiological exemplar
Vancomycin AUC-guided dosing uses population models with Bayesian software: one or two measured levels update the patient's clearance estimate, from which the dose is chosen to reach AUC 400 to 600 mg·h/L (assuming MIC 1 mg/L) [S3, high]. For the shock exemplar, noradrenaline is titrated to MAP, so a population kinetic model is not needed for dosing it; it matters for co-administered antibiotics whose clearance changes in shock [S4, moderate] [authoring judgment].

## 9. Failure and pathophysiology
A model fitted in stable patients applied to shock or ECMO is out of distribution: typical clearance and covariate effects may not hold [S4, moderate]. High shrinkage makes individual estimates collapse to the typical value. Covariate effects may be mistaken for causal ones. [authoring judgment]

## 10. Observables and measurement
Fitted by maximum likelihood approximations (for example first-order conditional estimation) or Bayesian methods; judged by objective function changes, diagnostic plots, visual predictive checks and external validation [S1, high] [S2, moderate].

## 11. Temporal behaviour
The model is versioned; it is valid for the population and period it was built from and is updated as new data arrive. Within a patient, Bayesian estimates update with each level. [authoring judgment]

## 12. Clinical reasoning use
Question: given this patient's covariates and one or two levels, what are their parameters and what dose reaches the target? Ignoring the population layer forces either rich sampling of each patient or reliance on typical values. [authoring judgment] Population PK supports dosing in sparse-data and special populations [S2, moderate].

## 13. Intervention and pharmacological evidence
Bayesian AUC-guided vancomycin dosing using population models is recommended in the 2020 consensus guideline [Evidence: guideline] [S3, high]. Regulatory use of population PK for dose selection in subgroups is described in FDA guidance [Evidence: guideline] [S2, moderate].

## 14. Non-biological realization
A hierarchical performance model of a fleet: fleet-wide typical latency, per-instance random effects and per-run noise, with hardware class as a covariate. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Observation y_ij = f(theta_i, t_ij, dose_i) + epsilon_ij; individual parameters theta_i = g(TV, covariates_i)·exp(eta_i + kappa_ij); eta ~ N(0, Omega); kappa ~ N(0, Pi); epsilon ~ N(0, Sigma). Estimated by maximizing the marginal likelihood over eta. [S1, high]

## 16. Parameters and ranges
- typical clearance for the reference covariate values | TV_CL | agent- and population-specific | L/h | [S1, high]
- between-subject covariance matrix | Omega | model-specific | dimensionless | [S1, high]
- residual error variance | Sigma | model- and assay-specific | concentration units squared or dimensionless | [S1, high]
- vancomycin AUC24 target (MIC 1 mg/L) | AUC_target_vanco | 400 to 600 | mg·h/L | [S3, high]

## 17. Computational realization
A versioned `PopulationModel{structure, theta, omega, pi, sigma, covariate_model, population_ref, validation}`. RT07 (reasoning engine) computes Bayesian individual estimates and dose recommendations; RT05 (semantic validator) refuses use in a patient outside the covariate ranges without a transport flag (A50) and refuses a model without validation evidence; RT03 or the audit log records model version (A45). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Its individual predictions feed P017 ReassessmentRequired (was exposure adequate?) and P006 EvidenceSufficient when a model-informed dose is proposed. [authoring judgment]

## 19. Executable check
`map_estimate(model, patient, levels)` returns individual parameters and prediction intervals. It refuses a patient whose covariates fall outside the model's declared ranges unless a transport assumption is declared, refuses levels without dose-relative sampling times, and refuses a model lacking residual error or between-subject terms.

## 20. Falsifier
If Bayesian doses from a validated population model achieved target exposure no more often than typical-value dosing in prospective use, the claim that the model supports individualization would be wrong for that agent and setting.

## 21. Competency questions
- What are this patient's most likely parameters given covariates and levels?
- Is this patient inside the population the model was built from?
- How much of parameter variability is explained by covariates?

## 22. Axiom bindings
- A39 Model-error allowance: model predictions carry structural and population error.
- A45 Reference contextuality: the model names its population and version.
- A50 Transportability burden: use outside the source population must be justified.
- A54 Aggregation transparency: typical values are not individual values.
- A12 Uncertainty explicitness: parameter uncertainty and variability are reported separately.

## 23. Source register
- S1: Sheiner LB, Rosenberg B and Marathe VV, 1977, Estimation of population characteristics of pharmacokinetic parameters from routine clinical data, Journal of Pharmacokinetics and Biopharmaceutics 5(5):445 to 479.
- S2: US Food and Drug Administration, 2022, Population Pharmacokinetics, guidance for industry (section numbers to confirm).
- S3: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S4: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.

## 24. Known gaps and limitations
Release finding: the parent Compartment model captures only the structural layer; some population models use non-compartmental or physiologically based structures, which this parent excludes. A parent under Dynamical model (BCSO:0303) with the compartment structure as a part would be more general. The Sheiner 1977 citation supports the method's origin; modern estimation methods are cited to the FDA guidance at moderate grade.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
