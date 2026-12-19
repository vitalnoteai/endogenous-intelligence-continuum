---
id: BCSO:0787
label: Incidence
module: M26
parent: BCSO:0241
constraints: A12, A42, A43, A45, A54
predicates: none
links:
  - BCSOR:103 BCSO:0790 | is about: incidence is computed over a population at risk, which supplies the denominator
  - BCSOR:103 BCSO:0188 | is about: incidence is always of a named condition with a case definition for new cases
  - BCSOR:101 BCSO:0474 | derived from: an incidence estimate is computed from a dataset of followed members and their onset times
  - BCSOR:101 BCSO:0778 | derivation of: in a steady state, prevalence follows from incidence rate and mean duration
  - BCSOR:101 BCSO:0129 | derivation of: the average risk over a period is estimated by the incidence proportion in a closed population
  - BCSOR:108 BCSO:0230 | incidence refers to a stated period of observation
  - BCSOR:079 BCSO:0242 | an incidence rate has a unit of cases per person-time; an incidence proportion is unitless
  - BCSOR:032 BCSO:0104 | an incidence estimate carries uncertainty from sampling and case ascertainment
---
# BCSO:0787 Incidence

## 1. Identity
ID BCSO:0787, label Incidence, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0241 Quantity value. Tier 2.
Definition (RC-3.0 additions): "The occurrence of new cases in a population at risk during a stated period, expressed as a proportion or a rate per person-time."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information content entity: a quantity value computed over a population at risk. Parent Quantity value fits the expressed value; the definition begins "the occurrence of new cases", which is the event pattern being measured; field 24. Two measures fall under it: incidence proportion (cumulative incidence, average risk) and incidence rate (cases per person-time) [S1, high].

## 3. Scope and distinctions
An instance names the condition with case definition, the population at risk, the period, the measure type and the value with uncertainty. Example: 30-day incidence of acute kidney injury among resuscitated haemorrhagic shock patients without kidney injury at admission.
- Prevalence BCSO:0778: existing cases at a point or period. Test: incidence counts only onsets in the period among those free of the condition at entry.
- Risk BCSO:0129: probability for an individual or group over a horizon. Test: incidence proportion estimates average risk in a closed population; a rate is not a probability.
- Reproduction number BCSO:0796: secondary cases per case. Test: incidence counts new cases per population at risk, regardless of source.
- Rate of change BCSO:0224: a derivative of a variable. Test: an incidence rate is events over person-time, not the change of a state variable.

## 4. Necessary conditions
- A population at risk (denominator).
- A case definition with onset time (numerator).
- A stated period. Without any one the measure is undefined.

## 5. Required attributes
- `population_at_risk_ref`, `condition_ref` with case definition, `period`, `measure_type` (proportion or rate), `numerator`, `denominator` (count or person-time), `value`, `unit`, `confidence_interval`, `ascertainment_method`, `dataset_ref`.

## 6. Connections
- is_a BCSO:0241 Quantity value (RC-3.0 parent).
- is about (BCSOR:103) BCSO:0790 Population at risk: shock patients without kidney injury at entry.
- is about (BCSOR:103) BCSO:0188 Clinical condition: acute kidney injury by a stated definition.
- derived from (BCSOR:101) BCSO:0474 Dataset: a trauma registry with daily creatinine.
- derivation of (BCSOR:101) BCSO:0778 Prevalence: steady-state relation with duration.
- derivation of (BCSOR:101) BCSO:0129 Risk: incidence proportion as average risk.
- has horizon (BCSOR:108) BCSO:0230 Observation window: 30 days.
- has unit (BCSOR:079) BCSO:0242 Unit of measure: per 1000 person-days.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty: confidence interval.

## 7. Domain profile bindings
Not warranted: incidence is a computed epidemiological measure with no clean clinical terminology code; it binds through its population, condition and dataset.

## 8. Physiological exemplar
Worked example, not data: 400 resuscitated haemorrhagic shock patients without kidney injury at admission are followed 30 days; 60 develop acute kidney injury. Incidence proportion = 60 / 400 = 0.15 over 30 days. If they contribute 10,000 person-days at risk, the incidence rate is 6 per 1000 person-days [S1, high]. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: including prevalent cases in numerator or denominator; quoting a proportion without its period; mixing proportions and rates; comparing incidences with different case ascertainment (surveillance intensity raises apparent incidence) [S1, high]. [authoring judgment]

