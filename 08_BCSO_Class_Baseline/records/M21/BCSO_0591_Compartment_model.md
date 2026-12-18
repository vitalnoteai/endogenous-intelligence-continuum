---
id: BCSO:0591
label: Compartment model
module: M21
parent: BCSO:0303
constraints: A31, A34, A39
predicates: none
links:
  - BCSOR:103 BCSO:0576 | is about: the model represents the agent disposition process as transfers among compartments
  - BCSOR:118 BCSO:0301 | has member: the model declares a set of compartments
  - BCSOR:118 BCSO:0603 | has member: the model carries kinetic parameters (volumes, clearances, rate constants)
  - BCSOR:066 BCSO:0213 | the model holds only within its boundary conditions (well-mixed compartments, linear transfer, declared regime)
  - BCSOR:101 BCSO:0474 | derived from: the model is fitted to a concentration-time dataset
  - BCSOR:094 BCSO:0276 | the model is valid at the whole-body scale it was fitted at, not at tissue or receptor scale
---
# BCSO:0591 Compartment model

## 1. Identity
ID BCSO:0591, label Compartment model, module M21 Pharmacokinetics & Exposure, parent BCSO:0303 Dynamical model (RC-3.0 Tier 2 addition).
Definition: "Kinetic model representing disposition as transfers among a declared set of compartments with specified input and elimination functions."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a dynamical model (system of ordinary differential equations) about a disposition process. Parent Dynamical model (BCSO:0303) fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one declared model structure with its parameters for one agent and population: a one-compartment model for noradrenaline with an endogenous production term; a two-compartment model for esmolol.
- Dynamical model BCSO:0303 (parent): any state-evolution model; a compartment model is restricted to mass transfer among compartments.
- Physiologically based PK models: compartments correspond to organs with blood flows; a subtype in this scheme. [authoring judgment]
- Compartment BCSO:0301: one element of the model.
- Population kinetic model BCSO:0623 (Tier 3): adds between-subject variability around a compartment model.
- Exposure-response relationship BCSO:0582: links exposure to effect; a compartment model predicts the exposure.

## 4. Necessary conditions
- A declared, finite set of compartments.
- Declared input functions (route, rate) and elimination functions.
- Transfer rules between compartments with parameters.

## 5. Required attributes
- `compartments[]` (name, volume), `transfers[]` (from, to, rate constant or clearance), `inputs[]` (compartment, function), `eliminations[]` (compartment, CL or k, order), `endogenous_production` (optional), `parameters[]`, `population_ref`, `regime`, `fit_dataset_ref`, `validity_range`.

## 6. Connections
- is_a BCSO:0303 Dynamical model (parent).
- is about (BCSOR:103) BCSO:0576 Agent disposition process.
- has member (BCSOR:118) BCSO:0301 Compartment and (BCSOR:118) BCSO:0603 Kinetic parameter.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition.
- derived from (BCSOR:101) BCSO:0474 Dataset.
- valid at scale (BCSOR:094) BCSO:0276 Scale: whole body.

## 7. Domain profile bindings
Not warranted: compartment models are exchanged as model code (for example NONMEM or PharmML files), not as coded concepts with a clean terminology match.

## 8. Physiological exemplar
Noradrenaline in septic shock and trauma patients has been described by a one-compartment model with an endogenous production term [S1, moderate]; the label reports Vd 8.8 L, clearance 3.1 L/min and half-life about 2.4 minutes [S2, high]. Esmolol shows a distribution half-life of about 2 minutes and an elimination half-life of about 9 minutes, a two-compartment pattern [S3, moderate]. Effect delay relative to plasma is modelled by adding an effect compartment (BCSO:0596) [S4, high].

## 9. Failure and pathophysiology
Model failures: too few compartments (one-compartment fit to a drug with a large distribution phase predicts too-high early concentrations and wrong half-life); parameters from healthy volunteers applied in shock, where volumes expand and clearances fall [S5, moderate]; extrapolation beyond the fitted dose range into nonlinearity. [authoring judgment]

## 10. Observables and measurement
Fitted to serial concentration measurements by nonlinear regression or mixed-effects methods; model choice by visual predictive checks and information criteria; a sum of exponentials in the concentration-time curve indicates the number of compartments [S6, high].

## 11. Temporal behaviour
Each compartment adds a time constant (an exponential phase). Model parameters are assumed stationary over the fitted interval; in critical illness they drift and models are re-estimated. [S6, high] [authoring judgment]

