---
id: BCSO:0491
label: Health-adjusted time measure
module: M17
parent: BCSO:0234
constraints: A34, A46, A52, A54
predicates: none
links:
  - BCSOR:101 BCSO:0267 | derived from: health-state utilities (QALY) or disability weights (DALY) weight each period of time
  - BCSOR:101 BCSO:0222 | derived from: the duration spent in each health state
  - BCSOR:095 BCSO:0277 | aggregated by: a declared rule summing weighted time, with or without discounting
  - BCSOR:080 BCSO:0243 | has scale: QALYs are on an interval scale anchored at 0 (dead) and 1 (full health)
  - BCSOR:104 BCSO:0233 | assesses: the measure summarizes a realized or modelled outcome trajectory
  - BCSOR:103 BCSO:0785 | is about: DALYs count years lived with disability and years of life lost
---
# BCSO:0491 Health-adjusted time measure

## 1. Identity
ID BCSO:0491, label Health-adjusted time measure, module M17 Decision, Objective & Value Semantics, release parent BCSO:0234 Outcome assessment, tier 2.
Release definition (RC-3.0 draft): "A summary outcome measure combining time with a valuation of functional state, so time in reduced function counts less than full function (e.g. QALY, DALY)."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
An information content entity: a summary measure computed over a trajectory of health states. Parent Outcome assessment fits when it is applied to a realized trajectory. It is often applied to modelled, expected trajectories instead (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the measure (QALY, DALY, HALE), the valuation set (EQ-5D tariff, GBD disability weights), the trajectory, the horizon and discounting. Lifetime QALYs gained by surviving septic shock with residual disability is one.
- Utility BCSO:0267: the valuation of a state. Test: the measure integrates utility over time.
- Effect measure BCSO:0481: the scale for contrasting groups. Test: incremental QALYs are an effect on this measure.
- Disability BCSO:0785: the state valued by DALY weights.
- QALY versus DALY: QALYs count health gained (higher is better), weighted by utility; DALYs count health lost (higher is worse), weighted by disability [S1, high] [S2, high].

## 4. Necessary conditions
- A trajectory of time in health states.
- A valuation of each state on a declared scale.
- Aggregation of valued time into one number.

## 5. Required attributes
- `measure_type` (QALY, DALY, other), `valuation_set` with source and version, `trajectory[]` (state, duration), `horizon`, `discount_rate`, `population` whose preferences were used, `uncertainty`.

## 6. Connections
- is_a BCSO:0234 Outcome assessment (release parent).
- derived from (BCSOR:101) BCSO:0267 Utility and BCSO:0222 Duration.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule.
- has scale (BCSOR:080) BCSO:0243 Measurement scale.
- assesses (BCSOR:104) BCSO:0233 Outcome realization.
- is about (BCSOR:103) BCSO:0785 Disability.
- Incoming: Economic evaluation BCSO:0488 is derived from it.

## 7. Domain profile bindings
Not warranted: the measures are named methods rather than coded concepts. Valuation sets (for example EQ-5D national value sets, GBD disability weights) belong in a health-economics or population-health profile.

## 8. Physiological exemplar
Not a physiological quantity. Clinical case: one year in full health is 1 QALY. Two years at utility 0.5 is also 1 QALY, with utilities anchored at 1 for full health and 0 for dead, and negative values allowed for states worse than dead [S1, high]. DALY = YLL + YLD, years of life lost to premature death plus years lived with disability weighted by severity [S2, high]. NICE prefers EQ-5D for measuring health-related quality of life in adults [S3, high].

## 9. Failure and pathophysiology
Reasoning failures: mixing value sets or anchors; treating QALY differences as interval-scale when the valuation method does not support it; ignoring that QALY maximization can disadvantage people with disabilities or short life expectancy (A52) [S1, moderate]. Comparing DALY estimates across Global Burden of Disease rounds, which changed age weighting and discounting, is another error [S2, moderate].

## 10. Observables and measurement
Health states measured by a descriptive system (EQ-5D) and converted to utilities by a population value set; durations from survival data or models [S1, high] [S3, high].

## 11. Temporal behaviour
Accumulates over the horizon; future QALYs are discounted in reference cases (3.5 percent per year at NICE) [S3, high].

## 12. Clinical reasoning use
Question: how much healthy time does an option add, counting both survival and function? It allows comparison of interventions that extend life with those that improve function. Ignoring it compares survival-only outcomes and undervalues rehabilitation and symptom relief. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a health-adjusted time measure is an outcome metric; interventions are evaluated with it rather than acting on it, so evidence belongs to the evaluations that use it.

## 14. Non-biological realization
Quality-weighted uptime or capability-adjusted service-years across an agent fleet: time in degraded modes counts less than time at full capability [authoring judgment]. Mapping kind: structural (time integrated with a state weight); TM0.

## 15. Mathematical representation
QALY = ∫_0^H u(s(t)) · e^{−ρt} dt, or discretely Σ_i u_i · Δt_i / (1 + r)^{t_i}, with u from a valuation set (u = 1 full health, 0 dead). DALY = YLL + YLD, with YLL = Σ deaths × standard life expectancy at age of death, and YLD = Σ prevalence (or incidence) × disability weight × duration [S1, high] [S2, high].

## 16. Parameters and ranges
- utility anchor for full health | u_full | 1 | dimensionless | [S1, high]
- utility anchor for dead | u_dead | 0 | dimensionless | [S1, high]
- disability weight range | DW | 0 to 1 | dimensionless | [S2, high]
- NICE discount rate for health effects | r_health_NICE | 3.5 | percent per year | [S3, high]

## 17. Computational realization
A `HealthAdjustedTime` value `{measure_type, valuation_set, trajectory, horizon, discount_rate, population, value, uncertainty}`. RT04 (type and unit checker) refuses adding QALYs to DALYs or values from different value sets without declared conversion; RT05 (semantic validator) refuses a QALY with no value set or anchors. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names this measure in its source basis, and it serves evaluation and policy rather than state predicates.

## 19. Executable check
`check_hatm(m)` refuses a measure with no valuation set, refuses arithmetic between QALYs and DALYs, and refuses discounting without a declared rate.

## 20. Falsifier
If two trajectories with the same states, durations, value set and discount rate produced different values, the measure would be underspecified.

## 21. Competency questions
- Which valuation set and whose preferences weight the time?
- Is the measure counting health gained (QALY) or health lost (DALY)?
- What horizon and discount rate were used?

## 22. Axiom bindings
- A34 Semantic determinacy: anchors, value set and units are needed for computation.
- A46 Outcome realization distinction: the measure summarizes an outcome; it is not the outcome itself.
- A52 Value plurality: a single QALY total embeds contested value judgments.
- A54 Aggregation transparency: the rule combining time and weights must be stated.

## 23. Source register
- S1: Weinstein MC, Torrance G and McGuire A, 2009, QALYs: the basics, Value in Health 12(Suppl 1):S5 to S9.
- S2: Murray CJL, 1994, Quantifying the burden of disease: the technical basis for disability-adjusted life years, Bulletin of the World Health Organization 72(3):429 to 445.
- S3: National Institute for Health and Care Excellence, 2022, NICE health technology evaluations: the manual, process and methods guide PMG36.

## 24. Known gaps and limitations
Release finding: parent Outcome assessment (A46: assessing a realized outcome) fits QALYs observed in a trial but not modelled, expected QALYs, which are predictions. The definition's "valuation of functional state" covers utilities (preference-based) and disability weights (severity-based) that differ in meaning. Sources were cited from knowledge and not opened in this session.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 tier 2. CM0: coherent specification only, not independently reviewed or tested.
