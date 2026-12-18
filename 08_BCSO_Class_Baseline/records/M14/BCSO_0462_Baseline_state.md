---
id: BCSO:0462
label: Baseline state
module: M14
parent: BCSO:0016
constraints: A02, A03, A20, A45
predicates: none
links:
  - BCSOR:044 BCSO:0133 | precedes: the baseline state is fixed before the intervention whose response it anchors
  - BCSOR:069 BCSO:0220 | ends at: the baseline interval ends at the onset of the intervention
  - BCSOR:018 BCSO:0230 | the baseline is measured within a declared observation window, not at an arbitrary earlier time
  - BCSOR:007 BCSO:0017 | has state variable: the baseline is stated as values of named state variables
  - BCSOR:103 BCSO:0097 | subject of: baseline measurement records are about this state
  - BCSOR:066 BCSO:0011 | has boundary condition: a baseline is valid only within its declared system context and regime
---
# BCSO:0462 Baseline state

## 1. Identity
ID BCSO:0462, label Baseline state, module M14 Temporal Semantics, release parent BCSO:0016 System state, tier 1.
Release definition (RC-3.0 draft): "The individual system state measured before an intervention, used as the reference for judging response or harm."
Development record. The RC-3.0 draft definition controls; RC-2.2 classes it links to keep their release meaning.

## 2. Ontological category
A system state, time-indexed to the interval before an intervention, picked out by its role as a reference. Parent System state BCSO:0016 fits for the state; the phrase "measured before" mixes in the observation of it, which by A03 is a separate object (field 24). [authoring judgment]

## 3. Scope and distinctions
An instance names the individual, the intervention, the state variables, the pre-intervention window and the measurements. A patient's creatinine of 80 µmol/L a week before surgery, used to stage postoperative acute kidney injury, and the MAP and heart rate recorded before a noradrenaline infusion is started are instances.
- Reference interval BCSO:0247: a population range. Test: is it this individual's own prior state? A baseline is individual; a reference interval is not.
- Normal functional state BCSO:0304 (Tier 1): a state of healthy function; a baseline may be abnormal (a patient already in shock before noradrenaline).
- Target state BCSO:0018: where the intervention aims. Test: was it observed (baseline) or specified (target)?
- Operating point BCSO:0021 and Steady state BCSO:0307: a baseline need not be steady, though an unsteady baseline weakens comparison.
- Observed response BCSO:0148: the post-intervention change judged against the baseline.

## 4. Necessary conditions
- A named individual system and intervention. Without the intervention there is nothing for the state to be "base" to.
- A time index before the intervention began.
- Declared state variables with values or estimates.
- A declared use as the comparison reference for response or harm.

## 5. Required attributes
- `system_ref`, `intervention_ref`, `variables[]` with values, units and uncertainty, `window` (start, end; A02), `measurement_refs[]` (A03), `regime` or context (A45), `stability` (steady, drifting, unknown), `source` (measured, recorded history, imputed).

## 6. Connections
- is_a BCSO:0016 System state (release parent).
- precedes (BCSOR:044) BCSO:0133 Intervention.
- ends at (BCSOR:069) BCSO:0220 Onset: the baseline window closes when the intervention begins.
- constrained by (BCSOR:018) BCSO:0230 Observation window: how far before the intervention the baseline may be taken (for example within 7 days for creatinine).
- has state variable (BCSOR:007) BCSO:0017 State variable.
- subject of (BCSOR:103) BCSO:0097 Measurement record: the records that report it.
- has boundary condition (BCSOR:066) BCSO:0011 System context: a baseline taken in one regime (at rest, off drugs) does not transfer to another.
- Incoming: Observed response BCSO:0148, Nonresponse BCSO:0150 and Deterioration BCSO:0155 are judged against it (not linked by a release relation; field 24).

## 7. Domain profile bindings
Not warranted: baseline is a role-relative temporal state; clinical profiles code the measured variables (LOINC for creatinine), not baseline-ness itself.

## 8. Physiological exemplar
Acute kidney injury is staged against the patient's baseline creatinine: a rise of at least 0.3 mg/dL (26.5 µmol/L) within 48 hours, or to at least 1.5 times baseline within the prior 7 days, or urine output below 0.5 mL/kg/h for 6 hours [S1, high]. In septic or haemorrhagic shock, MAP and heart rate recorded before vasopressor start are the reference for titration to a MAP target of 65 mmHg [S2, high]. A patient on chronic beta-blockade has a lower baseline heart rate, so tachycardia relative to population norms understates compensation; the individual baseline matters [authoring judgment].

## 9. Failure and pathophysiology
Reasoning failures: no baseline recorded, so response is judged against population norms; a baseline taken in a different regime (pre-illness creatinine in a patient who has since lost muscle mass); a baseline measured at a single extreme value, so regression to the mean mimics response [S3, high]; and an unstable baseline that was already changing before the intervention, so trend is mistaken for effect. [authoring judgment]

## 10. Observables and measurement
Each baseline variable is measured with its own procedure, unit and uncertainty; averaging several pre-intervention measurements reduces within-subject variability and regression to the mean [S3, high]. When no measured baseline exists, profiles must declare how one is imputed (for creatinine, back-calculation from an assumed eGFR is used in research and carries large error) [S1, high].

## 11. Temporal behaviour
A baseline is valid only for a window: hours for haemodynamics, days for creatinine (KDIGO uses 7 days) [S1, high]. It goes stale as the underlying state drifts; the baseline is not refreshed by post-intervention values, which would erase the response. [authoring judgment]

