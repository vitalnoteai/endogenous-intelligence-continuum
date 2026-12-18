---
id: BCSO:0237
label: Measurement act
module: M15
parent: Observation act
constraints: A41, A42, A43, A44
predicates: none
links:
  - BCSOR:075 BCSO:0097 | has result: the act yields a measurement record
  - BCSOR:076 BCSO:0244 | uses procedure: the act follows a defined measurement procedure
  - BCSOR:074 BCSO:0239 | observes: the act determines a value of an observable property
  - BCSOR:018 BCSO:0246 | constrained by: the act cannot report reliably beyond the procedure's detection limits
  - BCSOR:044 BCSO:0249 | follows: the act follows the sampling process that selected its specimen or time point
---
# BCSO:0237 Measurement act

## 1. Identity
ID BCSO:0237, label Measurement act, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Observation act.
RC-3.0 definition: "An observation act that determines a value or category according to a defined quantity, scale, procedure, calibration state, and context."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A process, a narrower kind of observation act. Parent Observation act BCSO:0236 fits: every measurement is an observation, not every observation is a measurement. [authoring judgment]

## 3. Scope and distinctions
An instance determines a value or category under a defined quantity and scale, with a procedure whose calibration state can be stated: a blood gas analyser run giving lactate 4.8 mmol/L, an arterial-line reading of mean arterial pressure, a GCS score of 13.
- Observation act BCSO:0236: the parent; an unscaled observation ("looks pale") is not a measurement act.
- Measurement record BCSO:0097: the artifact produced. Test: duration and performer, or content and storage.
- Estimator BCSO:0030: infers a latent value from several measurements (blood volume from heart rate, pressure and lactate); the measurement act determines the value of one observable property directly.
- Diagnostic test BCSO:0119: adds a diagnostic question and interpretation to one or more measurements.

## 4. Necessary conditions
- A defined quantity kind or categorical property. Remove it and the act is a mere observation.
- A declared scale or unit (or a declared unitless status) (A42).
- A defined procedure (A44).
- A calibration state that can be stated, even as "not applicable" for scored scales.
- Context: time, specimen or site, and conditions.

## 5. Required attributes
- Inherited from BCSO:0236, plus `quantity_kind_ref`, `unit_ref` or `scale_ref`, `calibration_state_ref`, `specimen_ref` or `site`, `result_ref` (a measurement record holding a quantity value and its uncertainty).

## 6. Connections
- is_a Observation act (release parent, BCSO:0236).
- has result (BCSOR:075) BCSO:0097 Measurement record: lactate 4.8 mmol/L, method, analyser, time.
- uses procedure (BCSOR:076) BCSO:0244 Measurement procedure: amperometric lactate sensor on a blood gas analyser, whole arterial blood.
- observes (BCSOR:074) BCSO:0239 Observable property: lactate substance concentration in blood.
- constrained by (BCSOR:018) BCSO:0246 Detection limit: values outside the procedure's measuring interval are reported as censored, not as numbers.
- follows (BCSOR:044) BCSO:0249 Sampling process: the arterial blood draw selects the specimen and its time point.
- Incoming: none written in M01 to M05; measurement records in M07 are expected to point back.

## 7. Domain profile bindings
VIM defines measurement as the process of experimentally obtaining one or more quantity values that can reasonably be attributed to a quantity; this is the alignment target [S1, high]. In a laboratory profile, LOINC codes the observable that the act measures, not the act itself [S2, high].

## 8. Physiological exemplar
A trauma patient with suspected class III haemorrhage has an arterial blood gas drawn on arrival. The analyser reports lactate 4.8 mmol/L, haemoglobin 11.2 g/dL and base deficit 7 mmol/L. Lactate above 2 mmol/L is the threshold used in the Sepsis-3 septic shock criteria and is widely read as evidence of inadequate perfusion [S3, high]. In acute haemorrhage the first haemoglobin can be near normal, because whole blood is lost and dilution by transcapillary refill and fluids takes hours [S4, high].

## 9. Failure and pathophysiology
Measurement acts fail by pre-analytical error (venous sample labelled arterial, delayed analysis that raises lactate in vitro), by analytical error (out-of-calibration analyser), and by context loss (a value without specimen type) [authoring judgment]. Reasoning fails when an early normal haemoglobin is read as "no significant bleeding" [S4, high].

## 10. Observables and measurement
The act itself is documented by method, device, calibration status, operator, specimen type and times of collection, receipt and result [S5, high]. Each measurement yields a quantity value with a unit and, where the profile requires it, an uncertainty statement [S1, high].

