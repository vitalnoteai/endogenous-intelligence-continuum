---
id: BCSO:0603
label: Kinetic parameter
module: M21
parent: BCSO:0305
constraints: A12, A35, A50
predicates: none
links:
  - BCSOR:103 BCSO:0576 | is about: a kinetic parameter quantifies an aspect of the agent disposition process
  - BCSOR:011 BCSO:0303 | the parameter is estimated by fitting a dynamical (compartmental) model
  - BCSOR:101 BCSO:0474 | derived from: the parameter is estimated from a concentration-time dataset
  - BCSOR:032 BCSO:0104 | the parameter carries estimation uncertainty and between-subject variability
  - BCSOR:068 BCSO:0209 | the parameter is valid only in the declared model, population and regime
---
# BCSO:0603 Kinetic parameter

## 1. Identity
ID BCSO:0603, label Kinetic parameter, module M21 Pharmacokinetics & Exposure, parent BCSO:0305 Parameter (RC-3.0 Tier 1 addition).
Definition: "Model parameter quantifying an aspect of agent disposition, such as clearance, volume, rate constant or bioavailability, for a declared model and population."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a parameter of a disposition model. Parent Parameter (BCSO:0305) fits. [authoring judgment]

## 3. Scope and distinctions
Instances: clearance (BCSO:0577), volume of distribution (BCSO:0583), elimination rate constant k, absorption rate constant ka, bioavailability F, intercompartmental clearance Q, and their typical values and variances in a population model.
- Elimination half-life BCSO:0578: a derived time quantity (subclass of Time constant), not a primary model parameter.
- Exposure metric BCSO:0580: describes a regimen's result; a kinetic parameter describes the system's handling of the agent.
- Pharmacodynamic parameters (EC50, Emax, BCSO:0520, BCSO:0582): describe effect, not disposition.

## 4. Necessary conditions
- A declared disposition model in which the parameter has meaning.
- A declared population or individual.
- A value with unit (or dimensionless for F) and an uncertainty.

## 5. Required attributes
- `kind` (CL, V, k, ka, F, Q), `value` (typical), `unit`, `model_ref`, `population_ref`, `regime`, `covariate_model` (for example CL = θ × (WT/70)^0.75), `between_subject_variability` (omega, CV percent), `residual_error`, `dataset_ref`, `estimation_method`, `version`.

## 6. Connections
- is_a BCSO:0305 Parameter (parent).
- is about (BCSOR:103) BCSO:0576 Agent disposition process.
- estimated by (BCSOR:011) BCSO:0303 Dynamical model.
- derived from (BCSOR:101) BCSO:0474 Dataset.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- valid in domain profile (BCSOR:068) BCSO:0209 Domain profile.
- Children: BCSO:0577 Clearance, BCSO:0583 Volume of distribution; wanted BCSO:0588 Bioavailability (Tier 2).

## 7. Domain profile bindings
In a CDISC SDTM PP profile, individual parameter estimates are recorded as PK parameter test codes (CLO, VZO, LAMZHL and others) [S4, moderate].

## 8. Physiological exemplar
Noradrenaline: Vd 8.8 L, metabolic clearance 3.1 L/min, half-life about 2.4 min, from healthy-subject data in the label [S1, high]. IV bioavailability F = 1 [S2, high]. Population models express clearance with allometric weight scaling and covariates such as renal function [S2, high].

## 9. Failure and pathophysiology
Parameters estimated in healthy volunteers do not transfer to shocked patients, whose clearance and volume shift with perfusion and fluid balance [S3, moderate]. Reasoning failures: using a typical value as if it were the patient's value, dropping its variability, and mixing parameters from different models (a two-compartment V1 in a one-compartment calculation). [authoring judgment]

## 10. Observables and measurement
Estimated from concentration-time data by non-compartmental analysis or nonlinear mixed-effects modelling; individual values by Bayesian estimation from sparse samples against a population prior [S2, high].

## 11. Temporal behaviour
Often treated as constant, but in critical illness parameters vary over hours to days; time-varying covariates (creatinine clearance, fluid balance) capture this. [authoring judgment]

## 12. Clinical reasoning use
Question: which parameter values apply to this patient now, and how sure are we? Ignoring the declared population is how healthy-volunteer kinetics get applied in septic shock. [authoring judgment]

## 13. Intervention and pharmacological evidence
Model-informed precision dosing with Bayesian individual parameter estimates is recommended for vancomycin [Evidence: guideline] [S5, high].

## 14. Non-biological realization
A learned or measured parameter of an input-processing model: cache eviction rate per tier, decay constant of an exponentially weighted average, fitted for a declared workload. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
In a population model, the individual parameter θ_i = θ_TV × f(covariates_i) × e^(η_i), with η_i ~ N(0, ω²); observations y_ij = C(t_ij; θ_i) × (1 + ε_ij), ε ~ N(0, σ²). The typical value θ_TV, ω and σ are estimated from a dataset under a declared model [S2, high].

## 16. Parameters and ranges
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S1, high]
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S1, high]
- IV bioavailability | F_iv | 1 | dimensionless | [S2, high]
- allometric exponent for clearance on body weight | b_CL | 0.75 | dimensionless | [S2, moderate]

## 17. Computational realization
A typed, versioned `KineticParameter` with kind, typical value, unit, variability, model, population, regime and dataset provenance. RT03 (ontology and profile resolver) resolves which parameter set applies to the patient's profile; RT05 (semantic validator) refuses a parameter without population or uncertainty (A12) and refuses mixing parameters from different models; RT06 (event-sourced state store) versions individual Bayesian updates; RT12 replays decisions with pinned parameter versions (A35). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Kinetic parameters determine predicted exposure, an input to P017 ReassessmentRequired; their mapping to other populations falls under P012 MappingEntitled when transported. [authoring judgment]

## 19. Executable check
`apply_parameter(param, patient)` refuses a parameter with no declared model or population, refuses use in a patient outside the population's validity range without a transport assumption, and refuses a value with no uncertainty (returns it flagged UNKNOWN variability instead).

## 20. Falsifier
If an agent's concentration profile across a population were predicted no better by a fitted parameter set than by a constant mean concentration, the parameters would not be quantifying disposition in that population.

## 21. Competency questions
- Which parameter set (population, regime) applies to this patient now?
- How variable is clearance between patients like this one?
- Have the parameters been updated with this patient's measured levels?

## 22. Axiom bindings
- A12 Uncertainty explicitness: variability and estimation uncertainty are recorded, not collapsed.
- A35 Version provenance: the parameter version used in a decision is identifiable.
- A50 Transportability burden: moving parameters from volunteers to patients requires declared assumptions.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S3: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S4: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).
- S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.

## 24. Known gaps and limitations
Elimination half-life (BCSO:0578) is placed under Time constant rather than here, which is defensible (it is derived) but means a query for "all kinetic parameters" misses it. Wanted link: BCSO:0588 Bioavailability, Tier 2. Kinetic parameter is placed in M21 although its parent Parameter is in M02; fine, noted.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