## 12. Clinical reasoning use
Question: given this regimen, what concentration-time course will the patient have? Ignoring the structure leads to wrong loading doses (wrong V) and wrong offset predictions (context-sensitive half-time after long infusions). [authoring judgment] Target-controlled infusion of anaesthetic agents relies on multi-compartment models [S6, moderate].

## 13. Intervention and pharmacological evidence
Model-informed dosing in critically ill patients (for example antibiotics) uses compartment models fitted to patient data [Evidence: observational] [S5, moderate]. Vasopressors are titrated to effect rather than to model-predicted concentrations [Evidence: guideline] [S7, high].

## 14. Non-biological realization
A multi-store flow model of an input in an AI system: context window, cache, retrieval index and fine-tuned weights as compartments, with transfer and decay rates. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
For n compartments with amounts A_i: dA_i/dt = u_i(t) + Σ_j k_ji·A_j − (Σ_j k_ij + k_i0)·A_i, C_i = A_i/V_i. In matrix form dA/dt = K·A + u(t). The solution for linear models is a sum of exponentials C(t) = Σ_m c_m·e^(−λ_m·t). One-compartment IV: C(t) = (D/V)·e^(−(CL/V)·t); with endogenous production R_endo and infusion R, Css = (R + R_endo)/CL. [S6, high] [S1, moderate]

## 16. Parameters and ranges
- noradrenaline volume of distribution | Vd_NE | 8.8 | L | [S2, high]
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S2, high]
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S2, high]
- esmolol distribution half-life | t_half_alpha_esmolol | about 2 | min | [S3, moderate]
- esmolol elimination half-life | t_half_esmolol | about 9 | min | [S3, moderate]
- inter-compartmental rate constant | k_ij | agent-specific | 1/min | [S6, high]

## 17. Computational realization
A `CompartmentModel` object: `{compartments, transfers, inputs, eliminations, parameters, population_ref, regime, validity_range, version}`. RT07 (reasoning engine) integrates it against the administration event stream; RT05 (semantic validator) refuses a model without elimination, refuses transfers to undeclared compartments, and flags use outside the validity range or regime (A31, A39); RT06 (event-sourced state store) versions models (A34). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Its predicted exposure feeds P017 ReassessmentRequired and P018 MechanismMatched through the exposure at the target. [authoring judgment]

## 19. Executable check
`validate_compartment_model(m)` refuses a model with no elimination function, refuses transfers to or from undeclared compartments, refuses negative volumes or rate constants, refuses parameter units incompatible with the declared time unit, and refuses simulation outside the declared concentration range.

## 20. Falsifier
If observed noradrenaline concentrations during infusion changes in shock patients showed a distinct slow distribution phase that a one-compartment model could not fit, the one-compartment structure cited in field 8 would be wrong for that agent and population.

## 21. Competency questions
- How many compartments does this agent's disposition require, and what are their volumes?
- What concentration-time course does this infusion schedule predict?
- Is the model being used inside its validated population and regime?

## 22. Axiom bindings
- A31 Boundary-condition obligation: each model declares its validity limits (dose range, population, regime).
- A34 Semantic determinacy: compartments, units and transfer constraints are explicit enough to compute.
- A39 Model-error allowance: model structure and parameters may not hold in shock; inadequacy is represented.

## 23. Source register
- S1: Beloeil H, Mazoit JX, Benhamou D and Duranteau J, 2005, Norepinephrine kinetics and dynamics in septic shock and trauma patients, British Journal of Anaesthesia 95(6):782 to 788.
- S2: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S3: Baxter, BREVIBLOC (esmolol hydrochloride) injection, US prescribing information, clinical pharmacology (revision to confirm).
- S4: Sheiner LB, Stanski DR, Vozeh S, Miller RD and Ham J, 1979, Simultaneous modeling of pharmacokinetics and pharmacodynamics: application to d-tubocurarine, Clinical Pharmacology and Therapeutics 25(3):358 to 371.
- S5: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.
- S6: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S7: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Intensive Care Medicine 47(11):1181 to 1247, doi:10.1007/s00134-021-06506-y.

## 24. Known gaps and limitations
Compartments in a fitted model are mathematical, not anatomical, while the member class Compartment BCSO:0301 is a subtype of Subsystem (a material region); the BCSOR:118 has member link therefore mixes a model with material entities, and a "model element" class would be cleaner. Beloeil 2005 parameter values are not reproduced because they were not checked; only the model structure is cited. Wanted link: BCSO:0623 Population kinetic model (Tier 3).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
