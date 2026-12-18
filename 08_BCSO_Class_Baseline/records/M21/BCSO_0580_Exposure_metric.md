---
id: BCSO:0580
label: Exposure metric
module: M21
parent: BCSO:0241
constraints: A42, A43, A54
predicates: none
links:
  - BCSOR:103 BCSO:0579 | is about: the metric summarizes an exposure profile over a declared interval
  - BCSOR:101 BCSO:0097 | derived from: the metric is computed from concentration measurement records
  - BCSOR:095 BCSO:0277 | samples are aggregated into the metric by a declared rule (linear-up log-down trapezoidal AUC, maximum)
  - BCSOR:079 BCSO:0242 | the metric carries a unit (mg·h/L, microgram/L)
  - BCSOR:032 BCSO:0104 | the metric carries uncertainty from sampling, assay and extrapolation
---
# BCSO:0580 Exposure metric

## 1. Identity
ID BCSO:0580, label Exposure metric, module M21 Pharmacokinetics & Exposure, parent BCSO:0241 Quantity value (RC-3.0 Tier 1 addition).
Definition: "Summary quantity of an exposure profile over a declared interval, used to compare regimens or relate exposure to response."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
An information content entity: a quantity value computed from an exposure profile. Parent Quantity value (BCSO:0241) fits. [authoring judgment]

## 3. Scope and distinctions
Instances: AUC over 0 to 24 h, AUC to infinity, Cmax, Tmax, Cmin (trough), C_ss, average concentration, time above a threshold, AUC/MIC.
- Exposure BCSO:0579: the profile; the metric is its summary.
- Kinetic parameter BCSO:0603: describes the system's handling of the agent (CL, V); exposure metrics describe what one regimen produced. CL is derived from AUC, not the other way.
- Measurement record BCSO:0097: one sample; a metric aggregates samples or a model profile.
- Exposure target BCSO:0581: a declared desired value of a metric.

## 4. Necessary conditions
- A declared exposure profile (observed or modelled) and site.
- A declared interval.
- A declared aggregation rule (integral, maximum, minimum, time above threshold).

## 5. Required attributes
- `exposure_ref`, `metric_kind` (AUC, Cmax, Cmin, C_ss, T>threshold, ratio to MIC), `interval`, `value`, `unit`, `aggregation_rule`, `source` (observed, model-predicted), `samples[]`, `extrapolated_fraction`, `uncertainty`.

## 6. Connections
- is_a BCSO:0241 Quantity value (parent).
- is about (BCSOR:103) BCSO:0579 Exposure.
- derived from (BCSOR:101) BCSO:0097 Measurement record: concentration samples.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: trapezoidal integration.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.
- Incoming: BCSO:0577 Clearance is derived from it; BCSO:0581 is about it; BCSO:0582 takes it as its input variable.

## 7. Domain profile bindings
In a CDISC SDTM PP profile, metrics map to PK parameter test codes such as CMAX, TMAX, AUCLST (AUC to last measurable concentration) and AUCIFO (AUC to infinity, observed) [S3, moderate].

## 8. Physiological exemplar
For a constant noradrenaline infusion the natural metric is C_ss = R/CL, about 2.3 microgram/L above endogenous for 7 microgram/min with CL 3.1 L/min [S1, high] [authoring judgment]. For vancomycin the metric used for dosing is the 24-hour AUC relative to MIC, with a target AUC/MIC of 400 to 600 for MRSA infections [S2, high].

## 9. Failure and pathophysiology
Wrong interval (a single-dose AUC compared with a steady-state AUC), unit errors (mg·h/L versus microgram·h/mL are equal; mg·h/L versus mg·min/L are not), large extrapolated fractions, and sparse sampling that misses Cmax. The reasoning failure is comparing metrics from different sites or intervals as if equivalent (A43). [authoring judgment]

