---
id: BCSO:0788
label: Outcome disparity
module: M26
parent: BCSO:0234
constraints: A12, A37, A45, A49, A52, A54
predicates: none
links:
  - BCSOR:103 BCSO:0800 | is about: an outcome disparity compares two or more declared subpopulations
  - BCSOR:103 BCSO:0457 | is about: a disparity may concern access to service rather than a health outcome
  - BCSOR:080 BCSO:0243 | a disparity is stated on a declared scale, absolute (difference) or relative (ratio), which can disagree in direction of change
  - BCSOR:116 BCSO:0251 | conditions on: a disparity states which variables it is adjusted for, since adjustment changes its meaning
  - BCSOR:032 BCSO:0104 | a disparity estimate carries sampling and measurement uncertainty
  - BCSOR:029 BCSO:0451 | evidence for: a disparity is evidence bearing on equity, but becomes an inequity only under a declared fairness criterion
---
# BCSO:0788 Outcome disparity

## 1. Identity
ID BCSO:0788, label Outcome disparity, module M26 Population, Prevention & Functioning, RC-3.0 parent BCSO:0234 Outcome assessment. Tier 2.
Definition (RC-3.0 additions): "A measurable difference in an outcome, exposure or access between subpopulations, stated without a normative judgment."
Development record. The RC-3.0 class row controls meaning.

## 2. Ontological category
An information content entity: a comparative assertion about subpopulations. Parent Outcome assessment (an evaluative assertion comparing an outcome realization with criteria) fits loosely: the disparity compares groups with each other, not with a criterion, and the definition explicitly excludes the normative judgment the parent implies; it also covers exposure and access, which are not outcomes; field 24. Whitehead and Braveman distinguish a disparity (a difference) from an inequity (a difference judged avoidable and unjust) [S1, high] [S2, high].

## 3. Scope and distinctions
An instance names the outcome, exposure or access measure, the subpopulations, the period, the scale (difference or ratio), adjustments and the estimate with uncertainty. Examples: difference in trauma mortality between insured and uninsured patients; difference in time to haemorrhage control between rural and urban patients; difference in a model's error rate between user groups.
- Equity BCSO:0451: a quality judged against a fairness criterion. Test: the disparity is stated without the criterion; adding the criterion yields an equity judgment.
- Effect measure BCSO:0481: the scale on which groups are contrasted. Test: the disparity is a stated contrast between subpopulations defined by a characteristic, not by an assigned exposure.
- Causal effect BCSO:0261: the effect of an intervention. Test: a disparity is descriptive; it does not assert that group membership causes the outcome.
- Bias BCSO:0108: systematic error in an estimate. Test: a disparity can be real and accurately measured.

## 4. Necessary conditions
- Two or more declared subpopulations.
- A measured outcome, exposure or access variable.
- A stated scale of comparison and a period. Without a scale "difference" is ambiguous; absolute and relative disparities can move in opposite directions.

## 5. Required attributes
- `outcome_ref`, `subpopulations[]` with defining attribute, `reference_group`, `scale` (difference or ratio), `adjustment_set`, `estimate`, `confidence_interval`, `period`, `data_source`, `normative_criterion` (absent by definition; set only in a derived equity assessment).

## 6. Connections
- is_a BCSO:0234 Outcome assessment (RC-3.0 parent; loose fit, field 24).
- is about (BCSOR:103) BCSO:0800 Subpopulation: rural versus urban residents.
- is about (BCSOR:103) BCSO:0457 Access: access to a level I trauma centre within 60 minutes.
- has scale (BCSOR:080) BCSO:0243 Measurement scale: risk difference or risk ratio.
- conditions on (BCSOR:116) BCSO:0251 Causal variable: age- and injury-severity-adjusted.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- evidence for (BCSOR:029) BCSO:0451 Equity: input to an equity judgment.
- Incoming: Determinant BCSO:0784 contributes to it.

## 7. Domain profile bindings
Not warranted: an outcome disparity is a computed comparison between groups and has no clinical terminology code; it binds through its outcome, subpopulation definitions and data source.

## 8. Physiological exemplar
An algorithm used to allocate extra care management used health costs as a proxy for health need; at the same risk score Black patients were considerably sicker than White patients, and correcting the disparity would have raised the share of Black patients flagged for extra help from 17.7 to 46.5 percent [S3, moderate]. In the haemorrhage exemplar, a shock index threshold derived in one population may detect occult haemorrhage less well in elderly patients on beta-blockers, a performance disparity across subpopulations. [authoring judgment]

## 9. Failure and pathophysiology
Reasoning failures: reporting only a relative disparity when the absolute one moves the other way; adjusting for a mediator of the disparity and so hiding it; treating a disparity as caused by group membership; and treating it as an inequity without stating the criterion [S2, high]. [authoring judgment]

