---
id: BCSO:0377
label: Predictive value
module: M08
parent: BCSO:0387
constraints: A12, A45, A53
predicates: none
links:
  - BCSOR:027 BCSO:0778 | moderated by: predictive values change with the prevalence of the target condition in the tested population
  - BCSOR:117 BCSO:0119 | quality of: the predictive value of a test result in a stated population
  - BCSOR:117 BCSO:0373 | quality of: the positive predictive value of an alert stream, the share of alerts that are true
  - BCSOR:064 BCSO:0123 | maps to: a PPV or NPV is the posterior probability for a patient drawn at random from the stated population
  - BCSOR:032 BCSO:0104 | has uncertainty: the confidence interval, wide when positives are few
---
# BCSO:0377 Predictive value

## 1. Identity
ID BCSO:0377, label Predictive value, module M08 Diagnostic Reasoning, release parent BCSO:0387 Diagnostic accuracy (RC-3.0 draft, Tier 1).
Definition: "A diagnostic accuracy measure giving the probability of the target condition given a positive (PPV) or negative (NPV) result, dependent on prevalence."
Development record. The RC-3.0 draft definition controls.

## 2. Ontological category
A quality of a test-or-alert in a population, valued as a conditional probability. Unlike sensitivity and specificity it is a property of the test-population pair by construction, since it changes with prevalence. Parent Diagnostic accuracy fits. [authoring judgment]

## 3. Scope and distinctions
An instance is PPV or NPV for (test, cut-off, target, population with its prevalence): "Epic Sepsis Model alert at score ≥ 6, sepsis prevalence 7 percent: PPV 12 percent, NPV 95 percent".
- Diagnostic sensitivity BCSO:0374 and specificity BCSO:0375: conditioned on true state; PV is conditioned on the result.
- Posterior belief BCSO:0123: the belief for one patient, which uses that patient's own prior. PV equals the posterior only when the patient's prior equals the population prevalence.
- Prevalence BCSO:0778: an input to PV, not part of it.
- Precision in machine learning is PPV.

## 4. Necessary conditions
- A test with a binary result at a declared positivity criterion.
- A population with a known or assumed prevalence of the target.
- Remove the prevalence and PV cannot be stated; a PV with no population is meaningless.

## 5. Required attributes
- `kind` (PPV | NPV), `estimate`, `ci95`, `prevalence` and how it was obtained, `se` and `sp` if derived, `positivity_criterion`, `target_condition`, `population` (A45), `source_ref`.

## 6. Connections
- is_a BCSO:0387 Diagnostic accuracy (release parent).
- moderated by (BCSOR:027) BCSO:0778 Prevalence: the defining dependency.
- quality of (BCSOR:117) BCSO:0119 Diagnostic test.
- quality of (BCSOR:117) BCSO:0373 Alert: alert PPV is what staff experience; its reciprocal is the number of alerts to evaluate per true case.
- maps to (BCSOR:064) BCSO:0123 Posterior belief: PV is the posterior at prior = prevalence.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
Not warranted: predictive values are population-level performance statistics, not record-level clinical concepts with terminology codes.

## 8. Physiological exemplar
Massive-transfusion screen with Se 0.75 and Sp 0.86 (ABC score ≥ 2) [S1, moderate]. By Bayes' theorem: at prevalence 5 percent of all trauma activations, PPV = 0.0375 / (0.0375 + 0.133) ≈ 0.22 and NPV ≈ 0.985; in a hypotensive subgroup with prevalence 20 percent, PPV ≈ 0.57 and NPV ≈ 0.93. The same score is "mostly wrong when positive" in the first population and "right more often than not" in the second [authoring judgment, prevalences illustrative]. The Epic Sepsis Model at score ≥ 6 had PPV 12 percent and NPV 95 percent at a sepsis prevalence of 7 percent; about eight alerted patients must be evaluated per true sepsis case [S2, high].

## 9. Failure and pathophysiology
Base-rate neglect: reading a positive result from a sensitive, specific test as near-certain disease in a low-prevalence population [S3, high]. Transporting a PPV from a high-prevalence referral cohort to a screening population overstates it. A falling PPV in deployment with stable Se and Sp signals a prevalence change (label shift), not necessarily model decay. [authoring judgment]

## 10. Observables and measurement
Directly as TP/(TP+FP) and TN/(TN+FN) in a cohort sample of the intended population; or derived from Se, Sp and a stated prevalence. PV cannot be read off a case-control study, because its prevalence is set by design [S4, high].

