---
id: BCSO:0618
label: Dose-relative sampling time
module: M21
parent: BCSO:0230
constraints: A02, A41, A44, A45
predicates: none
links:
  - BCSOR:044 BCSO:0575 | follows: the sample is timed as an offset after the most recent administration event
  - BCSOR:101 BCSO:0578 | derived from: whether steady state has been reached is computed from the elimination half-life (about 4 to 5 half-lives)
  - BCSOR:025 BCSO:0599 | contributes to: exposure monitoring results are interpretable only with this time attached
  - BCSOR:077 BCSO:0240 | the quantity kind is a time offset (time since last dose) plus a steady-state flag
---
# BCSO:0618 Dose-relative sampling time

## 1. Identity
ID BCSO:0618, label Dose-relative sampling time, module M21 Pharmacokinetics & Exposure, parent BCSO:0230 Observation window (RC-3.0 Tier 3 addition).
Definition: "Sampling time specified relative to the most recent administration and to steady-state attainment."
Development record. RC-3.0 draft definition controls.

## 2. Ontological category
A temporal specification attached to a sample: offset from the last dose, position in the dosing interval and steady-state status. Parent Observation window fits loosely: it is usually a point or a narrow window. [authoring judgment]

## 3. Scope and distinctions
An instance is the timing of one sample relative to dosing: "trough, within 30 minutes before the fourth dose, steady state assumed".
- Observation window BCSO:0230 (parent): any interval for observation; this one is anchored to administration.
- Clock time of a sample: absolute; uninterpretable without the dose time.
- Trough exposure BCSO:0628 and Peak exposure BCSO:0621: metrics that require a specific dose-relative time.
- Washout period BCSO:0612: an interval after discontinuation, not a sampling time.

## 4. Necessary conditions
- A recorded time of the most recent administration (start and end for infusions).
- The sample time.
- A declared steady-state status (reached, not reached, not applicable for continuous infusion before 4 to 5 half-lives).

## 5. Required attributes
- `sample_time`, `last_dose_ref`, `offset` (h), `interval_position` (pre-dose, post-infusion, mid), `doses_since_start` or `time_since_start`, `steady_state_flag`, `infusion_end_time` where relevant.

## 6. Connections
- is_a BCSO:0230 Observation window (parent).
- follows (BCSOR:044) BCSO:0575 Administration event.
- derived from (BCSOR:101) BCSO:0578 Elimination half-life: steady-state attainment.
- contributes to (BCSOR:025) BCSO:0599 Exposure monitoring.
- has quantity kind (BCSOR:077) BCSO:0240 Quantity kind: time.

## 7. Domain profile bindings
In an HL7 FHIR R4 profile, the specimen collection time and the MedicationAdministration effective time are separate elements, from which the offset is computed [S4, moderate].

## 8. Physiological exemplar
Digoxin levels drawn within the distribution phase overstate tissue exposure; the label advises sampling at least 6 to 8 hours after the last dose [S2, moderate]. Steady state is reached after about 4 to 5 half-lives [S1, high]. Noradrenaline: with a half-life of about 2.4 minutes, a constant infusion reaches steady state within about 10 to 12 minutes, so the haemodynamic response to a rate change is judged after that interval [S3, high] [authoring judgment].

## 9. Failure and pathophysiology
The classic TDM error: a level drawn at an unknown or wrong time is read as a trough or peak, leading to wrong dose changes. Drawing before steady state underestimates the eventual trough. [authoring judgment]

## 10. Observables and measurement
Computed from recorded administration and collection times; quality depends on accurate charting of both. [authoring judgment]

## 11. Temporal behaviour
Defined for each sample; the steady-state flag changes as doses accumulate and resets when the regimen or clearance changes [S1, high].

## 12. Clinical reasoning use
Question: what does this level mean? Without the dose-relative time a concentration cannot be compared with a target. [authoring judgment]

## 13. Intervention and pharmacological evidence
TDM guidance specifies sampling times relative to dose; vancomycin AUC estimation uses two timed levels or Bayesian methods with recorded times [Evidence: guideline] [S5, high].

## 14. Non-biological realization
Telemetry timestamps aligned to deployment or injection events, so a metric is read as "N minutes after rollout" rather than wall-clock time. Mapping kind: structural; TM0. [authoring judgment]

## 15. Mathematical representation
offset = t_sample − t_last_dose (or − t_end_infusion); steady-state fraction after n doses or time t of continuous input: 1 − exp(−k·t), with k = ln2/t1/2; steady state declared at 4 to 5 half-lives (about 94 to 97 percent). [S1, high]

## 16. Parameters and ranges
- half-lives to approximate steady state | n_half_ss | 4 to 5 | half-lives | [S1, high]
- digoxin minimum post-dose sampling delay | t_sample_digoxin | 6 to 8 | h | [S2, moderate]
- noradrenaline mean half-life | t_half_NE | about 2.4 | min | [S3, high]

## 17. Computational realization
A `SamplingTime{sample_ref, last_dose_ref, offset, interval_position, steady_state}` computed when a level is filed. RT04 refuses offsets without both timestamps (A02); RT05 refuses classification of a sample as trough or peak outside its declared window (A44). [authoring judgment]

## 18. Predicate roles
No predicate names this class. It is a precondition of any exposure evidence used by P006 EvidenceSufficient and P017 ReassessmentRequired. [authoring judgment]

## 19. Executable check
`dose_relative_time(sample, admin_log)` returns offset and steady-state flag. It refuses a sample with no preceding administration record, refuses a negative offset, and refuses a steady-state flag before 4 half-lives since the last regimen change.

## 20. Falsifier
If levels drawn without dose-relative timing guided dosing as well as timed levels in a comparison for an agent with marked peak-trough fluctuation, the claim that the time is required for interpretation would be wrong for that agent.

## 21. Competency questions
- How long after the last dose was this sample drawn?
- Was the patient at steady state when it was drawn?

## 22. Axiom bindings
- A02 State-time binding: a concentration is tied to its time relative to dosing.
- A41 Observation act/result separation: the sampling act's time is distinct from the result.
- A44 Procedure dependence: interpretation depends on the sampling protocol.
- A45 Reference contextuality: the regimen in force at sampling is named.

## 23. Source register
- S1: Rowland M and Tozer TN, 2011, Clinical Pharmacokinetics and Pharmacodynamics: Concepts and Applications, 4th edition, Lippincott Williams & Wilkins (edition and page to confirm).
- S2: LANOXIN (digoxin) tablets, US prescribing information, dosage and administration, serum digoxin concentrations (manufacturer and revision to confirm).
- S3: Pfizer, LEVOPHED (norepinephrine bitartrate) injection, US prescribing information, revised 11/2020, section 12.3.
- S4: HL7 International, FHIR Release 4 (4.0.1), Specimen and MedicationAdministration resources, hl7.org/fhir/R4/.
- S5: Rybak MJ et al., 2020, Therapeutic monitoring of vancomycin for serious methicillin-resistant Staphylococcus aureus infections: a revised consensus guideline, American Journal of Health-System Pharmacy 77(11):835 to 864.

## 24. Known gaps and limitations
Release finding: the parent Observation window is an interval, while a dose-relative sampling time is usually a time point with a tolerance; a parent under Temporal specification would fit better. The definition ties the time to "the most recent administration", which is ambiguous for infusions (start or end); the record requires the end time in field 5. The digoxin sampling delay is cited to the label without a confirmed revision, so graded moderate.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3.1, RC-3.0 Tier 3. CM0.
