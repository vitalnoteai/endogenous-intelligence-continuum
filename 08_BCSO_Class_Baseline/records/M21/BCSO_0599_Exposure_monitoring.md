---
id: BCSO:0599
label: Exposure monitoring
module: M21
parent: BCSO:0237
constraints: A03, A41, A44, A20
predicates: none
links:
  - BCSOR:074 BCSO:0579 | exposure monitoring observes the exposure of a declared site (usually plasma) to an agent or metabolite
  - BCSOR:075 BCSO:0097 | each monitoring act has a measurement record (concentration, unit, sample time, assay) as its result
  - BCSOR:076 BCSO:0244 | each act uses a declared measurement procedure (immunoassay, LC-MS/MS; total or unbound; sample matrix)
  - BCSOR:059 BCSO:0406 | monitoring acts are governed by the monitoring plan that sets which levels are drawn and when
  - BCSOR:044 BCSO:0575 | follows: each sample is timed relative to the administration events it is meant to assess
  - BCSOR:112 BCSO:0581 | tests: the result is compared with the declared exposure target
  - BCSOR:105 BCSO:0401 | triggers: a result outside the exposure target triggers a dose adjustment or review
---
# BCSO:0599 Exposure monitoring

## 1. Identity
ID BCSO:0599, label Exposure monitoring, module M21 Pharmacokinetics & Exposure, parent BCSO:0237 Measurement act (RC-3.0 Tier 2 addition).
Definition: "Measurement of agent or metabolite levels at specified times to verify exposure and guide regimen adjustment."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A planned process (measurement act) whose result is an information artifact. Parent Measurement act (BCSO:0237) fits; the class adds the purpose (exposure verification and regimen guidance) and the dose-relative timing. [authoring judgment]

## 3. Scope and distinctions
An instance is one sampling-and-assay act, or a declared series, for one agent or metabolite in one patient: a vancomycin peak and trough drawn to estimate AUC24; a gentamicin level; a lithium level 12 h post dose.
- Exposure BCSO:0579: the contact process itself; monitoring observes it (A03). Test: is it the time course or a sample of it?
- Exposure metric BCSO:0580: the computed summary (AUC, trough); monitoring produces the data from which it is derived.
- Monitoring plan BCSO:0406: the specification of what to monitor; the act realizes it.
- Response monitoring (MAP under noradrenaline): measures effect, not exposure. Test: is the analyte the agent or metabolite? Vasopressor titration to MAP is not exposure monitoring.
- Target engagement BCSO:0438: measures occupancy or proximal effect at the target, not level.

## 4. Necessary conditions
- The analyte is the agent or a named transformation product.
- Sample time is recorded relative to the administration events (dose-relative time). Without it the level cannot be interpreted.
- A declared purpose: verify exposure against a target or guide an adjustment. A level drawn without either is a measurement act, not this class.

## 5. Required attributes
- `analyte_ref`, `matrix` (plasma, serum, whole blood), `binding_basis` (total or unbound), `sample_time`, `dose_refs[]`, `time_since_last_dose`, `steady_state_flag`, `procedure_ref`, `result_ref`, `target_ref`, `purpose`.

## 6. Connections
- is_a BCSO:0237 Measurement act (parent).
- observes (BCSOR:074) BCSO:0579 Exposure.
- has result (BCSOR:075) BCSO:0097 Measurement record.
- uses procedure (BCSOR:076) BCSO:0244 Measurement procedure.
- governed by (BCSOR:059) BCSO:0406 Monitoring plan.
- follows (BCSOR:044) BCSO:0575 Administration event.
- tests (BCSOR:112) BCSO:0581 Exposure target.
- triggers (BCSOR:105) BCSO:0401 Dose adjustment.

## 7. Domain profile bindings
In a laboratory profile, each monitored analyte binds to an analyte-specific LOINC code with its property (mass concentration) and timing (peak, trough, random); the code is chosen per analyte, not per class. [authoring judgment]

## 8. Physiological exemplar
Vancomycin in septic shock: the 2020 consensus guideline recommends AUC-guided dosing with a target AUC24/MIC of 400 to 600 (assuming MIC 1 mg/L), estimated by Bayesian software or from two levels (peak and trough) [S1, high]. Noradrenaline is the counter-example in the shared case: its plasma level is not measured clinically and the drug is titrated to MAP 65 mmHg [S2, high], because its half-life of about 2.4 min [S3, high] makes response a faster and more relevant signal than a level.

## 9. Failure and pathophysiology
Monitoring fails when the sample time is wrong or unrecorded (a "trough" drawn mid-infusion), when steady state has not been reached, when the assay measures total concentration but unbound concentration has changed (hypoalbuminaemia), or when results arrive after the decision they were meant to inform [S4, high]. The reasoning failure is reading a level outside its dose-relative context, or treating "level in range" as therapeutic success (A05). [authoring judgment]

