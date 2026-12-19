---
id: BCSO:0244
label: Measurement procedure
module: M15
parent: Plan specification
constraints: A13, A31, A44
predicates: none
links:
  - BCSOR:083 BCSO:0248 | has calibration state: the procedure's instrument or model has a calibration state
  - BCSOR:032 BCSO:0245 | the procedure carries a characteristic measurement uncertainty
  - BCSOR:018 BCSO:0246 | constrained by: each procedure has its own detection and quantitation limits
  - BCSOR:066 BCSO:0213 | has boundary condition: the procedure is valid only within declared conditions
---
# BCSO:0244 Measurement procedure

## 1. Identity
ID BCSO:0244, label Measurement procedure, module M15 Measurement, Quantity & Data Semantics, RC-3.0 parent Plan specification.
RC-3.0 definition: "A specified method, protocol, algorithm, instrument configuration, or operational procedure used to produce a measurement."
Development record. The RC-3.0 release row controls meaning.

## 2. Ontological category
A plan specification: a directive information entity that prescribes how measurement acts are carried out. Parent fits. It is realized in measurement acts, but it is not itself an act. [authoring judgment]

## 3. Scope and distinctions
An instance is "oscillometric non-invasive blood pressure, upper arm, adult cuff sized to arm circumference, patient supine", "invasive arterial pressure, radial catheter, transducer levelled at the phlebostatic axis and zeroed", "amperometric lactate, whole arterial blood, analysed within 15 minutes".
- Measurement act BCSO:0237: one execution of the procedure.
- Sensor BCSO:0029: the physical transducer the procedure configures.
- Measurement validity BCSO:0250: whether the procedure supports an intended interpretation; the procedure is the method, validity is a quality of method-and-result for a use.
- Diagnostic test BCSO:0119: may wrap a procedure with a diagnostic question and cut-off.
- Estimator BCSO:0030: an algorithm that infers a latent state; a derived-measure algorithm (shock index = HR/SBP) is a procedure when it computes a declared observable directly.

## 4. Necessary conditions
- A specification precise enough that two operators following it would measure the same property of the same feature in the same way.
- A declared observable property and output quantity kind or scale.
- Declared validity conditions (A31): specimen type, range, interfering conditions.

## 5. Required attributes
- `procedure_id`, `version` (A35), `observable_property_ref`, `method_principle`, `instrument_or_algorithm_ref`, `specimen_or_site`, `operating_conditions`, `measuring_interval`, `uncertainty_profile_ref`, `detection_limits_ref`, `calibration_requirements`, `known_interferences[]`.

## 6. Connections
- is_a Plan specification (release parent, upper level).
- has calibration state (BCSOR:083) BCSO:0248 Calibration state: the arterial transducer must be zeroed and levelled; the blood gas analyser runs scheduled calibrations.
- has uncertainty (BCSOR:032) BCSO:0245 Measurement uncertainty: the procedure's uncertainty budget under stated conditions.
- constrained by (BCSOR:018) BCSO:0246 Detection limit: the analyser's lower and upper reportable limits.
- has boundary condition (BCSOR:066) BCSO:0213 Boundary condition: oscillometry becomes unreliable in arrhythmia, severe vasoconstriction and very low pressures.
- Incoming: Observation act BCSO:0236 and Measurement act BCSO:0237 use procedure (BCSOR:076).

## 7. Domain profile bindings
In a laboratory profile the LOINC method axis and the device identifier carry the procedure; FHIR Observation.method and Observation.device hold it in the record [S1, high] [S2, high]. ISO 15189 requires laboratories to document and validate examination procedures [S3, high].

## 8. Physiological exemplar
In a hypotensive trauma patient, oscillometric and invasive arterial pressure diverge: in a large intraoperative comparison, non-invasive readings tended to be higher than invasive readings in the hypotensive range, so the non-invasive procedure can underestimate the severity of hypotension [S4, moderate]. Invasive measurement depends on transducer levelling: a transducer 10 cm below the heart reads about 7.4 mmHg too high, since 1 mmHg equals about 1.36 cmH2O [S5, high]. The procedure is therefore part of the meaning of a pressure value in haemorrhage.

## 9. Failure and pathophysiology
Procedures fail by misuse (wrong cuff size: a cuff too small reads high), by operation outside validity conditions (oscillometry in atrial fibrillation or profound shock), by poor dynamic response of a fluid-filled arterial line (overdamping lowers systolic and raises diastolic readings; underdamping exaggerates systolic) [S6, high], and by undocumented version changes in algorithms. [authoring judgment]

## 10. Observables and measurement
The procedure's own performance is characterized by trueness (bias), precision, measuring interval, detection limits and interference studies, usually in method validation and Bland-Altman comparison against a reference method [S7, high] [S3, high].

## 11. Temporal behaviour
Stable between versions; laboratory methods are revalidated on change, and calibration requirements set how often a procedure must be re-verified in use [S3, high].

