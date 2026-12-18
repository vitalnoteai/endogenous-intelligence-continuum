---
id: BCSO:0582
label: Exposure-response relationship
module: M21
parent: BCSO:0117
constraints: A14, A15, A50
predicates: none
links:
  - BCSOR:007 BCSO:0580 | the relationship takes an exposure metric as its input variable
  - BCSOR:007 BCSO:0253 | the relationship's output is an outcome variable (effect magnitude or probability)
  - BCSOR:026 BCSO:0520 | exposure influences effect through the concentration-response relationship at the target
  - BCSOR:027 BCSO:0521 | the attainable maximum effect is set by the agent's efficacy at its target
  - BCSOR:086 BCSO:0263 | an observational exposure-response estimate depends on identification assumptions (no confounding by indication)
  - BCSOR:103 BCSO:0777 | is about: the relationship holds in a declared population
  - BCSOR:007 BCSO:0027 | when an agent is titrated to a regulated variable (MAP for a vasopressor), that variable is the relationship's output
---
# BCSO:0582 Exposure-response relationship

## 1. Identity
ID BCSO:0582, label Exposure-response relationship, module M21 Pharmacokinetics & Exposure, parent BCSO:0117 Causal model (RC-3.0 Tier 1 addition).
Definition: "Function linking an exposure metric to the magnitude or probability of an effect in a declared population."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a model. Parent Causal model (BCSO:0117) fits when the relationship is causal (from randomized dose-ranging or a mechanistic PK/PD model); many published exposure-response curves are observational associations, see field 24. [authoring judgment]

## 3. Scope and distinctions
An instance is a function E = f(M) with declared metric, effect and population: an Emax model linking plasma concentration of an agent to MAP change; a logistic model linking vancomycin AUC to probability of nephrotoxicity.
- Concentration-response relationship BCSO:0520: concentration at the target to effect, usually in a controlled system (receptor, tissue, isolated organ). Exposure-response is at whole-system and population scale and uses an exposure metric. Test: is the input a site concentration under controlled conditions or a systemic exposure metric in a population?
- Dose-response: dose rather than exposure as input; it folds disposition into the curve.
- Exposure target BCSO:0581: a range chosen from this relationship.

## 4. Necessary conditions
- A declared exposure metric (input) and effect (output).
- A declared population (BCSO:0777).
- A functional form with parameters estimated from data, or a mechanistic derivation.

## 5. Required attributes
- `metric_ref`, `effect_ref`, `population_ref`, `functional_form` (linear, Emax, sigmoid Emax, logistic), `parameters` (E0, Emax, EC50, n), `data_source` (randomized, observational, model), `adjustment_set`, `validity_range`.

## 6. Connections
- is_a BCSO:0117 Causal model (parent).
- has state variable (BCSOR:007) BCSO:0580 Exposure metric (input) and BCSO:0253 Outcome variable (output).
- mediated by (BCSOR:026) BCSO:0520 Concentration-response relationship: the systemic exposure acts through the concentration-effect relation at the target.
- moderated by (BCSOR:027) BCSO:0521 Efficacy: a partial agonist plateaus below a full agonist's Emax.
- depends on assumption (BCSOR:086) BCSO:0263 Identification assumption.
- is about (BCSOR:103) BCSO:0777 Population.
- has state variable (BCSOR:007) BCSO:0027 Regulated variable: for a vasopressor the output is mean arterial pressure, the variable the titration rule BCSO:0409 holds at its target. Added at the Tier 1 gate.
- Incoming: BCSO:0581 Exposure target is derived from it.

## 7. Domain profile bindings
Not warranted: exposure-response models are agent- and population-specific analyses without a clean external terminology code for the model itself.

## 8. Physiological exemplar
In septic shock and trauma patients, noradrenaline plasma concentration and MAP were related in a PK/PD analysis using a one-compartment model with endogenous production [S1, moderate]. Higher-level exemplar: vasopressor dose correlates with mortality in septic shock, but this is confounded by severity because sicker patients are titrated to higher doses; the curve is not causal. [authoring judgment] A beta-blocked patient shows a flattened heart-rate response to the same catecholamine exposure, a shift of the curve by a second agent acting at beta-1 [S2, high].