## 10. Observables and measurement
Computed by non-compartmental analysis (trapezoidal AUC, observed Cmax and Tmax) or from a fitted population model with Bayesian estimation from one or two samples, as recommended for vancomycin AUC [S2, high] [S4, high].

## 11. Temporal behaviour
Each metric is indexed to its interval; steady-state metrics are valid only after about 4 to 5 half-lives [S4, high].

## 12. Clinical reasoning use
Question: is this regimen giving the exposure associated with effect, and is it comparable to another regimen? Ignoring it leaves dose as the only currency, which fails across patients with different clearance. [authoring judgment]

## 13. Intervention and pharmacological evidence
Bioequivalence is concluded when the 90 percent confidence interval of the test-to-reference ratio for AUC and Cmax lies within 80 to 125 percent [Evidence: guideline] [S5, high]. AUC-guided vancomycin dosing is recommended over trough-only monitoring [Evidence: guideline] [S2, high].

## 14. Non-biological realization
A summary statistic of an input's influence over a window: cumulative tokens from a source in a training run, peak load on a service, time a metric spent above an alert threshold. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
A functional M: C_site|[t_0,t_1] → R with a unit: AUC = ∫ C dt; Cmax = max C; C_ss,avg = AUC_τ/τ at steady state; T>θ = measure{t : C(t) > θ}. Trapezoidal estimate AUC ≈ Σ (C_i + C_{i+1})(t_{i+1} − t_i)/2. At steady state, AUC_τ = F·Dose/CL.

## 16. Parameters and ranges
- vancomycin AUC24/MIC target for MRSA | AUC_MIC_vanc | 400 to 600 | mg·h/L per mg/L | [S2, high]
- bioequivalence acceptance range for AUC and Cmax ratio, 90 percent CI | BE_range | 80 to 125 | percent | [S5, high]
- noradrenaline steady-state increment at 7 microgram/min | dC_ss_NE | about 2.3 | microgram/L | [authoring judgment]
- maximum extrapolated fraction of AUC to infinity commonly accepted | f_extrap_max | about 20 | percent | [S4, low]

## 17. Computational realization
A typed `ExposureMetric` value with kind, interval, unit, rule and source. RT04 (type and unit checker) refuses comparisons across incompatible units or kinds; RT05 (semantic validator) refuses comparison of metrics with different intervals or sites; RT07 (reasoning engine) computes model-predicted metrics. Provenance to samples is kept for replay (RT12). [authoring judgment]

## 18. Predicate roles
No predicate names this class. Exposure metrics are compared with exposure targets by the monitor, and target attainment can be one input to P017 ReassessmentRequired. [authoring judgment]

## 19. Executable check
`compute_metric(kind, samples, interval)` refuses fewer than three samples for an AUC to infinity, refuses an extrapolated fraction above the profile limit, refuses a steady-state metric before steady state, and refuses mixed units.

## 20. Falsifier
If regimens with equal values of the declared metric produced reliably different responses in the same population while differing only in profile shape, the metric would not be a sufficient summary for that agent and a different metric (time above threshold rather than AUC, say) would be needed.

## 21. Competency questions
- What AUC did this regimen achieve over the dosing interval?
- Are two regimens equivalent in exposure?
- Which metric best predicts effect for this agent?

## 22. Axiom bindings
- A42 Measurement determinacy: each metric declares kind, value, unit, procedure, interval and context.
- A43 Unit compatibility: metrics are compared only in compatible units and kinds.
- A54 Aggregation transparency: the aggregation rule and its loss (extrapolated fraction, sparse sampling) are declared.

## 23. Source register
- S1: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S2: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S3: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: US Food and Drug Administration, 2001, Guidance for Industry: Statistical Approaches to Establishing Bioequivalence.

## 24. Known gaps and limitations
The extrapolation limit of about 20 percent is a common convention, graded low. Parent Quantity value fits a single value but some metrics are ratios to a second quantity (AUC/MIC) whose source is a different class (a microbiological measurement); the relation set has no "normalized by" relation.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 Tier 1. CM0.