## 12. Clinical reasoning use
Question: how was this value produced, and is that method valid in this patient's condition? Ignoring it leads to trusting a cuff pressure in a peripherally shut-down patient in whom an arterial line would read lower, or to merging point-of-care and laboratory results without accounting for method bias. [authoring judgment]

## 13. Intervention and pharmacological evidence
For adults with septic shock requiring vasopressors, the Surviving Sepsis Campaign suggests invasive arterial pressure monitoring over non-invasive monitoring as soon as practical and if resources are available (weak recommendation, very low quality evidence) [Evidence: guideline] [S8, moderate]. The rationale is procedural: invasive monitoring is continuous and more reliable during hypotension [Evidence: expert consensus] [S8, moderate].

## 14. Non-biological realization
A documented test procedure for measuring service latency (percentile, window, client location), or a metrology laboratory's written calibration procedure [S3, high]. Mapping kind: identity/reuse; TM0. [authoring judgment]

## 15. Mathematical representation
A procedure π defines an observation map h_π: x → (v, U), with characteristic bias b_π(x), precision σ_π(x), measuring interval [L_π, H_π] and validity domain D_π over operating conditions. Two procedures π₁, π₂ for the same property agree within limits δ if, over D_π₁ ∩ D_π₂, the Bland-Altman limits of agreement (mean difference ± 1.96 SD of differences) lie inside ±δ [S7, high].

## 16. Parameters and ranges
- pressure error per 10 cm transducer height offset | e_level | about 7.4 | mmHg per 10 cm | [S5, high]
- Bland-Altman limits of agreement multiplier | z_LoA | 1.96 | standard deviations of differences | [S7, high]

## 17. Computational realization
A versioned `MeasurementProcedure` entry resolved by RT03 (ontology and profile resolver). Every measurement record references a procedure version, and RT12 can replay interpretation against the procedure version in force (A35). RT05 (semantic validator) refuses comparison or trending across procedures without a declared agreement or conversion. [authoring judgment]

## 18. Predicate roles
Not warranted: no release UBSRL predicate takes a measurement procedure as an argument; procedures shape the evidence that P006 later judges.

## 19. Executable check
`validate_procedure_use(m)` refuses a measurement whose procedure has no version, refuses a result reported outside the procedure's measuring interval as an exact value, and refuses a trend across two procedures with no declared agreement.

## 20. Falsifier
If cuff and arterial-line pressures, or point-of-care and laboratory lactates, agreed within clinically relevant limits across all conditions the profile covers, then preserving the procedure (A44) would not change interpretation there.

## 21. Competency questions
- Which procedure and version produced this value?
- Is this procedure valid in a patient who is vasoconstricted and hypotensive?
- Can these two series be trended together?

## 22. Axiom bindings
- A13 Provenance requirement: high-consequence evidence carries its method.
- A31 Boundary-condition obligation: each procedure states its validity limits.
- A44 Procedure dependence: the procedure is preserved because it changes results.

## 23. Source register
- S1: Regenstrief Institute, LOINC Users' Guide, online edition at loinc.org (section "Major parts of a LOINC term"); release version not pinned, method axis. Verified 2026-12-18.
- S2: HL7 International, FHIR Release 4 (v4.0.1, 2019), Observation resource, Observation.method and Observation.device elements. Verified 2026-12-18.
- S3: ISO 15189:2022, Medical laboratories, requirements for quality and competence, 4th edition, clauses 7.3.2 verification and 7.3.3 validation of examination methods, 7.3.6 documentation of examination procedures, 6.5 equipment calibration and metrological traceability. Verified 2026-12-18.
- S4: Wax DB, Lin HM and Leibowitz AB, 2011, Invasive and concomitant noninvasive intraoperative blood pressure monitoring: observed differences in measurements and associated therapeutic interventions, Anesthesiology 115(5):973 to 978.
- S5: Hall JE and Hall ME, 2021, Guyton and Hall Textbook of Medical Physiology, 14th edition, Elsevier (ISBN 978-0-323-59712-8), pressure measurement (1 mmHg ≈ 1.36 cmH2O); chapter/page not verified. Verified 2026-12-18.
- S6: Gardner RM, 1981, Direct blood pressure measurement: dynamic response requirements, Anesthesiology 54(3):227 to 236.
- S7: Bland JM and Altman DG, 1986, Statistical methods for assessing agreement between two methods of clinical measurement, Lancet 1(8476):307 to 310.
- S8: Evans L et al., 2021, Surviving Sepsis Campaign: international guidelines for management of sepsis and septic shock 2021, Critical Care Medicine 49(11):e1063 to e1143.

## 24. Known gaps and limitations
The release parent Plan specification excludes the realized instrument configuration from being a material thing, though the definition lists "instrument configuration"; the record treats it as the specification of a configuration. The Surviving Sepsis recommendation is for septic shock, not haemorrhage; the record uses it only for the procedural point. The relation set lacks a "has interference" or "agrees with" relation for method comparison.

## 25. Status and claim maturity
Draft, 2026-12-18, template v0.3. CM0: coherent specification only, not independently reviewed or tested.
