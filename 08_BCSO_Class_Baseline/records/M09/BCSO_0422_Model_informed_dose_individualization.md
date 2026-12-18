---
id: BCSO:0422
label: Model-informed dose individualization
module: M09
parent: BCSO:0038
constraints: A12, A31, A39, A42
predicates: none
links:
  - BCSOR:008 BCSO:0581 | has target: the process selects a regimen predicted to meet a declared exposure target in this individual
  - BCSOR:007 BCSO:0603 | has state variable: the individual's kinetic parameters (CL, Vd) are the latent state the process estimates
  - BCSOR:013 BCSO:0401 | the estimate acts through a dose adjustment of the running regimen
  - BCSOR:032 BCSO:0104 | the individual estimate and the predicted exposure carry posterior uncertainty, which the dose choice must respect
  - BCSOR:018 BCSO:0591 | constrained by: estimates are valid only within the structural compartment model and the population whose priors it uses
---
# BCSO:0422 Model-informed dose individualization

## 1. Identity
ID BCSO:0422, label Model-informed dose individualization, module M09 Intervention & Treatment Logic, release parent BCSO:0038 Adaptive control.
Release definition (RC-3.0 draft, Tier 2): "Process estimating an individual's kinetic parameters from priors and sparse measurements to select a regimen achieving an exposure target."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process: a recursive estimate-then-act loop (Bayesian forecasting) in which the controller's model of the plant is updated per individual. Parent Adaptive control fits well. [authoring judgment]

## 3. Scope and distinctions
An instance names the agent, the population model and its priors, the measurements used (one or two levels with times), the estimation method, the target, and the selected regimen. Vancomycin AUC-guided dosing with Bayesian software, using one or two concentrations to estimate the individual's clearance and select a dose to reach AUC24 400 to 600 mg·h/L, is the guideline-preferred form [S2, high].
- Dose adjustment BCSO:0401: the action this process outputs. Dose adjustment can be done without a model (by a nomogram or a rule of thumb).
- Titration rule BCSO:0409: feedback from response without a kinetic model. Model-informed individualization feeds back from exposure through a model.
- Exposure monitoring BCSO:0599: supplies the measurements; it does not estimate parameters or choose a dose.
- Compartment model BCSO:0591: the structural model the process uses.
- Therapeutic drug monitoring with linear scaling (D_new = D_old × target/observed): a degenerate case with no prior and one parameter, valid only at steady state under linear kinetics.

## 4. Necessary conditions
- A population PK model with priors on individual parameters and covariate relations.
- At least one measurement of exposure in the individual, with dose and sampling times.
- An estimation step that combines prior and data (maximum a posteriori or full posterior).
- A declared exposure target and a regimen selected to meet it.

## 5. Required attributes
- `agent_ref`, `model_ref` with version and population, `covariates` used (weight, creatinine clearance), `measurements[]` (value, unit, time, assay), `dosing_history`, `estimation_method`, `posterior` (point estimate and interval for CL, Vd), `target`, `selected_regimen`, `predicted_exposure` with interval, `model_applicability_check`.

## 6. Connections
- is_a Adaptive control BCSO:0038 (release parent, M03).
- has target (BCSOR:008) BCSO:0581 Exposure target: AUC_MIC_target_vanc 400 to 600.
- has state variable (BCSOR:007) BCSO:0603 Kinetic parameter: individual CL and Vd.
- acts through (BCSOR:013) BCSO:0401 Dose adjustment: the action that changes the regimen.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the posterior interval.
- constrained by (BCSOR:018) BCSO:0591 Compartment model: model structure and population limit validity.

## 7. Domain profile bindings
Not warranted: Bayesian dosing software and its models are products and local protocols, not coded concepts; the measurements bind to LOINC codes in a laboratory profile.

## 8. Physiological exemplar
Vancomycin in a patient with septic shock and changing renal function: a population model with creatinine clearance as covariate supplies the prior; two levels after the first doses update the individual's clearance; the software selects a maintenance dose predicted to give AUC24 400 to 600 mg·h/L, replacing trough-only monitoring, which the 2020 consensus no longer recommends for serious MRSA infections [S2, high]. Noradrenaline is not individualized this way: it is titrated to MAP, and its plasma concentration is not measured in routine care [authoring judgment].

## 9. Failure and pathophysiology
Failures: using a model built in a population unlike the patient (non-critically ill priors in shock, where Vd and CL shift) [S4, moderate]; wrong sample or dose times, which corrupt the estimate; trusting a point estimate whose posterior interval is wide; and model misspecification (two-compartment drug fitted as one) [S3, high] [authoring judgment].

## 10. Observables and measurement
Drug concentrations with exact times relative to doses, assay with its limits, covariates (weight, serum creatinine, estimated clearance), and the dosing record. Output observables: individual CL and Vd with intervals, predicted AUC, and later the measured AUC as a check [S2, high] [S3, high].

## 11. Temporal behaviour
The loop runs once per sampling cycle: hours to days for vancomycin and aminoglycosides. Each new level narrows the posterior; a change in the patient (renal recovery, fluid shifts) moves the true parameters and calls for new samples [S2, high]. With priors, a usable estimate is available before steady state, which trough-based methods cannot give [S2, high].

