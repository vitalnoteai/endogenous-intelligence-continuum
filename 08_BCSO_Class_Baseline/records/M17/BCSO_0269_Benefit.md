---
id: BCSO:0269
label: Benefit
module: M17
parent: Outcome assessment
constraints: A21, A46, A49, A51
predicates: none
links:
  - BCSOR:089 BCSO:0267 | has utility: a benefit is valued on a declared utility scale
  - BCSOR:085 BCSO:0261 | has estimand: a benefit against a counterfactual comparator estimates a causal effect
  - BCSOR:032 BCSO:0104 | has uncertainty: a benefit carries its confidence interval and applicability doubt
  - BCSOR:029 BCSO:0140 | evidence for: an assessed benefit supports the rationale for the intervention
  - BCSOR:069 BCSO:0232 | ends at: a benefit is assessed at a declared outcome horizon
---
# BCSO:0269 Benefit

## 1. Identity
ID BCSO:0269, label Benefit, module M17 Decision, Objective & Value Semantics, RC-3.0 parent Outcome assessment.
RC-3.0 definition: "An assessment of favorable consequence relative to a comparator, baseline, or objective under a declared value model."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
An information content entity: an assessment, judging a consequence favorable against a reference under a value model. It is not the outcome itself. Parent Outcome assessment fits. [authoring judgment]

## 3. Scope and distinctions
An instance names the consequence, the comparator (another option, a baseline, or an objective), the value model by which it is favorable, the magnitude and its uncertainty, and the horizon. "Tranexamic acid within 3 hours reduced death from bleeding at 28 days against placebo" is one.
- Outcome realization BCSO:0233: what happened. Benefit is a judgement about it relative to a comparator (A46).
- Harm BCSO:0270: the mirror assessment of adverse consequence. One intervention usually has both, assessed concurrently (A21); they are separate objects, not a single net score, unless a declared value model nets them.
- Observed response BCSO:0148 and Partial response BCSO:0151: responses against a response criterion. A response is not a benefit until a value model calls it favorable; a blood pressure rise is a response, survival is a benefit.
- Causal effect BCSO:0261: the counterfactual contrast. A benefit against a counterfactual comparator estimates it; a benefit against an objective does not.
- Utility BCSO:0267: the value scale; a benefit can be expressed in utility units.

## 4. Necessary conditions
- A named consequence.
- A comparator, baseline or objective. Without a reference, "favorable" has no meaning.
- A declared value model that says why the consequence is favorable.

## 5. Required attributes
- `consequence_ref`, `comparator_ref` (option, baseline or objective), `value_model_ref`, `magnitude` with unit and contrast type (absolute or relative), `uncertainty`, `population_or_system`, `horizon` (BCSO:0232), `evidence_ref`, `time`.

## 6. Connections
- is_a Outcome assessment (release parent, M02).
- has utility (BCSOR:089) BCSO:0267 Utility: deaths averted, or quality-adjusted life years gained.
- has estimand (BCSOR:085) BCSO:0261 Causal effect: the risk difference in 28-day death from bleeding, tranexamic acid against placebo, in bleeding trauma patients.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: the confidence interval and the doubt about applying a trial population to this patient.
- evidence for (BCSOR:029) BCSO:0140 Intervention rationale: the benefit supports giving tranexamic acid early.
- ends at (BCSOR:069) BCSO:0232 Outcome horizon: 28 days in the trial; a different horizon could give a different answer.

## 7. Domain profile bindings
Not warranted: benefit is a value-laden assessment with no clean code in clinical terminologies; trial outcome codes describe the outcome measured, not its valuation.

## 8. Physiological exemplar
In CRASH-2, tranexamic acid given to bleeding trauma patients within 8 hours reduced all-cause death at 28 days from 16.0 to 14.5 percent (relative risk 0.91) and death due to bleeding from 5.7 to 4.9 percent (relative risk 0.85) [S1, high]. An exploratory analysis found the benefit concentrated in early treatment, largest within 1 hour [S2, moderate]. The mechanism is inhibition of fibrinolysis, which limits clot breakdown at bleeding sites. [S3, high]

## 9. Failure and pathophysiology
Reasoning about benefit fails when a surrogate response is taken for a benefit (a higher blood pressure with crystalloid is not improved survival), when a relative risk is presented without the baseline risk, when a population benefit is assumed for a patient outside the trial population, and when benefit is assessed without assessing harm (A21) [S3, high] [authoring judgment].

## 10. Observables and measurement
Benefit is assessed, not observed. Its inputs are outcome measurements (deaths, transfusion volume in units, time to haemostasis in minutes) in the compared groups. Contrast measures: absolute risk difference, relative risk, number needed to treat, quality-adjusted life years. [S4, high]