## 11. Temporal behaviour
PV moves with seasonal and epidemic prevalence (for example influenza or COVID-19 surges change the PPV of fever-based screens), and with case-mix changes during a shift or a mass-casualty event. [authoring judgment]

## 12. Clinical reasoning use
Question: given this result, how likely is the condition in this patient group? It is what the decision maker needs per result. The error from ignoring it is overcalling positives in low-prevalence settings and underweighting negatives in high-prevalence ones [S3, high].

## 13. Intervention and pharmacological evidence
Not warranted: predictive value is changed by the tested population and the threshold, not by any drug or procedure given to the patient.

## 14. Non-biological realization
Precision and negative predictive value of a security alerting system; the fraction of pages that are real incidents falls as attacks become rarer, even with an unchanged detector. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
With prevalence π: PPV = Se·π / (Se·π + (1 − Sp)(1 − π)); NPV = Sp(1 − π) / (Sp(1 − π) + (1 − Se)π) [S4, high]. Odds form: post-test odds = π/(1 − π) × LR± [S3, high]. Number needed to evaluate = 1/PPV.

## 16. Parameters and ranges
- Epic Sepsis Model PPV at score ≥ 6 | PPV_ESM | 0.12 | proportion | [S2, high]
- Epic Sepsis Model NPV at score ≥ 6 | NPV_ESM | 0.95 | proportion | [S2, high]
- sepsis prevalence in the Epic Sepsis Model validation cohort | pi_ESM | 0.07 | proportion of hospitalizations | [S2, high]
- illustrative massive-transfusion prevalence, all trauma activations | pi_MT | 0.05 | proportion | [authoring judgment]
- ABC score ≥ 2 PPV at pi_MT, derived | PPV_ABC | about 0.22 | proportion | [authoring judgment]

## 17. Computational realization
A `PredictiveValue` object computed by RT07 (reasoning engine) from a `DiagnosticAccuracy` object and the current population prevalence, never stored without the prevalence used. RT11 (monitor) tracks realized alert PPV; a PPV drop with stable Se and Sp is routed as a possible prevalence change. RT05 (semantic validator) refuses a PV derived from a case-control design. [authoring judgment]

## 18. Predicate roles
Not warranted: no UBSRL predicate names BCSO:0377 in its source basis, and predictive values enter predicates only through posterior belief.

## 19. Executable check
`validate_predictive_value(pv)` requires kind, prevalence and population. It refuses a PV without a prevalence, refuses one whose derived value from Se, Sp and π differs from the stated value beyond rounding, and refuses PV from a case-control sample.

## 20. Falsifier
If the share of positive results that were true positives in a cohort of the stated population and prevalence differed from the computed PPV beyond sampling error, the record's Se, Sp or prevalence would be wrong.

## 21. Competency questions
- Given a positive (or negative) result here, what is the probability of the target condition?
- How many alerts must be evaluated to find one true case?
- How will PPV change if prevalence doubles?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a negative from a test with NPV below 1 is not "normal".
- A45 Reference contextuality: predictive values name the population and prevalence they apply to.
- A53 Scale binding: PV is a population-scale quantity; applying it to one patient requires that patient's prior to match.

## 23. Source register
- S1: Nunez TC et al., 2009, Early prediction of massive transfusion in trauma: simple as ABC?, Journal of Trauma 66(2):346 to 352; values to confirm against the paper.
- S2: Wong A et al., 2021, External validation of a widely implemented proprietary sepsis prediction model in hospitalized patients, JAMA Internal Medicine 181(8):1065 to 1070.
- S3: Sox HC, Higgins MC and Owens DK, 2013, Medical Decision Making, 2nd edition, Wiley-Blackwell, chapter 4 (Bayes' theorem); edition and page to confirm.
- S4: Altman DG and Bland JM, 1994, Diagnostic tests 2: predictive values, BMJ 309(6947):102.

## 24. Known gaps and limitations
Release finding: the definition fixes "dependent on prevalence" correctly, but the class sits under a parent described as a quality of a test independent of prevalence in common teaching; PV is the member of the accuracy family that is most a property of the population. There is no "computed from" relation, so PV's derivation from Se, Sp and BCSO:0778 is carried in field 15; BCSOR:064 maps to is used for the PV-posterior equivalence and is weaker than wanted.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