## 10. Observables and measurement
Plasma or serum concentration by immunoassay or LC-MS/MS, with assay range and limits; unbound concentration by ultrafiltration where binding is altered [S4, high]. Derived AUC requires at least two timed samples or a Bayesian prior [S1, high].

## 11. Temporal behaviour
Levels are usually drawn at steady state (after about 4 to 5 half-lives) unless a loading regimen or Bayesian method allows earlier sampling [S4, high]. In critical illness, repeated monitoring is needed because clearance drifts over days [S5, moderate].

## 12. Clinical reasoning use
Question: did this patient actually achieve the intended exposure, and should the regimen change? It is also the check A20 needs before declaring nonresponse: inadequate exposure must be excluded first. Ignoring it confuses under-exposure with resistance. [authoring judgment]

## 13. Intervention and pharmacological evidence
AUC-guided vancomycin monitoring is recommended over trough-only monitoring for serious MRSA infections [Evidence: guideline] [S1, high]. Therapeutic drug monitoring of beta-lactams and aminoglycosides in critical illness is supported by pharmacokinetic studies showing wide exposure variability [Evidence: observational] [S5, moderate].

## 14. Non-biological realization
Telemetry on the effective level of an injected input: sampling, at declared times after a configuration push, the concentration of a feature flag's traffic share or of a cache's fill, compared against a target band before the rollout proceeds. Mapping kind: functional; TM0. [authoring judgment]

## 15. Mathematical representation
A monitoring act m = (analyte, t_sample, t_dose_refs, procedure, y). With a kinetic model C(t; θ) and prior p(θ), the posterior p(θ | y) ∝ p(y | θ) p(θ) gives individual parameters, from which AUC and the regimen needed to reach the target are computed. Sampling error enters as y = C(t_sample; θ) + ε.

## 16. Parameters and ranges
- vancomycin AUC24/MIC target for MRSA | AUC_MIC_vanc | 400 to 600 | mg·h/L per mg/L | [S1, high]
- minimum number of timed levels for first-order AUC estimation without a Bayesian prior | n_samples_AUC | 2 | samples | [S1, high]
- half-lives before a steady-state level is interpretable | n_ss | 4 to 5 | half-lives | [S4, high]

## 17. Computational realization
An `ExposureMonitoringAct` linked to its plan, the dose events and the result. RT11 (monitor) schedules samples from the plan and dose times; RT05 (semantic validator) refuses a result without sample time or dose reference; RT07 (reasoning engine) runs Bayesian estimation; RT08 (planner) proposes the regimen change; RT06 (event-sourced state store) keeps the act and result immutable. [authoring judgment]

## 18. Predicate roles
No predicate names this class. Its result is evidence for P017 ReassessmentRequired (exposure adequacy before nonresponse) and for P006 EvidenceSufficient when a dose adjustment is proposed. [authoring judgment]

## 19. Executable check
Given a level, its dose history and the plan, the check classifies the sample (peak, trough, random), tests steady state, and compares the derived metric with the target. It refuses a level with no sample time or dose reference, refuses to call a pre-steady-state trough a steady-state trough, and refuses to compare a total concentration with an unbound target.

## 20. Falsifier
If regimen adjustments guided by monitored levels produced no better attainment of the exposure target than adjustments made without them, for an agent with large between-patient variability, the record's claim that this act guides regimen adjustment would be unsupported for that agent.

## 21. Competency questions
- Was this level drawn at the time its interpretation assumes, relative to the last dose?
- Does the measured exposure fall within the declared exposure target, and what regimen would reach it?
- Before calling this infection or shock refractory, was exposure adequacy checked?

## 22. Axiom bindings
- A03 Observation-state separation: a level is an observation of exposure, not the exposure.
- A41 Observation act/result separation: the monitoring act and its measurement record are distinct.
- A44 Procedure dependence: total versus unbound and assay method change interpretation.
- A20 Nonresponse reassessment: exposure adequacy must be established before nonresponse triggers reassessment.

## 23. Source register
- S1: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.
- S2: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S4: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S5: Roberts JA and Lipman J, 2009, Pharmacokinetic issues for antibiotics in the critically ill patient, Critical Care Medicine 37(3):840 to 851.

## 24. Known gaps and limitations
The definition says "levels", which reads as concentration only; exposure monitoring by biomarker of exposure (e.g. anti-Xa for heparin) sits at the boundary with target engagement and is not settled. The link to Exposure target uses BCSOR:112 tests, whose range names hypotheses and criteria; a "compared with" relation would be cleaner. Wanted link: BCSO:0618 Dose-relative sampling time (Tier 3), which is the attribute this class most depends on. BCSOR:126 does not apply: monitoring does not oppose a mechanism.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 2. CM0: coherent specification only, not independently reviewed or tested.