## 11. Temporal behaviour
A benefit is tied to a horizon and to timing of the intervention. Tranexamic acid's benefit falls with delay from injury [S2, moderate]. In PROPPR, a 1:1:1 plasma, platelet and red-cell ratio reduced death from exsanguination at 24 hours without a significant difference in all-cause mortality at 24 hours or 30 days, so the benefit seen depends on the horizon chosen [S5, high].

## 12. Clinical reasoning use
Question: against what, and by how much, is this option better for this patient? The error from ignoring the class is acting on a favourable response or a relative effect without asking about the comparator, the baseline risk or the horizon. [authoring judgment]

## 13. Intervention and pharmacological evidence
- Tranexamic acid in bleeding trauma patients reduces death due to bleeding, with the benefit greatest when given early [Evidence: RCT] [S1, high] [S2, moderate]. Guidelines recommend it as early as possible and within 3 hours of injury [Evidence: guideline] [S3, high].
- A balanced high-ratio transfusion strategy reduces early death from exsanguination [Evidence: RCT] [S5, high].

## 14. Non-biological realization
The estimated lift in conversion from an online A/B test, assessed against the control arm under a revenue value model. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
B = g(Y^a, Y^c; V), where Y^a and Y^c are outcome distributions under the option and the comparator (or Y^c replaced by an objective level), V the value model, and g a contrast (difference, ratio, or difference in expected utility). With a counterfactual comparator, B estimates the causal effect E[V(Y^a)] − E[V(Y^c)] for a declared population and horizon [S4, high]. B is reported with an interval, not a point alone.

## 16. Parameters and ranges
- CRASH-2 relative risk, all-cause death at 28 days | RR_all | 0.91 | ratio | [S1, high]
- CRASH-2 relative risk, death due to bleeding | RR_bleed | 0.85 | ratio | [S1, high]
- recommended latest start of tranexamic acid after injury | t_TXA_max | 3 | h | [S3, high]

## 17. Computational realization
A `Benefit` assessment object linked to an option, a comparator, a value model and evidence. RT05 reads it beside the matching harm assessment when evaluating options; the runtime refuses to rank on benefit alone when a harm assessment is required and missing (A21), and treats an unknown benefit as UNKNOWN, not zero (A12). RT12 records the benefit estimate and its version for each decision. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate names benefit in its source basis or takes it directly as an argument.

## 19. Executable check
`validate_benefit(b)` confirms consequence, comparator, value model, magnitude with unit, uncertainty and horizon. It refuses a benefit with no comparator, refuses a causal estimand claim without a declared population and horizon (A49), and refuses a recommendation that cites benefit without a concurrent harm assessment.

## 20. Falsifier
If assessments that declared comparator, value model and horizon gave decisions no better calibrated to outcomes than assessments that reported only the observed response, the separation of benefit from response would add nothing.

## 21. Competency questions
- Benefit against which comparator, under which value model, at which horizon?
- Does the benefit hold for this patient, or only for the trial population?
- What is the matching harm, assessed on the same scale and horizon?

## 22. Axiom bindings
- A21 Adverse response monitoring: benefit and harm are monitored and assessed concurrently.
- A46 Outcome realization distinction: the assessment of benefit is separate from the outcome realized.
- A49 Estimand declaration: a causal benefit identifies estimand, population, contrast, outcome, horizon and uncertainty.
- A51 Decision objective explicitness: a recommendation names its benefits as well as its harms.

## 23. Source register
- S1: CRASH-2 trial collaborators, 2010, Effects of tranexamic acid on death, vascular occlusive events, and blood transfusion in trauma patients with significant haemorrhage (CRASH-2): a randomised, placebo-controlled trial, Lancet 376(9734):23 to 32.
- S2: CRASH-2 collaborators (Roberts I et al.), 2011, The importance of early treatment with tranexamic acid in bleeding trauma patients: an exploratory analysis of the CRASH-2 randomised controlled trial, Lancet 377(9771):1096 to 1101.
- S3: Rossaint R et al., 2023, The European guideline on management of major bleeding and coagulopathy following trauma: sixth edition, Critical Care 27:80.
- S4: Hernán MA and Robins JM, Causal Inference: What If, 2020, Chapman and Hall/CRC, Boca Raton (chapter/page not verified); bibliographic details not web-verified on 2026-12-18 (search budget exhausted); flagged for a later check.
- S5: Holcomb JB et al., 2015, Transfusion of plasma, platelets, and red blood cells in a 1:1:1 vs a 1:1:2 ratio and mortality in patients with severe trauma: the PROPPR randomized clinical trial, JAMA 313(5):471 to 482.

## 24. Known gaps and limitations
Release finding (inherited from RC-2.2): there is no relation from an assessment to the outcome realization it assesses ("assesses"), so the link from a benefit to the realized outcome is carried as an attribute. BCSOR:085 has estimand is defined for causal effect estimates; using it from a benefit is valid only when the comparator is counterfactual, and benefits against an objective have no estimand. The release parent Outcome assessment fits benefits of realized outcomes better than expected (prospective) benefits used in decisions; profiles should state which.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0.