## 12. Clinical reasoning use
Question: compared with what? Response, nonresponse and harm are undefined without the patient's own pre-intervention state. Ignoring it leads to calling a creatinine of 150 µmol/L "mild" in a patient whose baseline was 60 µmol/L, or to missing nonresponse because the value is "near normal". [authoring judgment]

## 13. Intervention and pharmacological evidence
In randomized trials, adjusting for the baseline value of the outcome (analysis of covariance) gives more precise and less biased treatment-effect estimates than analysing change scores or final values alone [Evidence: expert consensus] [S4, high] [S5, high].

## 14. Non-biological realization
A pre-deployment performance snapshot used to detect regression after a release: latency, error rate and throughput recorded before the change, with the window and load regime declared [authoring judgment]. Mapping kind: identity/reuse (the same comparison logic applies); TM ceiling not applicable to the class.

## 15. Mathematical representation
Let y_i(t) be the vector of state variables for individual i, and t_0 the intervention onset. The baseline is b_i = E[y_i(t) | t ∈ W], W = [t_0 − Δ, t_0), estimated by the mean of n measurements with standard error σ_w / √n, where σ_w is within-subject variability. Response is r_i(t) = y_i(t) − b_i for t > t_0, or a ratio y_i(t)/b_i for multiplicative criteria (KDIGO ratio ≥ 1.5). Regression to the mean: if units are selected because a single measurement exceeds a cut-off, the expected later value moves toward the population mean by (1 − ρ) times the initial deviation, where ρ is the test-retest correlation [S3, high]. ANCOVA estimates the effect as the coefficient on treatment in y_post = α + β · b + θ · treatment + ε [S4, high].

## 16. Parameters and ranges
- AKI absolute creatinine rise within 48 h | ΔCr_48 | 0.3 (26.5) or more | mg/dL (µmol/L) | [S1, high]
- AKI relative creatinine rise within 7 days | Cr/Cr_base | 1.5 or more | ratio | [S1, high]
- AKI urine output criterion | UO | below 0.5 for 6 h | mL/kg/h | [S1, high]
- MAP target for initial vasopressor titration in septic shock | MAP_target | 65 | mmHg | [S2, high]
- baseline window | Δ | profile-defined per variable; 7 days for creatinine in KDIGO | d | [S1, high]

## 17. Computational realization
A `BaselineState` record `{system_ref, intervention_ref, variables[{name, value, unit, n, sd}], window, regime, stability, source, measurement_refs[]}` written to RT06 (event-sourced state store) once and frozen when the intervention event is recorded; later edits create a new version, never an overwrite. RT05 (semantic validator) refuses a response assessment that has no baseline or uses a baseline outside its window, and RT04 (type and unit checker) refuses comparisons across incompatible units. RT11 (monitor) computes response against it and feeds nonresponse to P017 ReassessmentRequired. [authoring judgment]

## 18. Predicate roles
Not warranted: no RC-3.0 predicate names Baseline state in its source basis; it is the reference inside P017 ReassessmentRequired and P009 Recovered evaluations rather than an argument of either.

## 19. Executable check
`set_baseline(system, intervention, measurements, window)` refuses measurements time-stamped after intervention onset, refuses an empty window, refuses a baseline from a different declared regime unless marked as such, and returns UNKNOWN response when no baseline exists rather than comparing to population norms silently (A12).

## 20. Falsifier
If response classifications in a cohort were the same whether judged against each individual's baseline or against a population reference value, the individual baseline added nothing for that variable and the class is not needed there.

## 21. Competency questions
- What was this patient's state before the intervention, measured when and under what conditions?
- Is the observed change a response, regression to the mean, or pre-existing drift?
- Is the baseline still valid for the current regime?

## 22. Axiom bindings
- A02 State-time binding: a baseline is defined by its pre-intervention window.
- A03 Observation-state separation: baseline measurements are evidence of the baseline state, not the state.
- A20 Nonresponse reassessment: nonresponse is computed against the baseline.
- A45 Reference contextuality: a baseline states the regime and method it holds for.

## 23. Source register
- S1: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group, 2012, KDIGO Clinical Practice Guideline for Acute Kidney Injury, Kidney International Supplements 2(1):1 to 138.
- S2: Evans L, Rhodes A, Alhazzani W et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Barnett AG, van der Pols JC and Dobson AJ, 2005, Regression to the mean: what it is and how to deal with it, International Journal of Epidemiology 34(1):215 to 220.
- S4: Vickers AJ and Altman DG, 2001, Statistics notes: analysing controlled trials with baseline and follow up measurements, BMJ 323(7321):1123 to 1124.
- S5: Senn S, 2006, Change from baseline and analysis of covariance revisited, Statistics in Medicine 25(24):4334 to 4344.

## 24. Known gaps and limitations
Release finding: the definition says "measured before an intervention", which folds the measurement into the state; by A03 the state and its measurement records are separate, and an imputed or historical baseline (never measured in the window) should still count. Suggest "the individual system state before an intervention, as established by declared measurements". No release relation reads "reference for" from a response to its baseline; BCSOR:113 defined against / reference for is restricted to capacity and demand. Wanted relation: "judged against" (response or harm to baseline).

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3, RC-3.0 tier 1. CM0: coherent specification only, not independently reviewed or tested.