## 11. Temporal behaviour
Point-of-care blood gas results arrive within minutes; central laboratory results take tens of minutes; a cuff cycle takes under a minute [authoring judgment]. Collection time is recorded as part of the pre-examination process [S5, high]; collection time, not result time, is the phenomenon time [authoring judgment].

## 12. Clinical reasoning use
Question: what value did this property have, under which procedure, and how far can that value be trusted? Ignoring the defining parts (quantity, scale, procedure, calibration) leads to adding a point-of-care haemoglobin to a laboratory haemoglobin trend as if they were one series, or to reading a GCS sum as a ratio quantity. [authoring judgment]

## 13. Intervention and pharmacological evidence
Not warranted: a measurement act is an epistemic process; treatments act on the measured property, not on the act.

## 14. Non-biological realization
A calibrated flow meter reading a pipeline flow rate in L/s, or a benchmark harness measuring request latency in milliseconds [S1, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A measurement function m_π: (x_p(t), c) → (v, u, U, s), where x_p is the measurand, c the calibration state and context, v the reported value, u the unit or scale, and s a status (numeric, censored below, censored above, failed). With measurement error, v = x_p(t) + b_π + ε, with bias b_π and random error ε of standard deviation σ_π.

## 16. Parameters and ranges
- lactate threshold used in septic shock criteria | lac_thr | 2 | mmol/L | [S3, high]
- molar mass of lactate, used to convert mmol/L to mg/dL | M_lac | 90.08 | g/mol | [authoring judgment]

## 17. Computational realization
A `MeasurementAct` event in RT06 with the attributes of field 5. RT04 (type and unit checker) checks unit and quantity-kind compatibility of the result (A43). RT05 (semantic validator) refuses a measurement result whose act has no procedure or calibration state, and refuses numeric storage of a censored result. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes the measurement act itself; predicates read the measurement records and evidence it produces.

## 19. Executable check
`validate_measurement_act(m)` refuses an act with no quantity kind or scale, refuses an act with no procedure, refuses a result outside the procedure's measuring interval that is stored as an exact number, and refuses a calibration state that was expired at the act time unless the result is flagged.

## 20. Falsifier
If a profile could interpret measurement results correctly and reproducibly without knowing procedure or calibration state, for example if cuff and arterial-line pressures agreed within clinical tolerance in shocked patients, then requiring them here would be unnecessary for that profile.

## 21. Competency questions
- Which procedure and analyser produced this lactate, and was the analyser in calibration?
- Is this result a number or a censored value?
- Was the specimen arterial or venous?

## 22. Axiom bindings
- A41 Observation act/result separation: the act and its measurement record are distinct.
- A42 Measurement determinacy: quantity kind, value, unit, procedure, time and context are required.
- A43 Unit compatibility: results are compared or converted only between compatible units.
- A44 Procedure dependence: procedure choice changes results (cuff against arterial line, point-of-care against laboratory).

## 23. Source register
- S1: JCGM 200:2012, International vocabulary of metrology, basic and general concepts and associated terms (VIM), 3rd edition, entry 2.1 measurement (definition checked against the JCGM online text). Verified 2026-12-18.
- S2: Regenstrief Institute, LOINC Users' Guide, online edition at loinc.org (section "Major parts of a LOINC term"); release version not pinned, six-axis model. Verified 2026-12-18.
- S3: Singer M et al., 2016, The Third International Consensus Definitions for Sepsis and Septic Shock (Sepsis-3), JAMA 315(8):801 to 810.
- S4: American College of Surgeons Committee on Trauma, 2018, Advanced Trauma Life Support (ATLS) Student Course Manual, 10th edition, Chicago, ACS; shock chapter, chapter/page not verified. Verified 2026-12-18.
- S5: ISO 15189:2022, Medical laboratories, requirements for quality and competence, 4th edition, clauses 7.2 pre-examination processes and 7.3.6 documentation of examination procedures. Verified 2026-12-18.

## 24. Known gaps and limitations
The release definition lists "calibration state" as a defining part, which fits instrument measurement but not scored clinical scales such as GCS, where inter-rater training plays the role of calibration; the record allows "not applicable" and the profile must decide. The relation set has no "has calibration state" link from an act (BCSOR:083 runs from sensor or procedure), so calibration is reached through the procedure.
Source check 2026-12-18: the claim that collection time is the phenomenon time was split; ISO 15189 (S5) supports recording collection time, and the phenomenon-time reading is authoring judgment.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