## 10. Observables and measurement
Group-specific rates or means with confidence intervals, and their difference and ratio; a reference group declared; adjustment set declared [S2, high].

## 11. Temporal behaviour
Disparities change as determinants and interventions change; an intervention that improves an average can widen a disparity if uptake differs between groups. [authoring judgment]

## 12. Clinical reasoning use
Question: does this outcome, exposure or access differ between groups, by how much and on which scale? Ignoring the class lets an average hide a subgroup for whom a threshold, model or service works worse [S3, moderate]. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: an outcome disparity is a descriptive measurement and is not itself treated; interventions act on its determinants, whose evidence belongs to those records.

## 14. Non-biological realization
A performance gap of a model across user groups or deployment contexts (error rate by dialect, latency by region), stated descriptively before any fairness criterion is applied. Mapping kind: identity/reuse (the comparison is domain-neutral); TM0. [authoring judgment]

## 15. Mathematical representation
For outcome Y and subpopulations g1 and g0 (reference): absolute disparity Δ = E[Y | g1] − E[Y | g0]; relative disparity ρ = E[Y | g1] / E[Y | g0]. An adjusted disparity conditions on a declared set Z: Δ_Z = E_Z[E[Y | g1, Z] − E[Y | g0, Z]]. Both carry intervals [S2, high].

## 16. Parameters and ranges
- absolute disparity | Delta_disp | mean(Y in g1) − mean(Y in g0) | outcome unit | [S2, high]
- relative disparity | rho_disp | mean(Y in g1) / mean(Y in g0) | ratio | [S2, high]
- share of Black patients flagged for extra care, algorithm as deployed | p_flag_obs | 17.7 | percent | [S3, moderate]
- share of Black patients flagged for extra care, disparity corrected | p_flag_corr | 46.5 | percent | [S3, moderate]

## 17. Computational realization
An `OutcomeDisparity` assertion with subpopulations, scale, adjustment set and estimate. RT05 (semantic validator) refuses one with no reference group or scale and refuses a normative label on it; RT11 (monitor) tracks model and service performance per subpopulation; RT04 (type and unit checker) keeps difference and ratio apart. [authoring judgment]

## 18. Predicate roles
No predicate names Outcome disparity. A model or mapping used in a subpopulation where a performance disparity is recorded must satisfy P012 MappingEntitled for that subpopulation, and evidence about the disparity enters P006 EvidenceSufficient [S4, high]. [authoring judgment]

## 19. Executable check
`validate_outcome_disparity(d)` refuses one with fewer than two subpopulations, refuses one with no scale or reference group, refuses one carrying a normative judgment (that belongs to an equity assessment), and refuses a causal reading of group membership without a declared causal model.

## 20. Falsifier
If stratified reporting of outcomes by subpopulation never revealed differences that averages concealed, recording disparities would add nothing to outcome assessment.

## 21. Competency questions
- Does this outcome differ between these subpopulations, on which scale and by how much?
- What is the disparity adjusted for, and does adjustment remove a mediator?
- Does this model or threshold perform worse in a subgroup?

## 22. Axiom bindings
- A12 Uncertainty explicitness: the disparity carries an interval.
- A37 Multi-scale consistency: a group disparity is not an individual property.
- A45 Reference contextuality: the reference group is declared.
- A49 Estimand declaration: adjusted and unadjusted disparities answer different questions.
- A52 Value plurality: the normative judgment is kept out of the class and left to a declared criterion.
- A54 Aggregation transparency: group summaries name their aggregation rule.

## 23. Source register
- S1: Whitehead M, 1992, The concepts and principles of equity and health, International Journal of Health Services 22(3):429 to 445.
- S2: Braveman P, 2006, Health disparities and health equity: concepts and measurement, Annual Review of Public Health 27:167 to 194.
- S3: Obermeyer Z, Powers B, Vogeli C and Mullainathan S, 2019, Dissecting racial bias in an algorithm used to manage the health of populations, Science 366(6464):447 to 453.
- S4: BCSO-UBSRL RC-3.0 draft release, release/RC-3.0/UBSRL_predicates_v3.0.csv, P006, P012.

## 24. Known gaps and limitations
Release finding: the parent BCSO:0234 Outcome assessment is an evaluative assertion against outcome criteria, while the definition says "stated without a normative judgment" and includes exposure and access, which are not outcomes; a parent such as an information content entity "comparative measure" or Effect measure BCSO:0481 would fit better. BCSOR:029 evidence for targets propositions; Equity BCSO:0451 is a quality, so the link is a stretch; wished relation "input to assessment of". Braveman's definition of health disparity carries a normative element (systematic disadvantage of socially disadvantaged groups), unlike this class; the class follows the release definition. The Obermeyer percentages are from the paper's abstract as I recall it; confirm.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only.
