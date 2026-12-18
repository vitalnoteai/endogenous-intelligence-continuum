---
id: BCSO:0592
label: Cumulative exposure
module: M21
parent: BCSO:0580
constraints: A42, A43, A54
predicates: none
links:
  - BCSOR:103 BCSO:0579 | is about: cumulative exposure summarizes an exposure profile by its time integral
  - BCSOR:095 BCSO:0277 | concentrations or doses are aggregated by a declared integration rule (trapezoidal AUC, summed dose)
  - BCSOR:101 BCSO:0575 | derived from: a cumulative dose is summed from recorded administration events
  - BCSOR:079 BCSO:0242 | cumulative exposure carries a concentration-times-time or dose unit (mg·h/L, mg/m2)
  - BCSOR:025 BCSO:0356 | cumulative exposure to a toxic agent contributes to toxic injury (anthracycline cardiomyopathy)
  - BCSOR:032 BCSO:0104 | the estimate carries uncertainty from sampling, missing records and extrapolation
---
# BCSO:0592 Cumulative exposure

## 1. Identity
ID BCSO:0592, label Cumulative exposure, module M21 Pharmacokinetics & Exposure, parent BCSO:0580 Exposure metric (RC-3.0 Tier 2 addition).
Definition: "The integral of exposure intensity over time for a system, used where effect depends on accumulated rather than current exposure."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A quantity (information content entity): a summary metric of an exposure profile. Parent Exposure metric (BCSO:0580) fits. [authoring judgment]

## 3. Scope and distinctions
An instance is the integral for one agent, one system and one declared interval: AUC of plasma concentration over 24 hours; lifetime cumulative doxorubicin dose in mg/m2.
- Exposure metric BCSO:0580 (parent): includes peak and trough, which are not integrals.
- Accumulation BCSO:0585: rise in level with repeated dosing; cumulative exposure grows with any exposure, even at constant level.
- Peak exposure BCSO:0621 (Tier 3): maximum, used where effect depends on current level.
- Dose or intensity BCSO:0141: a single dose; cumulative dose sums many.

