---
id: BCSO:0778
label: Prevalence
module: M26
parent: BCSO:0241
constraints: A12, A42, A45, A54
predicates: none
links:
  - BCSOR:103 BCSO:0777 | is about: prevalence is computed over a defined population, which supplies the denominator
  - BCSOR:103 BCSO:0188 | is about: prevalence is always of a named condition with a case definition
  - BCSOR:101 BCSO:0474 | derived from: a prevalence estimate is computed from a dataset of members classified as cases or non-cases
  - BCSOR:101 BCSO:0377 | derivation of: predictive values are derived from sensitivity, specificity and the prevalence in the tested population
  - BCSOR:101 BCSO:0122 | derivation of: a pretest probability is often set from the prevalence in a population matching the patient
  - BCSOR:032 BCSO:0104 | a prevalence estimate carries uncertainty from sampling and case ascertainment
  - BCSOR:108 BCSO:0230 | prevalence refers to a point in time or a period, which must be declared
  - BCSOR:080 BCSO:0243 | prevalence is a proportion on a 0 to 1 scale (or percent), not a rate
---
# BCSO:0778 Prevalence

## 1. Identity
ID BCSO:0778, label Prevalence, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0241 Quantity value. Tier 1.
Definition (RC-3.0 additions): "The proportion of a population that has a condition at a point or during a period."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information content entity: a quantity value (a proportion) computed over a population. Parent Quantity value fits, as the value of a population-level measure; the measure itself (prevalence as a quantity kind) is not separated in the class. [authoring judgment]

## 3. Scope and distinctions
An instance names the condition (with case definition), the population, the time (point or period) and the value with uncertainty. Example: the proportion of adult major trauma patients taking a beta-blocker at admission; the proportion of a fleet of deployed agents in a degraded state today.
- Incidence: new cases per person-time or per population at risk over a period; prevalence counts existing cases. In a steady state, prevalence odds equal incidence rate times mean duration [S1, high].
- Risk BCSO:0129: the probability of a future event for an individual or group; prevalence is a present proportion.
- Prior belief BCSO:0122: a probability for one case; it may be set from prevalence but is a different object.
- Predictive value BCSO:0377: depends on prevalence; it is not prevalence.

## 4. Necessary conditions
- A defined population (denominator).
- A case definition for the condition (numerator).
- A time reference: a point or a period. Without any one, the proportion is undefined.

## 5. Required attributes
- `population_ref`, `condition_ref` with case definition, `time_point` or `period`, `numerator`, `denominator`, `value` (0 to 1), `confidence_interval`, `ascertainment_method`, `dataset_ref`.

## 6. Connections
- is_a BCSO:0241 Quantity value (RC-3.0 parent).
- is about (BCSOR:103) BCSO:0777 Population: the denominator.
- is about (BCSOR:103) BCSO:0188 Clinical condition: the numerator's case definition.
- derived from (BCSOR:101) BCSO:0474 Dataset: a registry or survey.
- derivation of (BCSOR:101) BCSO:0377 Predictive value: PPV and NPV computed from sensitivity, specificity and prevalence.
- derivation of (BCSOR:101) BCSO:0122 Prior belief: pretest probability.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: confidence interval.
- has horizon (BCSOR:108) BCSO:0230 Observation window: point or period.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: proportion.

## 7. Domain profile bindings
Not warranted: prevalence is a computed epidemiological measure with no clean clinical terminology code; it binds through its population, condition and dataset rather than through a code of its own.

## 8. Physiological exemplar
About 15 percent of the world's population lives with some form of disability [S3, high]. For the shock exemplar: if a test for occult haemorrhage has sensitivity 0.90 and specificity 0.90, its positive predictive value is about 0.08 at prevalence 0.01 and 0.90 at prevalence 0.50; the same test means very different things in a low-risk clinic and a trauma bay [S2, high]. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: ignoring prevalence when interpreting a positive test (base-rate neglect) [S2, high]; using a prevalence from one population as the prior for a patient from another (A45); confusing prevalence with incidence; and counting only diagnosed cases, so prevalence tracks case finding rather than disease [S1, high].