## 9. Failure and pathophysiology
The curve shifts right with desensitization (tachyphylaxis) during prolonged catecholamine exposure, and the maximum falls with receptor downregulation or acidosis [S2, moderate]. The reasoning failure is reading an observational titration curve as causal: under response-guided titration, exposure is a consequence of severity as well as a cause of effect (A15). [authoring judgment]

## 10. Observables and measurement
Estimated from paired exposure metrics and effect measures across patients or dose levels; randomized fixed-dose designs give the least confounded estimates [S3, high].

## 11. Temporal behaviour
Effect may lag exposure (hysteresis), handled by an effect-compartment model with rate constant ke0; desensitization changes the curve over hours to days [S3, high] [S2, moderate].

## 12. Clinical reasoning use
Question: how much more effect, or harm, does more exposure buy in this population? Ignoring it leads to escalating doses on the flat part of the curve where only toxicity increases. [authoring judgment]

## 13. Intervention and pharmacological evidence
Exposure-response analysis supports dose selection and labelling in regulatory review [Evidence: guideline] [S4, high]. For vancomycin, the AUC target is set from exposure-efficacy and exposure-nephrotoxicity relationships [Evidence: observational] [S5, high].

## 14. Non-biological realization
The response curve of a system's behaviour to input strength: model output quality against retrieval-context fraction, or service error rate against load. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
Sigmoid Emax: E(M) = E0 + Emax·M^n / (EC50^n + M^n). For a binary outcome, logit P(Y=1) = β0 + β1·g(M). With effect delay, an effect compartment dCe/dt = ke0·(C − Ce) feeds E(Ce) [S3, high]. Identification of the causal slope requires exogenous variation in M (randomized dose) or adjustment for confounders of M and Y.

## 16. Parameters and ranges
- baseline effect | E0 | agent and effect specific | effect unit | [S3, high]
- maximum effect above baseline | Emax | agent and population specific | effect unit | [S3, high]
- exposure giving half-maximal effect | EC50 | agent and population specific | exposure-metric unit | [S3, high]
- Hill coefficient | n | commonly 0.5 to 3 | dimensionless | [S3, moderate]
- effect-compartment equilibration rate constant | ke0 | agent specific | 1/min | [S3, high]

## 17. Computational realization
An `ExposureResponseModel` with metric, effect, population, form, parameters and data source. RT07 (reasoning engine) uses it to predict effect at a proposed exposure; RT05 (semantic validator) refuses causal use of a model tagged observational without a declared adjustment set (A14, A15), and refuses transport to another population without declared assumptions (A50); RT08 (planner) uses the curve's slope to judge whether escalation buys effect. [authoring judgment]

## 18. Predicate roles
No predicate names this class. It supplies the "expected response" used by P017 ReassessmentRequired and the mechanism-to-effect link evaluated in P018 MechanismMatched. [authoring judgment]

## 19. Executable check
`predict_effect(model, M, population)` refuses a population other than the declared one without a transport assumption, refuses extrapolation beyond the validity range, and refuses causal interpretation of an observational model without an adjustment set.

## 20. Falsifier
If, in a randomized fixed-exposure comparison, effect did not differ across exposure levels where the model predicts a material difference, the relationship would be shown wrong for that population.

## 21. Competency questions
- How much additional effect does doubling exposure give at the current point on the curve?
- Is this exposure-response estimate causal or confounded by titration?
- Has desensitization shifted the curve in this patient?

## 22. Axiom bindings
- A14 Causal-claim burden: the model names its assumptions and data source.
- A15 Association non-equivalence: an observational exposure-effect correlation does not entail causation.
- A50 Transportability burden: use in another population requires declared transport assumptions.

## 23. Source register
- S1: Beloeil H, Mazoit JX, Benhamou D and Duranteau J, 2005, Norepinephrine kinetics and dynamics in septic shock and trauma patients, British Journal of Anaesthesia 95(6):782 to 788.
- S2: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; pharmacodynamics and adrenergic chapters (edition and page to confirm).
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S4: US Food and Drug Administration, 2003, Guidance for Industry: Exposure-Response Relationships, Study Design, Data Analysis, and Regulatory Applications.
- S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.

## 24. Known gaps and limitations
Release finding: parent Causal model overstates many instances; observational exposure-response curves are associational, and the class would sit better under a neutral "Response function" (BCSO:0314) with a causal flag. Beloeil 2005 parameter values and functional form are not reproduced here because they were not verified. Parameters in field 16 are symbols with agent-specific values; no universal values exist.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