## 4. Necessary conditions
- An exposure profile with a measurable intensity over time (concentration, dose rate, contact).
- A declared start and end of the interval.
- An effect model in which accumulated, not current, exposure is relevant (by the definition's use clause).

## 5. Required attributes
- `exposure_ref`, `interval` (start, end), `intensity_measure` (concentration, dose), `integration_rule`, `value`, `unit`, `extrapolation_fraction`, `missing_data_handling`.

## 6. Connections
- is_a BCSO:0580 Exposure metric (parent).
- is about (BCSOR:103) BCSO:0579 Exposure.
- aggregated by (BCSOR:095) BCSO:0277 Aggregation rule: trapezoidal integration or dose summation.
- derived from (BCSOR:101) BCSO:0575 Administration event.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.
- contributes to (BCSOR:025) BCSO:0356 Toxic injury.
- has uncertainty (BCSOR:032) BCSO:0104 Uncertainty.

## 7. Domain profile bindings
In a CDISC SDTM PP profile, AUC to infinity (observed) and AUC to the last measurable concentration carry PK parameter test codes AUCIFO and AUCLST [S1, moderate].

## 8. Physiological exemplar
Under a constant noradrenaline infusion of 7 microgram/min for 60 minutes, the plasma AUC increment equals the dose divided by clearance: 420 microgram / 3.1 L/min, about 135 microgram·min/L [authoring judgment, computed from S2]. AUC equals dose over clearance for linear kinetics [S3, high]. Doxorubicin cardiomyopathy risk rises with lifetime cumulative dose, which is why a cumulative-dose ceiling is applied [S4, moderate].

## 9. Failure and pathophysiology
Effects that depend on cumulative exposure (anthracycline cardiotoxicity, radiation dose, aminoglycoside ototoxicity over a course) are missed when only current levels are watched [S4, moderate]. Lost administration records undercount the integral. The reasoning failure is judging safety from a normal current level after a long, high cumulative exposure. [authoring judgment]

## 10. Observables and measurement
AUC from serial concentrations by the linear-up log-down trapezoidal rule, with extrapolation to infinity from the terminal slope; cumulative dose by summing administration records, normalized to body surface area or weight where the source does [S3, high] [S1, moderate].

## 11. Temporal behaviour
Monotonically non-decreasing over the interval; for lifecourse measures the interval may be years [S4, moderate]. Interpretation requires the interval to be stated, since AUC over 24 hours and over a dosing interval differ. [authoring judgment]

## 12. Clinical reasoning use
Question: how much exposure has this system received in total, and is the relevant effect cumulative? Ignoring it leads to missed cumulative toxicity and to exposure-response analyses that use the wrong metric. [authoring judgment] AUC is the metric used to estimate clearance (CL = F·Dose/AUC) [S3, high].

## 13. Intervention and pharmacological evidence
Lifetime cumulative-dose limits for anthracyclines rest on retrospective analyses of trial cohorts [Evidence: observational] [S4, moderate]. AUC-guided dosing (vancomycin AUC24/MIC) is guideline practice [Evidence: guideline] [S5, high].

## 14. Non-biological realization
Total exposure of a model to a data source or perturbation class across training and deployment, for example cumulative tokens from one source, used where behavioural drift depends on accumulated rather than recent exposure. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
CumExp(t0, t1) = ∫_{t0}^{t1} C(t) dt (AUC), or Σ D_i for t0 ≤ t_i ≤ t1 (cumulative dose). For linear kinetics after a single dose, AUC_0→∞ = F·D/CL; under constant infusion at steady state, AUC over T = R·T/CL. Trapezoid: AUC ≈ Σ (C_i + C_{i+1})/2·(t_{i+1} − t_i). [S3, high]

## 16. Parameters and ranges
- noradrenaline average metabolic clearance | CL_NE | 3.1 | L/min | [S2, high]
- AUC increment for 7 microgram/min noradrenaline over 60 min | AUC_NE_60min | about 135 | microgram·min/L | [authoring judgment]
- AUC after a single dose, linear kinetics | AUC_inf | F·D/CL | concentration × time | [S3, high]
- vancomycin AUC24/MIC target for MRSA | AUC_MIC_vanc | 400 to 600 | mg·h/L per mg/L | [S5, high]

## 17. Computational realization
A `CumulativeExposure` metric object computed over an exposure profile with interval, rule and unit. RT07 (reasoning engine) updates it with each administration or level; RT04 (type and unit checker) refuses sums or comparisons across incompatible units or normalizations (A43); RT05 (semantic validator) refuses a cumulative value with gaps in the administration record unless missingness is declared (A54). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It informs P007 ActionAdmissible where a cumulative-dose ceiling applies (for example anthracyclines). [authoring judgment]

## 19. Executable check
`cumulative_exposure(profile, t0, t1, rule)` refuses an undeclared interval, refuses mixing concentration-time and dose sums, refuses an AUC to infinity whose extrapolated fraction exceeds the declared limit, and refuses a total when administration records have undeclared gaps.

## 20. Falsifier
If an effect attributed to cumulative exposure (such as anthracycline cardiomyopathy) were shown to depend only on peak level and not on the integral across schedules with equal peaks, cumulative exposure would be the wrong metric for that effect.

## 21. Competency questions
- What is this patient's cumulative dose or AUC over the declared interval?
- Is the effect of concern driven by cumulative or by current exposure?
- Is the cumulative total near a declared ceiling?

## 22. Axiom bindings
- A42 Measurement determinacy: the metric declares quantity kind, value, unit and interval.
- A43 Unit compatibility: mg·h/L and mg/m2 totals are not compared or summed.
- A54 Aggregation transparency: the integration rule and missing-record handling are declared.

## 23. Source register
- S1: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).
- S2: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S3: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S4: Swain SM, Whaley FS and Ewer MS, 2003, Congestive heart failure in patients treated with doxorubicin: a retrospective analysis of three trials, Cancer 97(11):2869 to 2879.
- S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.

## 24. Known gaps and limitations
The definition covers both PK AUC and epidemiological lifecourse exposure (pack-years, cumulative radiation dose); these share the integral but not units or measurement, as noted for BCSO:0579. "Used where effect depends on accumulated exposure" is a use condition, not a defining property: AUC is cumulative exposure even when the effect depends on peak. The Swain 2003 citation was not opened in this session; numbers from it are deliberately not reproduced.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0.