## 10. Observables and measurement
Numerator (cases) over denominator (population members) at the declared time, from a survey, registry or screening programme, with a confidence interval; the case-ascertainment method changes the value [S1, high].

## 11. Temporal behaviour
Prevalence rises with incidence and with duration: a treatment that prolongs survival without cure raises prevalence [S1, high]. Point and period prevalence differ for conditions that come and go.

## 12. Clinical reasoning use
Question: how common is this condition in a population like this patient? It sets the pretest probability and so the meaning of every test result. Ignoring it overcalls disease in low-prevalence settings [S2, high].

## 13. Intervention and pharmacological evidence
Not warranted: prevalence is a population measure, not something treated directly; interventions act on incidence or duration, whose evidence belongs to those interventions' records.

## 14. Non-biological realization
The fraction of a fleet of deployed agents currently in a degraded state, which sets the prior for interpreting a monitoring alert. Mapping kind: identity/reuse (the proportion is domain-neutral); TM0. [authoring judgment]

## 15. Mathematical representation
P(t) = C(t) / N(t) for point prevalence, with C cases and N members at t; period prevalence P(T) = C(T) / N(T) over interval T. Steady state: P / (1 − P) = I × D̄ with incidence rate I and mean duration D̄ [S1, high]. PPV = Se·P / (Se·P + (1 − Sp)(1 − P)) [S2, high].

## 16. Parameters and ranges
- global proportion of people living with disability, 2011 estimate | P_dis | about 15 | percent | [S3, high]
- worked example PPV at prevalence 0.01, sensitivity and specificity 0.90 | PPV_low | about 0.083 | proportion | [authoring judgment]
- worked example PPV at prevalence 0.50, sensitivity and specificity 0.90 | PPV_high | 0.90 | proportion | [authoring judgment]

## 17. Computational realization
A `Prevalence` value with population, condition, time and interval. RT04 (type and unit checker) refuses mixing a proportion with a rate; RT07 (reasoning engine) uses it as a prior when computing post-test probabilities; RT05 (semantic validator) flags its use as a prior for a patient outside its population. [authoring judgment]

## 18. Predicate roles
No predicate names Prevalence. As the prior that sets predictive value, it feeds evidence evaluation in P006 EvidenceSufficient and decision thresholds read by P018 MechanismMatched [S4, high]. [authoring judgment]

## 19. Executable check
`validate_prevalence(p)` refuses a value outside 0 to 1, refuses one with no population, case definition or time reference, refuses treating a rate per person-time as a prevalence, and returns UNKNOWN rather than a default prior when no matching prevalence exists (A12).

## 20. Falsifier
If predictive values computed from local prevalence did not track observed proportions of true positives across settings better than predictive values ignoring prevalence, the role this record gives prevalence would be wrong.

## 21. Competency questions
- What proportion of this population has the condition, at what time, and by what case definition?
- What pretest probability does that give for this patient, and is the patient in that population?
- How does this prevalence change the predictive value of the test result in hand?

## 22. Axiom bindings
- A12 Uncertainty explicitness: a missing prevalence is not replaced by a silent default.
- A42 Measurement determinacy: the value declares its quantity kind (proportion), denominator, time and method.
- A45 Reference contextuality: a prevalence names its population.
- A54 Aggregation transparency: the counting rule from members to proportion is explicit.

## 23. Source register
- S1: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins; measures of occurrence, prevalence, incidence and duration (page to confirm).
- S2: Altman DG and Bland JM, 1994, Diagnostic tests 2: predictive values, BMJ 309(6947):102.
- S3: World Health Organization and World Bank, 2011, World Report on Disability, Geneva: WHO.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P018.

## 24. Known gaps and limitations
The parent Quantity value makes a prevalence a value, so "prevalence of hypertension in adults" as a measure definition (without a value) has no class; a Tier 2 "Epidemiological measure" or "Incidence" class would help. Wanted link: BCSOR:101 BCSO:0787 Incidence, Tier 2 (derived from: steady-state prevalence follows from incidence and duration). Predictive value BCSO:0377 is being written concurrently; the derivation link from this side is honest whether or not it links back.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0: coherent specification only.
