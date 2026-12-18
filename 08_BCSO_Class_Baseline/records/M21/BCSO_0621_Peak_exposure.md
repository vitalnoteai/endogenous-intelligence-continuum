---
id: BCSO:0621
label: Peak exposure
module: M21
parent: BCSO:0580
constraints: A02, A43, A45
predicates: none
links:
  - BCSOR:103 BCSO:0579 | is about: Cmax summarizes the highest point of one exposure profile
  - BCSOR:101 BCSO:0599 | derived from: read from monitored concentrations, observed or model-estimated
  - BCSOR:027 BCSO:0625 | moderated by: the release profile of the formulation sets how high and how early the peak occurs
  - BCSOR:079 BCSO:0242 | Cmax carries a concentration unit and Tmax a time unit
---
# BCSO:0621 Peak exposure

## 1. Identity
ID BCSO:0621, label Peak exposure, module M21 Pharmacokinetics & Exposure, parent BCSO:0580 Exposure metric (RC-3.0 Tier 3 addition).
Definition: "Exposure metric equal to the maximum concentration over a declared interval, with its time of occurrence (Tmax)."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A quantity value summarizing an exposure profile. Parent Exposure metric fits. [authoring judgment]

## 3. Scope and distinctions
An instance is one Cmax and Tmax for one agent, dose, interval and patient or population.
- Trough exposure BCSO:0628: the minimum before the next dose.
- Exposure metric BCSO:0580 (parent): includes AUC; Cmax tracks peak-driven effects and absorption rate, AUC tracks overall exposure.
- Steady-state concentration under constant infusion: no peak within the interval; Cmax equals C_ss. [authoring judgment]
- Target-site exposure BCSO:0609: peak at the site can lag plasma peak.

## 4. Necessary conditions
- A declared interval and reference fluid.
- The maximum concentration in it, with its time.

## 5. Required attributes
- `agent_ref`, `Cmax`, `unit`, `Tmax`, `interval`, `dose_ref`, `observed_or_predicted`, `sampling_times`, `steady_state_flag`.

## 6. Connections
- is_a BCSO:0580 Exposure metric (parent).
- is about (BCSOR:103) BCSO:0579 Exposure.
- derived from (BCSOR:101) BCSO:0599 Exposure monitoring.
- moderated by (BCSOR:027) BCSO:0625 Release profile.
- has unit (BCSOR:079) BCSO:0242 Unit of measure.

## 7. Domain profile bindings
In a CDISC SDTM PP profile, Cmax and Tmax are PK parameter test codes CMAX and TMAX [S4, moderate].

## 8. Physiological exemplar
Aminoglycosides: a peak-to-MIC ratio of about 8 to 10 or above was associated with clinical response [S2, moderate]. Noradrenaline is infused continuously, so there is no dosing-interval peak; a bolus or rapid rate increase creates a transient peak with hypertension and reflex bradycardia [S3, moderate] [authoring judgment].

## 9. Failure and pathophysiology
Peak-related toxicity (for example arrhythmia or hypotension after rapid IV injection) occurs when the input rate is too high. An observed Cmax from sparse samples underestimates the true peak. Rapid-release formulations raise peaks without changing AUC. [S1, high] [authoring judgment]

## 10. Observables and measurement
Observed as the highest measured concentration (non-compartmental) or computed from a fitted model; observed Cmax depends on sampling density around Tmax [S1, high].

## 11. Temporal behaviour
Tmax follows input: end of infusion for IV, about 1 to several hours for oral immediate release; extended release delays and blunts the peak [S1, high].

## 12. Clinical reasoning use
Question: is the highest concentration in the effective or toxic range? Ignoring Cmax misses peak-driven toxicity and peak-driven efficacy (concentration-dependent killing). [authoring judgment]

## 13. Intervention and pharmacological evidence
Extended-interval aminoglycoside dosing exploits peak-dependent killing [Evidence: observational] [S2, moderate].

## 14. Non-biological realization
Maximum instantaneous input intensity: peak request rate or peak power draw over a window, with its time. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
Cmax = max over t in the interval of C(t); Tmax = argmax. For a one-compartment oral model, Tmax = ln(ka/k)/(ka − k). [S1, high]

## 16. Parameters and ranges
- aminoglycoside peak-to-MIC ratio associated with response | Cmax_MIC_AG | about 8 to 10 | ratio | [S2, moderate]
- time of peak, one-compartment first-order input | Tmax | ln(ka/k)/(ka − k) | h | [S1, high]

## 17. Computational realization
An `ExposureMetric(kind=peak){value, unit, Tmax, interval, basis}`. RT05 refuses a Cmax with no declared interval or with sampling that misses the expected Tmax window; RT04 checks units. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Peak exposure informs the safety screen of P007 ActionAdmissible for bolus or rapid-rate actions. [authoring judgment]

## 19. Executable check
`cmax(profile, interval)` returns Cmax and Tmax. It refuses a profile without sampling times, refuses an interval not containing any sample, and refuses comparison with a target stated in different units.

## 20. Falsifier
If, for a peak-driven agent, outcome tracked AUC alone and Cmax added no information across regimens of equal AUC and different peaks, the claim that peak exposure is decision-relevant for that agent would be wrong.

## 21. Competency questions
- What peak did this dose produce, and when?
- Does the peak exceed a toxicity threshold?

## 22. Axiom bindings
- A02 State-time binding: Cmax has Tmax.
- A43 Unit compatibility: Cmax compared only in matching units.
- A45 Reference contextuality: interval, dose and fluid are named.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: Moore RD, Lietman PS and Smith CR, 1987, Clinical response to aminoglycoside therapy: importance of the ratio of peak concentration to minimal inhibitory concentration, Journal of Infectious Diseases 155(1):93 to 99.
- S3: Brunton LL, Hilal-Dandan R and Knollmann BC (eds), 2018, Goodman & Gilman's The Pharmacological Basis of Therapeutics, 13th edition, McGraw-Hill; adrenergic agonists chapter (edition and page to confirm).
- S4: CDISC, SDTM Controlled Terminology, PK Parameters Test Code (PKPARMCD) codelist (version to confirm).

## 24. Known gaps and limitations
The definition bundles two quantities (Cmax and Tmax) in one metric; a case test needs them as separate rows. For continuous infusions the class is degenerate (Cmax equals C_ss). The 8 to 10 ratio comes from one cohort analysis, graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