## 12. Clinical reasoning use
Question: given what this patient's levels show about their kinetics, which regimen will reach the target, and how sure is that prediction? Ignoring the class leaves population dosing in patients whose clearance differs widely from the average; the why_needed draft (Bayesian forecasting and precision dosing) holds [S1, high].

## 13. Intervention and pharmacological evidence
AUC-guided vancomycin dosing, preferably with Bayesian software, recommended over trough-only monitoring for serious MRSA infection [Evidence: expert consensus] [S2, high]. Bayesian forecasting of individual kinetics from sparse levels was described by Sheiner and colleagues [Evidence: mechanistic] [S3, high]. Barriers to routine use include software integration, model validation in local populations and workflow [Evidence: expert consensus] [S5, moderate].

## 14. Non-biological realization
Per-instance tuning of an autoscaler: a fleet-wide prior on how quickly each service sheds load, updated from a few observed scale events of one service, to choose that service's replica count for a target latency. The release note calls it online per-instance personalization of control input [S1, high]. Mapping kind: control; TM0. [authoring judgment]

## 15. Mathematical representation
Maximum a posteriori estimate: θ̂ = argmin_θ [ Σ_j (y_j − f(θ, t_j, D))²/σ_j² + Σ_k (log θ_k − log θ_pop,k)²/ω_k² ], with θ = (CL, V), f the compartment-model prediction for dosing history D, σ_j residual error and ω_k inter-individual variability [S3, high]. Regimen selection: choose D* such that predicted AUC24(θ̂, D*) is in the target range, and report the posterior predictive interval of AUC24 [S2, high].

## 16. Parameters and ranges
- vancomycin AUC24/MIC target for serious MRSA infection | AUC_MIC_target_vanc | 400 to 600 | mg·h/L per mg/L | [S2, high]
- number of vancomycin levels suggested for Bayesian AUC estimation | n_levels_vanc | 1 to 2 | samples | [S2, high]
- inter-individual variability of a kinetic parameter | omega_k | model-specific | dimensionless (log scale SD) | [S3, high]
- residual error | sigma_j | model-specific | concentration unit or proportional | [S3, high]

## 17. Computational realization
A `DoseIndividualization` process: inputs (model version, covariates, levels, dosing history), estimator, posterior, selected regimen, predicted exposure. RT07 (reasoning engine) computes the posterior; RT08 (planner) proposes the regimen; RT05 (semantic validator) refuses a run whose patient lies outside the model's covariate range; RT12 (provenance and replay) pins the model version, priors and inputs so the dose recommendation can be reproduced (A35 through the regimen record). [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names model-informed dosing; its recommendation is a dose action checked by P007 ActionAdmissible, and its input sufficiency is a P006-type question handled by the profile.

## 19. Executable check
`individualize(model, data)` refuses to run without dose and sample times; refuses a patient whose covariates fall outside the model's validated range unless the override is recorded; refuses a regimen whose posterior predictive interval for exposure lies mostly outside the target; and refuses to treat a prior-only prediction as individualized.

## 20. Falsifier
If regimens chosen by Bayesian individualization reached the exposure target no more often than population dosing in the population the model was built for, the process as specified would add nothing; if posterior intervals failed to cover measured exposures at their nominal rate, the model would be miscalibrated.

## 21. Competency questions
- What are this patient's estimated CL and Vd, and how uncertain are they?
- Which regimen is predicted to reach the target, with what probability?
- Is this patient within the population the model was built in?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the posterior interval travels with the recommendation.
- A31 Boundary-condition obligation: the model declares the populations and covariate ranges in which it is valid.
- A39 Model-error allowance: misspecification and out-of-population use are represented, not hidden.
- A42 Measurement determinacy: levels carry unit, assay and sampling time.

## 23. Source register
- S1: BCSO-UBSRL RC-3.0 draft release, release_rc3/BCSO_classes_rc3_additions.csv, row BCSO:0422.
- S2: Rybak MJ, Le J, Lodise TP et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline and review, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S3: Sheiner LB, Beal S, Rosenberg B and Marathe VV, 1979, Forecasting individual pharmacokinetics, Clinical Pharmacology and Therapeutics 26(3):294 to 305.
- S4: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S5: Darwich AS, Ogungbenro K, Vinks AA et al., 2017, Why has model-informed precision dosing not yet become common clinical reality? Lessons from the past and a roadmap for the future, Clinical Pharmacology and Therapeutics 101(5):646 to 656.

## 24. Known gaps and limitations
Release finding: the definition limits the class to kinetic parameters and exposure targets; model-informed dosing to a response target (PK-PD models, for example anticoagulant dose by INR) is the same process and could be included. No release class for an estimation process was used; BCSO:0030 Estimator is a functional entity that executes the estimate. A relation "estimated by" exists (BCSOR:011) but runs from the latent variable to the estimator, so it belongs on the Kinetic parameter side. The "1 to 2 levels" row paraphrases the consensus and is graded high only for vancomycin.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1. CM0.