## 10. Observables and measurement
Onset times of new cases and entry, exit and censoring times of members, from cohorts, registries or surveillance; with a confidence interval (Poisson for rates, binomial for proportions) [S1, high].

## 11. Temporal behaviour
Incidence changes with exposure, susceptibility and prevention; it reacts to a preventive intervention faster than prevalence, which also depends on duration [S1, high].

## 12. Clinical reasoning use
Question: how often do new cases arise in people like this, over what period? It is the target of primary prevention and the basis of absolute risk; ignoring it confuses burden (prevalence) with occurrence [S1, high]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Primary prevention is defined by its effect on incidence; trials report incidence in each arm, and the absolute risk reduction is the difference in incidence proportions [Evidence: expert consensus] [S1, high].

## 14. Non-biological realization
New-fault rate per instance-hour across a fleet of deployed agents, computed over instances not already in the fault state. Mapping kind: identity/reuse (the measure is domain-neutral); TM0. [authoring judgment]

## 15. Mathematical representation
Incidence proportion CI(T) = A / N_0, with A new cases in period T among N_0 at risk at start (closed population). Incidence rate IR = A / PT, with PT person-time at risk. Under a constant rate, CI(T) = 1 − exp(−IR · T), about IR · T when small. Steady state: P / (1 − P) = IR × D̄ [S1, high].

## 16. Parameters and ranges
- incidence proportion | CI_inc | A / N_0 | proportion | [S1, high]
- incidence rate | IR | A / PT | cases per person-time | [S1, high]
- worked example 30-day incidence proportion of acute kidney injury | CI_AKI_example | 0.15 | proportion | [authoring judgment]

## 17. Computational realization
An `Incidence` value with population at risk, condition, period, type and interval. RT04 (type and unit checker) refuses adding a rate to a proportion and checks person-time units; RT05 (semantic validator) refuses an incidence whose denominator includes prevalent cases; RT07 (reasoning engine) converts rate to period risk under a declared assumption. [authoring judgment]

## 18. Predicate roles
No predicate names Incidence. Incidence estimates used as baseline risk for a decision enter P006 EvidenceSufficient for scope and freshness; the rate of new failures after recovery is the population counterpart of P011 Recurrence [S2, high]. [authoring judgment]

## 19. Executable check
`validate_incidence(i)` refuses one with no period, refuses a rate with no person-time denominator, refuses a proportion outside 0 to 1, refuses counting cases present at entry, and refuses comparing two incidences with different case definitions without a declared mapping.

## 20. Falsifier
If incidence proportions in closed cohorts did not predict the share of new members who develop the condition in a later comparable period, the class would not be serving as an occurrence measure.

## 21. Competency questions
- How many new cases arise per person-time, or what proportion over the period, among those at risk?
- Is the value a proportion or a rate, and over what period?
- How does incidence differ between exposed and unexposed or between arms?

## 22. Axiom bindings
- A12 Uncertainty explicitness: incidence carries its interval; missing data are not filled silently.
- A42 Measurement determinacy: the measure type, denominator and period are declared.
- A43 Unit compatibility: rates and proportions are not combined.
- A45 Reference contextuality: the population at risk is named.
- A54 Aggregation transparency: the rule from onsets and person-time to the value is explicit.

## 23. Source register
- S1: Rothman KJ, Greenland S and Lash TL, 2008, Modern Epidemiology, 3rd edition, Lippincott Williams and Wilkins; measures of occurrence, incidence rate and incidence proportion (page to confirm).
- S2: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P011.

## 24. Known gaps and limitations
Release finding: the definition begins "the occurrence of new cases", an event pattern, while the parent Quantity value makes incidence a value; the same tension as Prevalence BCSO:0778. A Tier 2 or 3 "Epidemiological measure" class would hold the measure definition. The class merges two quantity kinds (proportion and rate) that have different units; profiles must declare which. The derivation of Prevalence closes the wanted link named in the Prevalence record.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
